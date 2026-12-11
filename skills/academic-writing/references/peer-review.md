# Peer Review, Integrity Gate & Style Calibration

Modul kontrol mutu riset, audit integritas akademik, dan kalibrasi gaya
penulis untuk skill `academic-writing`. Gunakan modul ini saat pengguna meminta
**review kritis draf**, **audit integritas sebelum submit**, atau **kalibrasi
gaya pribadi**.

---

## 1. Integrity Gate (Audit Sebelum Submit)

Periksa 5 gerbang wajib sebelum menyatakan naskah siap kumpul/submit:
1. **Verifikasi Eksistensi Sitasi**: Setiap sumber di teks dan Daftar Pustaka
   terverifikasi melalui Mendeley MCP, `scripts/openalex.py`, atau berkas resmi
   pengguna. Tandai sumber yang meragukan dengan `[PERLU RUJUKAN: ...]`.
2. **Claim–Source Faithfulness (Kesesuaian Klaim vs Sumber)**: Pastikan sumber
   yang disitir benar-benar menyatakan klaim yang ditulis (bukan "sitasi nyata
   untuk klaim yang tidak pernah dikatakan penulisnya").
3. **Integritas Data & Angka**: Bandingkan setiap angka, persen, nilai *p*,
   ukuran sampel, nomor pasal, dan nomor tabel terhadap sumber mentah pengguna.
   Jalankan `python scripts/periksa.py --banding asli.md hasil.md` bila ada draf
   pembanding.
4. **Kalibrasi Kekuatan Klaim (*Claim-Strength Ladder*)**: Pastikan kekuatan
   klaim tidak melampaui bukti:
   - Data korelasional/deskriptif → pakai *berhubungan*, *cenderung*, *diduga*
     (bukan *membuktikan sebab-akibat*).
   - Harapan/usulan metode → pakai *dirancang untuk*, *diharapkan dapat* (bukan
     *terbukti paling unggul*).
5. **Kesejajaran Struktur**: Setiap Rumusan Masalah terjawab tuntas di
   Pembahasan dan dirangkum tepat di Kesimpulan tanpa hal baru.

---

## 2. Simulasi Multi-Perspective Peer Review

Ketika pengguna meminta *"review paper/skripsi ini"* atau *"kritisi seperti
dosen penguji / reviewer jurnal"*, evaluasi dari **3 sudut pandang**:

1. **Penguji Metodologi & Data**:
   - Apakah metode dapat direplikasi dan selaras dengan Rumusan Masalah?
   - Apakah ada bias sampel, definisi variabel yang kabur, atau lompatan logika
     dari data ke kesimpulan?
2. **Penguji Substansi & Literatur**:
   - Apakah *research gap* jelas? Apakah literatur mutakhir dan relevan?
   - Apakah pembahasan membandingkan temuan dengan penelitian terdahulu (bukan
     sekadar mengulang angka di tabel)?
3. **Devil's Advocate (Penguji Kritis / Skeptis)**:
   - Cari 3–5 kelemahan paling tajam yang paling mungkin ditanyakan saat sidang
     skripsi atau review jurnal.
   - Berikan saran perbaikan konkret beserta contoh kalimat/langkah revisinya.

Format keluaran review:
- **Ringkasan Penilaian** (kekuatan utama & masalah paling kritis).
- **Temuan Mayor** (wajib diperbaiki: logika, metode, sitasi, data).
- **Temuan Minor** (gaya bahasa, format, kejelasan tabel/gambar).
- **Simulasi Pertanyaan Sidang / Reviewer** (3–5 pertanyaan + panduan jawaban).

---

## 3. Style Calibration (Meniru Suara Asli Penulis)

Jika pengguna memberikan 1–3 paragraf contoh tulisan aslinya sendiri:
1. Analisis ciri khas penulis secara langsung dari korpus:
   - Panjang rata-rata kalimat, simpangan baku (ukur via `python scripts/metrik.py contoh.md --preset akademik`), dan persentase kalimat panjang (≥ 28 kata).
   - Pilihan konektor alami yang sering dipakai maupun yang absen (jangan sisipkan pola yang tidak ada di tulisan asli penulis).
   - Tingkat formalitas (akademik impersonal vs semi-formal), pola pembuka paragraf, penggunaan *adalah* vs *merupakan*, dan posisi kalimat pendek penutup paragraf.
2. Terapkan profil gaya tersebut selama menyusun atau menyunting naskah agar hasilnya terdengar konsisten seperti karya pengguna sendiri.
3. Jangan memampatkan tulisan lebih ringkas daripada gaya asli penulis jika kelonggaran kata (*akan*, *dapat*, *untuk*) memang merupakan karakter suaranya. Bila tulisan asli penulis gagal pada ambang bawaan `metrik.py`, sesuaikan target penyuntingan mengikuti rentang korpus penulis.
