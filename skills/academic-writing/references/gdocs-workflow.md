# Alur Kerja & Manajemen Riwayat Versi Google Docs (GDocs Workflow)

Panduan operasional untuk menyinkronkan naskah akademik ke Google Docs secara
bertahap (*staged versioning*) menggunakan CLI `gdocs` (bila plugin Google Docs
terpasang), menjaga keterlacakan riwayat versi (*version history*), serta
menyiapkan arsip luring (`.docx`, `.pdf`, `.bib`).

---

## 1. Perintah Inti CLI `gdocs`

- **Cek Dokumen & Dapatkan URL**:
  ```bash
  gdocs readonly get-url DOC_ID
  ```
- **Sinkronisasi Markdown ke Dokumen**:
  ```bash
  gdocs mutate import-md /path/to/stage.md --update DOC_ID
  ```
  Setiap pembaruan mencatat stempel waktu revisi resmi pada riwayat versi
  Google Docs.
- **Multi-Akun (Untuk Tugas Kelompok yang Terhubung Multi-Akun)**:
  ```bash
  AGY_ACCOUNT=<nama_akun> gdocs mutate import-md /path/to/stage.md --update DOC_ID
  ```

---

## 2. Manajemen Riwayat Versi Bertahap (*Staged Updates*)

Untuk tugas kuliah yang mensyaratkan bukti proses pengerjaan bertahap di Google
Docs, hindari memasukkan seluruh naskah panjang dalam satu kali unggah:

1. **Tahap 1 — Kerangka & Bagian Awal**: Sampul, Daftar Isi/Outline, dan
   struktur Bab.
2. **Tahap 2 — Pendahuluan**: Latar Belakang, Rumusan Masalah, Tujuan, dan
   Metode (bila ada).
3. **Tahap 3 — Tinjauan Pustaka / Landasan Teori**: Konsep pokok dan penelitian
   terdahulu.
4. **Tahap 4 — Pembahasan (Per Subbab)**: Unggah per subbab pembahasan agar
   progres penulisan terekam alami.
5. **Tahap 5 — Penutup**: Simpulan (paragraf deskriptif mengalir) dan Saran.
6. **Tahap 6 — Finalisasi**: Daftar Pustaka terverifikasi, tabel/gambar, dan
   lampiran (jika diminta).

### Pembagian Akun pada Tugas Kelompok
- **Multi-Akun**: Masing-masing anggota menyunting bagiannya sesuai pembagian
  tugas sehingga riwayat versi menampilkan kontribusi tiap anggota.
- **Akun Tunggal (Koordinator/Editor Teknis)**: Apabila kelompok menyusun draf
  secara terpisah lalu satu orang bertugas mengompilasi agar format seragam,
  cantumkan keterangan peran *Technical Editor* secara transparan pada Lembar
  Kontribusi Anggota.

---

## 3. Sinkronisasi Berkas Luring (`.docx`, `.pdf`, & `.bib`)

Selain tautan Google Docs, siapkan arsip berkas lokal sesuai kebutuhan
pengumpulan:
1. **Berkas `.docx`**: Dikompilasi lewat `scripts/export_docx.py` (Times New
   Roman 12 pt, spasi 1,5, nol jarak antar paragraf, footnote resmi Word Times
   New Roman 10 pt spasi 1,0 hitam justified, penomoran Romawi kecil untuk
   halaman awal dan Arab mulai Bab I bila ber-cover).
2. **Berkas `.pdf`**: Hasil ekspor langsung dari `.docx` siap cetak/kumpul.
3. **Berkas `.bib` / `.ris`** *(opsional)*: Hasil ekspor basis data sitasi
   Mendeley atau `scripts/openalex.py bib`.
