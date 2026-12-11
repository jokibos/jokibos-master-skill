#!/usr/bin/env bash
# Installer otomatis JokiBos Master Skill (academic-writing) untuk macOS & Linux.
# Mendukung: Antigravity (#1), Claude (#2), DeepSeek (#3), Muse (#4), & Platform Lain.
#
# Penggunaan:
#   ./install.sh
#   ./install.sh --target antigravity --campus undip-skripsi --faculty "Fakultas Hukum" --program "S1 Hukum"
#   ./install.sh --target all --skip-campus

set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILL_SRC="${REPO_ROOT}/skills/academic-writing"
PROFILE_PATH="${ACADEMIC_PROFILE_PATH:-${HOME}/.academic-writing-profile.json}"

TARGET="ask"
CAMPUS_PRESET=""
INSTITUTION=""
FACULTY=""
PROGRAM=""
LOGO_PATH=""
SKIP_CAMPUS=0
SKIP_DEPS=0
SKIP_TESTS=0

while [[ $# -gt 0 ]]; do
  case "$1" in
    --target)      TARGET="${2:-ask}"; shift 2 ;;
    --campus)      CAMPUS_PRESET="${2:-}"; shift 2 ;;
    --institution) INSTITUTION="${2:-}"; shift 2 ;;
    --faculty)     FACULTY="${2:-}"; shift 2 ;;
    --program)     PROGRAM="${2:-}"; shift 2 ;;
    --logo)        LOGO_PATH="${2:-}"; shift 2 ;;
    --skip-campus) SKIP_CAMPUS=1; shift ;;
    --skip-deps)   SKIP_DEPS=1; shift ;;
    --skip-tests)  SKIP_TESTS=1; shift ;;
    -h|--help)
      echo "Penggunaan: ./install.sh [--target antigravity|claude|deepseek|muse|other|all] [--campus <preset>] [--institution <nama>] [--faculty <nama>] [--program <nama>] [--logo <path>] [--skip-campus] [--skip-deps] [--skip-tests]"
      exit 0
      ;;
    *) echo "Opsi tidak dikenal: $1"; exit 1 ;;
  esac
done

header() {
  echo ""
  echo "============================================================"
  echo "  $1"
  echo "============================================================"
}

copy_skill_clean() {
  local src="$1"
  local dst="$2"
  rm -rf "$dst"
  mkdir -p "$dst"
  cp -R "${src}/." "$dst/"
  find "$dst" -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
  find "$dst" -type f \( -name "*.pyc" -o -name "*.pyo" \) -delete 2>/dev/null || true
}

install_antigravity() {
  local plugin_dst="${HOME}/.gemini/config/plugins/jokibos-master-skill"
  rm -rf "$plugin_dst"
  mkdir -p "${plugin_dst}/skills"
  cp "${REPO_ROOT}/.antigravity-plugin/plugin.json" "${plugin_dst}/plugin.json"
  [[ -d "${REPO_ROOT}/assets" ]] && cp -R "${REPO_ROOT}/assets" "${plugin_dst}/assets"
  [[ -f "${REPO_ROOT}/README.md" ]] && cp "${REPO_ROOT}/README.md" "${plugin_dst}/README.md"
  copy_skill_clean "$SKILL_SRC" "${plugin_dst}/skills/academic-writing"
  echo "[OK] Antigravity Plugin terpasang di: ${plugin_dst}"
}

install_claude() {
  local dst="${HOME}/.claude/skills/academic-writing"
  copy_skill_clean "$SKILL_SRC" "$dst"
  echo "[OK] Claude Code Skill terpasang di: ${dst}"
  echo "     -> Untuk Claude.ai / Claude Desktop, jalankan: python3 scripts/build_web_bundles.py"
}

install_deepseek() {
  local dst="${HOME}/.agents/skills/academic-writing"
  copy_skill_clean "$SKILL_SRC" "$dst"
  echo "[OK] DeepSeek / Open Agent Skill terpasang di: ${dst}"
  echo "     -> Untuk DeepSeek Chat (Web/App/API), salin prompt dari: ${REPO_ROOT}/platforms/deepseek/SYSTEM_PROMPT.md"
}

install_muse() {
  copy_skill_clean "$SKILL_SRC" "${HOME}/.config/muse/skills/academic-writing"
  copy_skill_clean "$SKILL_SRC" "${HOME}/.agents/skills/academic-writing"
  echo "[OK] Muse Code Skill terpasang di: ${HOME}/.config/muse/skills/academic-writing"
}

