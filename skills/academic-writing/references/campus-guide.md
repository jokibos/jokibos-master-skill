# Panduan Preset & Kustomisasi Format Kampus Indonesia

Dokumen ini memuat daftar **preset margin dan tata letak kampus Indonesia** yang
terintegrasi langsung dengan `scripts/export_docx.py`.

---

## 1. Menggunakan Preset Kampus di `export_docx.py`

Pilih preset kampus yang sesuai melalui argumen `--preset` pada CLI atau
parameter `preset="..."` pada kelas `AcademicDocument`:

```bash
# Lihat semua preset bawaan langsung dari skrip
python scripts/export_docx.py --list-presets

# Kompilasi naskah Markdown dengan preset kampus tertentu
python scripts/export_docx.py --md naskah.md --mode bab --preset ui-skripsi --pdf
```

Penggunaan melalui Python API:
```python
from scripts.export_docx import AcademicDocument

doc = AcademicDocument(default_heading_mode="bab", preset="ipb-ppki")
```

---

## 2. Daftar Preset Kampus Bawaan

Semua preset menggunakan kertas **A4 (21,0 × 29,7 cm)**, font **Times New Roman
12 pt** hitam pekat (`#000000`), dan spasi baris **1,5** sebagai nilai default.

| ID Preset | Institusi / Format | Margin (Atas - Bawah - Kiri - Kanan) | Indent Alinea | Catatan Khusus |
|---|---|---|---|---|
| `skripsi-4433` | Skripsi Tradisional (Default) | 4,0 - 3,0 - 4,0 - 3,0 cm | 1,27 cm | Format baku jilid hardcover margin kiri 4 cm |
| `standard` | Standar Modern | 2,0 - 3,0 - 2,5 - 2,5 cm | 1,27 cm | Laporan magang, praktikum, atau tugas ringan |
| `ui-skripsi` | Universitas Indonesia (UI) | 3,0 - 3,0 - 4,0 - 3,0 cm | 1,27 cm | Pedoman Teknis Tugas Akhir UI |
| `itb-ta` | Institut Teknologi Bandung (ITB) | 4,0 - 3,0 - 4,0 - 3,0 cm | 1,27 cm | Cover minimalis tanpa dosen pembimbing di sampul luar |
| `ugm-skripsi` | Universitas Gadjah Mada (UGM) | 4,0 - 3,0 - 4,0 - 3,0 cm | 1,27 cm | Cover akademik lengkap |
| `its-skripsi` | ITS Surabaya | 3,0 - 2,5 - 3,0 - 2,0 cm | 1,27 cm | Buku Pedoman TA & Tesis ITS |
| `unpad-skripsi` | Universitas Padjadjaran (UNPAD) | 4,0 - 3,0 - 4,0 - 3,0 cm | 1,27 cm | Format skripsi & karya ilmiah UNPAD |
| `ub-skripsi` | Universitas Brawijaya (UB) | 4,0 - 3,0 - 4,0 - 3,0 cm | 1,27 cm | Pedoman penulisan skripsi UB |
| `undip-skripsi` | Universitas Diponegoro (UNDIP) | 4,0 - 3,0 - 4,0 - 3,0 cm | 1,27 cm | Pedoman akademik skripsi UNDIP |
| `unair-skripsi` | Universitas Airlangga (UNAIR) | 4,0 - 3,0 - 4,0 - 3,0 cm | 1,27 cm | Pedoman karya ilmiah UNAIR |
| `ipb-ppki` | IPB University (PPKI) | 3,0 - 3,0 - 4,0 - 3,0 cm | 1,00 cm | Pedoman PPKI IPB (indent 1 cm, subbab tanpa titik akhir) |
| `telkom-ta` | Telkom University (Tel-U) | 3,0 - 3,0 - 4,0 - 3,0 cm | 1,27 cm | Buku Pedoman Tugas Akhir Telkom University |

---

## 3. Penyesuaian Jika Kampus Meminta Aturan Khusus

Apabila pengguna melampirkan Buku Pedoman Penulisan Tugas Akhir (PDF/DOCX) dari
kampus yang belum ada di daftar di atas:
1. Jalankan `python scripts/bedah_tugas.py <pedoman_kampus.pdf>` untuk
   mengekstrak ketentuan margin, font, spasi, dan sitasi.
2. Pilih preset terdekat sebagai dasar, lalu timpa parameter spesifiknya
   langsung di `AcademicDocument` (misalnya `section.top_margin = Cm(...)`,
   `line_spacing=2.0`, atau `--footnote-size 10 --footnote-spacing 1.0`).
3. Untuk halaman sampul (*cover*) dengan logo kampus, gunakan
   `doc.add_cover_page(..., logo_path="path/ke/logo.png")` serta
   `doc.add_section_break_arabic_numbering()` bila bagian awal memakai angka
   Romawi kecil (`i, ii, iii`) dan BAB I mulai dari angka Arab (`1`).

---

## 4. Format Halaman Sampul Baku Universitas Diponegoro (UNDIP)

