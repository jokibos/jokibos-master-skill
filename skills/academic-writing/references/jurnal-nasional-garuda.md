# Pedoman Riset & Sitasi Jurnal Nasional Terindeks SINTA & Garuda

Pedoman ini mengatur strategi penelusuran, verifikasi integritas, dan tata cara sitasi untuk artikel jurnal nasional Indonesia yang terakreditasi **SINTA (Science and Technology Index)** dan terindeks di **Garuda (Garba Rujukan Digital)** Kemendikbudristek.

---

## 1. Ekosistem Jurnal Ilmiah Nasional Indonesia

Dalam tugas akademik, skripsi, dan makalah di perguruan tinggi Indonesia, dosen sering mensyaratkan rujukan dari **jurnal nasional terakreditasi minimal SINTA 2, 3, atau 4**:
- **SINTA 1 & SINTA 2**: Jurnal ilmiah nasional bereputasi tertinggi (banyak yang terindeks Scopus atau memiliki proses peer-review internasional yang sangat ketat).
- **SINTA 3 & SINTA 4**: Jurnal nasional dengan tata kelola profesional dan proses telaah sejawat (*blind peer review*) yang teratur.
- **SINTA 5 & SINTA 6**: Jurnal tingkat awal / jurnal prodi kampus.
- **Portal Garuda (garuda.kemdikbud.go.id)**: Basis data komprehensif penerbit perguruan tinggi seluruh Indonesia.

---

## 2. Strategi Pencarian Jurnal Nasional (Nol Fabrikasi)

Untuk menjamin prinsip **Kontrak Integritas (Nol Sitasi Palsu)**, setiap artikel jurnal nasional wajib diperoleh dari sumber nyata yang memiliki metadata lengkap dan dapat diverifikasi:

### A. Pencarian via OpenAlex & Crossref Script
Gunakan skrip `scripts/openalex.py` dengan kata kunci berbahasa Indonesia dan rentang tahun berjalan ($Y-4 \text{ s/d } Y$):
```powershell
python scripts/openalex.py cari "perlindungan data pribadi perbankan digital" --tahun <Y-4>-<Y> --n 10
```
OpenAlex telah mengindeks ratusan ribu artikel jurnal universitas di Indonesia yang terdaftar di Crossref.

### B. Pengenal Prefix DOI Perguruan Tinggi Indonesia Terkemuka
Artikel jurnal dari universitas di Indonesia umumnya memiliki prefix DOI Crossref yang khas:
- `10.22146` — Universitas Gadjah Mada (UGM)
- `10.14710` — Universitas Diponegoro (UNDIP)
- `10.17509` — Universitas Pendidikan Indonesia (UPI)
- `10.15294` — Universitas Negeri Semarang (UNNES)
- `10.13057` — Universitas Sebelas Maret (UNS / Biodiversitas)
- `10.20473` — Universitas Airlangga (UNAIR)
- `10.20885` — Universitas Islam Indonesia (UII)
- `10.11591` — IAES / Institute of Advanced Engineering and Science

### C. Penelusuran via Library Mendeley Pengguna
Panggil tool Mendeley MCP:
- `mendeley_search_library(query="judul/topik")`
- `mendeley_search_catalog(query="kata kunci indonesia")`
- `mendeley_get_document_text(document_id=...)` untuk mengutip temuan spesifik tanpa rekayasa.

---

## 3. Format Sitasi Baku Jurnal Nasional

### A. Format APA 7th Edition (Daftar Pustaka)
Susunan: Nama Belakang Penulis, Inisial. (Tahun). Judul artikel huruf kecil kecuali awal kalimat. *Nama Jurnal Dicetak Miring*, *Volume*(Nomor), halaman–halaman. https://doi.org/10.xxxx/xxxxx

*Contoh*:
> Pratama, A. B., & Wulandari, R. (2024). Analisis yuridis tanggung jawab penyedia platform digital terhadap kebocoran data konsumen. *Jurnal Hukum Ius Quia Iustum*, *31*(1), 89–112. https://doi.org/10.20885/iustum.vol31.iss1.art5

### B. Format Footnote Resmi Microsoft Word (Hukum & Humaniora)
Susunan: Nama Lengkap Penulis, "Judul Artikel di dalam Tanda Kutip," *Nama Jurnal Dicetak Miring*, Vol. X, No. Y (Tahun), hlm. Z, https://doi.org/10.xxxx/xxxxx.

*Contoh*:
> Adi Bagus Pratama dan Retno Wulandari, "Analisis Yuridis Tanggung Jawab Penyedia Platform Digital terhadap Kebocoran Data Konsumen," *Jurnal Hukum Ius Quia Iustum*, Vol. 31, No. 1 (2024), hlm. 95, https://doi.org/10.20885/iustum.vol31.iss1.art5.

---

## 4. Verifikasi Keaslian & Rentang Waktu (Aturan 5 Tahun Dinamis)

1. **Rentang Tahun Dinamis**: Hanya rujuk artikel yang diterbitkan dalam rentang waktu:
   $$\text{Tahun Rujukan} = (Y - 4) \text{ s/d } Y$$
   *(Jika tahun berjalan 2026, rentang wajib adalah 2022 s.d. 2026).*
2. **Keterverifikasian DOI**: Setiap entri jurnal wajib menyertakan URL DOI yang valid (`https://doi.org/...`). Dilarang mencantumkan URL portal agregator yang mati atau tautan fiktif.
