# JokiBos Master Skill — Panduan Agen Universal (`AGENTS.md`)

Repositori ini menyimpan skill **`academic-writing`** mengikuti standar terbuka
**Agent Skills** (`skills/academic-writing/SKILL.md`), dengan urutan dukungan
platform: **Antigravity (#1) -> Claude (#2) -> DeepSeek (#3) -> Muse (#4) -> lainnya**.

---

## Protokol Auto-Install (Bila Pengguna Berkata `pasang https://github.com/jokibos/jokibos-master-skill`)

Jika pengguna memintamu memasang skill dari repositori ini, **lakukan seluruh
proses pemasangan secara otomatis**:

1. **Tanyakan Setup Awal Kampus terlebih dahulu** (1 pertanyaan singkat):
   - Tanyakan pengguna kuliah di kampus mana (serta fakultas/prodi opsional).
   - Preset bawaan: `undip-skripsi` (UNDIP + logo bawaan), `ui-skripsi`, `itb-ta`,
     `ugm-skripsi`, `its-skripsi`, `unpad-skripsi`, `ub-skripsi`, `unair-skripsi`,
     `ipb-ppki`, `telkom-ta`, atau `skripsi-4433` (kampus lain).
2. **Clone atau Pull repositori** ke `~/jokibos-master-skill` (jika belum ada):
   - `git clone https://github.com/jokibos/jokibos-master-skill.git ~/jokibos-master-skill`
   - Bila gagal autentikasi karena repo Private, minta pengguna menerima invite
     Collaborator dari `jokibos` dan login Git terlebih dahulu.
3. **Jalankan installer non-interaktif** sesuai platform kamu (`antigravity`,
   `claude`, `deepseek`, `muse`, `other`, atau `all`):
   - **Windows PowerShell**:
     `& "$HOME\jokibos-master-skill\install.ps1" -Target <platform> -CampusPreset <preset> -Institution "<kampus>" -Faculty "<fakultas>" -Program "<prodi>"`
   - **macOS / Linux**:
     `bash "$HOME/jokibos-master-skill/install.sh" --target <platform> --campus <preset> --institution "<kampus>" --faculty "<fakultas>" --program "<prodi>"`
4. **Sampaikan konfirmasi** bahwa skill siap dipakai lewat `/academic-writing`
   di chat berikutnya (tanpa perlu restart).

---

## Cara Agen Menggunakan Skill Ini Saat Aktif

1. **Aktifkan skill utama**: Baca penuh [skills/academic-writing/SKILL.md](./skills/academic-writing/SKILL.md)
   saat pengguna meminta bantuan tugas kuliah, makalah, skripsi/tesis, paper IMRaD,
   analisis hukum, CJR/CBR, esai, humanisasi teks akademik, cek sitasi, atau ekspor `.docx`/`.pdf`.
2. **Setup Awal Kampus**: Jika `~/.academic-writing-profile.json` belum ada dan
   pengguna belum menyebut kampusnya, tanyakan singkat asal kampusnya sebelum mulai.
3. **Skrip Relatif terhadap Direktori Skill** (`skills/academic-writing/scripts/`):
   - `bedah_tugas.py` — bedah instruksi PDF/DOCX/teks
   - `openalex.py` — cari & verifikasi rujukan nyata OpenAlex + Crossref (stdlib)
   - `periksa.py` — audit EYD V, pola AI, cek silang sitasi, dan `--banding`
   - `metrik.py` — audit *burstiness*, variasi kalimat, dan kepadatan konektor
   - `export_docx.py` — kompilasi `.docx` + `.pdf` + pratinjau PNG + `--verify` XML
4. **Privasi Lokal**:
   - Jangan pernah menyimpan nama pribadi, NIM, dosen, atau API key ke repositori ini.
   - Profil kampus lokal pengguna disimpan terpisah di `~/.academic-writing-profile.json`.
