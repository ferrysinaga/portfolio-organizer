"""PDC-8 — Export Package (Transfer Keluar)

Mengemas folder `data/` (snapshot `library.db` + media) menjadi paket ZIP
`.portfolioorg` lengkap dengan `manifest.json` (SHA-256 per file).
"""

from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
import hashlib
import json
import os
from pathlib import Path
import shutil
import sqlite3
import tempfile
from typing import Any, Callable
import zipfile

CHUNK_SIZE = 1024 * 1024
FAT32_FILE_LIMIT_BYTES = 4 * 1024 * 1024 * 1024
EXCLUDED_SUFFIXES = {".tmp", ".part", ".bak", "-wal", "-shm", "-journal"}
EXCLUDED_NAMES = {"manifest.json"}
EXCLUDED_DIRS = {"__pycache__", ".git"}


class ExportCancelledError(Exception):
    """Dilemparkan saat pembatalan kooperatif diminta oleh PDC-7."""


class ExportPackageError(Exception):
    """Error standar PDC-8 dengan payload {code, message, details}."""

    def __init__(self, code: str, message: str, details: dict[str, Any] | None = None) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.details = details or {}

    def to_dict(self) -> dict[str, Any]:
        return {
            "code": self.code,
            "message": self.message,
            "details": self.details,
        }


@dataclass(frozen=True)
class ExportTarget:
    rel_path: str
    source_path: Path
    size_bytes: int


def normalize_rel_posix(path: Path, root: Path) -> str:
    """Konversi path ke relatif POSIX ('/') dan tolak traversal/absolut."""
    resolved_root = root.resolve()
    resolved_path = path.resolve()
    try:
        rel = resolved_path.relative_to(resolved_root)
    except ValueError as exc:
        raise ExportPackageError(
            "EXPORT_PATH_ERROR",
            "Path berada di luar direktori data/",
            {"path": str(path)},
        ) from exc

    posix_rel = rel.as_posix()
    if not posix_rel or posix_rel.startswith("/") or ".." in Path(posix_rel).parts:
        raise ExportPackageError(
            "EXPORT_PATH_ERROR",
            "Path relatif tidak valid",
            {"path": posix_rel},
        )
    return posix_rel


def snapshot_sqlite_wal(source_db: Path, dest_db: Path) -> Path:
    """Buat snapshot konsisten SQLite (mendukung mode WAL & indeks FTS5)."""
    dest_db.parent.mkdir(parents=True, exist_ok=True)
    src_conn = sqlite3.connect(str(source_db))
    dst_conn = sqlite3.connect(str(dest_db))
    try:
        src_conn.backup(dst_conn)
        dst_conn.commit()
    except sqlite3.Error as exc:
        raise ExportPackageError(
            "EXPORT_DB_SNAPSHOT_FAILED",
            "Gagal membuat snapshot SQLite library.db",
            {"db_path": str(source_db), "reason": str(exc)},
        ) from exc
    finally:
        dst_conn.close()
        src_conn.close()
    return dest_db


def _hash_single_file(file_path: str) -> tuple[str | None, str | None]:
    """Hitung SHA-256 streaming per chunk; aman untuk dipanggil ProcessPoolExecutor."""
    path = Path(file_path)
    digest = hashlib.sha256()
    try:
        with open(path, "rb") as handle:
            while chunk := handle.read(CHUNK_SIZE):
                digest.update(chunk)
        return digest.hexdigest(), None
    except OSError as exc:
        return None, str(exc)


def _is_wal_sidecar(filename: str) -> bool:
    lower = filename.lower()
    return lower.startswith("library.db-") and any(
        lower.endswith(suffix) for suffix in ("-wal", "-shm", "-journal")
    )


