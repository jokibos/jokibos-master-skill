# Panduan Pasang di Claude (Claude Code CLI, Claude Desktop, & Claude.ai)

`jokibos-master-skill` mendukung dua jalur Claude secara langsung:

---

## Opsi A: Claude Code CLI (Otomatis Penuh + Semua Skrip Python Jalan)

### Cara 1 — Langsung lewat Installer Repo (Paling Cepat)
Jalankan `install.ps1` (Windows) atau `install.sh` (macOS/Linux), lalu pilih opsi **Claude Code** (atau **SEMUA**). Skill akan terpasang ke `~/.claude/skills/academic-writing/`.

### Cara 2 — Langsung dari GitHub sebagai Claude Code Plugin
Di dalam sesi Claude Code, jalankan:
```text
/plugin marketplace add jokibos/jokibos-master-skill
/plugin install jokibos-master-skill@jokibos-master-skill
```
> Untuk repo **Private**, pastikan Git / GitHub CLI (`gh auth login`) di laptop kamu sudah login dengan akun yang diundang sebagai Collaborator.

Setelah terpasang, panggil langsung dengan `/academic-writing` atau cukup jelaskan tugas kuliahmu.

---

## Opsi B: Claude.ai (Web) & Claude Desktop (Upload Skill / Projects)

### 1. Upload sebagai Claude Skill (`.zip`)
Jalankan skrip pembuat paket di root repo:
```bash
python scripts/build_web_bundles.py
```
Hasilnya tersimpan di `dist/academic-writing-claude-skill.zip`. Unggah berkas `.zip` tersebut pada menu **Settings -> Capabilities -> Skills** di Claude.ai atau Claude Desktop.

### 2. Atau Pasang di Claude Projects
1. Buat Project baru di Claude.ai (mis. *Academic Writing*).
2. Tempel isi `platforms/universal/SYSTEM_PROMPT.md` ke **Project Instructions**.
3. Unggah berkas penting dari `skills/academic-writing/references/` (misalnya `academic-humanizer.md`, `campus-guide.md`, `citation-styles.md`, `sitasi-hukum.md`, `ejaan-eyd-v.md`) ke **Project Knowledge**.
