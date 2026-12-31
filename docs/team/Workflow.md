# Workflow PDC-8

`pdc-8-(fungsi)` -> `pdc-8` (fork tim) -> `drestanto:main` (PR akhir)

## Branch dan commit
| Orang | Branch | Contoh commit |
|---|---|---|
| Billy | `pdc-8-router` | `(pdc-8-router) isi _run_export` |
| Ahmad | `pdc-8-snapshot` | `(pdc-8-snapshot) isi _snapshot_db` |
| Ferry | `pdc-8-zip` | `(pdc-8-zip) isi _write_zip` |
| Nawaf | `pdc-8-verifikasi` | `(pdc-8-verifikasi) isi verify_package` |
| Orang 5 | `pdc-8-fat32` | `(pdc-8-fat32) isi is_fat32` |

Format: `(pdc-8-fungsi) apa yang benar-benar dikerjakan`.

## Langkah
```bash
git checkout pdc-8
git pull
git checkout -b pdc-8-zip        # ganti sesuai bagianmu

# kerjakan, lalu tes
git add apps/backend/app/transfer
git status
git commit -m "(pdc-8-zip) isi _write_zip"
git push -u origin pdc-8-zip
```

## Pull request
- **base repository:** `ferrysinaga/portfolio-organizer`
- **base:** `pdc-8`
- **compare:** branch kamu
- Minta 1 teman review sebelum merge.

## Aturan
- Commit dari akun sendiri, sesuai yang benar-benar dikerjakan.
- Selama di fork, jangan tulis `#14` atau link issue.
- Jangan commit `uji_import.py`.
- PR akhir berjudul `[PDC-8] Export Package`, isi `Closes #14`, tanpa folder `docs/team`.
- Jangan tambahin Refs drestanto#14 dalam pesan commit
