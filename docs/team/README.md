# PDC-8 Export Package: jobdesk kelompok

Deadline: 7 Januari 2027, 23:59 WIB.

## Langkah untuk semua orang
1. Ambil branch dari ketua (butuh main.py dan modul job PDC-7), lalu buat branch latihan sendiri.
2. Salin isi `kode/app/transfer/` dari zip-mu ke `apps/backend/app/transfer/`.
3. Isi bagian yang bertanda `NAMA FUNCTION` atau `ISI DI SINI`, lalu hapus baris `raise NotImplementedError`.
4. Jalankan tes bagianmu, lalu semua tes: `python -m pytest app/transfer tests -q`
5. Setor ke ketua: fungsi yang kamu isi (bukan satu file penuh), bukti, penjelasan singkat, dan bagian yang sempat salah.
6. Tulis refleksi sendiri di isu #14, sesuai yang benar-benar kamu kerjakan. Kode dasar modul sudah disiapkan lebih dulu, jadi jangan menulis seolah dibuat dari nol.

Jalankan perintah dari folder `apps/backend` dengan .venv aktif. Jangan commit `uji_import.py`.

## Billy Andreas (ketua)
- **Poin DoD:** 2. Proses build jalan sebagai job async (202 + job_id), tidak memblokir request lain
- **Isi fungsi:** `_run_export` di `router.py`
- **Tes:** `python -m pytest app/transfer -v -k "test_status_job"`
- **Bukti yang disetor:** Screenshot job_id dan status completed

## Ahmad Fuady
- **Poin DoD:** 4. Dataset besar tidak membuat backend hang (plus feedback dosen soal WAL)
- **Isi fungsi:** `_snapshot_db` di `export_package.py`
- **Tes:** `python -m pytest app/transfer -v -k "selagi"`
- **Bukti yang disetor:** Screenshot health tetap cepat selama export, dan tes selagi lolos

## Ferry Firmando
- **Poin DoD:** 3. Progress naik seiring file masuk ke zip
- **Isi fungsi:** `_write_zip` di `export_package.py`
- **Tes:** `python -m pytest app/transfer -v -k "manifest"`
- **Bukti yang disetor:** Screenshot persentase naik

## Nawaf  Muhammad Fawaz
- **Poin DoD:** 1. manifest.json dan semua hash cocok 100%
- **Isi fungsi:** `_hash_entries`, `verify_package` di `export_package.py`
- **Tes:** `python -m pytest app/transfer -v -k "verifikasi_paralel or diubah_ditolak"`
- **Bukti yang disetor:** Screenshot tes verifikasi lolos dan hasil benchmark

## Muhammad Afiq Aqhdaq
- **Poin DoD:** 5. Package bisa dipakai PDC-9 (plus cek FAT32 dari SPEC)
- **Isi fungsi:** `is_fat32` di `export_package.py`
- Satu lagi: blok cek FAT32 sebelum menulis di `build_package` (cari `ISI DI SINI`).
- **Tes:** `python -m pytest app/transfer -v -k "fat32"`
- **Bukti yang disetor:** Screenshot tes fat32 lolos dan tulisan BERHASIL dari uji_import.py
