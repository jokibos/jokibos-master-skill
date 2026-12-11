# Citation Styles & Indonesian Academic Writing Standards

## Citation Quick Reference

### 1. APA 7th Edition (Default for Indonesian Universities)
- **In-text (parenthetical)**:
  - 1 penulis: `(Santoso, 2023)`
  - 2 penulis: `(Santoso & Wijaya, 2023)`
  - 3+ penulis: `(Santoso et al., 2023)` atau `(Santoso dkk., 2023)` *(konsisten pilih satu bahasa)*
  - Kutipan langsung: `(Santoso, 2023, hlm. 45)` / `(Santoso, 2023, p. 45)`
- **In-text (narrative)**: `Santoso dan Wijaya (2023) menyatakan bahwa...`
- **Daftar Pustaka**:
  - **Artikel Jurnal**:
    `Nama Belakang, I. M. (Tahun). Judul artikel dengan huruf kapital hanya di awal kalimat dan nama diri. *Nama Jurnal*, *Volume*(Nomor), halaman–halaman. https://doi.org/xxxxx`
  - **Buku**:
    `Nama Belakang, I. M. (Tahun). *Judul buku dicetak miring* (Edisi ke-X). Penerbit.`
  - **Prosiding Konferensi**:
    `Nama Belakang, I. M. (Tahun). Judul paper. Dalam *Nama Prosiding* (hlm. xx–xx). Penerbit. https://doi.org/xxxxx`

### 2. IEEE (Common for Engineering / Computer Science)
- **In-text**: Nomor urut kemunculan dalam kurung siku `[1]`, `[2], [3]`, atau `[1]–[3]`.
- **Daftar Pustaka** (urut sesuai nomor kemunculan, bukan abjad):
  - **Jurnal**: `[1] A. Santoso and B. Wijaya, "Judul artikel," *Nama Jurnal*, vol. 12, no. 3, pp. 45–56, Mar. 2023, doi: 10.xxxx/xxxx.`
  - **Konferensi**: `[2] A. Santoso, "Judul paper," in *Proc. Nama Konferensi*, Kota, Negara, 2023, pp. 100–105.`

### 3. Chicago (Notes-Bibliography) / Standar Penulisan Hukum Indonesia (Footnote)
- **Tipografi Default Footnote Word**: Times New Roman 10 pt, hitam (`#000000`), spasi 1,0 (tunggal), rata kanan-kiri (*justified*) — otomatis diterapkan oleh `scripts/export_docx.py` via penanda `{{FN: ...}}` (gunakan `--footnote-size 12 --footnote-spacing 1.5` bila kampus meminta lain).
- **Format Catatan Kaki (Footnote)**:
  - **Artikel Jurnal**: `Nama Penulis, "Judul Artikel," *Nama Jurnal*, Vol. X, No. Y (Tahun), hlm. Z, https://doi.org/xxxxx.`
  - **Buku**: `Nama Penulis, *Judul Buku*, (Kota Penerbit: Penerbit, Tahun), hlm. Z.`
  - **Peraturan Perundang-undangan**: `Indonesia, *Undang-Undang Nomor 25 Tahun 2009 tentang Pelayanan Publik*, Lembaran Negara Republik Indonesia Tahun 2009 Nomor 112, Tambahan Lembaran Negara Republik Indonesia Nomor 5038, Pasal X.`
  - **Putusan Pengadilan**: `Pengadilan Tata Usaha Negara [Nama Kota], *Putusan Nomor xx/G/202x/PTUN.xxx*, hlm. Z.`
  - **Kutipan Berulang**: `Nama Belakang Penulis, *op. cit.*, hlm. Z.` atau `*Ibid.*, hlm. Z.` jika mengutip rujukan yang sama berturut-turut.
- **Daftar Pustaka**: Disusun menurut abjad tanpa nomor, memuat data bibliografis lengkap dengan model *hanging indent*.

### 4. Chicago (Author-Date) & Harvard
- **In-text**: `(Santoso 2023, 45)` (Chicago) atau `(Santoso, 2023, p. 45)` (Harvard).
- **Daftar Pustaka**: Urut abjad berdasarkan nama belakang penulis pertama; pastikan konsistensi tanda baca di seluruh daftar.

---

## Panduan Bahasa Akademik Indonesia (EYD V)

- **Gaya Bahasa**: Objektif, lugas, dan menggunakan sudut pandang orang ketiga (*"Penelitian ini bertujuan..."*, *"Berdasarkan hasil analisis..."*; hindari *"saya/aku/kita"* kecuali pada esai reflektif).
- **Istilah Asing**: Cetak miring (*italic*) istilah bahasa asing yang belum diserap baku, misal *machine learning*, *literature review*, *framework*. Jangan cetak miring kata serapan baku (analisis, sistem, metode, efektivitas, praktik).
- **Kata Sambung & Ejaan Umum**:
  - Gunakan *di* sebagai kata depan terpisah untuk tempat (`di Indonesia`, `di laboratorium`), dan gabung untuk imbuhan pasif (`dianalisis`, `digunakan`).
  - Hindari kata informal: *banget, kayak, gimana, terus, dikarenakan* (gunakan *karena* / *disebabkan oleh*), *dimana* sebagai kata hubung (gunakan *yang*, *tempat*, atau ubah struktur kalimat).
  - Gunakan *adalah* / *merupakan* secara tepat; hindari memulai kalimat dengan *"Sedangkan"*, *"Sehingga"*, atau *"Dimana"*.
- **Anti-Klise AI**:
  - Hindari pembuka generik seperti: *"Di era globalisasi / digital yang semakin maju..."*, *"Tidak dapat dipungkiri bahwa..."*, *"Penting untuk dicatat bahwa..."*.
  - Mulai langsung dengan fakta, fenomena spesifik, data, atau ketegangan konseptual yang relevan dengan topik.
- **Struktur Paragraf Kuat**:
  - Idealnya 4–7 kalimat per paragraf (tidak terlalu pendek 1 kalimat, tidak tembok teks 1 halaman).
  - Setiap paragraf memuat 1 kalimat utama + kalimat penjelas/bukti sitasi + sintesis/kaitan ke argumen.
