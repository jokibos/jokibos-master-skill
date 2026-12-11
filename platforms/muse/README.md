# Panduan Pasang di Muse (Meta Muse Code / Muse Spark)

**Muse Code** mendukung standar terbuka **Agent Skills (`SKILL.md`)** dan `AGENTS.md`, sehingga seluruh skill + skrip Python di `jokibos-master-skill` berjalan penuh tanpa ubahan!

## Cara 1 — Lewat Installer Repo (Otomatis + Setup Kampus + Python)
Jalankan `install.ps1` (Windows) atau `install.sh` (macOS/Linux), lalu pilih opsi **Muse Code** (atau **SEMUA**). Installer akan memasang skill ke:
- `~/.config/muse/skills/academic-writing/`
- `~/.agents/skills/academic-writing/`

## Cara 2 — Langsung lewat CLI `muse`
Setelah clone repositori ini:
```bash
muse skills install ./skills/academic-writing --scope user
muse skills list
```

Jika kamu sudah memasangnya lebih dulu di Claude Code (`~/.claude/skills/`), Muse Code juga dapat langsung membaca atau mengimpornya lewat:
```bash
muse skills import --from claude
```

## Cara 3 — Per-Proyek (Workspace)
Salin folder `skills/academic-writing` ke `.agents/skills/academic-writing` di dalam folder proyekmu, lalu setujui *workspace trust* saat membuka `muse`.
