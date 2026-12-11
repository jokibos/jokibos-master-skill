# Ketentuan Tambahan Baku (Standard Operating Procedures)

Dokumen ini merupakan *single source of truth* untuk standar operasional wajib
penulisan dan ekspor dokumen akademik pada skill `academic-writing`.

---

## 1. Konfirmasi Target Halaman & Perhitungan Presisi
- **Konfirmasi di Awal**: Jika pengguna belum menyebutkan target jumlah halaman
  secara spesifik, agen **wajib menanyakan terlebih dahulu** sebelum menyusun
  naskah.
- **Batasan Perhitungan**: Perjelas apakah target halaman tersebut:
  - Hanya naskah utama (tidak termasuk Cover dan Daftar Pustaka), atau
  - Total keseluruhan dokumen.
- **Kalibrasi Halaman Ketat**: Sesuaikan volume kata dan ruang visual (tabel/
  gambar) agar jumlah halaman naskah utama tepat sesuai target pengguna.

---

## 2. Filter Rentang Tahun Sitasi Jurnal Dinamis
- **Prinsip 5 Tahun Terakhir Otomatis**: Referensi artikel jurnal dibatasi 5
  tahun terakhir secara dinamis berdasarkan tahun berjalan ($Y$):
  $$\text{Rentang Tahun} = (Y - 4) \text{ s.d. } Y$$
  *Contoh*: Pada tahun 2026 rentang jurnal adalah **2022–2026**; pada tahun 2027
  otomatis bergeser ke **2023–2027**.
- **Verifikasi Sitasi**: Setiap artikel jurnal wajib memiliki DOI aktif atau
  terverifikasi di OpenAlex / Crossref / Mendeley / portal jurnal resmi.

---

## 3. Format Sitasi Catatan Kaki: Footnotes Resmi Microsoft Word
- **Default Hukum & Tugas Ber-Footnote**: Gunakan **Footnote Resmi Microsoft
  Word** (`{{FN: teks sitasi}}` yang dikonversi menjadi `doc.Footnotes.Add` oleh
  `scripts/export_docx.py`), bukan teks ketikan manual di bawah halaman.
- **Tipografi Default Footnote (Terkunci)**:
  - **Font**: Times New Roman, **10 pt**.
  - **Warna**: Hitam pekat (`#000000`).
  - **Spasi baris**: **1,0** (tunggal / *single space*), rata kanan-kiri (*justified*), `space_before = 0 pt`, `space_after = 0 pt`.
  - **Format teks**: Mendukung huruf miring (`*italic*`) untuk judul buku, nama
    jurnal, serta *Ibid.* / *op. cit.* secara otomatis.
  - *Catatan*: Apabila panduan kampus secara eksplisit mewajibkan ukuran 12 pt
    atau spasi 1,5, gunakan argumen CLI
    `--footnote-size 12 --footnote-spacing 1.5`.

---

## 4. Manajemen Berkas Output & Penamaan
- **Pola Penamaan Berkas yang Disarankan**:
  `nim_nama_jenis-tugas_matkul.docx` dan `nim_nama_jenis-tugas_matkul.pdf`
  *Contoh*: `1234567890_Nama-Mahasiswa_Makalah_Hukum-Administrasi.docx`
  (Jika identitas tidak diberikan, gunakan nama file bersih berdasarkan topik).
- **Direktori Output Portabel**:
  - Prioritas: argumen `--output <path>` → variabel lingkungan
    `ACADEMIC_OUTPUT_DIR` → default `~/Documents/AcademicOutput/`.
  - Gunakan fungsi `get_resolved_output_dir()` di `scripts/export_docx.py` agar
    direktori otomatis dibuat tanpa galat path.
- **Format Ganda**: Hasilkan berkas **.docx** dan **.pdf** (bila Microsoft Word
  tersedia untuk ekspor COM).

---

## 5. Standar Tipografi Mutlak & Solusi Bug OpenXML Office Theme
- **Tipografi Seragam Default 12 pt (Nol Spacing Antar Paragraf)**:
  - Seluruh teks naskah (**Heading 1, Heading 2, Heading 3, Heading 4**,
    Paragraf Tubuh, hingga Daftar Pustaka) secara default berhuruf **Times New
    Roman 12 pt**, warna **hitam pekat (`#000000`)**, spasi baris **1,5**
    (kecuali Daftar Pustaka dan kutipan blok panjang yang memakai spasi 1,0).
  - **Tanpa Jarak Antar Paragraf (`0 pt`)**: Paragraf tubuh secara default
    memiliki `space_before = 0 pt` dan `space_after = 0 pt` (pemisahan alinea
    ditandai dengan lekukan baris pertama 1,27 cm atau sesuai preset).
  - **Footnote**: Times New Roman **10 pt**, hitam pekat (`#000000`), spasi
    baris **1,0**, rata kanan-kiri (*justified*).
  - Jangan memperbesar Heading 1 menjadi 14 pt atau 16 pt kecuali diminta
    secara tertulis oleh dosen/panduan kampus.
  - Judul pada halaman sampul (*cover*) tersendiri berukuran 14 pt tebal (atau 12 pt tebal untuk preset UNDIP); judul
    pada halaman pertama tanpa cover berukuran 12 pt tebal.
  - **Penjangkaran Blok Institusi Sampul ke Margin Paling Bawah**: Pada setiap halaman sampul (*cover*, baik format `undip` maupun `default`), blok identitas institusi bagian bawah (mulai dari `KELAS` / `PROGRAM STUDI` / `FAKULTAS` / `UNIVERSITAS` sampai `TAHUN`) **wajib selalu menempel tepat di margin paling bawah halaman sampul** tanpa menyisakan ruang kosong di bawah tahun, menggunakan perataan vertikal penuh (`<w:vAlign w:val="both"/>`) pada section sampul dengan penggabungan `<w:sectPr>` langsung pada paragraf terakhir sampul.
