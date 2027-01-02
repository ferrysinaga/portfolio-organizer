# Panduan tes, screenshot, dan PR PDC-8

Deadline: 7 Januari 2027, 23:59 WIB.

## A. Siapkan branch PR (tanpa file PDC-7)
1. GitHub Desktop: Branch > New branch, nama `pdc-8-export-package`, based on **upstream/main**.
2. Ekstrak `pdc8-PR-final.zip` ke folder `portfolio-organizer` (folder paling atas), timpa.
3. Di `apps/backend/app/main.py`, di bawah `app.include_router(portfolios.router)`, tambahkan:

```python
from app.transfer.router import router as transfer_router
app.include_router(transfer_router)
```

4. Terminal VS Code:

```powershell
cd D:\projek\portfolio-organizer\apps\backend
.venv\Scripts\Activate.ps1
python -m pytest tests -q
```
Harapan: `28 passed`.

5. Commit: `feat(pdc8): export package .portfolioorg sebagai job async`, lalu **Publish branch**.
   File yang ikut hanya `app/transfer/` (5 file), `tests/test_export_package.py`, dan `main.py`.

## B. Branch tes (gabung PDC-7, JANGAN di-commit atau di-push)
1. GitHub Desktop: New branch `tes-gabung-pdc7`, based on `pdc-8-export-package`.
2. Terminal:

```powershell
git fetch https://github.com/muriz-dev/portfolio-organizer pdc-7-pr
git checkout FETCH_HEAD -- app/jobs tests/test_jobs_d014.py
```
3. Tambahkan di `main.py`:

```python
from app.jobs.router import router as jobs_router
app.include_router(jobs_router)
```

## C. Tes dan screenshot (Win + Shift + S)

### SS1: tes otomatis
```powershell
python -m pytest tests -v
```
Harapan: `31 passed`. Pastikan baris `31 passed` dan tes `test_export_selagi_database_ditulisi` terlihat (boleh dua gambar).

### Terminal 1: server
```powershell
Remove-Item -Recurse -Force "$env:TEMP\pdc8-coba","$env:TEMP\pdc8-hasil" -ErrorAction SilentlyContinue
$env:PORTFOLIO_DATA_DIR="$env:TEMP\pdc8-coba\data"
uvicorn app.main:app
```

### Terminal 2: data dummy (sekitar 2 GB, sediakan ruang 8 GB)
```powershell
cd D:\projek\portfolio-organizer\apps\backend
.venv\Scripts\Activate.ps1
$d="$env:TEMP\pdc8-coba\data\media\originals"
mkdir $d -Force | Out-Null
1..3000 | % { "isi $_" | Set-Content "$d\foto_$_.jpg" }
1..200 | % { fsutil file createnew "$d\besar_$_.bin" 10485760 | Out-Null }
python -c "import sqlite3,os; c=sqlite3.connect(os.environ['TEMP']+'/pdc8-coba/data/library.db'); c.execute('create table if not exists activities(title)'); c.commit()"
```

### SS2: job_id, progress naik, server tidak hang
```powershell
$u="http://127.0.0.1:8000"
$job=Invoke-RestMethod -Method Post "$u/transfer/export"
$job | Format-List
do {
  $ms=(Measure-Command { Invoke-RestMethod "$u/health" }).TotalMilliseconds
  $s=Invoke-RestMethod "$u/jobs/$($job.job_id)"
  "{0} {1}% health {2:N0} ms" -f $s.status,$s.progress,$ms
  Start-Sleep -Milliseconds 500
} while ($s.status -in "queued","running")
```
Ambil dua gambar: bagian atas (`job_id` dan persentase awal) dan bagian bawah (`completed 100%`).

### SS3: 202 Accepted
Di terminal 1, scroll ke `"POST /transfer/export HTTP/1.1" 202 Accepted`.

### SS4: manifest dan hash cocok
```powershell
tar -tf $s.result.path | Select-Object -First 8
tar -tf $s.result.path | Select-String manifest
python "$HOME\Downloads\pc\uji_import.py" $s.result.path "$env:TEMP\pdc8-hasil"
```
Harapan: `manifest.json` muncul dan `BERHASIL: semua hash cocok, 3200 file media, database: ok`.

### SS5: benchmark
Matikan server (Ctrl+C), lalu:
```powershell
python -m app.transfer.benchmark_export
```

### Selesai: bersihkan
```powershell
Remove-Item -Recurse -Force "$env:TEMP\pdc8-coba","$env:TEMP\pdc8-hasil"
git restore --staged --worktree app/main.py app/jobs
git rm -f tests/test_jobs_d014.py
git status
```
`git status` harus bersih. Setelah itu kembali ke `pdc-8-export-package`.

## D. Buka PR
Dari branch `pdc-8-export-package` ke `drestanto/portfolio-organizer` `main`.

Judul: `[PDC-8] Export Package`

Isi:

```
Closes #14

## Isi
- POST /transfer/export: job async, membalas 202 + job_id
- Package .portfolioorg: manifest.json (sha256), snapshot library.db, media
- Verifikasi hash paralel (process pool), cancel, cek FAT32
- Tes di tests/test_export_package.py dan benchmark

## Ketergantungan
Butuh modul job PDC-7 (GET /jobs/{id}). Tanpa itu endpoint membalas 501.
Bukti lewat server diambil di branch lokal gabungan dengan pdc-7-pr.

## Catatan
- Perubahan di luar folder modul: dua baris di app/main.py dan satu file tes di tests/.
- Belum diuji dengan implementasi final PDC-9.

Bukti DoD ada di komentar Issue #14.
```

## E. Komentar bukti di Issue #14
Tempel teks ini, lalu seret tiap screenshot ke bawah judulnya.

```
## Bukti DoD PDC-8
Link PR: (isi)
Diuji di laptop Billy, gabungan branch PDC-8 dan pdc-7-pr.

### Tes otomatis: 31 passed
(SS1)

### 1. manifest.json dan semua hash cocok 100%
3.200 file media, semua hash cocok.
(SS4)

### 2. Job async (202 + job_id), tidak memblokir
(SS3 dan bagian atas SS2)

### 3. Progress naik sampai 100%
(SS2)

### 4. Dataset besar (3.200 file, sekitar 2 GB) tidak membuat backend hang
/health tetap dijawab selama export.
(SS2)

### 5. Dipakai PDC-9: BELUM PENUH
Diuji dengan script import tiruan di folder data berbeda (SS4). Belum diuji dengan import_package.py final PDC-9.

### Benchmark verifikasi (1, 2, 4 worker)
(SS5)
```

Centang poin 1-4 saja kalau hasilmu sesuai. Poin 5 dicentang setelah diuji dengan kode PDC-9.

## F. Refleksi
Tiap anggota menulis komentar terpisah, diawali nama, sesuai yang benar-benar dia lakukan (membaca, mengetes, atau mengisi fungsi).
