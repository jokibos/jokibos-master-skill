# Academic Humanizer (Adapted from AIScientists-Dev/academic-humanizer v0.3.3, MIT)

Pedoman penyuntingan khusus naskah ilmiah, makalah, skripsi/tesis, paper jurnal/konferensi, analisis hukum, dan proposal hibah riset (NSF, NIH, DRTPM, BRIN). Diadaptasi dari [AIScientists-Dev/academic-humanizer](https://github.com/AIScientists-Dev/academic-humanizer) (`v0.3.3`, lisensi MIT) dan diperkuat temuan arsitektur wacana *StoryScope* (Russell dkk., COLM 2026, `arXiv:2604.03136`), lalu diselaraskan dengan standar EYD V serta diagnostik `scripts/periksa.py` dan `scripts/metrik.py`.

> **Prinsip Inti**: Tulisan akademik sudah memiliki suara manusia yang tepat, yaitu **netral, presisi, argumentatif, dan terikat pada bukti**. Jangan sekali-kali menyuntikkan opini personal, humor, metafora jurnalistik, atau retorika bergaya blog (*"personality"*). Tugas penyunting adalah (1) membersihkan pola AI tanpa mengubah teks menjadi populer/kasual, dan (2) menegakkan disiplin ilmiah: **setiap klaim wajib ditopang angka, tabel, pasal, putusan, atau sitasi, dan tidak ada kata kerja yang lebih kuat daripada buktinya**.

---

## Alur Kerja 4 Tahap (Wajib untuk Mode 2: Humanize & Poles)

1. **Read & Detect Register**: Baca naskah serta sampel tulisan asli penulis (bila ada). Tentukan jenis dokumen (`paper`/`makalah`/`analisis hukum` vs `proposal hibah`) dan konvensi targetnya. Jika dokumen adalah proposal pendanaan, aktifkan **Layer 6**.
2. **Audit (Jangan Menyunting Dulu)**: Petakan bagian yang memang bermasalah (atau halaman berindikasi AI tinggi bila ada laporan pemindai), catat pola AI beserta lokasi tepatnya, dan periksa status bukti tiap klaim empiris/normatif. **Jangan menulis ulang paragraf atau halaman yang sudah terbaca alami/manusiawi.**
3. **Rewrite (Sunting Terarah)**: Pertahankan jumlah paragraf, alur argumen, angka, simbol, kutipan langsung, bunyi pasal, dan seluruh rujukan 100% utuh. Bersihkan pola AI, selaraskan kekuatan verba dengan bukti, jaga konstruksi ilmiah sah (*Layer 3*), serta pastikan variasi panjang kalimat (*burstiness*) terbentuk organik.
4. **Change Log & Integrity Check**: Sajikan ringkasan pola yang dibersihkan dan klaim yang diselaraskan, lalu wajib jalankan audit deterministik:
   ```bash
   python scripts/periksa.py --banding draf_lama.md draf_baru.md
   python scripts/periksa.py draf_baru.md
   python scripts/metrik.py --preset hukum draf_baru.md   # atau --preset akademik
   ```

---

## 7 Lapis Penyuntingan Akademik

### Layer 1: Katalog Umum Pola AI (Tunduk pada Pengecualian Layer 3)

Bersihkan pola umum penulisan mesin, dengan padanan Inggris (EN) dan Indonesia (ID):
- **Inflated significance / Hiperbola historis**: *marks a pivotal moment*, *enduring legacy* | *menandai tonggak bersejarah*, *membuka lembaran baru*.
- **Shallow `-ing` / ekor partisipia dangkal**: *..., underscoring the importance of...* | *..., yang sekaligus menegaskan betapa pentingnya...*.
- **Promotional / figurative phrasing**: *rich, vibrant, groundbreaking* | *terobosan revolusioner*, *lanskap yang dinamis*, *ekosistem holistik*.
- **Vague attributions**: *experts argue* tanpa rujukan | *para ahli sepakat* atau *banyak peneliti menilai* tanpa menyebut nama dan tahun.
- **Overused AI vocabulary**: *delve, underscore, intricate, tapestry, testament, landscape (abstract), pivotal, showcase, foster, leverage, realm, seamless* | *menyelami lebih jauh*, *menggarisbawahi*, *benang merah*, *lanskap*, *dinamika kompleks*, *menjadi bukti nyata*.
- **Copula avoidance**: *serves as / stands as / functions as* -> *is* | penumpukan *berfungsi sebagai* / *merupakan* padahal cukup memakai *adalah* atau verba aktif langsung.
- **Negative parallelisms**: *not just X, but Y* | *bukan sekadar X, melainkan Y*, *bukan hanya ..., tetapi juga ...* yang diulang untuk efek retoris.
- **Rule-of-three padding (Triplet mekanis)**: menumpuk tepat tiga nomina/adjektiva/verba (*A, B, dan C*) hampir di setiap paragraf tanpa kebutuhan informasi yang berbeda.
- **Elegant variation**: mengganti-ganti sinonim artifisial untuk merujuk satu konsep yang sama sehingga mengaburkan definisi teknis.
<!-- periksa:abaikan -->
- **Filler**: *it is worth noting that*, *in order to* | *perlu dicatat bahwa*, *patut untuk diperhatikan bahwa*, *dalam rangka untuk*.
<!-- periksa:lanjut -->
- **Overlong clause-stacked sentences**: kalimat > 35 kata yang menumpuk tiga atau lebih anak kalimat berantai (`yang ... yang ... sedangkan ...`).
- **Em-dash & en-dash**: nol *em dash* (`—`) maupun *en dash* (`–`) di badan prosa; ganti dengan koma, tanda kurung, titik dua baku, atau pecah menjadi kalimat baru.

---

### Layer 2: 11 Pola AI Khusus Akademik (*Academic AI Tells*)

#### 2.1 Over-claiming Verbs (Verba Melampaui Bukti)
Riset empiris *menunjukkan* (*shows*) atau *mengindikasikan* (*indicates*), bukan *membuktikan kebenaran mutlak* (*proves*/*guarantees*) tanpa bukti deduktif atau pembuktian kausal penuh.
<!-- periksa:abaikan -->
- **Waspadai:** *demonstrate, prove, establish, confirm, guarantee*, serta *significantly* tanpa nilai uji; padanan ID: *membuktikan secara mutlak*, *menjamin sepenuhnya*, *sangat signifikan* tanpa *p-value*.
- **Sebelum:** *We prove that our method significantly outperforms all prior approaches.*
<!-- periksa:lanjut -->
- **Sesudah:** *Our method improves held-out accuracy by 4--7 points over the strongest prior approach (Table 3); the gain is significant at p < 0.01 by a paired test.*

#### 2.2 Significance Hype (Klaim Dampak Berlebihan)
<!-- periksa:abaikan -->
- **Waspadai:** *paves the way for, a crucial/pivotal step toward, has the potential to revolutionize, opens new avenues, sheds light on, of paramount importance, bridges the gap* | *membuka cakrawala baru*, *menjadi langkah krusial*, *menjembatani kesenjangan fundamental*, *mematahkan kebuntuan lama*.
- **Sebelum:** *This work paves the way for a new paradigm and sheds light on a problem of paramount importance.*
<!-- periksa:lanjut -->
- **Sesudah:** *This work addresses one failure mode of prior methods: error accumulation under long-horizon rollout (Section 4).*

#### 2.3 Empty Intensifiers (Penguat Kabur Tanpa Kuantitas)
<!-- periksa:abaikan -->
- **Waspadai:** *extensive/comprehensive/thorough experiments, a wide range of, numerous, various* | *kajian mendalam dan komprehensif*, *berbagai aspek yang sangat beragam*, *banyak penelitian terdahulu*.
- **Sebelum:** *We conduct extensive experiments on a wide range of datasets.*
<!-- periksa:lanjut -->
- **Sesudah:** *We evaluate on three datasets (ImageNet, CIFAR-100, and iNaturalist).*

#### 2.4 Novelty Padding (Klaim Kebaruan Kosong)
<!-- periksa:abaikan -->
- **Waspadai:** pemakaian kata *novel* lebih dari sekali per bagian; *to the best of our knowledge*, *for the first time* | *untuk pertama kalinya dalam sejarah*, *sepengetahuan penulis*, *kebaruan mutlak*.
- **Sebelum:** *We propose a novel framework and, to the best of our knowledge, are the first to study this.*
<!-- periksa:lanjut -->
- **Sesudah:** *We study online calibration under delayed labels, which prior calibration work (offline) does not address.*

#### 2.5 Formulaic Openers (Pembuka Kalimat/Bab Klise)
<!-- periksa:abaikan -->
- **Waspadai:** *"In recent years, X has attracted increasing attention"*, *"With the rapid development of..."*, *"Despite recent advances,..."* | *"Di era modern/digital ini..."*, *"Seiring perkembangan zaman..."*, *"Terlepas dari berbagai kemajuan..."*.
- **Sebelum:** *In recent years, tabular deep learning has attracted increasing attention.*
<!-- periksa:lanjut -->
- **Sesudah:** *Tabular deep learning has a structural limitation: most models discard feature-type metadata and must relearn it from data.*

#### 2.6 Connective Overuse (Konektor Bertumpuk di Awal Kalimat)
Jangan memulai beberapa kalimat berturut-turut dengan *Moreover*, *Furthermore*, *Additionally*, *In particular* atau padanan ID seperti *Selain itu*, *Oleh karena itu*, *Di sisi lain*, *Dengan demikian*. Biarkan urutan logis (lama ke baru) membawa alur bacaan.

#### 2.7 Contribution-List Cliches (Daftar Kontribusi Abstrak)
Setiap poin kontribusi atau tujuan penelitian wajib menyebut mekanisme, pasal, atau capaian konkret, bukan mengulang abstrak atau menderetkan daftar regulasi panjang.
<!-- periksa:abaikan -->
- **Sebelum:** *Our contributions are: (1) a novel method; (2) extensive experiments; (3) strong results.*
<!-- periksa:lanjut -->
- **Sesudah:** *We (1) introduce a metadata-aware encoder that reaches 0.91 AUROC vs 0.86 for the strongest baseline; (2) show it stays within 2 points under 20% label noise where the baseline drops 9; (3) release the benchmark.*

#### 2.8 Citation Dumping (Tumpukan Sitasi Tanpa Alasan)
Hindari mengikat klaim kabur dengan daftar rujukan bertumpuk (`Many methods exist [3, 7, 9, 12, 15]`) tanpa menjelaskan relevansinya. Rujuk satu atau dua karya kunci yang benar-benar relevan dan jelaskan kontribusi atau perbedaannya.

#### 2.9 Hedging-by-Vagueness (Pagar Ketidakpastian yang Kabur)
<!-- periksa:abaikan -->
- **Waspadai:** *somewhat, relatively, fairly, to some extent, quite* | *sampai batas tertentu*, *relatif cukup baik*, *agak lebih unggul*. Ganti dengan angka, rentang perbandingan, atau hilangkan bila tanpa rujukan.
- **Sebelum:** *Performance is somewhat better and relatively robust.*
<!-- periksa:lanjut -->
- **Sesudah:** *Accuracy is 3 points higher and varies by less than 1 point across five seeds.*

#### 2.10 Boilerplate Emphasis (Penekanan Kosong)
<!-- periksa:abaikan -->
- **Waspadai:** *"It is worth noting that"*, *"It should be emphasized that"*, *"Notably,"*, *"Importantly,"* | *"Perlu dicatat bahwa"*, *"Patut digarisbawahi bahwa"*, *"Penting untuk dicatat bahwa"*, *"Ringkasnya, Tabel X menunjukkan satu hal penting."* Jika fakta tersebut memang penting, kalimat intinya sudah menunjukkannya secara langsung.

#### 2.11 Overlong Clause-Stacked Sentences (Kalimat Beranak-Pinak Berlebih)
AI kerap menumpuk 3–4 anak kalimat dengan koma dan *which/that/while/with* atau rantai *yang/sedangkan/di mana* melebihi ~35 kata. Sederhanakan bila anak kalimat tidak menambah presisi, **tetapi tetap perhatikan variasi panjang kalimat** agar tidak jatuh ke pemecahan mekanis.

---

### Layer 3: Pertahankan Konvensi Ilmiah (Jangan *Over-Correct*)

Penyunting umum sering merusak ketepatan akademik. **Pertahankan hal berikut**:
- **Evidence-tied hedging yang sah**: *suggests, is consistent with, may indicate, appears to* | *diduga, cenderung, mengindikasikan, sejalan dengan* ketika bukti memang belum final.
- **Pasif ilmiah pada Metode/Hasil & Prosa Hukum**: *"Sampel diambil menggunakan teknik..."*, *"Pidana pengawasan dijatuhkan berdasarkan..."* sudah baku di Indonesia. Jangan memaksakan kalimat aktif bila pelakunya memang tidak menjadi fokus.
- **Sudut pandang konsisten**: *first-person plural* (`we` / `kami`) atau sudut pandang impersonal (`penulis`, `Kelompok 6`, `penelitian ini`) dipertahankan sesuai gaya selingkung.
- **Definisi formal, istilah teknis disiplin ilmu, bunyi pasal peraturan, kutipan putusan pengadilan, simbol matematika, angka, dan kunci sitasi**: wajib dibiarkan **100% utuh**.
- **Kalimat panjang presisi dalam hukum dan humaniora** (`references/pertahankan.md`): uraian syarat kumulatif pasal atau silogisme putusan sah memakai kalimat >25 kata asalkan induk kalimatnya jelas.

---

### Layer 4: Disiplin *Claim <-> Evidence*

Periksa setiap klaim empiris maupun normatif dengan dua pertanyaan: (a) apakah klaim sudah ditopang angka, tabel, gambar, pasal, putusan, atau sitasi di dalam teks; dan (b) apakah verba selaras dengan kekuatan bukti tersebut.
- **Klaim tanpa sandaran -> pasang rujukan atau perhalus verbanya.**
- **Verba melampaui data -> turunkan ke level bukti.**
- **Besaran kabur -> ganti dengan angka atau rentang terukur beserta pembandingnya.** Misalnya: alih-alih menulis *"penurunan signifikan"*, tulis *"peningkatan akurasi 2--6% dibanding baseline terkuat (Tabel 2)"*; dalam naskah hukum, alih-alih menulis *"kekurangan sangat parah"*, sebut langsung data *"baru tersedia 94 Bapas definitif dari kebutuhan 514 kabupaten/kota, dengan 2.623 PK aktif dibanding kebutuhan 16.422 petugas (Ditjenpas RI, 2026)"*.

---

### Layer 5: Kalibrasi Suara Penulis dan Target Publikasi (*Voice & Venue Matching*)

1. Jika pengguna memberi sampel tulisan pribadi atau terdapat bagian naskah yang sudah terverifikasi berkarakter alami (*human voice*), amati profil kalimatnya (rerata panjang, simpangan baku, pilihan konektor alami, cara membuka paragraf, dan tingkat kerapatan fungsi kata).
2. Sesuaikan register target: konferensi CS/AI (*ICLR/NeurIPS*) bernada padat-langsung (*results-forward*); jurnal alam (*Nature/PNAS*) lebih ekspositori; naskah hukum Indonesia memakai register dogmatik-analitis yang tertib, lugas, dan bertumpu pada hierarki norma serta pertimbangan putusan.

---

### Layer 6: Mode Proposal Pendanaan (*NSF / NIH / Hibah Riset*)

Proposal pendanaan **bukan** paper hasil riset: naskah ini dinilai dari **visi jangka panjang dan kelayakan pelaksanaan (*vision + feasibility*)**. Jangan memangkas bahasa visi yang memang diharapkan penelaah (*goal jangka panjang, kontribusi kerangka konseptual, dampak terukur*), melainkan terapkan disiplin **Claim <-> Feasibility**:

1. **Prioritas Halaman 1–3 (*First-3-Pages Primacy*)**: Di akhir halaman 1 (atau halaman 2–3 untuk proposal lengkap), penelaah harus sudah menangkap: (a) masalah nyata dan biayanya (*hook + gap*), (b) gagasan inti dalam satu kalimat tegas, (c) tujuan khusus/*Aims* yang tajam dan paralel, serta (d) dampak bila berhasil. Fokuskan 70% energi penyuntingan di bagian pembuka ini.
2. **Perbaiki Pola Lemah Khas Proposal**:
   - *Vague importance* ("masalah ini sangat penting dan tepat waktu") -> sebut biaya konkret akibat kesenjangan tersebut.
   - *Method-as-aim* ("Tujuan 2: Menerapkan algoritma X") -> ubah menjadi pertanyaan atau luaran terukur (*outcome-framed aim*).
   - *Dominoed aims* (Tujuan 2 & 3 gugur bila Tujuan 1 gagal) -> susun agar paralel dan bernilai independen, atau nyatakan rencana mitigasi (*fallback*).
   - *Hedged central hypothesis* -> hipotesis utama pada halaman tujuan harus bisa diuji/difalsifikasi secara tegas, bukan dikaburkan modalitas bertumpuk.
   - *Boilerplate Broader Impacts / Rencana Pembinaan* -> sebut mata kuliah, perangkat lunak terbuka, atau mitra pelaksana secara spesifik (hanya dari rekam jejak nyata pengusul).
3. **Claim <-> Feasibility**: Setiap target ambisius wajib berdampingan dengan pijakan nyata (data pendahuluan/studi awal, publikasi tim, landasan teoretis baku, atau dukungan mitra). Jika pijakan belum tersedia, tandai dengan `[PERLU DATA PENDUKUNG: ...]` dan jangan pernah mengarang data atau mitra fiktif.

---

### Layer 7: Arsitektur Argumen & Anti-*Macro-Shape* AI (Adaptasi *StoryScope*, COLM 2026)

Riset *StoryScope* (Russell dkk., 2026, 61.608 teks dari manusia dan 5 LLM) membuktikan bahwa struktur wacana saja membedakan teks manusia vs AI dengan **93,2% macro-F1** dan nyaris kebal terhadap polesan kosakata permukaan (hanya turun 1,6 poin setelah penyuntingan *span-level* LAMP). Oleh karena itu, selain membersihkan pola kalimat (*Layer 1–6*), periksa lima bentuk makro argumen berikut:

1. **Anti-*False Neat Closure* (Bongkar Penutup Serba Rapi)**
   - *Temuan*: AI menutup alur lewat penerimaan/pemahaman rapi jauh lebih sering (**47% vs 27%** manusia), dengan penutup paling rapi dan berlarut-larut (*extended denouement*) pada Gemini serta kecenderungan *epilogue* tenang pada Claude.
   - *Aturan*: Pada Pembahasan dan Kesimpulan, **jangan memaksa semua persoalan selesai mulus** lewat formulasi generik (*harmonisasi regulasi, sinergi lintas lembaga, optimalisasi implementasi*). Sisakan ketegangan empiris/yuridis yang memang belum tuntas (*unresolved tension*), keterbatasan data, atau konflik norma yang masih terbuka secara jujur.
2. **Ambivalensi & *Trade-Off* Analitis (Hindari Penilaian Hitam-Putih)**
   - *Temuan*: Penulis manusia membingkai evaluasi secara ambivalen/bernuansa (**59% vs 38%** AI).
   - *Aturan*: Saat menilai teori, kebijakan, putusan, atau metode komputasi, uraikan keunggulan sekaligus biaya, batas keberlakuan, atau risiko inherennya (*trade-off*) secara proporsional, bukan pembelaan atau kritik satu arah.
3. **Cabang Pembanding Paralel & Rekontekstualisasi (*Analytical Detour*)**
   - *Temuan*: AI dominan bergerak satu rel tanpa cabang (**79% tanpa sub-alur vs 57%** manusia; cabang paralel **21% vs 42%** manusia; rantai kausal satu garis **4,20 vs 3,92**), sedangkan tulisan manusia lebih kuat memaksa pembaca meninjau ulang premis awal (*recontextualization* **3,28 vs 2,95**).
   - *Aturan*: Jangan menyusun Pembahasan di mana seluruh rujukan hanya membenarkan tesis utama. Sisipkan minimal satu jalur pembanding yang bermakna (*counter-example*, *edge case*, anomali data, yurisdiksi/putusan yang menyimpang, atau studi dengan hasil berbeda) lalu tunjukkan bagaimana pengecualian itu menguji atau mempersempit klaim awal.
4. **Anti-*Over-Explaining* Subbab & Variasi Ritme *Back-Loaded***
   - *Temuan*: AI mengeja makna secara eksplisit (**3,94 vs 3,28** skala 1–5; komentar tematik narator **77% vs 52%** manusia), dan model seperti DeepSeek cenderung menumpahkan konteks secara seragam di depan (*front-loading*), sedangkan ritme *back-loaded revelation* menjadi ciri khas tulisan manusia (keunikan **7,7x**).
   - *Aturan*: Bila angka, tabel, atau bunyi pasal sudah berbicara sendiri, **hapus kalimat "hikmah/penegas ulang" di akhir subbab**. Variasikan arsitektur subbab: pada bagian analisis tertentu, bangun bukti atau kasus konkret lebih dahulu lalu tarik sintesis analitisnya di akhir (*back-loaded framing*), tidak selalu berpola seragam *tesis -> 3 penjelas -> simpulan ulang*.
5. **Rujukan Konkret Bernama & Anti-Eskalasi Datar (Keluar dari Klaster *Hivemind*)**
   - *Temuan*: Manusia menyebut rujukan/karya konkret hampir dua kali lipat AI (**47% vs 24%**; paduan eksplisit-implisit seimbang **37% vs 16%**), sedangkan AI mengandalkan alusi kabur (**72% vs 50%**) dan menggerombol pada struktur homogen (persentil kelangkaan **0,49 vs 0,71** manusia, *Cohen's d* = 0,83; Claude mencatat eskalasi datar dengan rasio keunikan **22,4x**).
   - *Aturan*: Sebut entitas konkret (nama peneliti, tahun, nomor pasal, nomor putusan, dataset, nilai pembanding) dan pecah bobot seragam antar-subbab: bedah 1–2 isu fondasi (**P0**) secara jauh lebih mendalam, sementara aspek pelengkap (**P1**) cukup ringkas dan padat.

> **Batas Domain (Jangan Diimpor dari Fiksi)**: Jangan sekali-kali menerapkan fitur khusus fiksi dari *StoryScope* (metafora sensasi tubuh/indrawi, sapaan langsung pembaca/*fourth-wall*, dialog filosofis, atau kilas balik non-linear) ke dalam karya ilmiah.

---

## Larangan Anti-Over-Humanization (Pelajaran Empiris Penting)

Penyuntingan yang terlalu bernafsu atau keliru meniru gaya blog **justru menaikkan skor AI** pada detektor modern (terbukti dari audit GPTZero `2026-06-10-multilingual`). Hindari empat kesalahan berikut:

1. **Dilarang memakai gaya *"blog-humanizer / punchy LLM"***:
   <!-- periksa:abaikan -->
   - *Titik dua pengungkap retoris (colon-reveal)* di awal/tengah kalimat: *"Akarnya jelas: ..."*, *"Arahnya tegas: ..."*, *"Di sinilah letak pentingnya probasi terpadu: ia menjadi..."*, *"mengingatkan satu hal krusial: ..."*, *"menjadi peringatan keras: ..."*. Ganti dengan kalimat berita langsung memakai konjungsi baku (*bahwa*, *karena*, *sehingga*).
   - *Pembuka & penutup teatrikal/percakapan*: *"Sayangnya,"*, *"Masalahnya,"*, *"Ringkasnya, Tabel X menunjukkan satu hal penting."*, *"Nyatanya,"*, *"Pelajaran berharga datang dari..."*, *"memberi pelajaran pahit"*.
   - *Metafora populer & kata ragam lisan di prosa ilmiah/hukum*: *"taji rehabilitatif"*, *"tulang punggung"*, *"keranjang sampah di hilir"*, *"mencicipi sel penjara"*, *"bertengger di angka"*, *"nyambung"*, *"cuma"*, *"gampang"*.
2. **Dilarang memecah kalimat secara mekanis hingga merusak *burstiness***:
   - Memotong semua kalimat panjang supaya memenuhi batas maksimal kata membuat >65% kalimat menumpuk di pita seragam `11–25 kata` dan menurunkan simpangan baku (`SD`) di bawah `7–8`. Pertahankan perpaduan organik antara kalimat singkat yang menyambung alur (8–13 kata), kalimat sedang (15–22 kata), dan kalimat analisis bertingkat (28–40 kata).
3. **Dilarang memampatkan kata fungsi hingga prosa berbunyi seperti telegram**:
   - Prosa ilmiah Indonesia manusiawi memiliki kepadatan kata pemadat (*yang, untuk, dapat, telah, akan, terhadap, ini, tersebut*) pada kisaran korpus `73–139 per 1.000 kata` (`metrik.py`). Penyuntingan yang memangkas habis kata penghubung dan penanda gramatikal (hingga `< 40 per 1.000 kata`) menghasilkan ritme kering dengan *perplexity* rendah.
4. **Dilarang memproduksi daftar 3 butir (*Triplet*) dan templat subbab yang seragam**:
   - Pecah pola subbab berulang (misalnya setiap subbab selalu berurutan *pengantar -> kutipan -> "mengandung N unsur:" -> daftar bernomor 1-2-3-4*), dan kurangi triplet retoris `A, B, dan C` hingga di bawah 3 per 1.000 kata.

---

## Contoh Suntingan *Before / After*

### Contoh 1 — Prosa Ilmiah Inggris (*Layer 1, 2, 4*)
<!-- periksa:abaikan -->
**Sebelum (AI tells + over-claim):**
> In recent years, graph representation learning has attracted increasing attention. In this paper, we propose a novel method and demonstrate through extensive experiments that it significantly outperforms existing approaches, paving the way for a new paradigm. To the best of our knowledge, this is the first work to delve into this crucial problem.

<!-- periksa:lanjut -->
**Sesudah (Academic-Humanized):**
> Existing graph methods for imbalanced node classification reweight the loss but ignore label noise. We add a noise-aware reweighting term and evaluate it on three citation benchmarks, where it improves minority-class F1 by 3-6 points over focal loss while leaving majority-class accuracy within 1 point.

### Contoh 2 — Prosa Hukum Indonesia (Menghindari Gaya Blog-Punchy & Klise AI)
<!-- periksa:abaikan -->
**Sebelum (mengandung AI-21 colon-reveal, AI-22, metafora, dan triplet retoris):**
> Akarnya jelas: selama puluhan tahun, peradilan pidana hampir selalu menjatuhkan penjara. Kebuntuan lama itulah yang coba dipatahkan oleh KUHP 2023. Arahnya tegas meninggalkan pembalasan retributif demi menyeimbangkan keadilan korektif, restoratif, dan rehabilitatif. Sayangnya, kesiapan lapangan belum mengimbangi ambisi tersebut.

<!-- periksa:lanjut -->
**Sesudah (netral, presisi, dan bertaut pada fakta hukum):**
> Ketergantungan peradilan pidana pada pidana penjara berlangsung cukup lama dan memicu kelebihan kapasitas hunian di berbagai lapas maupun rutan. Undang-Undang Nomor 1 Tahun 2023 tentang KUHP kemudian menempatkan pidana pengawasan dan pidana kerja sosial sebagai pidana pokok mandiri melalui Pasal 65 ayat (1) agar hakim memiliki alternatif pembinaan di luar lembaga. Meski norma baru itu sudah berlaku efektif sejak 2 Januari 2026, kesiapan prasarana pelaksana di daerah belum merata sehingga penerapannya masih menghadapi kendala koordinasi lintas lembaga.