def _collect_targets(
    data_dir: Path,
    snapshot_db_path: Path | None = None,
    include_backups: bool = False,
) -> tuple[list[ExportTarget], list[dict[str, Any]]]:
    """Kumpulkan daftar file target dengan path relatif POSIX yang deterministik."""
    targets: list[ExportTarget] = []
    errors: list[dict[str, Any]] = []

    resolved_root = data_dir.resolve()
    resolved_snap = snapshot_db_path.resolve() if snapshot_db_path else None
    resolved_source_db = (data_dir / "library.db").resolve()

    for root_str, dirnames, filenames in os.walk(resolved_root, followlinks=False):
        current_dir = Path(root_str)
        dirnames[:] = [
            d
            for d in sorted(dirnames)
            if d not in EXCLUDED_DIRS and (include_backups or d != "backups")
        ]

        for filename in sorted(filenames):
            file_path = current_dir / filename
            if file_path.is_symlink():
                continue
            if filename in EXCLUDED_NAMES or _is_wal_sidecar(filename):
                continue
            if file_path.suffix.lower() in EXCLUDED_SUFFIXES:
                continue

            try:
                resolved_file = file_path.resolve()
                if resolved_snap and resolved_file == resolved_snap:
                    continue
                if resolved_file == resolved_source_db:
                    continue

                rel_path = normalize_rel_posix(file_path, resolved_root)
                if rel_path == "library.db":
                    continue
                size_bytes = file_path.stat().st_size
                targets.append(
                    ExportTarget(
                        rel_path=rel_path,
                        source_path=file_path,
                        size_bytes=size_bytes,
                    )
                )
            except ExportPackageError as err:
                errors.append(err.to_dict())
            except OSError as exc:
                errors.append(
                    {
                        "code": "EXPORT_FILE_STAT_ERROR",
                        "message": str(exc),
                        "details": {"file": filename},
                    }
                )

    if snapshot_db_path and snapshot_db_path.exists():
        try:
            size_bytes = snapshot_db_path.stat().st_size
            targets.append(
                ExportTarget(
                    rel_path="library.db",
                    source_path=snapshot_db_path,
                    size_bytes=size_bytes,
                )
            )
        except OSError as exc:
            errors.append(
                {
                    "code": "EXPORT_DB_STAT_ERROR",
                    "message": str(exc),
                    "details": {"file": "library.db"},
                }
            )

    targets.sort(key=lambda item: item.rel_path)
    return targets, errors


def build_manifest(
    data_dir: str,
    max_workers: int | None = None,
    snapshot_db_path: str | None = None,
    include_backups: bool = False,
    on_progress: Callable[[int], None] | None = None,
    is_cancelled: Callable[[], bool] | None = None,
) -> dict[str, Any]:
    """Bangun manifest.json dengan hashing SHA-256 paralel (ProcessPoolExecutor)."""
    root = Path(data_dir)
    if not root.exists() or not root.is_dir():
        raise ExportPackageError(
            "EXPORT_SOURCE_NOT_FOUND",
            "Folder data/ tidak ditemukan",
            {"data_dir": str(root)},
        )

    snap_path = Path(snapshot_db_path) if snapshot_db_path else None
    targets, item_errors = _collect_targets(
        root,
        snapshot_db_path=snap_path,
        include_backups=include_backups,
    )
    total = len(targets)

    if total == 0:
        return {"files": [], "errors": item_errors}

    source_paths = [str(item.source_path) for item in targets]
    results: list[tuple[str | None, str | None]] = []

    if is_cancelled and is_cancelled():
        raise ExportCancelledError("Export dibatalkan sebelum hashing selesai.")

    if max_workers == 1 or total == 1:
        for idx, src in enumerate(source_paths):
            if is_cancelled and is_cancelled():
                raise ExportCancelledError("Export dibatalkan saat hashing.")
            results.append(_hash_single_file(src))
            if on_progress:
                on_progress(int(((idx + 1) / total) * 45))
    else:
        with ProcessPoolExecutor(max_workers=max_workers) as pool:
            for idx, res in enumerate(pool.map(_hash_single_file, source_paths, chunksize=16)):
                if is_cancelled and is_cancelled():
                    raise ExportCancelledError("Export dibatalkan saat hashing paralel.")
                results.append(res)
                if on_progress:
                    on_progress(int(((idx + 1) / total) * 45))

    manifest_files: list[dict[str, str]] = []
    for target, (digest, err_msg) in zip(targets, results):
        if digest is not None:
            manifest_files.append({"path": target.rel_path, "sha256": digest})
        else:
            item_errors.append(
                {
                    "code": "EXPORT_HASH_FAILED",
                    "message": err_msg or "Gagal menghitung SHA-256",
                    "details": {"file": target.rel_path},
                }
            )

    return {"files": manifest_files, "errors": item_errors}


