# Katalog Pola Tulisan AI dan Kalke Inggris (Bahasa Indonesia)

Katalog terpadu pola kalimat yang membuat naskah Indonesia terasa ditulis mesin
atau diterjemahkan kata per kata dari bahasa Inggris. Kode di depan judul
(mis. `AI-01`) merujuk langsung ke keluaran `scripts/periksa.py`.

Label: **K** kaidah (wajib diperbaiki) · **G** gaya (anjuran penyunting) · **AI** klise mesin.
Pola berlabel *lemah bila sendirian* baru ditindak bila muncul bersama pola lain atau berulang.
Prinsip sunting: **jangan menambah fakta, angka, atau rujukan yang tidak ada** (gunakan penanda `[PERLU DATA: ...]` atau `[PERLU RUJUKAN: ...]` bila perlu).

---

## A. Pembuka, Penutup, & Penegas Kosong

- **AI-01, AI-02 · Pembuka kosmik** (*Di era digital ini*; *Seiring perkembangan zaman*; *Di tengah pesatnya kemajuan teknologi*): Hapus dan mulai langsung dari fenomena, data, atau masalah penelitian yang spesifik.
- **AI-03, AI-04 · Penegas tanpa isi** (*Tidak dapat dipungkiri bahwa*; *Seperti yang kita ketahui bersama*; *Sudah menjadi rahasia umum*): Ganti dengan klaim langsung disertai sumber/data.
- **AI-11 · Nada ceramah** (*Mari kita bahas*; *Perlu diingat bahwa*; *Penting untuk dipahami bahwa*): Nyatakan proposisi secara langsung tanpa mengajak pembaca berbincang.
- **AI-18 · Penutup ritual per paragraf** (*Secara keseluruhan*; *Dengan demikian dapat disimpulkan bahwa*; *Hal ini membuktikan bahwa* di akhir paragraf biasa): Hapus pengulangan; simpulan cukup berada di Bab Penutup.
- **AI-20, AI-21, AI-22, AI-23 · Gaya *blog-punchy*, penekanan kosong, & kebaruan semu**: Larang konstruksi titik dua pengungkap retoris (*Akarnya jelas: ...*, *Di sinilah letak...:*, *mengingatkan satu hal krusial: ...*), pembuka teatrikal (*Sayangnya,*, *Masalahnya,*, *Ringkasnya,*, *Faktanya,*), boilerplate (*perlu dicatat bahwa*, *patut dicatat bahwa*), klaim kebaruan kosong (*sepengetahuan penulis*, *untuk pertama kalinya*), serta *hedging* kabur (*sampai batas tertentu*, *relatif cukup baik*). Rujuk `references/academic-humanizer.md` untuk katalog *Layer 2–7* lengkap.
- **Kalimat penanda arah kosong** (*Kemudian ada tantangan infrastruktur*; *Peluang terkuat datang dari...*): Satukan langsung dengan fakta pertama paragraf tersebut.

---

## B. Kalke Inggris & Sintaksis Kaku

- **AI-14 · `di mana` sebagai penghubung** (tiruan *where* / *in which*): Ganti dengan *yang*, *tempat*, atau *saat/ketika* sesuai konteks. (`Di mana` tetap sah sebagai kata tanya).
- **AI-13 · `yang mana`** (tiruan *which*): Ganti menjadi *yang* atau pecah menjadi dua kalimat.
- **AI-05, AI-06, AI-08 · Frasa verba Inggris & verba ringan**: Ganti *memainkan peran* → *berperan*; *mengambil tempat* → *berlangsung*; *adalah penting untuk* → nyatakan langsung; *melakukan analisis / memberikan kontribusi / membuat keputusan* → *menganalisis / menyumbang / memutuskan*. (Lihat `references/kalimat-efektif.md`).
- **Pengisi `dalam hal ini` / `dalam konteks ini`**: Umumnya bisa langsung dihapus tanpa mengubah makna.
- **`merupakan` sebagai kopula default**: Jangan mengganti seluruh *adalah* atau verba aktif menjadi *merupakan*; pakai *merupakan* hanya untuk definisi atau penggolongan yang jelas.
- **Preposisi penghilang subjek** (*Dalam penelitian ini menunjukkan...*, *Berdasarkan Tabel 2 memperlihatkan...*): Buang preposisi di awal atau ubah verbanya menjadi pasif (*Pada Tabel 2 diperlihatkan...*).
- **Konjungsi berpasangan ganda** (*Meskipun ..., tetapi ...*; *Karena ..., maka ...*): Buang salah satu konjungsinya.
- **Pasif berlebihan di luar Metode/Hasil**: Aktifkan kalimat di Pendahuluan dan Pembahasan jika pelakunya jelas.

