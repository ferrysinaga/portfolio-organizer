# Tim PDC-8: Export Package

Membungkus data aplikasi (`library.db` + media + `manifest.json`) menjadi satu file `.portfolioorg` untuk dipindah ke komputer lain.

**Deadline:** 7 Januari 2027, 23:59 WIB (target internal 6 Januari).

## Aturan commit (wajib)
Semua commit masuk lewat branch `pdc-8` di `ferrysinaga/portfolio-organizer`, **bukan `main`**.

- **Summary:** `[PDC-8] apa yang dikerjakan`, pakai bahasa Indonesia
- **Description:** wajib diisi, tidak boleh kosong. Tulis poin-poin perubahan yang benar-benar dibuat.
- Jangan tulis `#14`, `Refs`, atau link issue.

Contoh:

**Summary**
```text
[PDC-8] Memperbarui profil tim dan workflow
```

**Description**
```text
- Melengkapi data anggota di team-profile.md
- Memperbarui format nama branch dan judul commit di Workflow.md
- Menegaskan semua pekerjaan masuk ke branch pdc-8
```

## Isi folder
| File | Isinya |
|---|---|
| `team-profile.md` | Anggota dan bagiannya |
| `Workflow.md` | Aturan branch, commit, dan PR |
| `KONTRAK-PDC9.md` | Usulan format package untuk PDC-9 |
| `reflections/` | Draf refleksi |

## Definition of Done
- [ ] Manifest dan semua hash cocok 100%
- [ ] Export jalan sebagai job async (`202` + `job_id`)
- [ ] Progress naik seiring file masuk ke zip
- [ ] Ribuan file tidak membuat backend hang
- [ ] Package bisa di-import PDC-9

## Menjalankan tes
Dari `apps/backend` dengan `.venv` aktif:
```bash
python -m pytest app/transfer tests -q
```