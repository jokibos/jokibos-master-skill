# JokiBos Master Skill (`academic-writing`)

Paket skill penulisan akademik lengkap berbahasa Indonesia & Inggris (makalah, skripsi BAB I–V, tesis, proposal, paper jurnal IMRaD, analisis hukum, CJR/CBR, esai, dan laporan praktikum) — dari riset rujukan terverifikasi (**OpenAlex + Crossref** / opsional Mendeley MCP), penulisan alami EYD V bebas pola AI, audit deterministik (`periksa.py` & `metrik.py`), hingga ekspor **Word (`.docx`) + PDF** berstandar kampus Indonesia dengan penomoran otomatis resmi Word.

Dirancang **multi-platform** dalam satu repositori (urutan prioritas):
1. **Antigravity** (App, CLI `agy`, & IDE)
2. **Claude** (Claude Code CLI, Claude Desktop, & Claude.ai)
3. **DeepSeek** (Coding Agent lokal & DeepSeek Chat Web/API)
4. **Muse** (Meta Muse Code / Muse Spark)
5. **Model & Platform Lain** (Cursor, Windsurf, OpenAI Codex, ChatGPT Custom GPT, Gemini CLI/Gems, Cline/Roo Code/OpenCode, Qwen, dll.)

---

## Cara Pasang Paling Mudah (Cukup Chat ke AI)

Di **Antigravity**, **Claude Code**, **Muse Code**, **Cline / Roo Code (DeepSeek)**, **Cursor**, atau **Codex**, kamu cukup mengetik 1 kalimat di chat AI:

```text
pasang https://github.com/jokibos/jokibos-master-skill
```

> **Syarat Repo Private:** Pastikan akun GitHub kamu sudah diundang sebagai **Collaborator** oleh `jokibos` dan Git di laptopmu sudah login GitHub.

---

<!-- AI_AGENT_AUTO_INSTALL_PROTOCOL -->
## Instruksi Otomatis untuk AI Agent (Saat Pengguna Berkata `pasang https://github.com/jokibos/jokibos-master-skill`)

Jika pengguna memintamu memasang repositori ini (misalnya *"pasang https://github.com/jokibos/jokibos-master-skill"* atau *"install skill ini"*), **ikuti protokol ini secara berurutan tanpa membuat pengguna mengetik perintah manual**:

1. **Tanyakan Setup Awal Kampus ke Pengguna Lebih Dulu** (1 pertanyaan singkat):
   - Tanyakan: *"Sebelum dipasang, kamu kuliah di kampus mana (dan fakultas/prodi apa, opsional)?"*
   - Cocokkan jawaban ke preset bawaan:
     - `undip-skripsi` (Universitas Diponegoro — **logo UNDIP bawaan tersedia**)
     - `ui-skripsi` (UI), `itb-ta` (ITB), `ugm-skripsi` (UGM), `its-skripsi` (ITS), `unpad-skripsi` (UNPAD), `ub-skripsi` (UB), `unair-skripsi` (UNAIR), `ipb-ppki` (IPB), `telkom-ta` (Tel-U), atau `skripsi-4433` (Kampus Lain).
2. **Clone / Update Repositori Secara Lokal**:
   - Jika folder repositori belum ada, jalankan:
     ```bash
     git clone https://github.com/jokibos/jokibos-master-skill.git ~/jokibos-master-skill
     ```
     *(Di Windows PowerShell: `git clone https://github.com/jokibos/jokibos-master-skill.git "$HOME\jokibos-master-skill"`)*
   - Jika sudah ada, jalankan `git -C ~/jokibos-master-skill pull`.
   - **Bila `git clone` gagal autentikasi (repo Private)**: hentikan dan beri tahu pengguna dengan ramah untuk (a) menerima undangan Collaborator GitHub dari `jokibos`, lalu (b) login Git/GitHub di komputernya dan ulangi perintahnya.
3. **Deteksi Platform AI Kamu Sendiri & Jalankan Installer Non-Interaktif**:
   Pilih `-Target` / `--target` sesuai platform yang sedang kamu jalankan (`antigravity`, `claude`, `deepseek`, `muse`, `other`, atau `all`):
   - **Windows (PowerShell):**
     ```powershell
     & "$HOME\jokibos-master-skill\install.ps1" -Target <platform> -CampusPreset <preset> -Institution "<nama_kampus>" -Faculty "<fakultas>" -Program "<prodi>"
     ```
   - **macOS / Linux:**
     ```bash
     bash "$HOME/jokibos-master-skill/install.sh" --target <platform> --campus <preset> --institution "<nama_kampus>" --faculty "<fakultas>" --program "<prodi>"
     ```
   *(Installer otomatis memasang skill/plugin ke folder konfigurasi platformmu, menyimpan profil kampus privat di `~/.academic-writing-profile.json`, menginstal `requirements.txt`, dan menjalankan verifikasi `--tes`.)*
