# Checkpoint — 31 Des 2026 (untuk cek Pak Dyas ±09.00-10.00 WIB)

Snapshot diambil pagi 31 Des 2026 dari GitHub `drestanto/portfolio-organizer` (issue + PR).
Deadline project: Kamis, 7 Jan 2027, 23:59 WIB.

## Ringkasan cepat

- **17 issue modul** semua masih OPEN (1 per modul, OS-1..6, PDC-1..11). Semua masih punya
  komentar pengumuman deadline dari owner (21 Des) — baseline, bukan progress.
- **3 PR** sejauh ini, semua dari modul **OS-2** / **PDC-7** — belum ada PR dari 15 modul lain.
- **Belum ada review/approval** di PR manapun (`reviews: []` di ketiganya) — jadi belum ada
  "PR yang disetujui" untuk di-merge hari ini.
- Refleksi individu **tidak** dicek di sini — itu di Rise (LMS kampus), bukan komentar issue.
  Jangan jadikan ketiadaan refleksi di issue sebagai alasan nahan merge/close.

## Status per PR

| PR | Modul | Status | Catatan |
|----|-------|--------|---------|
| [#18](https://github.com/drestanto/portfolio-organizer/pull/18) | OS-2 (Khidhir-ziyan) | OPEN, bukan draft | Closes #2. Eksplisit di body: "Belum siap di-merge sampai seluruh DoD terpenuhi" — masih tahap 1 (activity dropdown, file picker). Checklist "pekerjaan berikutnya" masih kosong semua. |
| [#19](https://github.com/drestanto/portfolio-organizer/pull/19) | PDC-7 (muriz-dev) | OPEN, **draft** | Closes #13. Body bilang sengaja draft, DoD & refleksi individu menyusul sebelum "ready for review". |
| [#20](https://github.com/drestanto/portfolio-organizer/pull/20) | OS-2 (Lnggaa) | **CLOSED** (self-closed, 31 Des 02:44, 2 menit setelah dibuka) | Branch `OS-2-progress-bar`, isinya = commit-commit PR #18 + 1 commit tambahan punya Lnggaa ("tambah progress bar dan polling status job"). Ini kelihatannya **tabrakan antar anggota kelompok OS-2**: Lnggaa buka PR dari branch sendiri yang menumpuk di atas kerjaan Khidhir, lalu close sendiri — kemungkinan sadar itu duplikat PR #18. **Perlu ditanyakan ke kelompok OS-2**: progress bar + polling dari Lnggaa itu mau disatukan ke PR #18 atau branch terpisah? Supaya tidak ada kerja ganda/hilang. |

**Kesimpulan PR: belum ada yang siap merge.** #18 eksplisit belum, #19 masih draft, #20 sudah ditutup sendiri.

## Issue yang butuh balasan owner — SUDAH DIBALAS (31 Des)

1. **[#2] OS-2 — Import Media & Progress** ✅ dibalas — jawab 3 pertanyaan Khidhir (status
   PDC-2/PDC-7 belum siap untuk integrasi, dispatch per-chunk tetap 1 job ID itu sudah benar,
   belum ada branch integration test) + sekalian tanya soal duplikasi PR #20/#18 di komentar
   yang sama.
2. **[#11] PDC-5 — Portfolio & Story API** ✅ diputuskan — bukan nunggu PDC-5 approve, owner
   langsung putuskan kontrak `GET /portfolios/{id}` pakai usulan PDC-6 apa adanya (items
   ter-resolve, `title`, `items: []` untuk kosong, `404 PORTFOLIO_NOT_FOUND`), ditulis ke
   `docs/api/README.md` bagian "DECIDED", lalu diposting sebagai keputusan final ke issue,
   bukan pertanyaan. PDC-5 tinggal implementasikan.

## Koordinasi antar kelompok yang sudah jalan sendiri (info saja, tidak perlu aksi owner)

- **D-014** (status job `package_import` saat PDC-9 swap `library.db`) — diskusi PDC-7 ⇄ PDC-9
  di [#13](https://github.com/drestanto/portfolio-organizer/issues/13) dan
  [#15](https://github.com/drestanto/portfolio-organizer/issues/15), selesai disepakati
  30 Des, helper `export_job`/`restore_job` sudah merged ke branch `pdc-7` (PR #12 di fork
  muriz-dev, bukan ke repo utama). Rapi, tidak perlu tindakan owner.
- PDC-7 (arsya2405) membagikan `module-contract.md` miliknya ke issue PDC-2, PDC-5, PDC-6,
  PDC-8, PDC-9 (28 Des) — sekadar notifikasi, tidak perlu balasan.

## Modul yang masih nihil progress — SUDAH DIKASIH HINT (31 Des)

OS-1 (#1), OS-3 (#3), OS-4 (#4), OS-5 (#5), OS-6 (#6), PDC-1 (#7), PDC-3 (#9), PDC-4 (#10),
PDC-6 (#12), PDC-8 (#14), PDC-10 (#16), PDC-11 (#17) — 12 issue yang belum ada komentar
progress dari kelompoknya sendiri. Masing-masing sudah dikomentari 1 hint teknis (arah ke
teknik/section SPEC yang relevan, bukan instruksi implementasi) supaya ada titik mulai, tanpa
mendikte caranya. Lihat komentar terbaru di tiap issue untuk isinya.

Masih 7 hari ke deadline (7 Jan 2027 23:59) — belum mendesak, tapi worth dipantau kalau makin
dekat tanggal masih belum ada gerakan setelah hint ini.

## Action items — sisa, nunggu kamu (Pak Dyas)

1. **Klarifikasi PR #20 vs #18 ke kelompok OS-2** — sudah disinggung di balasan [#2], tapi
   belum ada jawaban dari kelompoknya soal commit progress bar punya Lnggaa mau disatukan ke
   PR #18 atau tidak. Pantau balasannya.
2. **Belum ada PR yang siap merge, belum ada issue yang pantas di-close** — #18 eksplisit
   belum siap (body-nya sendiri bilang begitu), #19 masih draft nunggu PDC-7 siap. Tunggu
   update berikutnya.
3. **Pantau 12 modul yang baru dikasih hint** — kalau mendekati deadline masih belum ada
   progress sama sekali, mungkin perlu tindak lanjut lebih langsung (japri/ketemu kelompok).
