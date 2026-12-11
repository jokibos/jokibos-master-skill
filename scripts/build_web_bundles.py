#!/usr/bin/env python3
"""
build_web_bundles.py - Pembuat paket .zip siap unggah untuk Claude.ai / Claude Desktop Skills
dan Custom GPT / Gemini Gems (bebas __pycache__ & bebas data pribadi).

Penggunaan:
    python scripts/build_web_bundles.py
"""

from pathlib import Path
import zipfile

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILL_DIR = REPO_ROOT / "skills" / "academic-writing"
DIST_DIR = REPO_ROOT / "dist"


def build_claude_skill_zip() -> Path:
    DIST_DIR.mkdir(parents=True, exist_ok=True)
    out_zip = DIST_DIR / "academic-writing-claude-skill.zip"
    with zipfile.ZipFile(out_zip, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for p in sorted(SKILL_DIR.rglob("*")):
            if p.is_dir():
                continue
            if "__pycache__" in p.parts or p.suffix.lower() in {".pyc", ".pyo"}:
                continue
            arcname = Path("academic-writing") / p.relative_to(SKILL_DIR)
            zf.write(p, arcname.as_posix())
    return out_zip


def main() -> None:
    if not (SKILL_DIR / "SKILL.md").exists():
        raise SystemExit(f"[Error] SKILL.md tidak ditemukan di {SKILL_DIR}")
    zip_path = build_claude_skill_zip()
    size_kb = zip_path.stat().st_size / 1024
    print(f"[OK] Paket siap unggah dibuat: {zip_path} ({size_kb:.1f} KB)")
    print("     -> Claude.ai / Claude Desktop: Settings -> Capabilities -> Skills -> Upload ZIP")


if __name__ == "__main__":
    main()
