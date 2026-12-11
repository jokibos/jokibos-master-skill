---
name: academic-writing
description: >-
  The all-in-one academic assistant for college assignments and scientific
  writing in Indonesian and English: makalah, skripsi (BAB I-V), tesis, proposal,
  paper jurnal/konferensi (IMRaD), analisis hukum (kasus/putusan/peraturan),
  CJR/CBR, esai, dan laporan praktikum. Handles the end-to-end pipeline:
  literature search & verified citation (Mendeley MCP + OpenAlex/Crossref),
  structural outline, natural humanized drafting (zero AI traces, zero em-dash,
  EYD V), deterministic quality audits (periksa.py & metrik.py), simulated peer
  review, and Microsoft Word (.docx) + PDF export with native numbering.
---

# Ultimate Academic Writing & Assignment Solver

Skill lengkap untuk menyelesaikan tugas kuliah dan karya ilmiah berbahasa
Indonesia maupun Inggris dari riset rujukan terverifikasi hingga dokumen Word
(`.docx`) dan PDF siap kumpul.

> Semua jalur `scripts/...` dan `references/...` di bawah bersifat relatif
> terhadap direktori skill `academic-writing/`.

---

## Prinsip Inti

1. **Setup Awal Profil Kampus ("Kuliah di Mana?")**:
   - Pada pemakaian pertama — apabila berkas profil lokal
     `~/.academic-writing-profile.json` belum ada dan pengguna belum menyebutkan
     asal kampusnya di percakapan — **wajib tanyakan terlebih dahulu secara
     singkat**: kuliah di kampus mana (serta fakultas/prodi bila diperlukan)
     agar preset margin, format sampul, dan logo kampus langsung tepat
     ([references/campus-guide.md](./references/campus-guide.md)).
   - Kampus dengan preset bawaan: **UNDIP** (`undip-skripsi`, sudah dilengkapi
     logo bawaan `resources/logo_undip.png`), **UI** (`ui-skripsi`), **ITB**
     (`itb-ta`), **UGM** (`ugm-skripsi`), **ITS** (`its-skripsi`), **UNPAD**
     (`unpad-skripsi`), **UB** (`ub-skripsi`), **UNAIR** (`unair-skripsi`),
     **IPB** (`ipb-ppki`), **Telkom University** (`telkom-ta`), atau kampus lain
     (`skripsi-4433`).
   - Bila pengguna berasal dari kampus di luar UNDIP dan menginginkan logo di
     halaman sampul, tawarkan untuk melampirkan berkas `.png` logo kampusnya.
   - Tawarkan menyimpan pilihan kampus tersebut ke berkas lokal
     `~/.academic-writing-profile.json` (hanya di komputer pengguna, tidak
     pernah masuk Git) agar sesi berikutnya otomatis aktif tanpa ditanya ulang.
2. **Konfirmasi Target Halaman**: Bila pengguna belum menyebutkan target halaman
   beserta batasannya (hanya naskah utama atau termasuk cover & daftar pustaka),
   tanyakan lebih dahulu sebelum menyusun naskah (dapat digabung dalam satu
   pertanyaan singkat bersama Setup Awal Kampus).
3. **Kontrak Integritas (Nol Fabrikasi)**:
   - Setiap rujukan wajib nyata dari **Mendeley MCP** (opsional bila terpasang),
     berkas pengguna, atau `scripts/openalex.py` (OpenAlex + Crossref gratis,
     berjalan tanpa API key wajib).
   - Artikel jurnal dibatasi 5 tahun terakhir secara dinamis ($Y-4$ s.d. $Y$).
   - Angka, nilai uji, kutipan, dan bunyi pasal 100% setia pada sumber.
4. **Human-First Writing**: Nol *em dash* (`—`) dan *en dash* (`–`) di prosa,
   judul bab/subbab bebas tanda titik dua (`:`), kesimpulan berbentuk paragraf
   deskriptif mengalir, nol pembuka klise AI, nol verba ringan/kalke Inggris, dan
   panjang kalimat bervariasi (*burstiness*).
5. **Ketentuan Dosen & Kampus Selalu Menang**: Rubrik atau pedoman kampus
   pengguna selalu menimpa standar default pada poin yang diaturnya.
