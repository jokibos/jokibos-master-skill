# Panduan Parafrase Ilmiah dan Mitigasi Skor Turnitin (Similarity Shield)

Pedoman ini dirancang untuk memastikan naskah karya ilmiah, skripsi, tesis, dan makalah bebas dari risiko skor similaritas tinggi pada perangkat lunak deteksi plagiarisme (Turnitin, iThenticate, PlagScan) dengan tetap menjaga integritas makna akademik.

---

## 1. Mekanisme Kerja Deteksi Turnitin

Turnitin bekerja menggunakan **algoritma pencocokan deret kata (*string-matching algorithm*)**:
1. **Ambang Sensitivitas Rantai Kata**: Turnitin menandai teks sebagai kesamaan (*similarity*) apabila menemukan **5 hingga 7 kata berturut-turut yang identik** dengan sumber di basis data (jurnal, repositori kampus, atau situs web).
2. **Skor Kesamaan Keseluruhan vs. Sumber Tunggal**:
   - Standar aman kampus Indonesia umumnya mensyaratkan skor total **< 15% s.d. 20%**.
   - **Kunci Lolos Sensor**: Persentase kemiripan dari **satu sumber tunggal tidak boleh lebih dari 2% atau 3%**. Kemiripan 15% yang tersebar masing-masing 1% dari 15 sumber berbeda jauh lebih aman dan wajar daripada 10% yang berasal dari satu skripsi/jurnal saja.
3. **Zona yang Rentan Ditandai Merah**:
   - Bab II (Landasan Teori): definisi konsep, pasal undang-undang, kutipan pendapat ahli.
   - Bab III (Metodologi Penelitian): definisi instrumen baku (misal skala Likert, rumus populasi Slovin).

---

## 2. Lima Teknik Parafrase Struktural Bebas Turnitin

Dilarang melakukan parafrase dangkal (hanya mengganti kata dengan sinonim kamus kata per kata). Terapkan **parafrase struktural**:

### Teknik 1: Pembalikan Urutan Klausa (Sebab-Akibat / Induk-Anak)
- *Teks Sumber Asli*:
  > "Kenaikan inflasi yang tidak terkendali menyebabkan daya beli masyarakat menurun secara signifikan pada kuartal kedua."
- *Hasil Parafrase Struktural*:
  > "Daya beli masyarakat mengalami pelemahan tajam sepanjang kuartal kedua sebagai konsekuensi dari lonjakan inflasi yang tidak terbendung."

### Teknik 2: Pengubahan Konstruksi Kalimat (Aktif ↔ Pasif Ilmiah)
- *Teks Sumber Asli*:
  > "Peneliti mengumpulkan data dengan menyebarkan kuesioner kepada 100 responden pelaku UMKM di wilayah Bandung."
- *Hasil Parafrase Struktural*:
  > "Sebanyak 100 kuesioner didistribusikan kepada para pelaku UMKM di kawasan Bandung guna menghimpun data primer penelitian."

### Teknik 3: Pemecahan dan Penggabungan Kalimat (*Split & Merge*)
Pecah kalimat panjang menjadi dua kalimat fokus, atau gabungkan dua gagasan pendek menjadi satu proposisi logis:
- *Teks Sumber Asli*:
  > "Kecerdasan buatan dapat meningkatkan efisiensi operasional perbankan melalui otomatisasi pemrosesan dokumen, tetapi teknologi ini juga memicu risiko kebocoran data nasabah jika protokol enkripsinya lemah."
- *Hasil Parafrase Struktural*:
  > "Otomatisasi pemrosesan berkas berbasis kecerdasan buatan mampu mendorong efisiensi operasional di sektor perbankan. Kendati demikian, kerentanan pada protokol enkripsi membuka peluang terjadinya kebocoran informasi nasabah."

### Teknik 4: Nominalisasi Selektif atau Sebaliknya
Ubah kata kerja proses menjadi kata benda konsep, atau jabarkan frasa benda yang kaku:
- *Teks Sumber Asli*:
  > "Pemerintah harus mengatur pemanfaatan ruang digital secara ketat agar persaingan usaha tidak terganggu."
- *Hasil Parafrase Struktural*:
  > "Pengaturan ketat terhadap pemanfaatan ruang digital diperlukan guna menjaga iklim persaingan usaha yang sehat."

### Teknik 5: Konseptualisasi Ulang (*Synthesized Re-framing*)
Alih-alih mengutip satu kalimat dari satu penulis, gabungkan temuan beberapa penulis ke dalam satu sintesis argumen mandiri:
- *Hasil Sintesis*:
  > "Sejumlah studi (Santoso, 2023; Wijaya, 2024) mengonfirmasi bahwa akselerasi transaksi digital berbanding lurus dengan peningkatan kompleksitas risiko operasional lembaga intermediasi keuangan."

---

## 3. Strategi Mengutip Pasal Hukum & Definisi Teori Baku

Pasal undang-undang dan definisi standar (seperti KUHP, UUD 1945, atau definisi ahli baku) tidak boleh diubah kata-katanya agar tidak merusak makna hukum. Agar tidak menyumbang skor kesamaan tinggi:

1. **Gunakan Format Blok Indentasi (*Block Quote*)**:
   - Jika kutipan lebih dari 4 baris, buat blok khusus (spasi 1,0, indent kanan-kiri 1 cm, ukuran 11 pt). Pada banyak filter Turnitin kampus, blok kutipan resmi otomatis dikecualikan (*exclude quotes*).
2. **Bungkus dengan Analisis Kontekstual Sendiri**:
   - Sebelum menyajikan isi pasal, berikan paragraf pengantar analisis minimal 3–4 kalimat.
   - Segera ikuti dengan paragraf penjelas yang menguraikan unsur-unsur norma pasal tersebut dengan bahasa sendiri.
3. **Sitasi Inti Pasal via Catatan Kaki (Footnote)**:
   - Alihkan teks formal peraturan ke dalam footnote Word (`{{FN:...}}`) sehingga batang tubuh naskah utama tetap didominasi oleh narasi analisis orisinal Anda.

---

## 4. Daftar Periksa Audit Kemiripan Sebelum Penyerahan Naskah

Sebelum menyerahkan naskah:
- [ ] Apakah ada kalimat dengan 6 kata atau lebih yang susunannya persis sama dengan jurnal rujukan? (Jika ada, ubah struktur kalimatnya).
- [ ] Apakah Bab II didominasi kutipan langsung? (Maksimal kutipan langsung adalah 10% dari total Bab II; 90% sisanya wajib parafrase naratif).
- [ ] Apakah setiap klaim teori/fakta sudah disertai sitasi terverifikasi?
- [ ] Jalankan audit kebahasaan dengan `python scripts/periksa.py <file>` untuk memastikan tidak ada kesalahan ejaan atau pola AI.
