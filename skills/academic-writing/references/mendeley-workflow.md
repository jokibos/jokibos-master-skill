# Mendeley MCP & OpenAlex Reference Workflow

Gunakan **Mendeley MCP** sebagai sumber rujukan utama, dan **`scripts/openalex.py`**
(OpenAlex + Crossref API) sebagai verifikator sekunder & pencari DOI/jurnal
SINTA.

---

## 1. Periksa Library Mendeley Pengguna Lebih Dulu
Sebelum mencari sumber eksternal, cek referensi yang sudah dikumpulkan pengguna:
1. `mendeley_list_folders` — lihat koleksi/folder mata kuliah atau bab skripsi.
2. `mendeley_search_library` / `mendeley_list_documents` — cari dokumen relevan.
3. `mendeley_get_document` — ambil metadata terverifikasi (penulis, tahun,
   jurnal, volume, nomor, halaman, DOI, abstrak).

## 2. Baca Isi PDF & Catatan (Jangan Sitir Hanya dari Judul)
Jika dokumen memiliki PDF atau sorotan:
- `mendeley_get_annotations` — baca *highlight* & catatan pengguna.
- `mendeley_search_document_text` — temukan klaim, metode, atau angka spesifik.
- `mendeley_get_document_text` — baca bagian relevan langsung untuk parafrase
  yang akurat dan setia pada sumber.

## 3. Cari & Verifikasi Rujukan Tambahan
Jika library pribadi belum cukup atau masih kosong:
- **Via Mendeley Global Catalog**:
  - `mendeley_search_catalog` untuk mencari paper berdasarkan kata kunci.
  - `mendeley_get_by_doi` untuk mengambil metadata lengkap dari DOI.
- **Via OpenAlex + Crossref (`scripts/openalex.py`, stdlib Python tanpa install)**:
  ```bash
  # Cari jurnal ilmiah relevan (rentang 5 tahun terakhir otomatis)
  python scripts/openalex.py cari "topik penelitian" --5tahun --n 10

  # Cari jurnal berbahasa Indonesia 5 tahun terakhir
  python scripts/openalex.py cari "topik penelitian" --5tahun --id --n 10

  # Verifikasi kebenaran judul/penulis/tahun/DOI
  python scripts/openalex.py cek "Judul Artikel" --tahun 2024

  # Buat entri daftar pustaka atau catatan kaki siap tempel (APA / IEEE / Chicago / Chicago-FN / BibTeX)
  python scripts/openalex.py rujukan 10.xxxx/xxxxx --gaya chicago-fn

  # Audit seluruh daftar pustaka dalam satu file (1 entri per baris)
  python scripts/openalex.py daftar pustaka.txt
  ```
- **Organisasi ke Mendeley** (atas izin/permintaan pengguna):
  - Buat folder khusus tugas (`mendeley_create_folder`).
  - Simpan referensi terverifikasi (`mendeley_add_document`, `mendeley_add_document_to_folder`).

## 4. Ekspor Daftar Pustaka & BibTeX
- Untuk LaTeX / Pandoc: gunakan `mendeley_export_bibtex` atau `openalex.py bib`.
- Untuk Word / Markdown: susun Daftar Pustaka langsung dari keluaran metadata
  terverifikasi, jangan mengetik ulang dari ingatan.
- Jika Mendeley MCP gagal autentikasi (misalnya token kedaluwarsa/app terhapus),
  informasikan pengguna untuk menjalankan `mendeley-auth.exe login`, lalu gunakan
  `scripts/openalex.py` dan pencarian web terverifikasi sebagai cadangan.