install_other() {
  copy_skill_clean "$SKILL_SRC" "${HOME}/.agents/skills/academic-writing"
  copy_skill_clean "$SKILL_SRC" "${HOME}/.cursor/skills/academic-writing"
  copy_skill_clean "$SKILL_SRC" "${HOME}/.codex/skills/academic-writing"
  echo "[OK] Platform Lain (Cursor / Codex / Universal Agents) terpasang."
  echo "     -> Untuk ChatGPT / Gemini Gems / Qwen / Web AI, salin prompt dari: ${REPO_ROOT}/platforms/universal/SYSTEM_PROMPT.md"
}

save_campus_profile() {
  local preset="$1" style="$2" inst="$3" fac="$4" prog="$5" logo="$6"
  if command -v python3 >/dev/null 2>&1; then
    python3 - "$PROFILE_PATH" "$preset" "$style" "$inst" "$fac" "$prog" "$logo" <<'PYEOF'
import json, sys
from pathlib import Path
out, preset, style, inst, fac, prog, logo = sys.argv[1:8]
p = Path(out)
p.parent.mkdir(parents=True, exist_ok=True)
data = {
    "campus_preset": preset,
    "cover_style": style,
    "institution": inst.strip(),
    "faculty": fac.strip(),
    "program": prog.strip(),
    "logo": logo.strip(),
}
p.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
PYEOF
    echo "[OK] Profil kampus (${preset}) disimpan secara lokal di: ${PROFILE_PATH}"
  else
    echo "[Warning] python3 tidak ditemukan, profil kampus belum tersimpan otomatis."
  fi
}

default_institution_for_preset() {
  case "$1" in
    undip-skripsi) echo "Universitas Diponegoro" ;;
    ui-skripsi)    echo "Universitas Indonesia" ;;
    itb-ta)        echo "Institut Teknologi Bandung" ;;
    ugm-skripsi)   echo "Universitas Gadjah Mada" ;;
    its-skripsi)   echo "Institut Teknologi Sepuluh Nopember" ;;
    unpad-skripsi) echo "Universitas Padjadjaran" ;;
    ub-skripsi)    echo "Universitas Brawijaya" ;;
    unair-skripsi) echo "Universitas Airlangga" ;;
    ipb-ppki)      echo "IPB University" ;;
    telkom-ta)     echo "Telkom University" ;;
    *)             echo "" ;;
  esac
}

run_campus_onboarding() {
  # Mode non-interaktif (dipanggil otomatis oleh AI agent lewat --campus)
  if [[ -n "$CAMPUS_PRESET" ]]; then
    local style="default"
    [[ "$CAMPUS_PRESET" == "undip-skripsi" ]] && style="undip"
    local inst="$INSTITUTION"
    [[ -z "$inst" ]] && inst="$(default_institution_for_preset "$CAMPUS_PRESET")"
    save_campus_profile "$CAMPUS_PRESET" "$style" "$inst" "$FACULTY" "$PROGRAM" "$LOGO_PATH"
    return
  fi

  header "Setup Awal Kampus (Tersimpan Lokal di Komputer Ini Saja)"
  echo "Kamu kuliah di kampus mana? Pilih nomor preset format margin & sampul:"
  echo "  [ 1] Universitas Diponegoro (UNDIP) — logo bawaan tersedia"
  echo "  [ 2] Universitas Indonesia (UI)"
  echo "  [ 3] Institut Teknologi Bandung (ITB)"
  echo "  [ 4] Universitas Gadjah Mada (UGM)"
  echo "  [ 5] Institut Teknologi Sepuluh Nopember (ITS)"
  echo "  [ 6] Universitas Padjadjaran (UNPAD)"
  echo "  [ 7] Universitas Brawijaya (UB)"
  echo "  [ 8] Universitas Airlangga (UNAIR)"
  echo "  [ 9] IPB University (PPKI)"
  echo "  [10] Telkom University (Tel-U)"
  echo "  [11] Kampus Lain (Standar Skripsi 4-4-3-3)"
  read -r -p "Pilih nomor (1-11, tekan Enter untuk lewati): " choice || true

  if [[ -z "${choice:-}" ]]; then
    echo "[Info] Setup kampus dilewati (AI akan menanyakannya saat chat pertama kali)."
    return
  fi

  local preset="skripsi-4433" style="default" inst=""
  case "$choice" in
    1)  preset="undip-skripsi"; style="undip"; inst="Universitas Diponegoro" ;;
    2)  preset="ui-skripsi";    inst="Universitas Indonesia" ;;
    3)  preset="itb-ta";        inst="Institut Teknologi Bandung" ;;
    4)  preset="ugm-skripsi";   inst="Universitas Gadjah Mada" ;;
    5)  preset="its-skripsi";   inst="Institut Teknologi Sepuluh Nopember" ;;
    6)  preset="unpad-skripsi"; inst="Universitas Padjadjaran" ;;
    7)  preset="ub-skripsi";    inst="Universitas Brawijaya" ;;
    8)  preset="unair-skripsi"; inst="Universitas Airlangga" ;;
    9)  preset="ipb-ppki";      inst="IPB University" ;;
    10) preset="telkom-ta";     inst="Telkom University" ;;
    *)  preset="skripsi-4433";  read -r -p "Ketik nama kampusmu (opsional): " inst || true ;;
  esac

  local faculty="" program="" logo=""
  read -r -p "Nama Fakultas (opsional, Enter untuk lewati): " faculty || true
  read -r -p "Nama Program Studi (opsional, Enter untuk lewati): " program || true
  if [[ "$preset" != "undip-skripsi" ]]; then
    read -r -p "Path file logo kampus .png jika ada (opsional, Enter untuk lewati): " logo || true
  fi

  save_campus_profile "$preset" "$style" "$inst" "$faculty" "$program" "$logo"
}