6. **Standar Tipografi & Penomoran Word ([references/ketentuan-tambahan.md](./references/ketentuan-tambahan.md))**:
   - **Real Headings & Native Numbering**: Wajib `Heading 1`–`Heading 4` dengan
     `<w:numPr>` (tidak pernah mengetik nomor manual) agar 100% terindeks di
     *Navigation Pane*. Heading bab (`mode="bab"`) memakai `BAB I` + *Shift+Enter*
     (`<w:br/>`) + judul kapital rata tengah, **Times New Roman 12 pt bold hitam
     (`#000000`)**; bagian non-nomor (`DAFTAR PUSTAKA`, `ABSTRAK`, `DAFTAR ISI`)
     tetap `Heading 1` satu baris rata tengah tanpa `BAB`.
   - **Naskah & Paragraf**: Times New Roman **12 pt**, spasi **1,5**, warna
     `#000000`, **0 pt spacing antar paragraf** (`space_before/after = 0`),
     **tanpa paragraf penjelasan/pengantar bab** di bawah judul bab (`BAB I`,
     `BAB II`, `BAB III` langsung diikuti subbab `A.`, tanpa kalimat klise
     seperti *"Bab ini menguraikan..."*).
   - **Halaman Sampul (Blok Institusi Paling Bawah)**: Blok institusi bawah (mulai dari
     `KELAS`/`PROGRAM STUDI` sampai `TAHUN`) wajib selalu menempel tepat di margin paling bawah
     halaman sampul via `<w:vAlign w:val="both"/>` pada section sampul (otomatis di `export_docx.py`).
   - **Footnote Resmi Word**: Default **Times New Roman 10 pt, hitam (`#000000`),
     spasi 1,0 (tunggal), *justified*** via `[^1]` atau `{{FN: ...}}`.

---

## 4 Mode Operasi

- **Mode 1: Tugas Penuh (DEFAULT)** — Susun lengkap dari riset hingga `.docx` + `.pdf`.
- **Mode 2: Humanize & Poles** — Jalankan protokol 4 tahap (`Read -> Audit -> Rewrite -> Change Log`) dan 7 lapis penyuntingan akademik di [references/academic-humanizer.md](./references/academic-humanizer.md) (termasuk *Layer 4 Claim <-> Evidence*, *Layer 6* proposal hibah/riset, dan *Layer 7 Macro-Shape Anti-AI*), selaraskan EYD V, lalu audit deterministik tanpa memampatkan prosa atau memakai gaya blog-punchy.
- **Mode 3: Simulasi Reviewer / Penguji** — Kritik metodologi, literatur, dan
  *Devil's Advocate* ([references/peer-review.md](./references/peer-review.md)).
- **Mode 4: Prompt Maker** — Susun prompt terstruktur hanya bila diminta.

---

## Alur Pengerjaan Tugas (End-to-End Pipeline)

### 1. Bedah Instruksi & Pilih Kerangka
```bash
python scripts/bedah_tugas.py <path_berkas_atau_teks>
```
Pilih sistematika di [references/templates.md](./references/templates.md)
(Tugas Singkat, Makalah 1-ke-1, Skripsi BAB I–V, Paper IMRaD, Analisis Hukum,
Proposal Doktrinal, CJR/CBR, Esai, Laporan) dan preset margin kampus di
[references/campus-guide.md](./references/campus-guide.md).

### 2. Riset Referensi Terverifikasi (Mendeley + OpenAlex + SINTA)
Ikuti [references/mendeley-workflow.md](./references/mendeley-workflow.md) dan
[references/jurnal-nasional-garuda.md](./references/jurnal-nasional-garuda.md):
- Dahulukan library Mendeley (`mendeley_search_library`, `mendeley_get_document_text`,
  `mendeley_get_annotations`) dan bedakan sitasi fondasi (**P0**) vs pelengkap (**P1**).
- Cari dan format sitasi terverifikasi otomatis:
  ```bash
  python scripts/openalex.py cari "topik" --5tahun --n 10        # tambah --id untuk artikel Indonesia
  python scripts/openalex.py rujukan <DOI> --gaya chicago-fn     # pilihan: apa | ieee | chicago | chicago-fn | bib
  ```
- Ikuti pedoman sitasi di [references/citation-styles.md](./references/citation-styles.md)
  dan [references/sitasi-hukum.md](./references/sitasi-hukum.md).

### 3. Penulisan Alami & Anti-Turnitin
Terapkan [references/academic-humanizer.md](./references/academic-humanizer.md) (7 Lapis *Claim <-> Evidence*, *Macro-Shape Anti-AI*, & protokol anti-over-humanization), [references/kalimat-efektif.md](./references/kalimat-efektif.md),
[references/kata-baku.md](./references/kata-baku.md),
[references/ejaan-eyd-v.md](./references/ejaan-eyd-v.md),
[references/parafrase-turnitin.md](./references/parafrase-turnitin.md),
[references/pola-ai.md](./references/pola-ai.md) (ID),
[references/pola-ai-inggris.md](./references/pola-ai-inggris.md) (EN), dan
[references/pertahankan.md](./references/pertahankan.md).