- **Solusi Kritis OpenXML Theme Bug**:
  - Pustaka `python-docx` secara bawaan membiarkan atribut tema Office
    (`asciiTheme`, `hAnsiTheme`, `cstheme`, `eastAsiaTheme`) sehingga Word
    memaksa font menjadi *Aptos* atau *Calibri*.
  - Fungsi `set_run_font_strict()` dan `configure_style_tnr()` di
    `scripts/export_docx.py` otomatis menghapus keempat atribut tema tersebut
    dan mengunci `w:ascii`, `w:hAnsi`, `w:cs`, `w:eastAsia` ke **Times New Roman**
    serta warna `000000`.

---

## 6. Penomoran Otomatis Resmi Microsoft Word & Keselarasan Lekukan 1,27 cm
- **Wajib 100% Native Multilevel Numbering (`<w:numPr>` + Linked Heading Styles)**:
  - **Dilarang mutlak mengetik nomor bab, subbab, kategori daftar pustaka, butir daftar, atau nomor halaman secara manual** di teks run.
  - Seluruh judul bab dan subbab memakai style `Heading 1` s.d. `Heading 4` beserta *linked character style* (`Heading 1 Char` s.d. `Heading 4 Char`) yang disesuaikan ke Times New Roman 12 pt bold hitam (`#000000`, bebas warna tema biru/Calibri) dan ditautkan langsung ke *Multilevel List* resmi Word (`<w:pStyle>` pada `numbering.xml` dan `<w:numPr>` pada `styles.xml`) sehingga 100% tampil terstruktur di *Word Navigation Pane*, *Styles Gallery*, Daftar Isi otomatis (*TOC*), dan otomatis melanjutkan nomor saat diedit di Microsoft Word.
  - **Keselarasan Presisi 1,27 cm (`720 twips`) dengan Lekukan Awal Paragraf Pertama**:
    - Seluruh koordinat lekukan dikunci dalam *twips* eksak (`720 twips = 1,27 cm`, atau mengikuti `indent_cm` preset seperti `1,00 cm` pada `ipb-ppki`), sehingga **teks Heading sejajar tepat secara vertikal dengan baris pertama paragraf di bawahnya** (0 selisih):
    - **Mode `paper` (`A.` → `1.` → `a.` → `1)`)**:
      - **Heading 1 (`A.`, `B.`, `C.`)**: label di `0,00 cm`, **teks dimulai tepat di `1,27 cm`** (`left=720, hanging=720, tab=720`) — sejajar vertikal dengan baris pertama paragraf (`1,27 cm`).
      - **Heading 2 (`1.`, `2.`, `3.`)**: **label dimulai di `1,27 cm`** (sejajar teks Heading 1 & baris pertama paragraf), teks menggantung di `1,905 cm` (`left=1080, hanging=360, tab=1080`), otomatis restart di setiap Heading 1 baru.
      - **Heading 3 (`a.`, `b.`)**: label di `1,905 cm`, teks di `2,54 cm` (`left=1440, hanging=360, tab=1440`).
      - **Heading 4 (`1)`, `2)`)**: label di `2,54 cm`, teks di `3,175 cm` (`left=1800, hanging=360, tab=1800`).
    - **Mode `bab` (`BAB I` → `A.` → `1.` → `a.`)**:
      - **Heading 1 (`BAB I`)**: diikuti *Shift+Enter* (`<w:br/>`) lalu judul bab pada baris kedua, **rata tengah, Times New Roman 12 pt tebal hitam**.
      - **Heading 2 (`A.`, `B.`)**: label di `0,00 cm`, **teks dimulai tepat di `1,27 cm`** (`left=720, hanging=720, tab=720`) — sejajar vertikal dengan baris pertama paragraf.
      - **Heading 3 (`1.`, `2.`)**: label di `1,27 cm`, teks di `1,905 cm` (`left=1080, hanging=360, tab=1080`).
      - **Heading 4 (`a.`, `b.`)**: label di `1,905 cm`, teks di `2,54 cm` (`left=1440, hanging=360, tab=1440`).
    - **Mode `decimal` (`1.` → `1.1` → `1.1.1` → `1.1.1.1`)**:
      - **Heading 1 (`1.`)**: label di `0,00 cm`, **teks dimulai tepat di `1,27 cm`** (`left=720, hanging=720, tab=720`).
      - **Heading 2–4 (`1.1`, `1.1.1`, `1.1.1.1`)**: bertingkat dari `1,27 cm` dengan lebar *hanging* adaptif (`540`, `720`, `900 twips`) agar penomoran multi-digit tidak meluap melewati *tab stop*.
    - **Bagian Non-Nomor (`DAFTAR PUSTAKA`, `ABSTRAK`, `KATA PENGANTAR`, `LAMPIRAN`)**: tetap memakai `Heading 1` (`auto_number=False`, `numId=0`) satu baris rata tengah tanpa penomoran dan tanpa *Shift+Enter*. Khusus `# DAFTAR PUSTAKA` otomatis memulai halaman baru (`page_break_before=True`).
    - **Sub-kategori Daftar Pustaka (`## Buku dan Monograf`, `## Artikel Jurnal Ilmiah`, `## Peraturan Perundang-undangan`, `## Putusan Pengadilan`)**: **wajib memakai Markdown `## `** (dilarang mengetik `**A. ...**` secara manual); `export_docx.py` otomatis merendernya sebagai `Heading 2` dengan penomoran otomatis resmi Word (`A.`, `B.`, `C.`, `D.` bold), label di `0,00 cm` dan **teks tepat di `1,27 cm`** sejajar *hanging indent* entri daftar pustaka.
    - **Daftar Butir (`add_ordered_list` / `add_bullet_list`)**: menggunakan `<w:numPr>` resmi Word yang restart otomatis di setiap kelompok daftar, dengan **label (`1.`, `a.`, `•`) tepat di `1,27 cm`** sejajar baris pertama paragraf dan teks menggantung di `1,905 cm` (`left=1080, hanging=360, tab=1080`).
  - **Nomor Halaman**: Field dinamis Word `PAGE` mengikuti pedoman baku kampus
    Indonesia:
    - Bagian awal (setelah sampul dan sebelum BAB I): Romawi kecil di **tengah
      bawah**, dimulai dari **`i`** (sampul berada pada section tersendiri tanpa
      nomor halaman).
    - Mode `bab` (default `academic-bab`): halaman pertama setiap bab (`BAB I`,
      `BAB II`, dst., serta `DAFTAR PUSTAKA`) di **tengah bawah** angka Arab,
      sedangkan halaman lanjutan di dalam bab berpindah ke **kanan atas** via
      *Section Break (Next Page)* otomatis.
    - Mode `paper`/`decimal` (default `bottom-center`): seragam di **tengah
      bawah**; dapat ditimpa lewat `--page-num-style bottom-center|top-right|bottom-right|academic-bab`.