Preset `undip-skripsi` (atau `cover_style: "undip"`) secara otomatis mengaktifkan
tata letak sampul resmi Universitas Diponegoro lengkap dengan logo bawaan
`resources/logo_undip.png` (tinggi 7,4 cm rata tengah) dan tipografi seragam
**Times New Roman 12 pt hitam (`#000000`), spasi 1,5** tanpa nomor halaman:

1. **Judul Karya** — Rata tengah, **tebal (*bold*)**, huruf kapital seluruhnya (12 pt).
2. **Keterangan Tujuan (`purpose`)** — Rata tengah, huruf reguler (12 pt), default:
   `Disusun untuk memenuhi Tugas Mata Kuliah <course>`.
3. **Logo Resmi UNDIP** — Rata tengah, otomatis dimuat dari `resources/logo_undip.png`.
4. **Dosen Pengampu** — Label `Dosen Pengampu :` (reguler), diikuti nama satu atau
   lebih dosen pengampu per baris (**tebal**, mendukung daftar YAML pada `lecturer` / `lecturers`).
5. **Penyusun** — Label `Disusun Oleh :` (reguler), diikuti nama lengkap pada baris
   pertama dan NIM pada baris kedua tanpa tanda kurung (reguler; untuk kelompok
   format `Nama (NIM)` per baris).
6. **Blok Institusi Bawah (Wajib Menempel Paling Bawah)** — Rata tengah, **tebal**, huruf kapital seluruhnya per baris:
   `KELAS ...` (`class_name` / `kelas`), `PROGRAM STUDI ...` (`program` / `prodi`),
   `FAKULTAS ...` (`faculty`), `UNIVERSITAS DIPONEGORO` (`institution`), dan `TAHUN` (`year`).
   Blok ini **wajib selalu menempel tepat di margin paling bawah halaman sampul** tanpa menyisakan ruang kosong di bawah tahun (diimplementasikan otomatis via `<w:vAlign w:val="both"/>` pada section sampul dengan penggabungan `<w:sectPr>` ke paragraf terakhir sampul di `scripts/export_docx.py`, sehingga posisi tetap menempel paling bawah baik ketika dosen pengampu/kelas dicantumkan maupun tidak).

Contoh YAML Frontmatter baku untuk tugas UNDIP:

```yaml
---
title: "PERTANGGUNGJAWABAN PIDANA DAN PERLINDUNGAN KORBAN KEKERASAN DALAM RUMAH TANGGA"
purpose: "Disusun untuk memenuhi Tugas Mata Kuliah Argumentasi Hukum"
course: "Argumentasi Hukum"
lecturer:
  - "Nama Dosen Pengampu 1, S.H., M.H."
  - "Nama Dosen Pengampu 2, S.H., M.H."
authors:
  - "Nama Mahasiswa | 12345678901234"
class_name: "KELAS A"
program: "Program Studi S1 Hukum"
faculty: "Fakultas Hukum"
institution: "Universitas Diponegoro"
year: "2026"
preset: "undip-skripsi"
cover_style: "undip"
mode: "paper"
cover: true
page_num_style: "bottom-center"
---
```

---

## 5. Setup Awal & Profil Kampus Lokal (`~/.academic-writing-profile.json`)

Agar skill langsung menyesuaikan margin, sampul, dan logo kampus pengguna sejak
pemakaian pertama tanpa harus mengulang di setiap tugas:

1. **Pertanyaan Setup Awal**: Saat pengguna pertama kali memakai skill dan
   belum memiliki berkas `~/.academic-writing-profile.json` serta belum
   menyebutkan kampusnya, tanyakan terlebih dahulu:
   - Kuliah di kampus mana? (cocokkan dengan tabel preset di atas, atau
     `skripsi-4433` untuk kampus lain)
   - Opsional: Fakultas, Program Studi, dan jalur berkas logo `.png` (khusus
     UNDIP sudah tersedia `resources/logo_undip.png`).
2. **Penyimpanan Lokal Privat**: Simpan preferensi tersebut di
   `~/.academic-writing-profile.json` (di direktori *home* komputer pengguna,
   **di luar repositori Git** sehingga data pribadi tidak pernah ikut terunggah):

```json
{
  "campus_preset": "undip-skripsi",
  "cover_style": "undip",
  "institution": "Universitas Diponegoro",
  "faculty": "Fakultas Hukum",
  "program": "Program Studi S1 Hukum",
  "logo": ""
}
```

3. **Prioritas Otomatis di `scripts/export_docx.py`**:
   `Argumen CLI` > `YAML Frontmatter naskah` > `~/.academic-writing-profile.json` > `Default bawaan`.
4. **Menambah Logo Kampus Lain**: Pengguna cukup menaruh berkas PNG transparan
   di `resources/logo_<kode>.png` (misalnya `resources/logo_ui.png`,
   `resources/logo_ugm.png`, `resources/logo_itb.png`) atau mengisi kunci
   `"logo"` pada `~/.academic-writing-profile.json`.