---

## C. Kohesi, Leksikal, & Klaim Berlebihan

- **AI-15 · `hal ini` berulang** (≥ 3 kali): Sebut ulang subjek/konsep spesifiknya (*Kadar serendah ini...*, *Ketimpangan tersebut...*) atau gunakan klitik `-nya`.
- **AI-16, AI-17, AI-19 · Konektor bertumpuk** (*Selain itu*, *Oleh karena itu*, *Di sisi lain*, *Dengan kata lain*, *Lebih lanjut* di awal hampir tiap kalimat/paragraf): Bangun kohesi lewat urutan informasi (lama → baru) atau klitik `-nya`; pakai konektor hanya ketika hubungan logis tidak terbaca tanpa penanda.
- **AI-12 · `sangat signifikan` & penguat statistik**: *Signifikan* bersifat biner secara statistik; sebut nilai uji dan besar efeknya (*p < 0,001*, *r = 0,68*) alih-alih memberi kata *sangat*.
- **AI-07, AI-09 · Penguat bertumpuk & klaim promosi** (*memegang peranan sangat krusial*, *solusi inovatif*, *sangat efektif dan efisien*, *langkah strategis*): Ganti dengan angka atau bukti terukur.
- **AI-10 & Penyangkalan antisipatif** (*Lebih dari sekadar X, Y adalah...*; *X, bukan berarti Y*; *bukan sekadar X, melainkan Y*): Nyatakan maksudnya secara positif dan langsung; hindari membantah tuduhan yang tidak pernah diajukan pembaca.
- **Modalitas bertumpuk** (*mungkin dapat*, *berpotensi dapat*, *dapat membantu untuk memungkinkan*): Sisakan satu penanda kepastian sesuai bukti.
- **Otoritas tanpa rujukan & kata payung kosong** (*banyak peneliti sepakat*, *para ahli menilai*, *berbagai aspek*, *faktor-faktor tertentu*): Sebut peneliti dan tahunnya, atau rinci variabel spesifiknya.

---

## D. Struktur Wacana & Ritme