header "JokiBos Master Skill — Multi-Platform Auto Installer"

if [[ ! -f "${SKILL_SRC}/SKILL.md" ]]; then
  echo "[Error] skills/academic-writing/SKILL.md tidak ditemukan."
  exit 1
fi

if [[ "$TARGET" == "ask" ]]; then
  echo "Pilih platform AI yang ingin dipasangi skill:"
  echo "  [1] Antigravity               (Prioritas #1 - Rekomendasi)"
  echo "  [2] Claude Code               (Prioritas #2)"
  echo "  [3] DeepSeek / Agen Universal (Prioritas #3)"
  echo "  [4] Muse Code                 (Prioritas #4)"
  echo "  [5] Platform Lain             (Cursor, Codex, Windsurf, Universal)"
  echo "  [6] SEMUA PLATFORM SEKALIGUS  (Antigravity + Claude + DeepSeek + Muse + Lainnya)"
  read -r -p "Pilih nomor (1-6, default = 1): " pick || true
  case "${pick:-1}" in
    1|"") TARGET="antigravity" ;;
    2)    TARGET="claude" ;;
    3)    TARGET="deepseek" ;;
    4)    TARGET="muse" ;;
    5)    TARGET="other" ;;
    6)    TARGET="all" ;;
    *)    TARGET="antigravity" ;;
  esac
fi

header "Langkah 1/3 — Memasang Skill (${TARGET})"
case "$TARGET" in
  antigravity) install_antigravity ;;
  claude)      install_claude ;;
  deepseek)    install_deepseek ;;
  muse)        install_muse ;;
  other)       install_other ;;
  all)
    install_antigravity
    install_claude
    install_deepseek
    install_muse
    install_other
    ;;
esac

if [[ "$SKIP_CAMPUS" -eq 0 ]]; then
  run_campus_onboarding
fi

header "Langkah 2/3 — Dependensi Python & LibreOffice"
PY_BIN=""
if command -v python3 >/dev/null 2>&1; then
  PY_BIN="python3"
elif command -v python >/dev/null 2>&1; then
  PY_BIN="python"
fi

if [[ -z "$PY_BIN" ]]; then
  echo "[Warning] Python 3 belum terpasang. Install Python 3.10+ lalu jalankan: pip install -r requirements.txt"
else
  echo "[OK] Python ditemukan: $(command -v "$PY_BIN")"
  if [[ "$SKIP_DEPS" -eq 0 ]]; then
    "$PY_BIN" -m pip install --upgrade -r "${REPO_ROOT}/requirements.txt" || echo "[Warning] Instalasi pip sebagian gagal."
  fi
  if [[ "$SKIP_TESTS" -eq 0 ]]; then
    header "Langkah 3/3 — Verifikasi Otomatis Skrip Skill"
    for pair in "periksa.py:--tes" "openalex.py:--tes" "bedah_tugas.py:--tes" "metrik.py:--help" "export_docx.py:--list-presets"; do
      t="${pair%%:*}"
      flg="${pair##*:}"
      if "$PY_BIN" -B "${SKILL_SRC}/scripts/${t}" "$flg" >/dev/null 2>&1; then
        echo "  [LULUS] ${t} (${flg})"
      else
        echo "  [GAGAL] ${t} (${flg})"
      fi
    done
  fi
fi

if ! command -v soffice >/dev/null 2>&1 && ! command -v libreoffice >/dev/null 2>&1; then
  echo "[Catatan macOS/Linux] Pasang LibreOffice (opsional) jika ingin ekspor PDF otomatis dari export_docx.py."
fi

header "Selesai! JokiBos Master Skill Siap Dipakai"
echo "  - Di Antigravity / Claude Code : ketik /academic-writing di chat baru."
echo "  - Untuk update di masa depan   : jalankan 'git pull && ./install.sh'."