def _check_fat32_warnings(output_path: Path, targets: list[ExportTarget]) -> list[str]:
    """Deteksi batas 4 GB per file jika target berada di filesystem FAT32."""
    warnings: list[str] = []
    oversized = [t.rel_path for t in targets if t.size_bytes >= FAT32_FILE_LIMIT_BYTES]
    if oversized:
        warnings.append(
            f"Terdapat {len(oversized)} file >= 4 GB yang berisiko gagal di drive FAT32."
        )

    drive_root = output_path.anchor or str(output_path.parent)
    if os.name == "nt" and drive_root:
        try:
            import ctypes

            fs_name_buf = ctypes.create_unicode_buffer(64)
            ok = ctypes.windll.kernel32.GetVolumeInformationW(
                ctypes.c_wchar_p(drive_root),
                None,
                0,
                None,
                None,
                None,
                fs_name_buf,
                len(fs_name_buf),
            )
            if ok and fs_name_buf.value.upper() == "FAT32":
                warnings.append(
                    "Target drive terdeteksi FAT32 (batas 4 GB per file); pastikan ukuran .portfolioorg aman."
                )
        except Exception:
            pass
    return warnings


def build_package(
    data_dir: str,
    output_path: str,
    on_progress: Callable[[int], None] | None = None,
    is_cancelled: Callable[[], bool] | None = None,
    max_workers: int | None = None,
    include_backups: bool = False,
) -> dict[str, Any]:
    """Bangun file `.portfolioorg` secara atomik via file `.part` + cleanup saat batal/gagal."""
    root = Path(data_dir)
    out_path = Path(output_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    temp_zip = out_path.parent / f".{out_path.name}.{os.getpid()}.part"

    warnings: list[str] = []

    with tempfile.TemporaryDirectory(prefix="pdc8_snap_") as snap_tmpdir:
        snapshot_db = Path(snap_tmpdir) / "library.db"
        source_db = root / "library.db"
        if source_db.exists():
            snapshot_sqlite_wal(source_db, snapshot_db)

        targets, collect_errors = _collect_targets(
            root,
            snapshot_db_path=snapshot_db if snapshot_db.exists() else None,
            include_backups=include_backups,
        )
        warnings.extend(_check_fat32_warnings(out_path, targets))

        def _hash_progress(pct: int) -> None:
            if on_progress:
                on_progress(min(45, max(0, pct)))

        manifest_data = build_manifest(
            data_dir=str(root),
            max_workers=max_workers,
            snapshot_db_path=str(snapshot_db) if snapshot_db.exists() else None,
            include_backups=include_backups,
            on_progress=_hash_progress,
            is_cancelled=is_cancelled,
        )

        # Schema manifest.json ketat untuk PDC-9: hanya {"files": [...]}.
        manifest_payload = {"files": manifest_data["files"]}
        errors = [*collect_errors, *manifest_data.get("errors", [])]
        target_map = {t.rel_path: t.source_path for t in targets}

        try:
            with zipfile.ZipFile(temp_zip, "w", compression=zipfile.ZIP_DEFLATED) as zf:
                zf.writestr(
                    "manifest.json",
                    json.dumps(manifest_payload, indent=2, ensure_ascii=False),
                )

                entries = manifest_payload["files"]
                total = max(len(entries), 1)
                for idx, entry in enumerate(entries):
                    if is_cancelled and is_cancelled():
                        raise ExportCancelledError("Export dibatalkan saat menulis ZIP.")

                    rel_path = entry["path"]
                    src_file = target_map.get(rel_path)
                    if src_file and src_file.exists():
                        zf.write(src_file, arcname=rel_path)
                    else:
                        errors.append(
                            {
                                "code": "EXPORT_MISSING_SOURCE",
                                "message": "File sumber tidak ditemukan saat zipping",
                                "details": {"file": rel_path},
                            }
                        )

                    if on_progress:
                        pct = 45 + int(((idx + 1) / total) * 55)
                        on_progress(min(99, pct))

            shutil.move(str(temp_zip), str(out_path))
            if on_progress:
                on_progress(100)
        except Exception:
            if temp_zip.exists():
                temp_zip.unlink(missing_ok=True)
            raise

    return {
        "path": str(out_path),
        "warnings": warnings,
        "errors": errors,
    }