- **Triplet & deret sejajar (deteksi di `metrik.py`)**: Hindari kebiasaan menulis daftar tepat 3 butir (*A, B, dan C*) di hampir setiap paragraf, enumerasi berulang dengan kata *seperti*, atau deret ≥ 4 butir dengan awalan seragam (*meningkatnya..., berubahnya..., naiknya..., turunnya...*). Pecah jadi klausa atau gabungkan butir yang sejenis.
- **Topic sentence terlalu mekanis**: Tidak semua paragraf harus berpola kaku *kalimat tesis → 3 penjelas → kalimat simpul*; sesekali masuk langsung ke bukti lalu tarik maknanya.
- **Keseragaman panjang kalimat & pemecahan mekanis**: Padukan secara organik kalimat pendek yang menyambung logika, kalimat sedang, dan kalimat analisis bertingkat (hindari >65% kalimat menumpuk di pita seragam 11–25 kata maupun memecah kalimat panjang secara mekanis hingga SD jatuh dan kata pemadat <55 per 1.000 kata). Hindari ≥ 3 kata `yang` berantai dalam satu kalimat, serta hindari templat subbab seragam (*pengantar -> kutipan -> "mengandung N unsur:" -> daftar bernomor 1–4*) berulang-ulang.
- **Sitasi formulaik** (*Menurut A (2020)... Senada dengan itu, B (2021)... Menurut C (2022)...*): Fokuskan kalimat pada temuannya, gabungkan rujukan sejalan dalam satu kurung *(A, 2020; B, 2021)*, atau kontras perbedaan temuannya. (Pertahankan gaya naratif bila memang diminta konvensi jurnal).
- **Arsitektur argumen (*Macro-Shape*, Layer 7, adaptasi *StoryScope* 2026)**: Jangan menutup Pembahasan/Kesimpulan secara serba manis (*False Neat Closure*), tampilkan *trade-off* secara berimbang, sisipkan minimal satu *counter-example*/*edge case* pembanding, hindari kalimat "hikmah" pengulang bukti di akhir subbab (variasikan ritme *back-loaded*), serta pecah bobot seragam antar-subbab dengan membedah isu fondasi (**P0**) jauh lebih dalam daripada pelengkap (**P1**).
- **Katalog Lanjutan**: Untuk disiplin *Claim <-> Evidence* (*Layer 4*), kalibrasi suara (*Layer 5*), mode proposal hibah (*Layer 6*), dan *Macro-Shape Anti-AI* (*Layer 7*), gunakan `references/academic-humanizer.md`.
- **Daftar bertitik untuk argumen**: Di Pembahasan dan Kesimpulan, uraikan argumen dalam paragraf mengalir, bukan daftar bullet berlabel tebal (`- **Aspek X:** ...`).
- **Rujukan spasial semu & rentang semu**: Ganti *tabel di bawah ini / grafik di atas* dengan nomor resmi (*Tabel 1.1*, *Gambar 2.1*); pakai *mulai dari X hingga Y* hanya untuk spektrum skala nyata, bukan dua contoh terpisah.
- **Residu chatbot & paragraf katalog kronologis**: Hapus sisa percakapan (*Tentu, berikut...*, *Semoga membantu*), emoji, serta hindari menumpuk fakta/spesifikasi berderet ala rilis berita tanpa mengaitkannya ke argumen naskah.

---

## E. Uji Cepat Metrik & Pengecualian (Jangan Disunting!)

### Ambang Pemeriksaan Cepat (`scripts/metrik.py --preset akademik`)
| Metrik | Sasaran Sehat |
|---|---|
| Rerata panjang kalimat | 14–20 kata |
| Simpangan baku panjang kalimat | ≥ 6,4 kata |
| Kalimat panjang (≥ 28 kata) | ≤ 20% |
| Konektor per 100 kata | ≤ 0,4 |
| Verba ringan per 100 kata | ≤ 0,4 |
| *merupakan* per 1.000 kata | ≤ 4,0 |
| Em dash (`—`) dan en dash (`–`) di prosa | 0 |

### Positif Palsu & Register yang Dikecualikan
1. **Jangan disunting**: Kutipan langsung, judul karya, nama diri, bunyi pasal peraturan/kontrak, dokumen paten/klaim HKI, serta butir instrumen penelitian/kuesioner yang sudah tervalidasi.
2. **Konvensi sah yang dipertahankan**: Pasif di bagian Metode/Hasil; istilah teknis serapan baku (*konveksi*, *konduktivitas*, *yurisprudensi*); kalimat panjang presisi pada naskah hukum/regulasi; *merupakan* untuk definisi sejati; *seperti yang* untuk menunjuk tabel/gambar/studi terdahulu; kesejajaran gramatikal butir daftar; serta partikel `pun` serangkai pada konjungsi baku (*meskipun*, *walaupun*, *adapun*, *sekalipun*).