### 4. Audit Kualitas Deterministik & Cek Silang Sitasi
```bash
python scripts/periksa.py naskah.md                            # audit kaidah EYD V & klise AI
python scripts/periksa.py --cek-sitasi naskah.md               # cek silang sitasi/footnote <-> Daftar Pustaka
python scripts/metrik.py --preset akademik naskah.md           # cek burstiness, SD, & konektor (pakai --preset hukum untuk hukum/humaniora)
python scripts/periksa.py --banding draf_lama.md draf_baru.md  # protokol Accept/Revert pasca-revisi
```

### 5. Ekspor Word (.docx), PDF, & Inspeksi Visual (All-in-One)
`scripts/export_docx.py` mendukung **YAML Frontmatter** (`title`, `doc_type`,
`purpose`, `course`, `lecturer` [teks atau daftar multi-dosen], `authors`
[`Nama | NIM`], `class_name`/`kelas`, `program`/`prodi`, `faculty`, `institution`,
`preset`, `cover_style` [termasuk `undip` otomatis dengan logo bawaan
`resources/logo_undip.png` untuk preset `undip-skripsi`], `mode`, `cover`, `toc`,
`chapter_page_break`, `page_num_style`),
footnote `[^1]` maupun `{{FN:...}}`, persamaan `$$...$$` / `{{EQ:...}}`, tabel
APA ([references/tabel-dan-gambar.md](./references/tabel-dan-gambar.md)), serta
fallback LibreOffice bila MS Word tidak terpasang:
```bash
python scripts/export_docx.py --md naskah.md --pdf --preview --verify --target-pages 12
```
- Opsi penting: `--mode paper|bab|decimal`, `--preset <id>`, `--cover`, `--toc`,
  `--chapter-page-break`, `--page-num-style academic-bab|bottom-center|top-right|bottom-right`
  (default: `academic-bab` untuk `mode=bab`, `bottom-center` untuk `paper`/`decimal`).
- **Penomoran & Heading 100% Otomatis Word (Selaras 1,27 cm)**: Seluruh `Heading 1..4`
  (termasuk sub-kategori Daftar Pustaka `## Buku dan Monograf`, dsb.) serta daftar bernomor/bullet
  memakai penomoran otomatis resmi Word (`<w:numPr>` + tautan *Multilevel List* pada style Heading)
  dengan presisi `720 twips` (`1,27 cm`) sejajar baris pertama paragraf; `--verify` menolak
  awalan nomor manual (`manual_numbered_paragraphs == 0`, `heading_align_ok == True`).
- Output default ke `~/Documents/AcademicOutput/` (atau `ACADEMIC_OUTPUT_DIR` / `--output`).
- **Wajib Inspeksi Visual**: Tinjau berkas PNG hasil `--preview` dengan `read_file`
  dan pastikan hasil `--verify` lulus (`ok: True`) sebelum menyerahkan `.docx` dan `.pdf`.
- Untuk pengerjaan bertahap di Google Docs, ikuti [references/gdocs-workflow.md](./references/gdocs-workflow.md).

---

## Daftar Referensi (`references/`)
- [ketentuan-tambahan.md](./references/ketentuan-tambahan.md) — SOP baku target halaman, tipografi, penomoran, footnote, & inspeksi.
- [templates.md](./references/templates.md) & [campus-guide.md](./references/campus-guide.md) — Sistematika dokumen & preset kampus.
- [citation-styles.md](./references/citation-styles.md), [sitasi-hukum.md](./references/sitasi-hukum.md), [mendeley-workflow.md](./references/mendeley-workflow.md), & [jurnal-nasional-garuda.md](./references/jurnal-nasional-garuda.md) — Riset & format sitasi.
- [academic-humanizer.md](./references/academic-humanizer.md), [pola-ai.md](./references/pola-ai.md), [pola-ai-inggris.md](./references/pola-ai-inggris.md), [pertahankan.md](./references/pertahankan.md), [kalimat-efektif.md](./references/kalimat-efektif.md), [kata-baku.md](./references/kata-baku.md), & [ejaan-eyd-v.md](./references/ejaan-eyd-v.md) — Bahasa, disiplin bukti, & anti-AI.
- [parafrase-turnitin.md](./references/parafrase-turnitin.md), [peer-review.md](./references/peer-review.md), [tabel-dan-gambar.md](./references/tabel-dan-gambar.md), & [gdocs-workflow.md](./references/gdocs-workflow.md) — Mutu riset, visual, & kolaborasi.