- **Tanpa Paragraf Penjelasan/Pengantar Bab**: Setelah judul bab (`BAB I`,
  `BAB II`, `BAB III`, dst.), langsung masuk ke subbab pertama (`A. Latar
  Belakang`, `A. ...`, `A. Kesimpulan`) tanpa menyisipkan paragraf pengantar
  klise yang menjelaskan isi bab (*"Bab ini memaparkan..."*, *"Bab ini
  merangkum..."*).
- **Bebas Tanda Titik Dua (`:`)**: Seluruh judul dokumen, bab, dan subbab bebas
  dari tanda titik dua.
- **Verifikasi XML Otomatis (`--verify`)**: `verify_docx_structure()` memeriksa `manual_numbered_paragraphs == 0` dan `heading_align_ok == True` (seluruh Heading 1 bernomor selaras `720 twips` dengan lekukan paragraf pertama).

---

## 7. Prosedur Wajib: Inspeksi Visual Mandiri (*Self-Inspection Loop*)
Jangan menyerahkan dokumen hanya karena skrip keluar dengan kode `0`:
1. Ekspor `.docx` ke `.pdf` via Word COM (`convert_docx_to_pdf()`).
2. Render halaman PDF ke PNG resolusi tinggi (`render_pdf_to_images()` dengan
   `pypdfium2`).
3. Tinjau gambar hasil render memakai `read_file` (halaman 1, transisi subbab,
   halaman dengan tabel/footnote, halaman akhir naskah utama, dan daftar pustaka).
4. Perbaiki ketidaksesuaian tipografi, pergeseran halaman, atau anomali visual
   sebelum menyerahkan berkas ke pengguna.

---

## 8. Metodologi Mutu & Verifikasi Lanjutan
- **Klasifikasi Sitasi P0 vs P1**:
  - **P0 (Fondasi)**: UU pokok, putusan utama, *grand theory*, *baseline*, atau
    data primer — wajib dibahas mendalam.
  - **P1 (Pelengkap)**: Literatur konteks pendukung. Hindari *ornamental
    citations*.
- **Protokol *Accept/Revert***: Jalankan
  `python scripts/periksa.py --banding draf_lama.md draf_baru.md` setiap kali
  merevisi draf. Terima revisi bila bahasa makin bersih tanpa mengubah fakta;
  batalkan (*revert*) bila angka, pasal, atau sitasi bergeser.
- **Budgeting Visual**: Alokasikan estimasi 0,3–0,5 halaman per tabel atau
  gambar sejak tahap *outline* agar total halaman tetap presisi.