4. **Khusus AI Web Tanpa Terminal (DeepSeek Web / ChatGPT / Gemini Web / Claude.ai)**:
   - Jelaskan singkat bahwa chat web tidak dapat menjalankan skrip lokal, lalu langsung terapkan pedoman dari `platforms/deepseek/SYSTEM_PROMPT.md` atau `platforms/universal/SYSTEM_PROMPT.md` di percakapan ini (untuk Claude.ai Desktop/Web, pengguna juga bisa mengunggah `.zip` hasil `scripts/build_web_bundles.py`).
5. **Konfirmasi Siap Pakai**:
   - Laporkan hasil pemasangan & lulusnya uji skrip, lalu beri tahu pengguna bahwa mereka dapat langsung mengetik **`/academic-writing`** di chat berikutnya (tanpa perlu restart).
<!-- /AI_AGENT_AUTO_INSTALL_PROTOCOL -->

---

## Setup Manual Lewat Terminal (Alternatif)

### Windows (PowerShell)
```powershell
git clone https://github.com/jokibos/jokibos-master-skill.git
cd jokibos-master-skill
.\install.ps1
```

### macOS / Linux
```bash
git clone https://github.com/jokibos/jokibos-master-skill.git
cd jokibos-master-skill
chmod +x install.sh
./install.sh
```

---

## Panduan Pasang Per Platform (Sesuai Urutan Prioritas)

### 1. Antigravity (Prioritas #1)
- **Paling cepat (via chat Antigravity):** ketik `pasang https://github.com/jokibos/jokibos-master-skill`.
- **Via Antigravity CLI (`agy`) — 1 perintah:**
  ```bash
  agy plugin install https://github.com/jokibos/jokibos-master-skill
  ```
- **Via Installer (App / IDE):** `.\install.ps1 -Target antigravity` (Windows) atau `./install.sh --target antigravity` (macOS/Linux).
  Plugin terpasang di `~/.gemini/config/plugins/jokibos-master-skill/` dan **langsung aktif di chat berikutnya tanpa restart** lewat `/academic-writing`.

### 2. Claude (Prioritas #2)
- **Paling cepat (via chat Claude Code):** ketik `pasang https://github.com/jokibos/jokibos-master-skill`.
- **Via Claude Code Plugin Marketplace:**
  ```text
  /plugin marketplace add jokibos/jokibos-master-skill
  /plugin install jokibos-master-skill@jokibos-master-skill
  ```
- **Claude.ai (Web) & Claude Desktop:**
  Jalankan `python scripts/build_web_bundles.py` -> unggah `dist/academic-writing-claude-skill.zip` di **Settings -> Capabilities -> Skills** (detail di [platforms/claude-web/README.md](./platforms/claude-web/README.md)).

### 3. DeepSeek (Prioritas #3)
- **DeepSeek di Coding Agent lokal (Cline, Roo Code, OpenCode, Continue, Aider):**
  Ketik `pasang https://github.com/jokibos/jokibos-master-skill` atau jalankan `.\install.ps1 -Target deepseek` (terpasang di `~/.agents/skills/academic-writing/`).
- **DeepSeek Chat (Web/App) & API:**
  Salin isi [platforms/deepseek/SYSTEM_PROMPT.md](./platforms/deepseek/SYSTEM_PROMPT.md) ke System Prompt / pesan awal (panduan di [platforms/deepseek/README.md](./platforms/deepseek/README.md)).

### 4. Muse — Meta Muse Code (Prioritas #4)
- **Paling cepat (via chat Muse Code):** ketik `pasang https://github.com/jokibos/jokibos-master-skill`.
- **Via CLI `muse`:** `muse skills install ./skills/academic-writing --scope user` atau `.\install.ps1 -Target muse` (panduan di [platforms/muse/README.md](./platforms/muse/README.md)).

### 5. Platform & Model Lain
- **Cursor, OpenAI Codex, Windsurf, Gemini CLI:** ketik `pasang https://github.com/jokibos/jokibos-master-skill` atau jalankan `.\install.ps1 -Target other` (atau `-Target all`).
- **ChatGPT Custom GPT, Gemini Gems, Qwen, Grok, Perplexity, Llama:** salin isi [platforms/universal/SYSTEM_PROMPT.md](./platforms/universal/SYSTEM_PROMPT.md).

