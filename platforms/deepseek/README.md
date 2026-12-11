# Panduan Pasang di DeepSeek (Web/App, API, & Coding Agent)

Karena DeepSeek digunakan lewat dua cara (chat web/API dan coding agent lokal), pilih sesuai kebiasaanmu:

---

## Cara 1: DeepSeek di Coding Agent Lokal (Cline, Roo Code, OpenCode, Continue, Aider) — Fitur Penuh

Kalau kamu menjalankan model **DeepSeek-V3 / DeepSeek-R1** lewat ekstensi IDE atau agen terminal (Cline, Roo Code, OpenCode, Continue, Cursor, Windsurf):
1. Jalankan `install.ps1` (Windows) atau `install.sh` (macOS/Linux), lalu pilih opsi **DeepSeek / Agen Universal** (atau **SEMUA**).
2. Skill otomatis terpasang di `~/.agents/skills/academic-writing/` (dan repositori ini juga menyediakan `AGENTS.md` di root).
3. Agen bisa langsung menjalankan seluruh skrip Python (`openalex.py`, `periksa.py`, `metrik.py`, `bedah_tugas.py`, dan `export_docx.py`)!

---

## Cara 2: DeepSeek Chat (chat.deepseek.com / Aplikasi Mobile) atau DeepSeek API

DeepSeek Web/App tidak menjalankan skrip lokal komputer, tetapi seluruh metodologi penulisan, setup awal kampus, EYD V, dan anti-AI tetap bekerja penuh:
1. Buka berkas [SYSTEM_PROMPT.md](./SYSTEM_PROMPT.md).
2. Salin isinya ke **System Prompt** (via API / Open WebUI / Cherry Studio) atau tempel sebagai pesan pembuka di chat baru DeepSeek (aktif juga tombol **Search** agar DeepSeek bisa memverifikasi DOI/jurnal secara nyata).
3. *(Opsional)* Jika ingin hasil Markdown dari DeepSeek berubah menjadi `.docx` + `.pdf` rapi dengan sampul kampus, simpan keluaran Markdown-nya sebagai `naskah.md`, lalu jalankan di komputermu:
   ```bash
   python ~/.agents/skills/academic-writing/scripts/export_docx.py --md naskah.md --pdf --preview --verify
   ```
