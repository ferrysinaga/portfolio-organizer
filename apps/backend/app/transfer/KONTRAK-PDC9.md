# Kontrak PDC-8 (export) untuk PDC-9 (import)

Status: usulan PDC-8, belum disepakati PDC-9.

## Isi file `.portfolioorg` (zip, tanpa kompresi, ZIP64)

- `manifest.json`: `{"files": [{"path": "library.db", "sha256": "..."}, ...]}`
- `library.db`: snapshot lewat SQLite backup API. Tabel `jobs` dikosongkan.
- `media/...`: path relatif terhadap `data/`, selalu memakai `/`.

`manifest.json` tidak tercantum di daftar `files`. Folder `backups/` tidak ikut.

## Fungsi yang boleh langsung dipakai

```python
from app.transfer.export_package import verify_package, PackageInvalid

manifest = verify_package(package_path)  # raise PackageInvalid kalau tidak cocok
```

Argumen opsional: `workers`, `on_progress(0..100)`, `should_cancel()`.
Saat cancel, fungsi ini raise `ExportCancelled`.

## Alur import yang disarankan

1. `verify_package(package_path)`.
2. Ekstrak **hanya** file yang ada di `manifest["files"]` ke folder staging.
3. Cek ulang hash hasil ekstrak, lalu swap atomik dengan `data/`.
4. Kalau gagal di langkah mana pun, `data/` lama tidak disentuh.

## Perlu disepakati

- Database hasil import tidak punya riwayat job. Job `package_import` dijaga dengan
  `export_job` sebelum swap dan `restore_job` sesudahnya (keputusan D-014 PDC-7).
- Package tidak membawa `backups/`. Kalau swap mengganti seluruh `data/`, backup lama
  di komputer tujuan perlu dipertahankan di sisi import.
- File media yang gagal dibaca saat export tidak ada di package walau mungkin masih
  tercatat di database. Daftarnya ada di `result.errors` job export.