---

## Preset Kampus & Logo Bawaan

| Preset | Kampus | Margin (A-B-K-Kn) | Catatan |
|---|---|---|---|
| `undip-skripsi` | Universitas Diponegoro (UNDIP) | 4-3-4-3 cm | Termasuk logo bawaan `resources/logo_undip.png` + sampul baku UNDIP |
| `ui-skripsi` | Universitas Indonesia (UI) | 3-3-4-3 cm | Pedoman Teknis TA UI |
| `itb-ta` | Institut Teknologi Bandung (ITB) | 4-3-4-3 cm | Cover minimalis ITB |
| `ugm-skripsi` | Universitas Gadjah Mada (UGM) | 4-3-4-3 cm | Cover akademik lengkap |
| `its-skripsi` | ITS Surabaya | 3-2,5-3-2 cm | Pedoman TA & Tesis ITS |
| `unpad-skripsi` | Universitas Padjadjaran (UNPAD) | 4-3-4-3 cm | Format skripsi UNPAD |
| `ub-skripsi` | Universitas Brawijaya (UB) | 4-3-4-3 cm | Pedoman skripsi UB |
| `unair-skripsi` | Universitas Airlangga (UNAIR) | 4-3-4-3 cm | Pedoman karya ilmiah UNAIR |
| `ipb-ppki` | IPB University (PPKI) | 3-3-4-3 cm | Indent 1,00 cm (PPKI IPB) |
| `telkom-ta` | Telkom University (Tel-U) | 3-3-4-3 cm | Pedoman TA Tel-U |
| `skripsi-4433` | Standar Umum / Kampus Lain | 4-3-4-3 cm | Default kampus Indonesia |

> **Menambah Logo Kampus Sendiri:** Taruh gambar PNG transparan di `skills/academic-writing/resources/logo_<kode>.png` (mis. `logo_ugm.png`, `logo_ui.png`) atau isi jalur `"logo"` pada `~/.academic-writing-profile.json`.

---

## Catatan Kompatibilitas OS & Integrasi Opsional

- **Windows + Microsoft Word:** Semua fitur berjalan 100%, termasuk Footnote resmi Word (`{{FN:...}}` / `[^1]`), Equation (`{{EQ:...}}`), dan ekspor PDF via Word COM.
- **macOS / Linux / Windows tanpa MS Word:** Pembuatan `.docx`, audit `periksa.py` / `metrik.py`, pencarian rujukan `openalex.py`, dan ekspor PDF fallback via **LibreOffice** berjalan lancar (konversi penanda `{{FN:...}}` & `{{EQ:...}}` ke objek Word COM aktif pada Microsoft Word Windows).
- **Mendeley MCP & Google Docs CLI (`gdocs`):** Bersifat **opsional**. Jika belum terpasang, skill tetap berjalan penuh memakai `scripts/openalex.py` (gratis tanpa API key wajib) dan ekspor lokal `.docx` + `.pdf`.
- **Update di Masa Depan:** Cukup katakan ke AI *"update jokibos-master-skill"* atau jalankan `git pull` lalu `.\install.ps1 -SkipCampusSetup` (macOS/Linux: `./install.sh --skip-campus`).

---

## Struktur Repositori

```text
jokibos-master-skill/
├── .antigravity-plugin/plugin.json   # Manifest resmi Antigravity (#1)
├── .claude-plugin/
│   ├── plugin.json                   # Manifest resmi Claude Code (#2)
│   └── marketplace.json              # Katalog GitHub untuk /plugin marketplace add
├── AGENTS.md                         # Panduan universal + protokol auto-install AI
├── assets/logo.svg                   # Ikon plugin untuk Antigravity UI
├── install.ps1                       # Auto-installer Windows + setup kampus
├── install.sh                        # Auto-installer macOS/Linux + setup kampus
├── requirements.txt                  # Dependensi Python lintas-OS
├── scripts/build_web_bundles.py      # Pembuat ZIP untuk Claude.ai / Web AI
├── platforms/                        # Panduan & System Prompt per platform
│   ├── claude-web/README.md
│   ├── deepseek/{README.md, SYSTEM_PROMPT.md}
│   ├── muse/README.md
│   └── universal/SYSTEM_PROMPT.md
└── skills/academic-writing/          # Inti skill (standar Agent Skills)
    ├── SKILL.md
    ├── references/
    ├── resources/logo_undip.png
    └── scripts/
```
