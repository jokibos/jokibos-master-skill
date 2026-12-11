#!/usr/bin/env python3
"""
export_docx.py - Academic Document Builder & PDF Exporter for Antigravity

Modul dan skrip otomatis untuk menghasilkan dokumen Microsoft Word (.docx)
berstandar akademik Indonesia baku yang 100% bebas dari bug tema OpenXML
(memastikan font tetap Times New Roman di semua versi Word Windows),
dilengkapi penomoran heading otomatis resmi Word (Word Native Numbering via
OpenXML <w:numPr> dan style Heading 1/2/3 yang 100% tampil di Word Navigation Pane),
hanging indent rapi, tabel standar APA (tiga garis), catatan kaki resmi,
ekspor PDF via Word COM, dan inspeksi visual rendering PNG.

Penggunaan CLI:
    python scripts/export_docx.py --bantu
    python scripts/export_docx.py --md naskah.md --judul "Judul Naskah" --output "output.docx" --pdf
    python scripts/export_docx.py --tes  # Uji pembuatan dokumen sampel & penomoran otomatis
"""

import os
import re
import json
import shutil
import subprocess
import argparse
import zipfile
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path
from typing import Optional, List, Dict, Any, Union, Tuple

import docx
from docx.shared import Pt, Cm, Twips, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_SECTION
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

# Direktori output default (generik & portabel; bisa ditimpa lewat ACADEMIC_OUTPUT_DIR atau --output)
DEFAULT_OUTPUT_DIR = Path.home() / "Documents" / "AcademicOutput"
# Profil kampus lokal pengguna (opsional, dibuat saat setup awal, di luar repo Git)
DEFAULT_PROFILE_PATH = Path.home() / ".academic-writing-profile.json"


def load_user_campus_profile() -> Dict[str, Any]:
    """Memuat preferensi kampus lokal pengguna dari ~/.academic-writing-profile.json bila tersedia."""
    env_p = os.environ.get("ACADEMIC_PROFILE_PATH", "").strip()
    prof_path = Path(env_p) if env_p else DEFAULT_PROFILE_PATH
    if not prof_path.exists() or not prof_path.is_file():
        return {}
    try:
        data = json.loads(prof_path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}

# Preset format kampus Indonesia (sinkron dengan references/campus-guide.md)
# Format margin: (top_cm, bottom_cm, left_cm, right_cm)
CAMPUS_PRESETS: Dict[str, Dict[str, Any]] = {
    "skripsi-4433":  {"name": "Skripsi Standar 4-4-3-3", "margins": (4.0, 3.0, 4.0, 3.0), "indent_cm": 1.27, "line_spacing": 1.5},
    "standard":      {"name": "Standar Modern",          "margins": (2.0, 3.0, 2.5, 2.5), "indent_cm": 1.27, "line_spacing": 1.5},
    "ui-skripsi":    {"name": "Universitas Indonesia",   "margins": (3.0, 3.0, 4.0, 3.0), "indent_cm": 1.27, "line_spacing": 1.5},
    "itb-ta":        {"name": "Institut Teknologi Bandung", "margins": (4.0, 3.0, 4.0, 3.0), "indent_cm": 1.27, "line_spacing": 1.5},
    "ugm-skripsi":   {"name": "Universitas Gadjah Mada", "margins": (4.0, 3.0, 4.0, 3.0), "indent_cm": 1.27, "line_spacing": 1.5},
    "its-skripsi":   {"name": "ITS Surabaya",            "margins": (3.0, 2.5, 3.0, 2.0), "indent_cm": 1.27, "line_spacing": 1.5},
    "unpad-skripsi": {"name": "Universitas Padjadjaran", "margins": (4.0, 3.0, 4.0, 3.0), "indent_cm": 1.27, "line_spacing": 1.5},
    "ub-skripsi":    {"name": "Universitas Brawijaya",   "margins": (4.0, 3.0, 4.0, 3.0), "indent_cm": 1.27, "line_spacing": 1.5},
    "undip-skripsi": {"name": "Universitas Diponegoro",  "margins": (4.0, 3.0, 4.0, 3.0), "indent_cm": 1.27, "line_spacing": 1.5},
    "unair-skripsi": {"name": "Universitas Airlangga",   "margins": (4.0, 3.0, 4.0, 3.0), "indent_cm": 1.27, "line_spacing": 1.5},
    "ipb-ppki":      {"name": "IPB University (PPKI)",   "margins": (3.0, 3.0, 4.0, 3.0), "indent_cm": 1.00, "line_spacing": 1.5},
    "telkom-ta":     {"name": "Telkom University",       "margins": (3.0, 3.0, 4.0, 3.0), "indent_cm": 1.27, "line_spacing": 1.5},
}

# Konstanta ID Penomoran Word
NUM_ID_PAPER = 100       # Level 0: A., Level 1: 1., Level 2: a., Level 3: 1)
NUM_ID_BAB = 200         # Level 0: BAB I\n, Level 1: A., Level 2: 1., Level 3: a.
NUM_ID_DECIMAL = 300     # Level 0: 1., Level 1: 1.1, Level 2: 1.1.1, Level 3: 1.1.1.1

ABSTRACT_ID_LIST_DECIMAL = 400
ABSTRACT_ID_LIST_LOWER_LETTER = 401
ABSTRACT_ID_LIST_UPPER_LETTER = 402
ABSTRACT_ID_LIST_DECIMAL_PAREN = 403
ABSTRACT_ID_LIST_BULLET = 404
ABSTRACT_ID_LIST_UPPER_LETTER_BOLD = 405

# Pola inline Markdown: ***bold+italic***, **bold**, *italic*
_INLINE_MD_RE = re.compile(r'(\*\*\*(.+?)\*\*\*|\*\*(.+?)\*\*|\*([^\*\n]+?)\*)')
# Pola penanda mentah {{FN:...}} dan {{EQ:...}} yang tidak boleh diparse sebelum Word COM
_RAW_MARKER_RE = re.compile(r'(\{\{(?:FN|EQ):[\s\S]*?\}\})')


def get_resolved_output_dir(target_dir: Optional[str] = None) -> Path:
    """Mengembalikan direktori output yang valid dan dapat ditulis.
    Urutan prioritas: argumen target_dir -> env ACADEMIC_OUTPUT_DIR -> ~/Documents/AcademicOutput."""
    candidates = []
    if target_dir:
        candidates.append(Path(target_dir))
    env_dir = os.environ.get("ACADEMIC_OUTPUT_DIR", "").strip()
    if env_dir:
        candidates.append(Path(env_dir))
    candidates.append(DEFAULT_OUTPUT_DIR)

    for p in candidates:
        try:
            p.mkdir(parents=True, exist_ok=True)
            return p
        except Exception:
            continue

    fallback = Path.cwd() / "AcademicOutput"
    fallback.mkdir(parents=True, exist_ok=True)
    return fallback


def insert_pPr_numPr(pPr, ilvl: int, num_id: int) -> None:
    """Menyisipkan <w:numPr> sesuai urutan skema OOXML CT_PPr (tepat setelah <w:pStyle>/<w:keepNext>/<w:keepLines>)."""
    existing = pPr.find(qn('w:numPr'))
    if existing is not None:
        pPr.remove(existing)
    numPr = parse_xml(f'<w:numPr {nsdecls("w")}><w:ilvl w:val="{ilvl}"/><w:numId w:val="{num_id}"/></w:numPr>')
    # Di skema OOXML CT_PPr, w:numPr berada setelah pStyle, keepNext, keepLines, pageBreakBefore, framePr, widowControl
    preceding_tags = {
        qn('w:pStyle'), qn('w:keepNext'), qn('w:keepLines'),
        qn('w:pageBreakBefore'), qn('w:framePr'), qn('w:widowControl')
    }
    insert_idx = 0
    for idx, child in enumerate(list(pPr)):
        if child.tag in preceding_tags:
            insert_idx = idx + 1
    pPr.insert(insert_idx, numPr)


def add_formatted_runs(p, text: str, font_name: str = "Times New Roman", size_pt: int = 12,
                       base_bold: bool = False, base_italic: bool = False, color_rgb: str = "000000") -> None:
    """Mem-parse inline Markdown (***bold italic***, **bold**, *italic*) sambil melindungi penanda {{FN:...}} / {{EQ:...}}."""
    if not text:
        r = p.add_run("")
        set_run_font_strict(r, font_name, size_pt=size_pt, bold=base_bold, italic=base_italic, color_rgb=color_rgb)
        return

    chunks = _RAW_MARKER_RE.split(text)
    for chunk in chunks:
        if not chunk:
            continue
        if _RAW_MARKER_RE.fullmatch(chunk):
            r = p.add_run(chunk)
            set_run_font_strict(r, font_name, size_pt=size_pt, bold=base_bold, italic=base_italic, color_rgb=color_rgb)
            continue

        pos = 0
        for m in _INLINE_MD_RE.finditer(chunk):
            if m.start() > pos:
                r = p.add_run(chunk[pos:m.start()])
                set_run_font_strict(r, font_name, size_pt=size_pt, bold=base_bold, italic=base_italic, color_rgb=color_rgb)
            if m.group(2) is not None:
                r = p.add_run(m.group(2))
                set_run_font_strict(r, font_name, size_pt=size_pt, bold=True, italic=True, color_rgb=color_rgb)
            elif m.group(3) is not None:
                r = p.add_run(m.group(3))
                set_run_font_strict(r, font_name, size_pt=size_pt, bold=True, italic=base_italic, color_rgb=color_rgb)
            elif m.group(4) is not None:
                r = p.add_run(m.group(4))
                set_run_font_strict(r, font_name, size_pt=size_pt, bold=base_bold, italic=True, color_rgb=color_rgb)
            pos = m.end()
        if pos < len(chunk):
            r = p.add_run(chunk[pos:])
            set_run_font_strict(r, font_name, size_pt=size_pt, bold=base_bold, italic=base_italic, color_rgb=color_rgb)


def _apply_rpr_strict(rPr, font_name: str, size_pt: int, bold: bool = False,
                      italic: bool = False, color_rgb: str = "000000") -> None:
    """Menghapus atribut tema Office dan mengunci font fisik, ukuran, tebal, miring, & warna pada <w:rPr>."""
    rFonts = rPr.find(qn('w:rFonts'))
    if rFonts is None:
        rFonts = OxmlElement('w:rFonts')
        rPr.append(rFonts)

    for attr in ['asciiTheme', 'hAnsiTheme', 'cstheme', 'eastAsiaTheme']:
        if qn(f'w:{attr}') in rFonts.attrib:
            del rFonts.attrib[qn(f'w:{attr}')]

    rFonts.set(qn('w:ascii'), font_name)
    rFonts.set(qn('w:hAnsi'), font_name)
    rFonts.set(qn('w:cs'), font_name)
    rFonts.set(qn('w:eastAsia'), font_name)

    sz_val = str(int(size_pt * 2))
    for tag in ('w:sz', 'w:szCs'):
        el = rPr.find(qn(tag))
        if el is None:
            el = OxmlElement(tag)
            rPr.append(el)
        el.set(qn('w:val'), sz_val)

    if bold:
        for tag in ('w:b', 'w:bCs'):
            if rPr.find(qn(tag)) is None:
                rPr.append(OxmlElement(tag))

    if italic:
        for tag in ('w:i', 'w:iCs'):
            if rPr.find(qn(tag)) is None:
                rPr.append(OxmlElement(tag))
    else:
        for tag in ('w:i', 'w:iCs'):
            el_i = rPr.find(qn(tag))
            if el_i is not None:
                rPr.remove(el_i)

    if color_rgb:
        col = rPr.find(qn('w:color'))
        if col is None:
            col = OxmlElement('w:color')
            rPr.append(col)
        for attr in ('themeColor', 'themeShade', 'themeTint'):
            if qn(f'w:{attr}') in col.attrib:
                del col.attrib[qn(f'w:{attr}')]
        col.set(qn('w:val'), color_rgb)


def set_run_font_strict(run, font_name="Times New Roman", size_pt=12, bold=False, italic=False, color_rgb="000000"):
    """Mengunci font fisik eksplisit pada run agar bebas dari bug Office theme (Aptos/Calibri)."""
    run.font.name = font_name
    run.font.size = Pt(size_pt)
    run.font.bold = bold
    run.font.italic = italic
    if color_rgb:
        run.font.color.rgb = RGBColor.from_string(color_rgb)
    _apply_rpr_strict(run._r.get_or_add_rPr(), font_name, size_pt, bold=bold, italic=italic, color_rgb=color_rgb)


def configure_style_tnr(style, font_name="Times New Roman", size_pt=12, bold=False, italic=False, color_rgb="000000", line_spacing=1.5):
    """Mengonfigurasi style dokumen Word agar bersih dari atribut tema Office dan patuh default TNR 12pt."""
    style.font.name = font_name
    style.font.size = Pt(size_pt)
    style.font.bold = bold
    style.font.italic = italic
    if color_rgb:
        style.font.color.rgb = RGBColor.from_string(color_rgb)
    style.paragraph_format.line_spacing = line_spacing
    _apply_rpr_strict(style._element.get_or_add_rPr(), font_name, size_pt, bold=bold, italic=italic, color_rgb=color_rgb)


def clean_heading_text(text: str, level: int = 1, mode: str = "paper") -> str:
    """Membersihkan awalan nomor manual dari judul agar tidak terduplikasi saat penomoran otomatis Word aktif."""
    cleaned = text.strip()
    if level == 1:
        if mode == "bab":
            cleaned = re.sub(r'^(?:BAB\s+[IVXLCDM\d]+[\s\.:\n]+)', '', cleaned, flags=re.IGNORECASE).strip()
        elif mode == "paper":
            cleaned = re.sub(r'^(?:[A-Z][\.\s\)\-:]\s*)', '', cleaned).strip()
        elif mode == "decimal":
            cleaned = re.sub(r'^(?:\d+[\.\s\)\-:]\s*)', '', cleaned).strip()
    elif level == 2:
        if mode == "bab":
            cleaned = re.sub(r'^(?:[A-Z][\.\s\)\-:]\s*|\d+(?:\.\d+)?[\.\s\)\-:]\s*)', '', cleaned).strip()
        else:
            cleaned = re.sub(r'^(?:\d+(?:\.\d+)?[\.\s\)\-:]\s*)', '', cleaned).strip()
    elif level == 3:
        cleaned = re.sub(r'^(?:[a-z][\.\s\)\-:]\s*|\d+(?:\.\d+){1,2}[\.\s\)\-:]\s*)', '', cleaned).strip()
    elif level == 4:
        cleaned = re.sub(r'^(?:\d+\)|[a-z]\))\s*', '', cleaned).strip()

    # Larangan tanda titik dua di akhir heading
    cleaned = re.sub(r'[:：]+$', '', cleaned).strip()
    return cleaned


def _build_lvl_xml(ilvl: int, num_fmt: str, lvl_text: str, font_name: str,
                   left_twips: int = 0, hanging_twips: int = 0, bold: bool = True,
                   jc: Optional[str] = None, suff: Optional[str] = None,
                   lvl_jc: str = "left", tab_pos: Optional[int] = None,
                   rfonts_override: Optional[str] = None,
                   p_style: Optional[str] = None) -> str:
    """Membangun elemen <w:lvl> sesuai urutan skema OOXML CT_Lvl (start -> numFmt -> pStyle -> suff -> lvlText -> lvlJc -> pPr -> rPr)."""
    pstyle_xml = f'<w:pStyle w:val="{p_style}"/>' if p_style else ''
    suff_xml = f'<w:suff w:val="{suff}"/>' if suff else ''
    tabs_xml = f'<w:tabs><w:tab w:val="num" w:pos="{tab_pos}"/></w:tabs>' if tab_pos is not None else ''
    jc_xml = f'<w:jc w:val="{jc}"/>' if jc else ''
    bold_xml = '<w:b/><w:bCs/>' if bold else ''
    rfonts_xml = (
        rfonts_override if rfonts_override
        else f'<w:rFonts w:ascii="{font_name}" w:hAnsi="{font_name}" w:cs="{font_name}" w:eastAsia="{font_name}"/>'
    )
    return (
        f'<w:lvl w:ilvl="{ilvl}">'
        f'<w:start w:val="1"/>'
        f'<w:numFmt w:val="{num_fmt}"/>'
        f'{pstyle_xml}'
        f'{suff_xml}'
        f'<w:lvlText w:val="{lvl_text}"/>'
        f'<w:lvlJc w:val="{lvl_jc}"/>'
        f'<w:pPr>{tabs_xml}<w:ind w:left="{left_twips}" w:hanging="{hanging_twips}"/>{jc_xml}</w:pPr>'
        f'<w:rPr>{rfonts_xml}{bold_xml}<w:sz w:val="24"/><w:szCs w:val="24"/><w:color w:val="000000"/></w:rPr>'
        f'</w:lvl>'
    )


def _cm_to_twips(cm_val: float) -> int:
    """Mengonversi sentimeter ke twips presisi Word (1,27 cm = tepat 720 twips = 0,5 inci)."""
    return int(round(cm_val * 1440.0 / 2.54))


def _heading_geometry_twips(mode: str, level: int, base_twips: int) -> Tuple[int, int]:
    """
    Mengembalikan pasangan (left_twips, hanging_twips) untuk Heading 1..4 yang selaras tepat
    dengan lekukan awal paragraf pertama (`base_twips`, standar 720 twips = 1,27 cm).
    - Mode 'paper':
        H1 (A.): label @ 0,00 cm, teks @ 1,27 cm (sejajar paragraf pertama)
        H2 (1.): label @ 1,27 cm, teks @ 1,905 cm
        H3 (a.): label @ 1,905 cm, teks @ 2,54 cm
        H4 (1)): label @ 2,54 cm, teks @ 3,175 cm
    - Mode 'bab':
        H1 (BAB I): rata tengah (0, 0)
        H2 (A.): label @ 0,00 cm, teks @ 1,27 cm (sejajar paragraf pertama)
        H3 (1.): label @ 1,27 cm, teks @ 1,905 cm
        H4 (a.): label @ 1,905 cm, teks @ 2,54 cm
    - Mode 'decimal':
        H1 (1.): label @ 0,00 cm, teks @ 1,27 cm (sejajar paragraf pertama)
        H2 (1.1): label @ 1,27 cm, teks @ 2,22 cm (hanging 540 twips agar '10.10' tidak meluap)
        H3 (1.1.1): label @ 2,22 cm, teks @ 3,49 cm (hanging 720 twips)
        H4 (1.1.1.1): label @ 3,49 cm, teks @ 5,08 cm (hanging 900 twips)
    """
    step = base_twips // 2  # 360 twips (0,635 cm) untuk base 720 twips (1,27 cm)
    if mode == "bab":
        if level == 1:
            return (0, 0)
        if level == 2:
            return (base_twips, base_twips)
        if level == 3:
            return (base_twips + step, step)
        return (base_twips + 2 * step, step)
    if mode == "decimal":
        if level == 1:
            return (base_twips, base_twips)
        if level == 2:
            return (base_twips + 540, 540)
        if level == 3:
            return (base_twips + 540 + 720, 720)
        return (base_twips + 540 + 720 + 900, 900)
    # Default: mode 'paper'
    if level == 1:
        return (base_twips, base_twips)
    if level == 2:
        return (base_twips + step, step)
    if level == 3:
        return (base_twips + 2 * step, step)
    return (base_twips + 3 * step, step)


class AcademicDocument:
    """Kelas pembungkus docx untuk standar akademik baku Indonesia dengan penomoran resmi Word."""

    def __init__(self, font_name="Times New Roman", line_spacing: Optional[float] = None,
                 default_heading_mode="paper", preset: str = "skripsi-4433",
                 page_num_style: Optional[str] = None):
        self.doc = docx.Document()
        self.preset_id = preset if preset in CAMPUS_PRESETS else "skripsi-4433"
        self.preset_cfg = CAMPUS_PRESETS[self.preset_id]
        self.font_name = font_name
        self.line_spacing = line_spacing if line_spacing is not None else self.preset_cfg["line_spacing"]
        self.body_indent_cm = self.preset_cfg["indent_cm"]
        self._base_twips = _cm_to_twips(self.body_indent_cm)
        self._step_twips = self._base_twips // 2
        self.default_heading_mode = default_heading_mode
        self.page_num_style = page_num_style or ("academic-bab" if default_heading_mode == "bab" else "bottom-center")
        self._next_num_id = 1000
        self._configure_page_setup()
        self._init_numbering_definitions()
        self._configure_default_styles()
        self.apply_page_numbering(self.doc.sections[0], style=self.page_num_style)

    def _configure_page_setup(self):
        """Konfigurasi kertas A4 dan margin sesuai preset kampus (default 4-3-4-3 / 4-4-3-3 cm)."""
        top_cm, bottom_cm, left_cm, right_cm = self.preset_cfg["margins"]
        for section in self.doc.sections:
            section.page_width = Cm(21.0)
            section.page_height = Cm(29.7)
            section.top_margin = Cm(top_cm)
            section.bottom_margin = Cm(bottom_cm)
            section.left_margin = Cm(left_cm)
            section.right_margin = Cm(right_cm)
            section.header_distance = Cm(2.0)
            section.footer_distance = Cm(2.0)

    def _configure_default_styles(self):
        """Menyetel gaya normal dokumen dan Heading 1..4 menjadi Times New Roman 12pt baku
        serta menautkan Heading 1..4 secara resmi ke skema Multilevel List aktif Word."""
        normal_style = self.doc.styles['Normal']
        configure_style_tnr(normal_style, self.font_name, 12, bold=False, line_spacing=self.line_spacing)
        normal_style.paragraph_format.space_after = Pt(0)
        normal_style.paragraph_format.space_before = Pt(0)

        active_num_id = (
            NUM_ID_BAB if self.default_heading_mode == "bab"
            else (NUM_ID_DECIMAL if self.default_heading_mode == "decimal" else NUM_ID_PAPER)
        )

        for lvl, st_name in [(1, 'Heading 1'), (2, 'Heading 2'), (3, 'Heading 3'), (4, 'Heading 4')]:
            if st_name in self.doc.styles:
                st = self.doc.styles[st_name]
                configure_style_tnr(st, self.font_name, 12, bold=True, line_spacing=self.line_spacing)
                st.paragraph_format.keep_with_next = True
                left_tw, hang_tw = _heading_geometry_twips(self.default_heading_mode, lvl, self._base_twips)
                st.paragraph_format.left_indent = Twips(left_tw)
                st.paragraph_format.first_line_indent = Twips(-hang_tw) if hang_tw else Twips(0)
                if lvl == 1:
                    st.paragraph_format.space_before = Pt(12)
                    st.paragraph_format.space_after = Pt(6)
                    if self.default_heading_mode == "bab":
                        st.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    else:
                        st.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
                else:
                    st.paragraph_format.space_before = Pt(6)
                    st.paragraph_format.space_after = Pt(0)
                    st.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
                # Tautkan style Heading 1..4 secara resmi ke daftar bertingkat (Multilevel List) Word
                insert_pPr_numPr(st._element.get_or_add_pPr(), ilvl=lvl - 1, num_id=active_num_id)

            # Selaraskan juga linked character style (Heading 1 Char..4 Char) agar Styles Gallery Word bebas biru/Calibri
            char_name = f"{st_name} Char"
            if char_name in self.doc.styles:
                cst = self.doc.styles[char_name]
                cst.font.name = self.font_name
                cst.font.size = Pt(12)
                cst.font.bold = True
                cst.font.italic = False
                cst.font.color.rgb = RGBColor.from_string("000000")
                _apply_rpr_strict(cst._element.get_or_add_rPr(), self.font_name, 12, bold=True, italic=False, color_rgb="000000")

    def _init_numbering_definitions(self):
        """Inisialisasi definisi skema penomoran multilevel dan single-level resmi Word OpenXML
        yang selaras presisi dengan lekukan awal paragraf pertama (`self._base_twips`, default 720 twips = 1,27 cm)."""
        numbering_part = self.doc.part.numbering_part
        num_elem = numbering_part._element
        fn = self.font_name
        bt = self._base_twips
        st = self._step_twips

        def _pstyle_for(mode_name: str, level: int) -> Optional[str]:
            return f"Heading{level}" if self.default_heading_mode == mode_name else None

        def make_abs(abs_id: int, multi_type: str, lvls: List[str]) -> str:
            return (
                f'<w:abstractNum {nsdecls("w")} w:abstractNumId="{abs_id}">'
                f'<w:multiLevelType w:val="{multi_type}"/>{"".join(lvls)}</w:abstractNum>'
            )

        p1_l, p1_h = _heading_geometry_twips("paper", 1, bt)
        p2_l, p2_h = _heading_geometry_twips("paper", 2, bt)
        p3_l, p3_h = _heading_geometry_twips("paper", 3, bt)
        p4_l, p4_h = _heading_geometry_twips("paper", 4, bt)

        b2_l, b2_h = _heading_geometry_twips("bab", 2, bt)
        b3_l, b3_h = _heading_geometry_twips("bab", 3, bt)
        b4_l, b4_h = _heading_geometry_twips("bab", 4, bt)

        d1_l, d1_h = _heading_geometry_twips("decimal", 1, bt)
        d2_l, d2_h = _heading_geometry_twips("decimal", 2, bt)
        d3_l, d3_h = _heading_geometry_twips("decimal", 3, bt)
        d4_l, d4_h = _heading_geometry_twips("decimal", 4, bt)

        # List di dalam paragraf: label mulai tepat di lekukan paragraf pertama (1,27 cm), teks di 1,905 cm
        list_left = bt + st
        list_hang = st

        abstracts = [
            make_abs(NUM_ID_PAPER, "multilevel", [
                _build_lvl_xml(0, "upperLetter", "%1.", fn, p1_l, p1_h, bold=True, tab_pos=p1_l, p_style=_pstyle_for("paper", 1)),
                _build_lvl_xml(1, "decimal",     "%2.", fn, p2_l, p2_h, bold=True, tab_pos=p2_l, p_style=_pstyle_for("paper", 2)),
                _build_lvl_xml(2, "lowerLetter", "%3.", fn, p3_l, p3_h, bold=True, tab_pos=p3_l, p_style=_pstyle_for("paper", 3)),
                _build_lvl_xml(3, "decimal",     "%4)", fn, p4_l, p4_h, bold=True, tab_pos=p4_l, p_style=_pstyle_for("paper", 4)),
            ]),
            make_abs(NUM_ID_BAB, "multilevel", [
                # WAJIB: lvl_jc="left" agar BAB %1 + <w:br/> tetap simetris tepat di tengah bersama judul bab
                _build_lvl_xml(0, "upperRoman",  "BAB %1", fn, 0, 0, bold=True, jc="center", suff="nothing", lvl_jc="left", p_style=_pstyle_for("bab", 1)),
                _build_lvl_xml(1, "upperLetter", "%2.",    fn, b2_l, b2_h, bold=True, tab_pos=b2_l, p_style=_pstyle_for("bab", 2)),
                _build_lvl_xml(2, "decimal",     "%3.",    fn, b3_l, b3_h, bold=True, tab_pos=b3_l, p_style=_pstyle_for("bab", 3)),
                _build_lvl_xml(3, "lowerLetter", "%4.",    fn, b4_l, b4_h, bold=True, tab_pos=b4_l, p_style=_pstyle_for("bab", 4)),
            ]),
            make_abs(NUM_ID_DECIMAL, "multilevel", [
                _build_lvl_xml(0, "decimal", "%1.",         fn, d1_l, d1_h, bold=True, tab_pos=d1_l, p_style=_pstyle_for("decimal", 1)),
                _build_lvl_xml(1, "decimal", "%1.%2",       fn, d2_l, d2_h, bold=True, tab_pos=d2_l, p_style=_pstyle_for("decimal", 2)),
                _build_lvl_xml(2, "decimal", "%1.%2.%3",    fn, d3_l, d3_h, bold=True, tab_pos=d3_l, p_style=_pstyle_for("decimal", 3)),
                _build_lvl_xml(3, "decimal", "%1.%2.%3.%4", fn, d4_l, d4_h, bold=True, tab_pos=d4_l, p_style=_pstyle_for("decimal", 4)),
            ]),
            make_abs(ABSTRACT_ID_LIST_DECIMAL, "singleLevel", [
                _build_lvl_xml(0, "decimal",     "%1.", fn, list_left, list_hang, bold=False, tab_pos=list_left),
            ]),
            make_abs(ABSTRACT_ID_LIST_LOWER_LETTER, "singleLevel", [
                _build_lvl_xml(0, "lowerLetter", "%1.", fn, list_left, list_hang, bold=False, tab_pos=list_left),
            ]),
            make_abs(ABSTRACT_ID_LIST_UPPER_LETTER, "singleLevel", [
                _build_lvl_xml(0, "upperLetter", "%1.", fn, list_left, list_hang, bold=False, tab_pos=list_left),
            ]),
            make_abs(ABSTRACT_ID_LIST_DECIMAL_PAREN, "singleLevel", [
                _build_lvl_xml(0, "decimal",     "%1)", fn, list_left, list_hang, bold=False, tab_pos=list_left),
            ]),
            make_abs(ABSTRACT_ID_LIST_BULLET, "singleLevel", [
                _build_lvl_xml(
                    0, "bullet", "&#xF0B7;", fn, list_left, list_hang, bold=False, tab_pos=list_left,
                    rfonts_override='<w:rFonts w:ascii="Symbol" w:hAnsi="Symbol" w:hint="default"/>'
                ),
            ]),
            # Penomoran otomatis kategori Daftar Pustaka (A., B., C., D. bold; teks sejajar 1,27 cm hanging indent dafpus)
            make_abs(ABSTRACT_ID_LIST_UPPER_LETTER_BOLD, "singleLevel", [
                _build_lvl_xml(0, "upperLetter", "%1.", fn, bt, bt, bold=True, tab_pos=bt),
            ]),
        ]

        nums = [
            f'<w:num {nsdecls("w")} w:numId="{nid}"><w:abstractNumId w:val="{nid}"/></w:num>'
            for nid in (NUM_ID_PAPER, NUM_ID_BAB, NUM_ID_DECIMAL)
        ]

        # ATURAN OPENXML KRITIS: Seluruh abstractNum wajib sebelum num pertama
        first_num = num_elem.find('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}num')
        for abs_xml in abstracts:
            abs_elm = parse_xml(abs_xml)
            if first_num is not None:
                first_num.addprevious(abs_elm)
            else:
                num_elem.append(abs_elm)

        for n_xml in nums:
            num_elem.append(parse_xml(n_xml))

    def _create_restart_num(self, abstract_num_id: int) -> int:
        """Membuat instance num baru di OpenXML agar nomor list baru otomatis restart dari 1."""
        num_elem = self.doc.part.numbering_part._element
        num_id = self._next_num_id
        self._next_num_id += 1
        num_xml = (
            f'<w:num {nsdecls("w")} w:numId="{num_id}">'
            f'  <w:abstractNumId w:val="{abstract_num_id}"/>'
            r'  <w:lvlOverride w:ilvl="0">'
            r'    <w:startOverride w:val="1"/>'
            r'  </w:lvlOverride>'
            r'</w:num>'
        )
        num_elem.append(parse_xml(num_xml))
        return num_id

    def add_title(self, text: str, is_cover: bool = False) -> docx.text.paragraph.Paragraph:
        """Menambahkan judul utama naskah / cover (Kapital, Tebal, Rata Tengah)."""
        p = self.doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(12 if not is_cover else 36)
        p.paragraph_format.space_after = Pt(18)
        p.paragraph_format.line_spacing = 1.15 if is_cover else self.line_spacing
        run = p.add_run(text.upper())
        set_run_font_strict(run, self.font_name, size_pt=14 if is_cover else 12, bold=True)
        return p

    def add_heading_1(self, title: str, auto_number: bool = True, style_mode: Optional[str] = None,
                      align: Optional[str] = None, size_pt: int = 12) -> docx.text.paragraph.Paragraph:
        """
        Menambahkan Heading 1 dengan Penomoran Resmi Word (Word Native Numbering)
        dan style 'Heading 1' sehingga 100% muncul di panel navigasi Word (Navigation Pane).
        - Default font: Times New Roman, 12 pt, Bold, Hitam (#000000), Spasi 1.5.
        - Mode 'paper': A. LATAR BELAKANG, B. PERMASALAHAN, dst.
        - Mode 'bab': BAB I + real Shift+Enter (<w:br/>) + PENDAHULUAN (Rata Tengah, 12 pt Bold)
        - Mode 'decimal': 1. PENDAHULUAN
        - Bagian Non-Nomor (auto_number=False atau judul DAFTAR PUSTAKA/ABSTRAK/LAMPIRAN):
          tetap memakai style 'Heading 1' satu baris rata tengah tanpa penomoran dan tanpa Shift+Enter.
        """
        mode = style_mode or self.default_heading_mode
        clean_title = clean_heading_text(title, level=1, mode=mode)

        is_unnumbered_title = clean_title.upper() in {
            "DAFTAR PUSTAKA", "REFERENCES", "ABSTRAK", "ABSTRACT",
            "KATA PENGANTAR", "DAFTAR ISI", "DAFTAR TABEL", "DAFTAR GAMBAR",
            "LAMPIRAN", "LAMPIRAN-LAMPIRAN"
        }

        if not auto_number or is_unnumbered_title:
            p = self.doc.add_paragraph(style='Heading 1')
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if (align == "center" or is_unnumbered_title) else WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.left_indent = Twips(0)
            p.paragraph_format.first_line_indent = Twips(0)
            p.paragraph_format.space_before = Pt(12)
            p.paragraph_format.space_after = Pt(6)
            p.paragraph_format.line_spacing = self.line_spacing
            p.paragraph_format.keep_with_next = True
            # Nonaktifkan warisan penomoran otomatis dari style Heading 1 khusus judul non-nomor (DAFTAR PUSTAKA, ABSTRAK, dll.)
            insert_pPr_numPr(p._p.get_or_add_pPr(), ilvl=0, num_id=0)
            run = p.add_run(clean_title.upper())
            set_run_font_strict(run, self.font_name, size_pt=size_pt, bold=True)
            return p

        p = self.doc.add_paragraph(style='Heading 1')
        p.paragraph_format.space_before = Pt(12)
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.line_spacing = self.line_spacing
        p.paragraph_format.keep_with_next = True

        left_tw, hang_tw = _heading_geometry_twips(mode, 1, self._base_twips)
        if mode == "bab":
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.left_indent = Twips(0)
            p.paragraph_format.first_line_indent = Twips(0)
            num_id = NUM_ID_BAB
        elif mode == "decimal":
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if align != "center" else WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.left_indent = Twips(left_tw)
            p.paragraph_format.first_line_indent = Twips(-hang_tw)
            num_id = NUM_ID_DECIMAL
        else:  # paper
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if align != "center" else WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.left_indent = Twips(left_tw)
            p.paragraph_format.first_line_indent = Twips(-hang_tw)
            num_id = NUM_ID_PAPER

        pPr = p._p.get_or_add_pPr()
        insert_pPr_numPr(pPr, ilvl=0, num_id=num_id)

        if mode == "bab":
            run_br = p.add_run()
            run_br.add_break()
            set_run_font_strict(run_br, self.font_name, size_pt=size_pt, bold=True)

        run = p.add_run(clean_title.upper() if mode != "decimal" else clean_title)
        set_run_font_strict(run, self.font_name, size_pt=size_pt, bold=True)
        return p

    def add_heading_2(self, title: str, auto_number: bool = True, style_mode: Optional[str] = None,
                      number_str: str = "", size_pt: int = 12) -> docx.text.paragraph.Paragraph:
        """
        Menambahkan Heading 2 dengan Penomoran Resmi Word (Word Native Numbering)
        dan style 'Heading 2' yang sejajar presisi dengan lekukan awal paragraf pertama (1,27 cm).
        - Mode 'paper': 1. dimulai di 1,27 cm, teks di 1,905 cm.
        - Mode 'bab'  : A. dimulai di 0,00 cm, teks di 1,27 cm (sejajar paragraf pertama).
        """
        mode = style_mode or self.default_heading_mode
        clean_title = clean_heading_text(title, level=2, mode=mode)
        left_tw, hang_tw = _heading_geometry_twips(mode, 2, self._base_twips)
        p = self.doc.add_paragraph(style='Heading 2')
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.left_indent = Twips(left_tw)
        p.paragraph_format.first_line_indent = Twips(-hang_tw) if hang_tw else Twips(0)
        p.paragraph_format.space_before = Pt(6)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = self.line_spacing
        p.paragraph_format.keep_with_next = True

        pPr = p._p.get_or_add_pPr()
        if auto_number:
            num_id = NUM_ID_BAB if mode == "bab" else (NUM_ID_DECIMAL if mode == "decimal" else NUM_ID_PAPER)
            insert_pPr_numPr(pPr, ilvl=1, num_id=num_id)
        else:
            insert_pPr_numPr(pPr, ilvl=0, num_id=0)
            if number_str:
                lbl = f"{number_str}. " if not number_str.endswith((".", " ")) else f"{number_str} "
                r_num = p.add_run(lbl)
                set_run_font_strict(r_num, self.font_name, size_pt=size_pt, bold=True)

        add_formatted_runs(p, clean_title, self.font_name, size_pt=size_pt, base_bold=True)
        return p

    def add_heading_3(self, title: str, auto_number: bool = True, style_mode: Optional[str] = None,
                      letter_str: str = "", size_pt: int = 12) -> docx.text.paragraph.Paragraph:
        """
        Menambahkan Heading 3 dengan Penomoran Resmi Word (Word Native Numbering)
        dan style 'Heading 3' sesuai kaskade lekukan 1,27 cm.
        """
        mode = style_mode or self.default_heading_mode
        clean_title = clean_heading_text(title, level=3, mode=mode)
        left_tw, hang_tw = _heading_geometry_twips(mode, 3, self._base_twips)
        p = self.doc.add_paragraph(style='Heading 3')
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.left_indent = Twips(left_tw)
        p.paragraph_format.first_line_indent = Twips(-hang_tw) if hang_tw else Twips(0)
        p.paragraph_format.space_before = Pt(6)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = self.line_spacing
        p.paragraph_format.keep_with_next = True

        pPr = p._p.get_or_add_pPr()
        if auto_number:
            num_id = NUM_ID_BAB if mode == "bab" else (NUM_ID_DECIMAL if mode == "decimal" else NUM_ID_PAPER)
            insert_pPr_numPr(pPr, ilvl=2, num_id=num_id)
        else:
            insert_pPr_numPr(pPr, ilvl=0, num_id=0)
            if letter_str:
                lbl = f"{letter_str}. " if not letter_str.endswith((".", " ")) else f"{letter_str} "
                r_num = p.add_run(lbl)
                set_run_font_strict(r_num, self.font_name, size_pt=size_pt, bold=True)

        add_formatted_runs(p, clean_title, self.font_name, size_pt=size_pt, base_bold=True)
        return p

    def add_heading_4(self, title: str, auto_number: bool = True, style_mode: Optional[str] = None,
                      size_pt: int = 12) -> docx.text.paragraph.Paragraph:
        """Menambahkan Heading 4 dengan Penomoran Resmi Word sesuai kaskade lekukan 1,27 cm."""
        mode = style_mode or self.default_heading_mode
        clean_title = clean_heading_text(title, level=4, mode=mode)
        left_tw, hang_tw = _heading_geometry_twips(mode, 4, self._base_twips)
        p = self.doc.add_paragraph(style='Heading 4')
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.left_indent = Twips(left_tw)
        p.paragraph_format.first_line_indent = Twips(-hang_tw) if hang_tw else Twips(0)
        p.paragraph_format.space_before = Pt(6)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = self.line_spacing
        p.paragraph_format.keep_with_next = True

        pPr = p._p.get_or_add_pPr()
        if auto_number:
            num_id = NUM_ID_BAB if mode == "bab" else (NUM_ID_DECIMAL if mode == "decimal" else NUM_ID_PAPER)
            insert_pPr_numPr(pPr, ilvl=3, num_id=num_id)
        else:
            insert_pPr_numPr(pPr, ilvl=0, num_id=0)

        add_formatted_runs(p, clean_title, self.font_name, size_pt=size_pt, base_bold=True)
        return p

    def add_body_paragraph(self, text: str, indent_first_line: bool = True) -> docx.text.paragraph.Paragraph:
        """Paragraf naskah utama: Justified (rata kanan-kiri), spasi 1.5, 0 pt spacing antar paragraf, lekukan awal alinea presisi twips (720 twips = 1,27 cm)."""
        p = self.doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.line_spacing = self.line_spacing
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        if indent_first_line:
            p.paragraph_format.first_line_indent = Twips(self._base_twips)

        add_formatted_runs(p, text, self.font_name, size_pt=12)
        return p

    def add_block_quote(self, text: str, source_str: str = "") -> docx.text.paragraph.Paragraph:
        """Kutipan langsung panjang (>4 baris): Spasi tunggal (1.0), indent kiri dan kanan sejajar 1,27 cm (720 twips), 11 pt."""
        p = self.doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.left_indent = Twips(self._base_twips)
        p.paragraph_format.right_indent = Twips(self._base_twips)
        p.paragraph_format.first_line_indent = Twips(0)
        p.paragraph_format.line_spacing = 1.0
        p.paragraph_format.space_before = Pt(6)
        p.paragraph_format.space_after = Pt(6)

        full_text = f'"{text}"' if not text.startswith('"') else text
        if source_str:
            full_text += f" ({source_str})"

        add_formatted_runs(p, full_text, self.font_name, size_pt=11, base_italic=False)
        return p

    def add_ordered_list(self, items: List[str], format_type: str = "decimal",
                         indent_cm: Optional[float] = None) -> List[docx.text.paragraph.Paragraph]:
        """
        Menambahkan butir daftar bernomor resmi Word (<w:numPr>).
        Setiap pemanggilan fungsi ini otomatis memulai daftar baru dari angka 1 (restart).
        Secara baku label butir sejajar tepat dengan lekukan awal paragraf pertama (1,27 cm)
        dan teks menggantung di 1,905 cm (720 + 360 twips).
        Pilihan format: 'decimal' (1.), 'lowerLetter' (a.), 'upperLetter' (A.), 'decimalParenthesis' (1))
        """
        abs_map = {
            "decimal": ABSTRACT_ID_LIST_DECIMAL,
            "lowerLetter": ABSTRACT_ID_LIST_LOWER_LETTER,
            "upperLetter": ABSTRACT_ID_LIST_UPPER_LETTER,
            "decimalParenthesis": ABSTRACT_ID_LIST_DECIMAL_PAREN,
        }
        abs_id = abs_map.get(format_type, ABSTRACT_ID_LIST_DECIMAL)
        num_id = self._create_restart_num(abs_id)

        left_tw = (self._base_twips + self._step_twips) if indent_cm is None else _cm_to_twips(indent_cm)
        hang_tw = self._step_twips

        paragraphs = []
        for item in items:
            p = self.doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            p.paragraph_format.left_indent = Twips(left_tw)
            p.paragraph_format.first_line_indent = Twips(-hang_tw)
            p.paragraph_format.line_spacing = self.line_spacing
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)

            pPr = p._p.get_or_add_pPr()
            insert_pPr_numPr(pPr, ilvl=0, num_id=num_id)

            clean_item = re.sub(r'^(?:\d+[\.\)]|[a-zA-Z][\.\)])\s*', '', item).strip()
            add_formatted_runs(p, clean_item, self.font_name, size_pt=12)
            paragraphs.append(p)
        return paragraphs

    def add_bullet_list(self, items: List[str], indent_cm: Optional[float] = None) -> List[docx.text.paragraph.Paragraph]:
        """Menambahkan butir daftar unnumbered bullet resmi Word sejajar lekukan awal paragraf pertama (1,27 cm)."""
        num_id = self._create_restart_num(ABSTRACT_ID_LIST_BULLET)
        left_tw = (self._base_twips + self._step_twips) if indent_cm is None else _cm_to_twips(indent_cm)
        hang_tw = self._step_twips
        paragraphs = []
        for item in items:
            p = self.doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            p.paragraph_format.left_indent = Twips(left_tw)
            p.paragraph_format.first_line_indent = Twips(-hang_tw)
            p.paragraph_format.line_spacing = self.line_spacing
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)

            pPr = p._p.get_or_add_pPr()
            insert_pPr_numPr(pPr, ilvl=0, num_id=num_id)

            clean_item = re.sub(r'^[\-\*•]\s*', '', item).strip()
            add_formatted_runs(p, clean_item, self.font_name, size_pt=12)
            paragraphs.append(p)
        return paragraphs

    def add_apa_table(self, title_num: str, title_text: str, headers: List[str], data_rows: List[List[str]],
                      note: str = "") -> docx.table.Table:
        """
        Menambahkan Tabel Akademik Standar APA (Tiga Garis Horizontal):
        - Garis 1: Atas tabel tebal
        - Garis 2: Bawah baris header
        - Garis 3: Penutup paling bawah
        - Tanpa garis vertikal sama sekali. Judul tabel diletakkan di ATAS tabel.
        """
        p_num = self.doc.add_paragraph()
        p_num.paragraph_format.space_before = Pt(12)
        p_num.paragraph_format.space_after = Pt(2)
        p_num.paragraph_format.keep_with_next = True
        r1 = p_num.add_run(f"Tabel {title_num}\n")
        set_run_font_strict(r1, self.font_name, size_pt=12, bold=True)
        r2 = p_num.add_run(title_text)
        set_run_font_strict(r2, self.font_name, size_pt=12, italic=True)

        rows = len(data_rows) + 1
        cols = len(headers)
        table = self.doc.add_table(rows=rows, cols=cols)
        table.alignment = WD_TABLE_ALIGNMENT.CENTER

        tblPr = table._tbl.tblPr
        tblBorders = parse_xml(
            f'<w:tblBorders {nsdecls("w")}>\n'
            f'  <w:top w:val="single" w:sz="12" w:space="0" w:color="000000"/>\n'
            f'  <w:left w:val="none"/>\n'
            f'  <w:bottom w:val="single" w:sz="12" w:space="0" w:color="000000"/>\n'
            f'  <w:right w:val="none"/>\n'
            f'  <w:insideH w:val="none"/>\n'
            f'  <w:insideV w:val="none"/>\n'
            f'</w:tblBorders>'
        )
        tblPr.append(tblBorders)

        hdr_row = table.rows[0]
        hdr_trPr = hdr_row._tr.get_or_add_trPr()
        hdr_trPr.append(OxmlElement('w:tblHeader'))
        hdr_trPr.append(OxmlElement('w:cantSplit'))
        hdr_cells = hdr_row.cells
        for idx, text in enumerate(headers):
            cell = hdr_cells[idx]
            cell.text = text
            cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
            cell.paragraphs[0].paragraph_format.line_spacing = 1.15
            cell.paragraphs[0].paragraph_format.space_before = Pt(4)
            cell.paragraphs[0].paragraph_format.space_after = Pt(4)
            cell.paragraphs[0].paragraph_format.keep_with_next = True
            for r in cell.paragraphs[0].runs:
                set_run_font_strict(r, self.font_name, size_pt=11, bold=True)

            tcPr = cell._tc.get_or_add_tcPr()
            tcBorders = parse_xml(
                f'<w:tcBorders {nsdecls("w")}>\n'
                f'  <w:bottom w:val="single" w:sz="8" w:space="0" w:color="000000"/>\n'
                f'</w:tcBorders>'
            )
            tcPr.append(tcBorders)

        keep_compact = len(data_rows) <= 3
        for r_idx, row_data in enumerate(data_rows):
            row_obj = table.rows[r_idx + 1]
            row_obj._tr.get_or_add_trPr().append(OxmlElement('w:cantSplit'))
            is_last_row = (r_idx == len(data_rows) - 1)
            row_cells = row_obj.cells
            for c_idx, cell_value in enumerate(row_data):
                if c_idx >= cols:
                    break
                cell = row_cells[c_idx]
                cell.text = ""
                p = cell.paragraphs[0]
                p.paragraph_format.line_spacing = 1.15
                p.paragraph_format.space_before = Pt(3)
                p.paragraph_format.space_after = Pt(3)
                if keep_compact and (not is_last_row or bool(note)):
                    p.paragraph_format.keep_with_next = True
                elif not keep_compact and r_idx == 0 and len(data_rows) > 1:
                    # Jaga agar header + baris data pertama selalu bersama dan tidak terpisah sendiri di dasar halaman
                    p.paragraph_format.keep_with_next = True
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT if c_idx == 0 else WD_ALIGN_PARAGRAPH.CENTER
                add_formatted_runs(p, str(cell_value), self.font_name, size_pt=11)

        if note:
            p_note = self.doc.add_paragraph()
            p_note.paragraph_format.space_before = Pt(4)
            p_note.paragraph_format.space_after = Pt(12)
            p_note.paragraph_format.line_spacing = 1.0
            r_note_lbl = p_note.add_run("Sumber: ")
            set_run_font_strict(r_note_lbl, self.font_name, size_pt=10, italic=True)
            add_formatted_runs(p_note, note, self.font_name, size_pt=10)

        return table

    def add_equation(self, formula_text: str, eq_num: Optional[str] = None) -> docx.text.paragraph.Paragraph:
        """Menambahkan Persamaan Matematika Ilmiah (LaTeX / Linear Math)."""
        p = self.doc.add_paragraph()
        p.paragraph_format.space_before = Pt(6)
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.line_spacing = 1.15

        marker = f"{{{{EQ: {formula_text.strip()}}}}}"
        if eq_num:
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.left_indent = Cm(2.0)
            run = p.add_run(f"{marker}\t\t({eq_num})")
        else:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = p.add_run(marker)
        set_run_font_strict(run, self.font_name, size_pt=12)
        return p

    def add_figure_placeholder(self, fig_num: str, fig_title: str, source_str: str = ""):
        """Keterangan Gambar diletakkan di BAWAH gambar."""
        p_box = self.doc.add_paragraph()
        p_box.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_box.paragraph_format.space_before = Pt(12)
        p_box.paragraph_format.space_after = Pt(4)
        run_box = p_box.add_run("[Ilustrasi / Bagan / Gambar]")
        set_run_font_strict(run_box, self.font_name, size_pt=11, italic=True)

        p_caption = self.doc.add_paragraph()
        p_caption.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_caption.paragraph_format.space_before = Pt(2)
        p_caption.paragraph_format.space_after = Pt(12)
        p_caption.paragraph_format.line_spacing = 1.15

        r1 = p_caption.add_run(f"Gambar {fig_num}. ")
        set_run_font_strict(r1, self.font_name, size_pt=11, bold=True)
        r2 = p_caption.add_run(fig_title)
        set_run_font_strict(r2, self.font_name, size_pt=11)

        if source_str:
            r3 = p_caption.add_run(f" (Sumber: {source_str})")
            set_run_font_strict(r3, self.font_name, size_pt=10, italic=True)

    def add_figure_image(self, image_path: str, fig_num: str, fig_title: str,
                         source_str: str = "", width_cm: float = 13.0):
        """Menyisipkan gambar nyata (PNG/JPG) dengan caption resmi di bawah gambar."""
        p_img = self.doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.space_before = Pt(12)
        p_img.paragraph_format.space_after = Pt(4)
        p_img.paragraph_format.keep_with_next = True
        run_img = p_img.add_run()
        run_img.add_picture(str(image_path), width=Cm(width_cm))

        p_caption = self.doc.add_paragraph()
        p_caption.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_caption.paragraph_format.space_before = Pt(2)
        p_caption.paragraph_format.space_after = Pt(12)
        p_caption.paragraph_format.line_spacing = 1.15

        r1 = p_caption.add_run(f"Gambar {fig_num}. ")
        set_run_font_strict(r1, self.font_name, size_pt=11, bold=True)
        add_formatted_runs(p_caption, fig_title, self.font_name, size_pt=11)

        if source_str:
            r3 = p_caption.add_run(f" (Sumber: {source_str})")
            set_run_font_strict(r3, self.font_name, size_pt=10, italic=True)

    def add_cover_page(self, title: str, doc_type: str = "MAKALAH", course: str = "",
                       lecturer: Union[str, List[str]] = "", authors: Optional[List[Tuple[str, str]]] = None,
                       institution: str = "", faculty: str = "", year: Optional[str] = None,
                       logo_path: Optional[str] = None, add_page_break: bool = True,
                       cover_style: str = "default", purpose: str = "",
                       class_name: str = "", program: str = "") -> None:
        """Menambahkan halaman sampul (cover) akademik standar atau format khusus kampus (mis. 'undip')."""
        yr = year or str(datetime.now().year)
        eff_style = (cover_style or "default").strip().lower()
        if eff_style == "default" and self.preset_id == "undip-skripsi":
            eff_style = "undip"

        # Normalisasi daftar dosen pengampu (mendukung list YAML, pemisah ';', atau string tunggal)
        lecturers_list: List[str] = []
        if isinstance(lecturer, list):
            lecturers_list = [str(x).strip() for x in lecturer if str(x).strip()]
        elif isinstance(lecturer, str) and lecturer.strip():
            lecturers_list = [x.strip() for x in lecturer.split(";") if x.strip()]

        # Resolusi logo bawaan kampus jika belum ditentukan manual
        resolved_logo = logo_path
        res_dir = Path(__file__).resolve().parent.parent / "resources"
        if not resolved_logo or not Path(resolved_logo).exists():
            if eff_style == "undip":
                bundled_undip = res_dir / "logo_undip.png"
                if bundled_undip.exists():
                    resolved_logo = str(bundled_undip)
            elif self.preset_id and "-" in self.preset_id:
                campus_code = self.preset_id.split("-", 1)[0].lower()
                bundled_campus = res_dir / f"logo_{campus_code}.png"
                if bundled_campus.exists():
                    resolved_logo = str(bundled_campus)

        if eff_style == "undip":
            # Format sampul resmi Universitas Diponegoro (Times New Roman 12 pt hitam seragam).
            # Setiap blok logis digabung dalam satu paragraf (<w:br/>) + <w:vAlign w:val="both"/> pada section sampul
            # agar Judul selalu menempel margin atas dan Blok Institusi (Program Studi s.d. Tahun) selalu menempel
            # tepat di paling bawah halaman sampul tanpa ruang kosong berlebih di bawah tahun.
            p_top = self.doc.add_paragraph()
            p_top.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p_top.paragraph_format.line_spacing = 1.5
            p_top.paragraph_format.space_before = Pt(0)
            p_top.paragraph_format.space_after = Pt(0)
            r_t = p_top.add_run(title.upper())
            set_run_font_strict(r_t, self.font_name, size_pt=12, bold=True)

            eff_purpose = purpose.strip() if purpose else (
                f"Disusun untuk memenuhi Tugas Mata Kuliah {course}" if course else (doc_type or "")
            )
            if eff_purpose:
                r_t.add_break()
                r_p = p_top.add_run(eff_purpose)
                set_run_font_strict(r_p, self.font_name, size_pt=12, bold=False)

            if resolved_logo and Path(resolved_logo).exists():
                p_logo = self.doc.add_paragraph()
                p_logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p_logo.paragraph_format.line_spacing = 1.0
                p_logo.paragraph_format.space_before = Pt(0)
                p_logo.paragraph_format.space_after = Pt(0)
                p_logo.add_run().add_picture(str(resolved_logo), height=Cm(7.4))

            if lecturers_list:
                p_lect = self.doc.add_paragraph()
                p_lect.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p_lect.paragraph_format.line_spacing = 1.5
                p_lect.paragraph_format.space_before = Pt(0)
                p_lect.paragraph_format.space_after = Pt(0)
                r_dl = p_lect.add_run("Dosen Pengampu :")
                set_run_font_strict(r_dl, self.font_name, size_pt=12, bold=False)
                r_dl.add_break()
                r_dv = p_lect.add_run("\n".join(lecturers_list))
                set_run_font_strict(r_dv, self.font_name, size_pt=12, bold=True)

            if authors:
                p_auth = self.doc.add_paragraph()
                p_auth.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p_auth.paragraph_format.line_spacing = 1.5
                p_auth.paragraph_format.space_before = Pt(0)
                p_auth.paragraph_format.space_after = Pt(0)
                r_al = p_auth.add_run("Disusun Oleh :")
                set_run_font_strict(r_al, self.font_name, size_pt=12, bold=False)
                r_al.add_break()
                if len(authors) == 1:
                    nama, nim = authors[0]
                    auth_text = f"{nama}\n{nim}" if nim else nama
                else:
                    auth_text = "\n".join(f"{nama} ({nim})" if nim else nama for nama, nim in authors)
                r_av = p_auth.add_run(auth_text)
                set_run_font_strict(r_av, self.font_name, size_pt=12, bold=False)

            bottom_lines: List[str] = []
            if class_name:
                bottom_lines.append(class_name.strip().upper())
            if program:
                bottom_lines.append(program.strip().upper())
            if faculty:
                if not program and "," in faculty:
                    bottom_lines.extend(part.strip().upper() for part in faculty.split(",") if part.strip())
                else:
                    bottom_lines.append(faculty.strip().upper())
            if institution:
                bottom_lines.append(institution.strip().upper())
            if yr:
                bottom_lines.append(str(yr).strip().upper())

            if bottom_lines:
                p_inst = self.doc.add_paragraph()
                p_inst.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p_inst.paragraph_format.line_spacing = 1.5
                p_inst.paragraph_format.space_before = Pt(0)
                p_inst.paragraph_format.space_after = Pt(0)
                r_i = p_inst.add_run("\n".join(bottom_lines))
                set_run_font_strict(r_i, self.font_name, size_pt=12, bold=True)

            self._set_section_valign(self.doc.sections[-1], "both")
            if add_page_break:
                self.add_section_break_arabic_numbering(page_num_style=self.page_num_style, start=1)
            return

        # Format sampul akademik standar (default) — blok institusi bawah selalu menempel margin bawah
        p_top = self.doc.add_paragraph()
        p_top.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_top.paragraph_format.line_spacing = 1.5
        p_top.paragraph_format.space_before = Pt(0)
        p_top.paragraph_format.space_after = Pt(0)
        r_t = p_top.add_run(title.upper())
        set_run_font_strict(r_t, self.font_name, size_pt=14, bold=True)
        if doc_type:
            r_t.add_break()
            r_sub = p_top.add_run(doc_type.upper())
            set_run_font_strict(r_sub, self.font_name, size_pt=12, bold=True)

        if course or lecturers_list:
            p_meta = self.doc.add_paragraph()
            p_meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p_meta.paragraph_format.space_before = Pt(0)
            p_meta.paragraph_format.space_after = Pt(0)
            p_meta.paragraph_format.line_spacing = 1.5
            lines_m = []
            if course:
                lines_m.append(f"Mata Kuliah: {course}")
            if lecturers_list:
                lines_m.append(f"Dosen Pengampu: {', '.join(lecturers_list)}")
            r = p_meta.add_run("\n".join(lines_m))
            set_run_font_strict(r, self.font_name, size_pt=12)

        if resolved_logo and Path(resolved_logo).exists():
            p_logo = self.doc.add_paragraph()
            p_logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p_logo.paragraph_format.line_spacing = 1.0
            p_logo.paragraph_format.space_before = Pt(0)
            p_logo.paragraph_format.space_after = Pt(0)
            p_logo.add_run().add_picture(str(resolved_logo), width=Cm(4.5))

        if authors:
            p_auth = self.doc.add_paragraph()
            p_auth.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p_auth.paragraph_format.space_before = Pt(0)
            p_auth.paragraph_format.space_after = Pt(0)
            p_auth.paragraph_format.line_spacing = 1.5
            r_lbl = p_auth.add_run("Disusun Oleh:")
            set_run_font_strict(r_lbl, self.font_name, size_pt=12, bold=True)
            r_lbl.add_break()
            auth_lines = [f"{nama} ({nim})" if nim else nama for nama, nim in authors]
            r_a = p_auth.add_run("\n".join(auth_lines))
            set_run_font_strict(r_a, self.font_name, size_pt=12)

        inst_lines = [x.upper() for x in [class_name, program, faculty, institution, yr] if x]
        if inst_lines:
            p_inst = self.doc.add_paragraph()
            p_inst.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p_inst.paragraph_format.space_before = Pt(0)
            p_inst.paragraph_format.space_after = Pt(0)
            p_inst.paragraph_format.line_spacing = 1.5
            r_i = p_inst.add_run("\n".join(inst_lines))
            set_run_font_strict(r_i, self.font_name, size_pt=12, bold=True)

        self._set_section_valign(self.doc.sections[-1], "both")
        if add_page_break:
            self.add_section_break_arabic_numbering(page_num_style=self.page_num_style, start=1)

    def set_section_page_number_format(self, section, fmt: str = "decimal", start: Optional[int] = 1):
        """Mengatur format nomor halaman section ('lowerRoman' untuk i, ii, iii; 'decimal' untuk 1, 2, 3)."""
        sectPr = section._sectPr
        existing = sectPr.find(qn('w:pgNumType'))
        if existing is not None:
            sectPr.remove(existing)
        start_attr = f' w:start="{start}"' if start is not None else ''
        pgNumType = parse_xml(f'<w:pgNumType {nsdecls("w")} w:fmt="{fmt}"{start_attr}/>')
        sectPr.append(pgNumType)

    def _clear_header_footer(self, hf) -> None:
        """Mengosongkan paragraf header atau footer secara bersih."""
        for p in list(hf.paragraphs):
            p._element.getparent().remove(p._element)
        hf.add_paragraph()

    def _set_page_number_in_hf(self, hf, alignment: str = "right") -> None:
        """Menyisipkan field resmi Word PAGE ke header/footer tertentu."""
        if not hf.paragraphs:
            hf.add_paragraph()
        p_hf = hf.paragraphs[0]
        if alignment == "center":
            p_hf.alignment = WD_ALIGN_PARAGRAPH.CENTER
        elif alignment == "left":
            p_hf.alignment = WD_ALIGN_PARAGRAPH.LEFT
        else:
            p_hf.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        p_hf.text = ""
        fld = parse_xml(
            f'<w:fldSimple {nsdecls("w")} w:instr="PAGE">\n'
            f'  <w:r><w:rPr>'
            f'    <w:rFonts w:ascii="{self.font_name}" w:hAnsi="{self.font_name}" w:cs="{self.font_name}" w:eastAsia="{self.font_name}"/>'
            f'    <w:sz w:val="24"/><w:szCs w:val="24"/><w:color w:val="000000"/>'
            f'  </w:rPr><w:t>1</w:t></w:r>'
            f'</w:fldSimple>'
        )
        p_hf._p.append(fld)

    def apply_page_numbering(self, section, style: str = "bottom-center",
                             fmt: str = "decimal", start: Optional[int] = 1,
                             suppress_first_page: bool = False) -> None:
        """
        Mengatur penomoran halaman pada suatu section:
        - bottom-right : footer kanan bawah
        - bottom-center: footer tengah bawah
        - top-right    : header kanan atas
        - academic-bab : halaman pertama section di tengah bawah, halaman lanjutan di kanan atas
        """
        self.set_section_page_number_format(section, fmt=fmt, start=start)
        section.header.is_linked_to_previous = False
        section.footer.is_linked_to_previous = False
        section.first_page_header.is_linked_to_previous = False
        section.first_page_footer.is_linked_to_previous = False

        self._clear_header_footer(section.header)
        self._clear_header_footer(section.footer)
        self._clear_header_footer(section.first_page_header)
        self._clear_header_footer(section.first_page_footer)

        if suppress_first_page:
            # Halaman pertama (misal Cover) bebas nomor; halaman lanjutan section (misal Daftar Isi) di tengah bawah
            section.different_first_page_header_footer = True
            self._set_page_number_in_hf(section.footer, alignment="center")
            return

        if style == "academic-bab":
            section.different_first_page_header_footer = True
            self._set_page_number_in_hf(section.first_page_footer, alignment="center")
            self._set_page_number_in_hf(section.header, alignment="right")
        elif style == "bottom-center":
            section.different_first_page_header_footer = False
            self._set_page_number_in_hf(section.footer, alignment="center")
        elif style == "top-right":
            section.different_first_page_header_footer = False
            self._set_page_number_in_hf(section.header, alignment="right")
        else:  # bottom-right
            section.different_first_page_header_footer = False
            self._set_page_number_in_hf(section.footer, alignment="right")

    def _set_section_valign(self, section, val: str = "top") -> None:
        """Mengatur perataan vertikal halaman section (<w:vAlign w:val='top|center|both|bottom'/>) sesuai skema OOXML CT_SectPr."""
        sectPr = section._sectPr
        existing = sectPr.find(qn('w:vAlign'))
        if existing is not None:
            sectPr.remove(existing)
        valign_el = parse_xml(f'<w:vAlign {nsdecls("w")} w:val="{val}"/>')
        # Urutan skema CT_SectPr: vAlign berada sebelum titlePg, textDirection, bidi, rtlGutter, docGrid, printerSettings, sectPrChange
        following_tags = {
            qn('w:noEndnote'), qn('w:titlePg'), qn('w:textDirection'),
            qn('w:bidi'), qn('w:rtlGutter'), qn('w:docGrid'),
            qn('w:printerSettings'), qn('w:sectPrChange'),
        }
        inserted = False
        for idx, child in enumerate(list(sectPr)):
            if child.tag in following_tags:
                sectPr.insert(idx, valign_el)
                inserted = True
                break
        if not inserted:
            sectPr.append(valign_el)

    def _add_new_section_next_page(self):
        """Menambahkan Section Break (Next Page) dengan margin preset; bila section sebelumnya memakai vAlign='both'
        (halaman sampul), <w:sectPr> digabungkan langsung ke paragraf terakhir sampul agar blok institusi
        menempel tepat di margin bawah tanpa tergeser oleh paragraf pemisah kosong."""
        prev_is_both = False
        if self.doc.sections:
            prev_va = self.doc.sections[-1]._sectPr.find(qn('w:vAlign'))
            if prev_va is not None and prev_va.attrib.get(qn('w:val')) == "both":
                prev_is_both = True

        new_sec = self.doc.add_section(WD_SECTION.NEW_PAGE)
        if len(self.doc.paragraphs) >= 2 and prev_is_both:
            p_brk = self.doc.paragraphs[-1]
            p_prev = self.doc.paragraphs[-2]
            pPr_brk = p_brk._p.find(qn('w:pPr'))
            sectPr_brk = pPr_brk.find(qn('w:sectPr')) if pPr_brk is not None else None
            if sectPr_brk is not None and not p_brk.text.strip():
                pPr_prev = p_prev._p.get_or_add_pPr()
                old_sp = pPr_prev.find(qn('w:sectPr'))
                if old_sp is not None:
                    pPr_prev.remove(old_sp)
                pPr_prev.append(sectPr_brk)
                p_brk._p.getparent().remove(p_brk._p)
        elif self.doc.paragraphs:
            p_brk = self.doc.paragraphs[-1]
            pPr = p_brk._p.find(qn('w:pPr'))
            if pPr is not None and pPr.find(qn('w:sectPr')) is not None and not p_brk.text:
                p_brk.paragraph_format.space_before = Pt(0)
                p_brk.paragraph_format.space_after = Pt(0)
                p_brk.paragraph_format.line_spacing = 1.0

        # Pastikan section isi setelah sampul selalu kembali rata atas ('top'), tidak mewarisi 'both'
        self._set_section_valign(new_sec, "top")
        top_cm, bottom_cm, left_cm, right_cm = self.preset_cfg["margins"]
        new_sec.page_width = Cm(21.0)
        new_sec.page_height = Cm(29.7)
        new_sec.top_margin = Cm(top_cm)
        new_sec.bottom_margin = Cm(bottom_cm)
        new_sec.left_margin = Cm(left_cm)
        new_sec.right_margin = Cm(right_cm)
        new_sec.header_distance = Cm(2.0)
        new_sec.footer_distance = Cm(2.0)
        return new_sec

    def add_section_break_roman_numbering(self, start: int = 1):
        """Menambahkan Section Break (Next Page) untuk bagian awal (Daftar Isi, dsb.) dengan angka Romawi kecil mulai `i`."""
        new_sec = self._add_new_section_next_page()
        self.apply_page_numbering(new_sec, style="bottom-center", fmt="lowerRoman", start=start, suppress_first_page=False)
        return new_sec

    def add_section_break_arabic_numbering(self, alignment: str = "right",
                                           page_num_style: Optional[str] = None,
                                           start: Optional[int] = 1):
        """Menambahkan Section Break (Next Page) dengan penomoran angka Arab (reset ke `start`, atau lanjut bila `start=None`)."""
        new_sec = self._add_new_section_next_page()
        eff_style = page_num_style or ("bottom-center" if alignment == "center" else self.page_num_style)
        self.apply_page_numbering(new_sec, style=eff_style, fmt="decimal", start=start, suppress_first_page=False)
        return new_sec

    def add_toc_field(self, title: str = "DAFTAR ISI") -> None:
        """Menyisipkan heading Daftar Isi dan field otomatis Word TOC (diperbarui saat dibuka/ekspor COM)."""
        self.add_heading_1(title, auto_number=False, align="center")
        p = self.doc.add_paragraph()
        p.paragraph_format.line_spacing = self.line_spacing
        fld = parse_xml(
            f'<w:fldSimple {nsdecls("w")} w:instr=\'TOC \\o "1-3" \\h \\z \\u\'>'
            f'  <w:r><w:rPr><w:rFonts w:ascii="{self.font_name}" w:hAnsi="{self.font_name}" w:cs="{self.font_name}" w:eastAsia="{self.font_name}"/>'
            f'  <w:sz w:val="24"/><w:szCs w:val="24"/><w:color w:val="000000"/></w:rPr>'
            f'  <w:t>Klik kanan lalu pilih Update Field untuk memperbarui Daftar Isi.</w:t></w:r>'
            f'</w:fldSimple>'
        )
        p._p.append(fld)

    def add_bibliography_subheading(self, title: str, num_id: Optional[int] = None,
                                    size_pt: int = 12) -> Tuple[docx.text.paragraph.Paragraph, int]:
        """
        Sub-kategori Daftar Pustaka (mis. A. Buku dan Monograf, B. Artikel Jurnal Ilmiah, C. Peraturan Perundang-undangan)
        menggunakan style asli 'Heading 2' dan penomoran otomatis resmi Word (upperLetter A., B., C., D.)
        dengan teks sejajar 1,27 cm (720 twips) mengikuti hanging indent entri daftar pustaka.
        """
        if num_id is None:
            num_id = self._create_restart_num(ABSTRACT_ID_LIST_UPPER_LETTER_BOLD)
        clean_title = clean_heading_text(title, level=1, mode="paper")
        p = self.doc.add_paragraph(style='Heading 2')
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.left_indent = Twips(self._base_twips)
        p.paragraph_format.first_line_indent = Twips(-self._base_twips)
        p.paragraph_format.line_spacing = 1.0
        p.paragraph_format.space_before = Pt(4)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.keep_with_next = True

        insert_pPr_numPr(p._p.get_or_add_pPr(), ilvl=0, num_id=num_id)
        add_formatted_runs(p, clean_title, self.font_name, size_pt=size_pt, base_bold=True)
        return p, num_id

    def add_bibliography_entry(self, text: str) -> docx.text.paragraph.Paragraph:
        """Entri Daftar Pustaka: Hanging indent presisi 1,27 cm (720 twips), spasi tunggal, spasi setelah 4 pt, mendukung *italic*."""
        p = self.doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.left_indent = Twips(self._base_twips)
        p.paragraph_format.first_line_indent = Twips(-self._base_twips)
        p.paragraph_format.line_spacing = 1.0
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(4)

        add_formatted_runs(p, text, self.font_name, size_pt=12)
        return p

    def add_page_number_to_footer(self, alignment: str = "right"):
        """Kompatibilitas API lama: menyetel nomor halaman pada semua section."""
        style = "bottom-center" if alignment == "center" else "bottom-right"
        for section in self.doc.sections:
            self.apply_page_numbering(section, style=style)

    def save(self, filepath: str) -> str:
        """Menyimpan dokumen Word."""
        p = Path(filepath)
        p.parent.mkdir(parents=True, exist_ok=True)
        self.doc.save(str(p))
        return str(p)


def parse_markdown_frontmatter(md_text: str) -> Tuple[Dict[str, Any], str]:
    """Mem-parse YAML frontmatter di awal berkas Markdown (pure stdlib) dan mengembalikan (meta, body_md)."""
    m = re.match(r'^\ufeff?---\r?\n(.*?)\r?\n---\r?\n([\s\S]*)$', md_text, re.DOTALL)
    if not m:
        return {}, md_text

    raw_yaml, body = m.group(1), m.group(2)
    meta: Dict[str, Any] = {}
    current_list_key: Optional[str] = None

    def _coerce(val: str) -> Any:
        v = val.strip()
        if (v.startswith('"') and v.endswith('"')) or (v.startswith("'") and v.endswith("'")):
            return v[1:-1]
        if v.lower() in ("true", "ya", "yes"):
            return True
        if v.lower() in ("false", "tidak", "no"):
            return False
        return v

    for line in raw_yaml.splitlines():
        if not line.strip() or line.strip().startswith("#"):
            continue
        m_item = re.match(r'^\s+-\s+(.+)$', line)
        if m_item and current_list_key is not None:
            meta.setdefault(current_list_key, [])
            if isinstance(meta[current_list_key], list):
                meta[current_list_key].append(_coerce(m_item.group(1)))
            continue
        m_kv = re.match(r'^([A-Za-z0-9_]+)\s*:\s*(.*)$', line)
        if m_kv:
            k, v = m_kv.group(1).strip(), m_kv.group(2).strip()
            if not v:
                meta[k] = []
                current_list_key = k
            else:
                meta[k] = _coerce(v)
                current_list_key = None
    return meta, body


def _expand_markdown_footnotes(md_text: str) -> str:
    """Mengonversi sintaks footnote standar Markdown [^1] dan [^1]: isi menjadi penanda {{FN: isi}}."""
    defs: Dict[str, str] = {}
    body_lines: List[str] = []
    lines = md_text.splitlines()
    idx = 0
    while idx < len(lines):
        m_def = re.match(r'^\[\^([^\]]+)\]:\s*(.+)$', lines[idx].strip())
        if m_def:
            key = m_def.group(1).strip()
            chunks = [m_def.group(2).strip()]
            idx += 1
            while idx < len(lines) and (lines[idx].startswith("    ") or lines[idx].startswith("\t")):
                chunks.append(lines[idx].strip())
                idx += 1
            defs[key] = " ".join(chunks)
        else:
            body_lines.append(lines[idx])
            idx += 1

    joined = "\n".join(body_lines)
    if not defs:
        return joined
    return re.sub(
        r'\[\^([^\]]+)\]',
        lambda m: f"{{{{FN:{defs[m.group(1).strip()]}}}}}" if m.group(1).strip() in defs else m.group(0),
        joined,
    )


def _parse_authors_meta(raw_authors: Any) -> List[Tuple[str, str]]:
    """Menormalisasi daftar penulis frontmatter ('Nama | NIM' atau 'Nama') menjadi list tuple (nama, nim)."""
    if not raw_authors:
        return []
    if isinstance(raw_authors, str):
        raw_authors = [x.strip() for x in raw_authors.split(",") if x.strip()]
    result: List[Tuple[str, str]] = []
    for item in raw_authors:
        s = str(item).strip()
        if "|" in s:
            nama, nim = s.split("|", 1)
            result.append((nama.strip(), nim.strip()))
        else:
            result.append((s, ""))
    return result


def build_from_markdown(md_file_or_text: Union[str, Path], output_docx: str,
                        mode: Optional[str] = None, title: Optional[str] = None,
                        preset: Optional[str] = None, cover: Optional[bool] = None,
                        toc: Optional[bool] = None, chapter_page_break: Optional[bool] = None,
                        page_num_style: Optional[str] = None) -> str:
    """
    Mengompilasi naskah Markdown menjadi dokumen Word (.docx) berstandar akademik baku
    dengan dukungan YAML frontmatter (cover, toc, chapter_page_break, page_num_style, preset, mode),
    penomoran heading 1-4 & list otomatis, inline formatting (*italic*, **bold**),
    footnote [^1] dan {{FN:...}}, tabel APA bernomor otomatis, persamaan $$...$$, dan gambar.
    """
    p_in = Path(md_file_or_text)
    base_dir = p_in.parent if (p_in.exists() and p_in.is_file()) else Path.cwd()
    if p_in.exists() and p_in.is_file():
        raw_text = p_in.read_text(encoding="utf-8")
    else:
        raw_text = str(md_file_or_text)

    meta, body_md = parse_markdown_frontmatter(raw_text)
    body_md = _expand_markdown_footnotes(body_md)
    profile = load_user_campus_profile()

    eff_mode = mode or str(meta.get("mode", "paper"))
    default_preset = str(profile.get("campus_preset") or "skripsi-4433")
    eff_preset = preset or str(meta.get("preset", default_preset))
    eff_title = title or (str(meta["title"]) if meta.get("title") else None)
    eff_cover = bool(meta.get("cover", False)) if cover is None else cover
    eff_toc = bool(meta.get("toc", False)) if toc is None else toc
    eff_chap_pb = bool(meta.get("chapter_page_break", False)) if chapter_page_break is None else chapter_page_break
    default_page_style = "academic-bab" if eff_mode == "bab" else "bottom-center"
    eff_page_style = page_num_style or str(meta.get("page_num_style", default_page_style))

    doc = AcademicDocument(
        default_heading_mode=eff_mode,
        preset=eff_preset,
        page_num_style=eff_page_style,
    )

    if eff_cover or eff_toc:
        front_sec = doc.doc.sections[0]
        if eff_cover:
            # Section 0 khusus Cover: bebas nomor halaman sama sekali
            doc.apply_page_numbering(
                front_sec,
                style="bottom-center",
                fmt="lowerRoman",
                start=1,
                suppress_first_page=True,
            )
            logo_val = meta.get("logo") or profile.get("logo")
            logo_full = None
            if logo_val:
                lp = Path(str(logo_val)).expanduser()
                logo_full = str(lp if lp.is_absolute() else (base_dir / lp))
            raw_lect = meta.get("lecturers", meta.get("lecturer", ""))
            default_cover_style = str(profile.get("cover_style") or "default")
            doc.add_cover_page(
                title=eff_title or "JUDUL KARYA ILMIAH",
                doc_type=str(meta.get("doc_type", "MAKALAH")),
                course=str(meta.get("course", "")),
                lecturer=raw_lect if isinstance(raw_lect, list) else str(raw_lect),
                authors=_parse_authors_meta(meta.get("authors")),
                institution=str(meta.get("institution") or profile.get("institution", "")),
                faculty=str(meta.get("faculty") or profile.get("faculty", "")),
                year=str(meta["year"]) if meta.get("year") else None,
                logo_path=logo_full,
                add_page_break=False,
                cover_style=str(meta.get("cover_style", default_cover_style)),
                purpose=str(meta.get("purpose", "")),
                class_name=str(meta.get("class_name", meta.get("kelas", ""))),
                program=str(meta.get("program", meta.get("prodi") or profile.get("program", ""))),
            )
            if eff_toc:
                # Section Break setelah Cover -> bagian awal (Daftar Isi, dsb.) mulai Romawi kecil 'i'
                doc.add_section_break_roman_numbering(start=1)
                doc.add_toc_field("DAFTAR ISI")
        elif eff_toc:
            doc.apply_page_numbering(
                front_sec,
                style="bottom-center",
                fmt="lowerRoman",
                start=1,
                suppress_first_page=False,
            )
            doc.add_toc_field("DAFTAR ISI")

        # Section Break -> mulai halaman isi utama (BAB I) dengan angka Arab 1
        doc.add_section_break_arabic_numbering(page_num_style=eff_page_style, start=1)
        if not eff_cover and eff_title:
            doc.add_title(eff_title)
    elif eff_title:
        doc.add_title(eff_title)

    lines = body_md.splitlines()
    in_bibliography = False
    bib_sub_num_id: Optional[int] = None
    in_table = False
    in_math_block = False
    first_main_h1_seen = False
    math_buffer: List[str] = []
    table_headers: List[str] = []
    table_rows: List[List[str]] = []
    pending_table_caption: Optional[Tuple[str, str]] = None
    table_counter = 0
    figure_counter = 0
    list_buffer: List[str] = []
    list_type = "decimal"
    bullet_buffer: List[str] = []

    def flush_ordered_list():
        nonlocal list_buffer
        if list_buffer:
            doc.add_ordered_list(list_buffer, format_type=list_type)
            list_buffer = []

    def flush_bullet_list():
        nonlocal bullet_buffer
        if bullet_buffer:
            doc.add_bullet_list(bullet_buffer)
            bullet_buffer = []

    def flush_all_lists():
        flush_ordered_list()
        flush_bullet_list()

    def flush_table(note_str: str = ""):
        nonlocal in_table, table_headers, table_rows, pending_table_caption, table_counter
        if in_table and table_headers:
            table_counter += 1
            if pending_table_caption:
                t_num, t_title = pending_table_caption
            else:
                t_num, t_title = str(table_counter), f"Data Penelitian {table_counter}"
            doc.add_apa_table(title_num=t_num, title_text=t_title, headers=table_headers,
                              data_rows=table_rows, note=note_str)
            table_headers = []
            table_rows = []
            pending_table_caption = None
            in_table = False

    i = 0
    while i < len(lines):
        s = lines[i].strip()
        i += 1

        # Blok persamaan multi-baris $$ ... $$
        if in_math_block:
            if s.endswith("$$"):
                tail = s[:-2].strip()
                if tail:
                    math_buffer.append(tail)
                doc.add_equation(" ".join(math_buffer))
                math_buffer = []
                in_math_block = False
            else:
                math_buffer.append(s)
            continue

        if s.startswith("$$"):
            flush_all_lists()
            flush_table()
            if s.endswith("$$") and len(s) > 4:
                doc.add_equation(s[2:-2].strip())
            else:
                in_math_block = True
                rest = s[2:].strip()
                if rest:
                    math_buffer.append(rest)
            continue

        if not s:
            flush_all_lists()
            if in_table:
                # Intip baris berikut untuk Sumber tabel sebelum flush
                next_note = ""
                if i < len(lines):
                    m_src = re.match(r'^(?:\*?Sumber\*?\s*:\s*)(.+)$', lines[i].strip(), re.I)
                    if m_src:
                        next_note = m_src.group(1).strip().strip("*")
                        i += 1
                flush_table(note_str=next_note)
            continue

        # Deteksi baris sumber tepat setelah tabel tanpa baris kosong
        if in_table and not (s.startswith("|") and s.endswith("|")):
            m_src = re.match(r'^(?:\*?Sumber\*?\s*:\s*)(.+)$', s, re.I)
            if m_src:
                flush_table(note_str=m_src.group(1).strip().strip("*"))
                continue
            else:
                flush_table()

        # Tabel Markdown
        if s.startswith("|") and s.endswith("|"):
            flush_all_lists()
            parts = [c.strip() for c in s[1:-1].split("|")]
            if all(re.match(r'^:?-+:?$', p) for p in parts):
                continue
            if not in_table:
                table_headers = parts
                in_table = True
            else:
                table_rows.append(parts)
            continue

        # Deteksi judul tabel di atas tabel Markdown (mendukung 0 atau 1 baris kosong sebelum baris '|...|')
        m_tcap = re.match(r'^(?:\*{1,2})?Tabel\s+([\d.]+)\s*[:.\-]?\s*(.+?)(?:\*{1,2})?$', s, re.I)
        if m_tcap:
            next_tbl_idx = i
            while next_tbl_idx < len(lines) and not lines[next_tbl_idx].strip():
                next_tbl_idx += 1
            if next_tbl_idx < len(lines) and lines[next_tbl_idx].strip().startswith("|"):
                flush_all_lists()
                pending_table_caption = (m_tcap.group(1).strip(), m_tcap.group(2).strip())
                continue

        # Gambar Markdown: ![Caption](path/to/image.png)
        m_img = re.match(r'^!\[(.*?)\]\((.+?)\)$', s)
        if m_img:
            flush_all_lists()
            figure_counter += 1
            fig_caption = m_img.group(1).strip() or f"Ilustrasi {figure_counter}"
            img_ref = Path(m_img.group(2).strip())
            img_full = img_ref if img_ref.is_absolute() else (base_dir / img_ref)
            if img_full.exists() and img_full.is_file():
                doc.add_figure_image(str(img_full), str(figure_counter), fig_caption)
            else:
                doc.add_figure_placeholder(str(figure_counter), fig_caption)
            continue

        # Deteksi Butir List
        m_dec = re.match(r'^\d+[\.\)]\s+(.+)$', s)
        m_let = re.match(r'^[a-z][\.\)]\s+(.+)$', s)
        m_bul = re.match(r'^[\-\*•]\s+(.+)$', s)
        if m_dec:
            flush_bullet_list()
            if list_buffer and list_type != "decimal":
                flush_ordered_list()
            list_type = "decimal"
            list_buffer.append(m_dec.group(1))
            continue
        elif m_let:
            flush_bullet_list()
            if list_buffer and list_type != "lowerLetter":
                flush_ordered_list()
            list_type = "lowerLetter"
            list_buffer.append(m_let.group(1))
            continue
        elif m_bul:
            flush_ordered_list()
            bullet_buffer.append(m_bul.group(1))
            continue
        else:
            flush_all_lists()

        # Headings
        if s.startswith("# "):
            h_text = s[2:].strip()
            if not eff_title and not eff_cover and not eff_toc and not doc.doc.paragraphs:
                doc.add_title(h_text)
                continue
            if first_main_h1_seen and eff_page_style == "academic-bab":
                # Mode academic-bab: setiap bab/bagian utama (#) memulai Section Break baru
                # agar halaman pertama setiap bab bernomor di tengah bawah dan lanjutan di kanan atas.
                doc.add_section_break_arabic_numbering(page_num_style=eff_page_style, start=None)
            if h_text.upper() in ["DAFTAR PUSTAKA", "REFERENCES"]:
                in_bibliography = True
                bib_sub_num_id = None
                p_h1 = doc.add_heading_1(h_text, auto_number=False)
                if first_main_h1_seen and eff_page_style != "academic-bab":
                    p_h1.paragraph_format.page_break_before = True
            else:
                in_bibliography = False
                bib_sub_num_id = None
                p_h1 = doc.add_heading_1(h_text, auto_number=True, style_mode=eff_mode)
                if eff_chap_pb and first_main_h1_seen and eff_page_style != "academic-bab":
                    p_h1.paragraph_format.page_break_before = True
            first_main_h1_seen = True
            continue
        elif s.startswith("## "):
            if in_bibliography:
                # Sub-kategori Daftar Pustaka (Buku, Jurnal, Peraturan, Putusan) -> Heading 2 + penomoran otomatis Word A., B., C., D.
                _, bib_sub_num_id = doc.add_bibliography_subheading(s[3:].strip(), num_id=bib_sub_num_id)
                continue
            doc.add_heading_2(s[3:].strip(), auto_number=True, style_mode=eff_mode)
            continue
        elif s.startswith("### "):
            in_bibliography = False
            doc.add_heading_3(s[4:].strip(), auto_number=True, style_mode=eff_mode)
            continue
        elif s.startswith("#### "):
            in_bibliography = False
            doc.add_heading_4(s[5:].strip(), auto_number=True, style_mode=eff_mode)
            continue

        # Blockquote
        if s.startswith("> "):
            doc.add_block_quote(s[2:].strip())
            continue

        # Bibliography Entry (sekaligus auto-konversi sub-kategori **A. Buku...** jika masih ada di draf lama)
        if in_bibliography:
            m_bib_sub = re.match(r'^\*\*([A-Z]\.\s+.+?)\*\*$', s)
            if m_bib_sub:
                _, bib_sub_num_id = doc.add_bibliography_subheading(m_bib_sub.group(1), num_id=bib_sub_num_id)
            else:
                doc.add_bibliography_entry(s)
            continue

        # Body Paragraph
        doc.add_body_paragraph(s)

    flush_all_lists()
    flush_table()
    return doc.save(output_docx)


def _latex_to_word_linear(latex_str: str) -> str:
    """Mengonversi sintaks LaTeX umum (\\frac, simbol Yunani, operator) ke Word Unicode Linear Math agar BuildUp() merender 2D sempurna."""
    s = latex_str.strip()
    replacements = [
        (r"\\alpha", "α"), (r"\\beta", "β"), (r"\\gamma", "γ"), (r"\\delta", "δ"),
        (r"\\epsilon", "ε"), (r"\\varepsilon", "ε"), (r"\\zeta", "ζ"), (r"\\eta", "η"),
        (r"\\theta", "θ"), (r"\\lambda", "λ"), (r"\\mu", "μ"), (r"\\nu", "ν"),
        (r"\\xi", "ξ"), (r"\\pi", "π"), (r"\\rho", "ρ"), (r"\\sigma", "σ"),
        (r"\\tau", "τ"), (r"\\phi", "φ"), (r"\\chi", "χ"), (r"\\psi", "ψ"),
        (r"\\omega", "ω"), (r"\\Sigma", "Σ"), (r"\\Delta", "Δ"), (r"\\Omega", "Ω"),
        (r"\\Theta", "Θ"), (r"\\Lambda", "Λ"), (r"\\Phi", "Φ"), (r"\\Psi", "Ψ"),
        (r"\\sum", "∑"), (r"\\prod", "∏"), (r"\\int", "∫"), (r"\\infty", "∞"),
        (r"\\times", "×"), (r"\\cdot", "·"), (r"\\div", "÷"), (r"\\pm", "±"),
        (r"\\leq", "≤"), (r"\\le\b", "≤"), (r"\\geq", "≥"), (r"\\ge\b", "≥"),
        (r"\\neq", "≠"), (r"\\approx", "≈"), (r"\\equiv", "≡"), (r"\\rightarrow", "→"),
        (r"\\to\b", "→"), (r"\\partial", "∂"), (r"\\nabla", "∇"),
        (r"\\sqrt", "√"), (r"\\left\(", "("), (r"\\right\)", ")"),
        (r"\\left\[", "["), (r"\\right\]", "]"), (r"\\left\|", "‖"), (r"\\right\|", "‖"),
    ]
    for pat, sym in replacements:
        s = re.sub(pat, sym, s)

    # Konversi \frac{A}{B} (termasuk kurung bersarang sederhana) ke (A)/(B) untuk Word OMath Linear
    def _extract_braced(txt: str, start_idx: int) -> Tuple[Optional[str], int]:
        while start_idx < len(txt) and txt[start_idx].isspace():
            start_idx += 1
        if start_idx >= len(txt) or txt[start_idx] != "{":
            return None, start_idx
        depth = 0
        for j in range(start_idx, len(txt)):
            if txt[j] == "{":
                depth += 1
            elif txt[j] == "}":
                depth -= 1
                if depth == 0:
                    return txt[start_idx + 1:j], j + 1
        return None, start_idx

    while "\\frac" in s:
        idx = s.find("\\frac")
        num, pos1 = _extract_braced(s, idx + 5)
        if num is None:
            break
        den, pos2 = _extract_braced(s, pos1)
        if den is None:
            break
        num_wrap = f"({num})" if any(ch in num for ch in " +-=*/") else num
        den_wrap = f"({den})" if any(ch in den for ch in " +-=*/") else den
        s = s[:idx] + f"{num_wrap}/{den_wrap}" + s[pos2:]

    # Subscript/superscript: x_{i} -> x_i atau x_(i) untuk ekspresi multi-karakter di Word Linear Math
    s = re.sub(r'([_^])\{([A-Za-z0-9α-ωΑ-Ω])\}', r'\1\2', s)
    s = re.sub(r'([_^])\{([^{}]+)\}', r'\1(\2)', s)
    return re.sub(r'\s+', ' ', s).strip()


def _format_word_com_inline_markdown(fn, raw_fn_text: str, font_name: str, size_pt: int) -> None:
    """Mem-parse *italic* dan **bold** di dalam Footnote Word COM, sekaligus memastikan font/warna/italic terpasang akurat."""
    raw_clean = raw_fn_text.strip()
    segments: List[Tuple[str, bool, bool]] = []
    pos = 0
    for m in _INLINE_MD_RE.finditer(raw_clean):
        if m.start() > pos:
            segments.append((raw_clean[pos:m.start()], False, False))
        if m.group(2) is not None:
            segments.append((m.group(2), True, True))
        elif m.group(3) is not None:
            segments.append((m.group(3), True, False))
        elif m.group(4) is not None:
            segments.append((m.group(4), False, True))
        pos = m.end()
    if pos < len(raw_clean) or not segments:
        segments.append((raw_clean[pos:], False, False))

    rng = fn.Range
    rng.Text = ""
    rng.Font.Name = font_name
    rng.Font.Size = size_pt
    rng.Font.Color = 0  # wdColorBlack (#000000)
    rng.Font.Bold = False
    rng.Font.Italic = False

    # Bangun segmen satu per satu via Collapse(0) (wdCollapseEnd = 0) agar aman di Footnote Story
    cursor = fn.Range.Duplicate
    cursor.Collapse(0)
    for text_part, is_bold, is_italic in segments:
        if not text_part:
            continue
        seg_rng = cursor.Duplicate
        seg_rng.InsertAfter(text_part)
        seg_rng.Font.Name = font_name
        seg_rng.Font.Size = size_pt
        seg_rng.Font.Color = 0
        seg_rng.Font.Bold = is_bold
        seg_rng.Font.Italic = is_italic
        cursor = seg_rng.Duplicate
        cursor.Collapse(0)


def post_process_doc_com(doc, footnote_size_pt: int = 10,
                         footnote_line_spacing: float = 1.0) -> Tuple[int, int]:
    """
    Memproses penanda {{FN: ...}} menjadi Footnote asli Word (default Times New Roman 10 pt,
    hitam #000000, spasi 1.0 tunggal, justified, mendukung *italic* dan **bold**) dan
    penanda {{EQ: ...}} menjadi Objek Persamaan Matematika asli (OMath BuildUp).
    Mengembalikan (jumlah_footnote, jumlah_equation).
    """
    fn_count = 0
    eq_count = 0
    max_iters = 500

    # Konstanta Word COM: wdAlignParagraphJustify = 3, wdLineSpaceSingle = 0, wdLineSpace1pt5 = 1, wdLineSpaceDouble = 2
    if abs(footnote_line_spacing - 1.0) < 0.05:
        fn_spacing_rule = 0
    elif abs(footnote_line_spacing - 1.5) < 0.05:
        fn_spacing_rule = 1
    elif abs(footnote_line_spacing - 2.0) < 0.05:
        fn_spacing_rule = 2
    else:
        fn_spacing_rule = 1

    # 1. Konversi Catatan Kaki {{FN: ...}}
    for _ in range(max_iters):
        rng = doc.Content
        find_fn = rng.Find
        find_fn.ClearFormatting()
        find_fn.Text = "{{FN:"
        if not find_fn.Execute():
            break
        start_pos = rng.Start
        end_rng = doc.Range(start_pos, doc.Content.End)
        end_find = end_rng.Find
        end_find.ClearFormatting()
        end_find.Text = "}}"
        if not end_find.Execute():
            break
        full_rng = doc.Range(start_pos, end_rng.End)
        text_content = full_rng.Text
        fn_text = text_content[5:-2].strip()
        full_rng.Text = ""
        fn = doc.Footnotes.Add(Range=full_rng)
        try:
            fn.Reference.Font.Name = "Times New Roman"
            fn.Reference.Font.Color = 0
        except Exception:
            pass
        _format_word_com_inline_markdown(fn, fn_text, "Times New Roman", footnote_size_pt)
        fn.Range.ParagraphFormat.Alignment = 3  # wdAlignParagraphJustify
        fn.Range.ParagraphFormat.LineSpacingRule = fn_spacing_rule
        fn.Range.ParagraphFormat.SpaceBefore = 0
        fn.Range.ParagraphFormat.SpaceAfter = 0
        fn_count += 1

    # 2. Konversi Persamaan Matematika {{EQ: ...}}
    # Karena persamaan regresi atau ekspresi kompleks dapat memuat '}}' (misal 'e^{-(...)} }'),
    # cari pasangan kurung kurawal seimbang dari '{{EQ:' alih-alih Find('}}') naif.
    for _ in range(max_iters):
        rng = doc.Content
        find_eq = rng.Find
        find_eq.ClearFormatting()
        find_eq.Text = "{{EQ:"
        if not find_eq.Execute():
            break
        start_pos = rng.Start
        tail_rng = doc.Range(start_pos, doc.Content.End)
        tail_text = tail_rng.Text
        # Cari penutup '}}' di dalam paragraf (abaikan }} yang menempel dari brace LaTeX bertingkat di dalam)
        depth = 0
        close_rel = -1
        j = 0
        while j < len(tail_text):
            if tail_text[j] == "{":
                depth += 1
            elif tail_text[j] == "}":
                depth -= 1
                if depth == 0 and j > 0 and tail_text[j - 1] == "}":
                    close_rel = j + 1
                    break
            elif tail_text[j] in ("\r", "\n"):
                break
            j += 1
        if close_rel == -1:
            # Fallback cari '}}' terdekat
            idx_close = tail_text.find("}}", 5)
            if idx_close == -1:
                break
            close_rel = idx_close + 2
        full_rng = doc.Range(start_pos, start_pos + close_rel)
        text_content = full_rng.Text
        eq_text = _latex_to_word_linear(text_content[5:-2].strip())
        full_rng.Text = eq_text
        omath_coll = doc.OMaths.Add(full_rng)
        omath = omath_coll.OMaths(1)
        try:
            omath.BuildUp()
        except Exception:
            pass
        eq_count += 1

    # Pastikan style "Footnote Text" memakai Times New Roman hitam, 10 pt, spasi 1.0
    try:
        fn_style = doc.Styles("Footnote Text")
        fn_style.Font.Name = "Times New Roman"
        fn_style.Font.Size = footnote_size_pt
        fn_style.Font.SizeBi = footnote_size_pt
        fn_style.Font.Color = 0
        fn_style.ParagraphFormat.LineSpacingRule = fn_spacing_rule
        fn_style.ParagraphFormat.SpaceBefore = 0
        fn_style.ParagraphFormat.SpaceAfter = 0
    except Exception:
        pass

    # Perbarui field otomatis (nomor halaman & Daftar Isi bila ada)
    try:
        doc.Fields.Update()
    except Exception:
        pass

    return fn_count, eq_count


def _convert_docx_to_pdf_libreoffice(docx_file: Path, pdf_file: Path) -> Optional[str]:
    """Fallback konversi DOCX ke PDF menggunakan LibreOffice headless jika MS Word COM tidak tersedia."""
    soffice = shutil.which("soffice") or shutil.which("libreoffice")
    if not soffice:
        return None
    try:
        res = subprocess.run(
            [soffice, "--headless", "--convert-to", "pdf", "--outdir", str(pdf_file.parent), str(docx_file)],
            capture_output=True, text=True, timeout=90
        )
        generated = pdf_file.parent / f"{docx_file.stem}.pdf"
        if res.returncode == 0 and generated.exists():
            if generated.resolve() != pdf_file.resolve():
                shutil.move(str(generated), str(pdf_file))
            return str(pdf_file)
    except Exception:
        pass
    return None


def convert_docx_to_pdf(docx_path: str, pdf_path: Optional[str] = None,
                        footnote_size_pt: int = 10, footnote_line_spacing: float = 1.0) -> Optional[str]:
    """
    Memproses penanda {{FN}} dan {{EQ}} pada docx, menyimpan perubahan,
    lalu mengonversi dokumen Word ke PDF menggunakan Microsoft Word COM
    (dengan fallback otomatis ke LibreOffice bila Word COM tidak tersedia).
    """
    docx_file = Path(docx_path).resolve()
    if not docx_file.exists():
        print(f"[Error] Berkas docx tidak ditemukan: {docx_file}")
        return None

    pdf_file = docx_file.with_suffix(".pdf") if pdf_path is None else Path(pdf_path).resolve()

    word = None
    doc = None
    com_initialized = False
    try:
        import win32com.client
        import pythoncom
        pythoncom.CoInitialize()
        com_initialized = True
        word = win32com.client.DispatchEx("Word.Application")
        word.Visible = False
        word.DisplayAlerts = False

        doc = word.Documents.Open(str(docx_file))

        # Proses penanda footnote dan persamaan matematika
        fn_c, eq_c = post_process_doc_com(
            doc, footnote_size_pt=footnote_size_pt, footnote_line_spacing=footnote_line_spacing
        )
        if fn_c > 0 or eq_c > 0:
            doc.Save()
            print(f"[Info] Berhasil memproses {fn_c} footnote asli dan {eq_c} persamaan matematika.")

        # Paksa Word me-refresh cache layout & penomoran list sebelum ekspor PDF
        try:
            doc.Repaginate()
        except Exception:
            pass

        # 17 adalah wdFormatPDF
        doc.ExportAsFixedFormat(str(pdf_file), 17)
        return str(pdf_file)
    except Exception as e:
        print(f"[Warning] Word COM tidak tersedia/gagal ({e}); mencoba fallback LibreOffice...")
        lo_pdf = _convert_docx_to_pdf_libreoffice(docx_file, pdf_file)
        if lo_pdf:
            print(f"[Info] Berhasil mengekspor PDF via LibreOffice: {lo_pdf}")
            return lo_pdf
        print("[Warning] Ekspor PDF gagal: MS Word COM dan LibreOffice sama-sama tidak tersedia.")
        return None
    finally:
        if doc is not None:
            try:
                doc.Close(False)
            except Exception:
                pass
        if word is not None:
            try:
                word.Quit()
            except Exception:
                pass
        if com_initialized:
            try:
                import pythoncom
                pythoncom.CoUninitialize()
            except Exception:
                pass


def verify_docx_structure(docx_path: str) -> Dict[str, Any]:
    """Audit XML deterministik pada berkas .docx untuk memastikan nol tanda '*' literal,
    real Heading1..4 dengan Word Native Numbering (<w:numPr> di paragraf/style), nol awalan nomor manual,
    keselarasan lekukan 1,27 cm (720 twips), <w:br/> bab, 0 pt body spacing, OMath, dan tipografi footnote."""
    W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
    M = "http://schemas.openxmlformats.org/officeDocument/2006/math"
    heading_manual_re = re.compile(r'^(?:(?:BAB|Bab|bab)\s+[IVXLCDM\d]+[\s\.:]|[A-Z]\.\s+|\d+(?:\.\d+)*[\.\)]\s+|[a-z][\.\)]\s+)')
    normal_list_re = re.compile(r'^(?:\d+(?:\.\d+)*[\.\)]\s+|[a-z][\.\)]\s+)')
    normal_subhead_re = re.compile(r'^[A-Z]\.\s+')

    with zipfile.ZipFile(docx_path) as z:
        root = ET.fromstring(z.read("word/document.xml"))
        # Baca definisi style Heading1..4 dari styles.xml agar tetap akurat bila Word COM menormalisasi atribut warisan
        style_num: Dict[str, Optional[str]] = {}
        style_ind: Dict[str, Tuple[int, int]] = {}
        if "word/styles.xml" in z.namelist():
            sroot = ET.fromstring(z.read("word/styles.xml"))
            for st in sroot.findall(f".//{{{W}}}style"):
                sid = st.attrib.get(f"{{{W}}}styleId", "")
                spPr = st.find(f"{{{W}}}pPr")
                if spPr is None:
                    continue
                snp = spPr.find(f"{{{W}}}numPr")
                if snp is not None:
                    sni = snp.find(f"{{{W}}}numId")
                    if sni is not None:
                        style_num[sid] = sni.attrib.get(f"{{{W}}}val")
                sind = spPr.find(f"{{{W}}}ind")
                if sind is not None:
                    style_ind[sid] = (
                        int(sind.attrib.get(f"{{{W}}}left", "0")),
                        int(sind.attrib.get(f"{{{W}}}hanging", "0")),
                    )

        body_stars = sum(1 for t in root.findall(f".//{{{W}}}t") if t.text and "*" in t.text)
        headings: List[str] = []
        auto_numbered_headings = 0
        manual_numbered_paragraphs = 0
        bab_breaks = 0
        body_nonzero_sp = 0
        body_first_lines: List[int] = []
        h1_left_hangs: List[Tuple[int, int]] = []

        for p in root.findall(f".//{{{W}}}body/{{{W}}}p"):
            txt = "".join(t.text or "" for t in p.findall(f".//{{{W}}}t")).strip()
            pPr = p.find(f"{{{W}}}pPr")
            pStyle = (
                pPr.find(f"{{{W}}}pStyle").attrib.get(f"{{{W}}}val", "Normal")
                if (pPr is not None and pPr.find(f"{{{W}}}pStyle") is not None) else "Normal"
            )
            numPr = pPr.find(f"{{{W}}}numPr") if pPr is not None else None
            num_id_val: Optional[str] = None
            if numPr is not None:
                ni = numPr.find(f"{{{W}}}numId")
                if ni is not None:
                    num_id_val = ni.attrib.get(f"{{{W}}}val")
            elif pStyle in style_num:
                num_id_val = style_num[pStyle]

            ind = pPr.find(f"{{{W}}}ind") if pPr is not None else None

            if pStyle.startswith("Heading"):
                headings.append(pStyle)
                if num_id_val and num_id_val != "0":
                    auto_numbered_headings += 1
                if txt and heading_manual_re.match(txt):
                    manual_numbered_paragraphs += 1
                if pStyle == "Heading1":
                    if p.findall(f".//{{{W}}}br"):
                        bab_breaks += 1
                    elif num_id_val and num_id_val != "0":
                        if ind is not None and (f"{{{W}}}left" in ind.attrib or f"{{{W}}}hanging" in ind.attrib):
                            l_v = int(ind.attrib.get(f"{{{W}}}left", "0"))
                            h_v = int(ind.attrib.get(f"{{{W}}}hanging", "0"))
                            h1_left_hangs.append((l_v, h_v))
                        elif pStyle in style_ind:
                            h1_left_hangs.append(style_ind[pStyle])
            elif pStyle == "Normal":
                if txt and (
                    normal_list_re.match(txt)
                    or (normal_subhead_re.match(txt) and len(txt) < 100 and not re.search(r'\(\d{4}\)', txt))
                ):
                    manual_numbered_paragraphs += 1
                if pPr is not None:
                    if ind is not None and ind.attrib.get(f"{{{W}}}firstLine") is not None:
                        body_first_lines.append(int(ind.attrib.get(f"{{{W}}}firstLine", "0")))
                    sp = pPr.find(f"{{{W}}}spacing")
                    if sp is not None:
                        b = sp.attrib.get(f"{{{W}}}before", "0")
                        a = sp.attrib.get(f"{{{W}}}after", "0")
                        if b != "0" or a != "0":
                            is_body_prose = ind is not None and ind.attrib.get(f"{{{W}}}firstLine") is not None
                            if is_body_prose:
                                body_nonzero_sp += 1

        # Periksa keselarasan Heading 1 bernomor (paper/decimal) dengan lekukan paragraf pertama
        heading_align_ok = True
        if body_first_lines and h1_left_hangs:
            ref_fl = body_first_lines[0]
            heading_align_ok = all(abs(lv - ref_fl) <= 5 and abs(hv - ref_fl) <= 5 for lv, hv in h1_left_hangs)

        omaths = len(root.findall(f".//{{{M}}}oMath"))
        fn_count = 0
        fn_stars = 0
        fn_italics = 0
        if "word/footnotes.xml" in z.namelist():
            fn_root = ET.fromstring(z.read("word/footnotes.xml"))
            fn_stars = sum(1 for t in fn_root.findall(f".//{{{W}}}t") if t.text and "*" in t.text)
            for fn in fn_root.findall(f".//{{{W}}}footnote"):
                if int(fn.attrib.get(f"{{{W}}}id", "0")) <= 0:
                    continue
                fn_count += 1
                fn_italics += len(fn.findall(f".//{{{W}}}i"))

    return {
        "headings": len(headings),
        "auto_numbered_headings": auto_numbered_headings,
        "manual_numbered_paragraphs": manual_numbered_paragraphs,
        "heading_align_ok": heading_align_ok,
        "bab_breaks": bab_breaks,
        "omaths": omaths,
        "footnotes": fn_count,
        "footnote_italics": fn_italics,
        "body_stars": body_stars,
        "footnote_stars": fn_stars,
        "body_nonzero_spacing": body_nonzero_sp,
        "ok": (
            body_stars == 0
            and fn_stars == 0
            and body_nonzero_sp == 0
            and manual_numbered_paragraphs == 0
            and heading_align_ok
        ),
    }


def report_page_count(pdf_path: str, target_pages: Optional[int] = None) -> int:
    """Menghitung jumlah halaman PDF aktual via pypdfium2 dan melaporkan perbandingan terhadap target."""
    try:
        import pypdfium2 as pdfium
        pdf = pdfium.PdfDocument(str(pdf_path))
        total = len(pdf)
    except Exception as e:
        print(f"[Warning] Gagal menghitung halaman PDF: {e}")
        return 0

    if target_pages is not None and target_pages > 0:
        diff = total - target_pages
        if diff == 0:
            print(f"[Halaman] Total PDF: {total} halaman — TEPAT sesuai target ({target_pages} halaman).")
        elif diff > 0:
            print(f"[Halaman] Total PDF: {total} halaman (target {target_pages}, lebih +{diff} hal / ~{diff * 280} kata).")
        else:
            print(f"[Halaman] Total PDF: {total} halaman (target {target_pages}, kurang {diff} hal / ~{abs(diff) * 280} kata).")
    else:
        print(f"[Halaman] Total PDF: {total} halaman.")
    return total


def render_pdf_to_images(pdf_path: str, output_folder: Optional[str] = None) -> List[str]:
    """Merender setiap halaman PDF menjadi gambar PNG resolusi tinggi menggunakan pypdfium2."""
    pdf_file = Path(pdf_path).resolve()
    if not pdf_file.exists():
        return []

    if output_folder is None:
        out_dir = pdf_file.parent / f"{pdf_file.stem}_preview"
    else:
        out_dir = Path(output_folder)
    out_dir.mkdir(parents=True, exist_ok=True)

    rendered_images = []
    try:
        import pypdfium2 as pdfium
        pdf = pdfium.PdfDocument(str(pdf_file))
        for page_idx in range(len(pdf)):
            page = pdf[page_idx]
            image = page.render(scale=2.0).to_pil()
            img_path = out_dir / f"halaman_{page_idx + 1:02d}.png"
            image.save(str(img_path))
            rendered_images.append(str(img_path))
    except Exception as e:
        print(f"[Warning] Gagal render gambar PDF: {e}")

    return rendered_images


def run_self_test():
    """Menguji fungsionalitas pembuatan dokumen akademik, penomoran otomatis Word, konversi PDF, dan rendering PNG."""
    print("=== Menjalankan Uji Mandiri AcademicDocument (Penomoran Otomatis Word) ===")
    out_dir = get_resolved_output_dir()
    print(f"Direktori output aktif: {out_dir}")

    test_docx = out_dir / "test_akademik_otomatis.docx"
    doc = AcademicDocument(default_heading_mode="paper")

    # Judul Dokumen
    doc.add_title("ANALISIS YURIDIS IMPLEMENTASI PRINSIP KEHATI-HATIAN DALAM PENYELENGGARAAN PERBANKAN DIGITAL DI INDONESIA", is_cover=False)

    # Heading 1 (A. LATAR BELAKANG) - Native Automatic Numbering
    doc.add_heading_1("Latar Belakang")
    doc.add_body_paragraph(
        "Transformasi perbankan digital di Indonesia menghadirkan pergeseran mendasar dalam lanskap intermediasi keuangan nasional. "
        "Pertumbuhan transaksi elektronik menuntut rekalibrasi penerapan prinsip kehati-hatian guna menjamin stabilitas sistem keuangan dan perlindungan nasabah."
    )

    # Heading 2 (1. Identifikasi Masalah) - Native Automatic Numbering
    doc.add_heading_2("Identifikasi Masalah Yuridis dan Operasional")
    doc.add_body_paragraph(
        "Ketentuan perbankan nasional menegaskan bahwa perbankan Indonesia berasaskan demokrasi ekonomi dengan menggunakan prinsip kehati-hatian.{{FN:Indonesia, *Undang-Undang Nomor 10 Tahun 1998 tentang Perbankan*, Lembaran Negara RI Tahun 1998 Nomor 182, Pasal 2.}}"
    )

    # Heading 3 (a. Aspek Pengawasan) - Native Automatic Numbering
    doc.add_heading_3("Aspek Pengawasan Berbasis Risiko")
    doc.add_body_paragraph(
        "Pengawasan perbankan digital membutuhkan sistem mitigasi terintegrasi untuk mendeteksi kerentanan siber sedini mungkin."
    )

    # Ordered list inside body - Native Automatic Numbering with restart
    doc.add_body_paragraph("Berikut butir-butir fokus pengawasan regulatori:")
    doc.add_ordered_list([
        "Penilaian kecukupan permodalan dan manajemen likuiditas minimum.",
        "Audit berkala keandalan arsitektur teknologi informasi dan sertifikasi ISO 27001.",
        "Penyediaan kanal pengaduan nasabah yang responsif dan transparan."
    ], format_type="decimal")

    # Heading 1 (B. PEMBAHASAN) - Native Automatic Numbering
    doc.add_heading_1("Pembahasan Komprehensif")
    doc.add_body_paragraph(
        "Bagian ini menguraikan keselarasan kebijakan pengawasan perbankan digital dengan asas pelayanan publik "
        "serta pemodelan kuantitatif risiko operasional berbasis data historis."
    )
    # Heading 2 (1. Analisis Yuridis) - Native Automatic Numbering (Restarts at 1!)
    doc.add_heading_2("Analisis Keselarasan Kebijakan dengan Regulasi Pelayanan Publik")
    doc.add_body_paragraph(
        "Pelayanan publik berbasis digital harus selaras dengan asas kepastian hukum, keterbukaan, dan akuntabilitas "
        "sebagaimana diatur dalam peraturan perundang-undangan. Pendekatan *prudential banking* menuntut keseimbangan "
        "antara inovasi layanan dan **perlindungan data nasabah**."
    )

    # Persamaan Matematika Native
    doc.add_body_paragraph("Model kuantitatif estimasi potensi risiko kredit dievaluasi menggunakan formulasi regresi logistik:")
    doc.add_equation(r"P(Y=1) = \frac{1}{1 + e^{-(\beta_0 + \beta_1 X_1 + \beta_2 X_2)}}", eq_num="1.1")

    # Tabel APA dengan rentang tahun dinamis
    yr_now = datetime.now().year
    yr_start = yr_now - 4
    doc.add_apa_table(
        title_num="1.1",
        title_text=f"Pertumbuhan Volume Transaksi Digital Banking ({yr_start}–{yr_now})",
        headers=["Tahun", "Volume Transaksi (Juta)", "Pertumbuhan (%)", "Tingkat Risiko"],
        data_rows=[
            [str(yr_start),     "15.420", "28,7", "Rendah"],
            [str(yr_start + 1), "20.110", "30,4", "Sedang"],
            [str(yr_start + 2), "26.350", "31,0", "Sedang"],
            [str(yr_start + 3), "34.500", "30,9", "Tinggi"],
            [str(yr_now),       "43.200", "25,2", "Tinggi"]
        ],
        note=f"Ilustrasi Data Uji Mandiri ({yr_now})"
    )

    # Gambar
    doc.add_figure_placeholder("1.1", "Alur Mitigasi Risiko Transaksi Digital", f"Ilustrasi Uji Mandiri ({yr_now})")

    # Heading 1 (C. PENUTUP) - Native Automatic Numbering
    doc.add_heading_1("Penutup dan Kesimpulan")
    doc.add_body_paragraph(
        "Penerapan prinsip kehati-hatian pada layanan perbankan digital tidak semata bertumpu pada kecukupan modal dan rasio likuiditas konvensional, "
        "melainkan mengintegrasikan tata kelola ketahanan siber, keandalan sistem enkripsi, dan manajemen risiko teknologi informasi secara berkesinambungan."
    )

    # Unnumbered Heading 1: DAFTAR PUSTAKA
    doc.add_heading_1("DAFTAR PUSTAKA", auto_number=False)
    doc.add_bibliography_entry(
        f"Bank Indonesia. ({yr_now}). *Laporan Stabilitas Sistem Keuangan Semester I {yr_now}*. Jakarta: Bank Indonesia."
    )
    doc.add_bibliography_entry(
        f"Santoso, B., & Wijaya, H. ({yr_now - 1}). Rekonseptualisasi Prinsip Kehati-hatian pada Layanan Perbankan Berbasis Kecerdasan Buatan. *Jurnal Hukum Bisnis*, 18(2), 145–160."
    )

    saved_path = doc.save(str(test_docx))
    print(f"[OK] Berkas docx berhasil dibuat: {saved_path}")

    # Inspect with Word COM (dilindungi try...finally)
    word = None
    wdoc = None
    try:
        import win32com.client
        word = win32com.client.DispatchEx("Word.Application")
        word.Visible = False
        word.DisplayAlerts = False
        wdoc = word.Documents.Open(saved_path)
        print("\n--- Verifikasi Word COM Navigation Pane & Numbering ---")
        for p in wdoc.Paragraphs:
            st = p.Style.NameLocal
            lvl = p.OutlineLevel
            l_str = p.Range.ListFormat.ListString
            txt = p.Range.Text.strip()
            if lvl <= 3 or l_str:
                print(f"Style: {st:<10} OutlineLvl: {lvl} ListStr: {repr(l_str):<8} Text: {repr(txt[:45])}")
    except Exception as e:
        print(f"[Info] Word COM tidak dapat diakses untuk inspeksi: {e}")
    finally:
        if wdoc is not None:
            try:
                wdoc.Close(False)
            except Exception:
                pass
        if word is not None:
            try:
                word.Quit()
            except Exception:
                pass

    # Konversi PDF
    pdf_path = convert_docx_to_pdf(saved_path)
    if pdf_path:
        print(f"[OK] Berkas PDF berhasil dibuat: {pdf_path}")
        images = render_pdf_to_images(pdf_path)
        print(f"[OK] Berhasil merender {len(images)} gambar pratinjau halaman:")
        for img in images:
            print(f"     -> {img}")
    print("=== Uji Mandiri Berhasil! ===")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Academic Word Document Builder (.docx) & PDF Exporter")
    parser.add_argument("--tes", action="store_true", help="Jalankan uji mandiri pembuatan dokumen & penomoran")
    parser.add_argument("--md", type=str, help="Path berkas Markdown sumber yang ingin dikompilasi ke Word")
    parser.add_argument("--judul", type=str, help="Judul dokumen akademik (menimpa frontmatter 'title')")
    parser.add_argument("--output", type=str, help="Path berkas .docx output tujuan")
    parser.add_argument("--pdf", action="store_true", help="Otomatis ekspor ke PDF setelah membuat .docx")
    parser.add_argument("--preview", action="store_true", help="Render halaman PDF ke PNG resolusi tinggi")
    parser.add_argument("--verify", action="store_true", help="Jalankan audit XML deterministik pasca-kompilasi")
    parser.add_argument("--target-pages", type=int, help="Target jumlah halaman untuk kalibrasi volume")
    parser.add_argument("--mode", type=str, choices=["paper", "bab", "decimal"], default=None,
                        help="Mode penomoran heading: paper, bab, atau decimal (default dari frontmatter / paper)")
    parser.add_argument("--preset", type=str, choices=sorted(CAMPUS_PRESETS.keys()), default=None,
                        help="Preset margin & format kampus Indonesia (lihat --list-presets)")
    parser.add_argument("--cover", action="store_true", help="Tambahkan halaman sampul (override frontmatter)")
    parser.add_argument("--toc", action="store_true", help="Tambahkan Daftar Isi otomatis Word (override frontmatter)")
    parser.add_argument("--chapter-page-break", action="store_true", help="Mulai setiap BAB/# baru di halaman baru")
    parser.add_argument("--page-num-style", type=str,
                        choices=["academic-bab", "bottom-center", "top-right", "bottom-right"], default=None,
                        help="Posisi nomor halaman (default: academic-bab utk mode bab, bottom-center utk paper/decimal)")
    parser.add_argument("--list-presets", action="store_true", help="Tampilkan daftar preset kampus bawaan")
    parser.add_argument("--footnote-size", type=int, default=10,
                        help="Ukuran font Footnote Resmi Word dalam pt (default: 10)")
    parser.add_argument("--footnote-spacing", type=float, default=1.0,
                        help="Spasi baris Footnote Resmi Word: 1.0, 1.5, atau 2.0 (default: 1.0)")
    args = parser.parse_args()

    if args.list_presets:
        print("Daftar Preset Kampus Bawaan (export_docx.py):")
        for pid, cfg in CAMPUS_PRESETS.items():
            t, b, l, r = cfg["margins"]
            print(f"  {pid:<15} | {cfg['name']:<26} | Margin A/B/K/Kn: {t}/{b}/{l}/{r} cm | Indent: {cfg['indent_cm']} cm")
    elif args.tes:
        run_self_test()
    elif args.md:
        out_target = args.output
        if not out_target:
            p_m = Path(args.md)
            out_target = str(get_resolved_output_dir() / f"{p_m.stem}.docx")
        saved_doc = build_from_markdown(
            args.md,
            out_target,
            mode=args.mode,
            title=args.judul,
            preset=args.preset,
            cover=True if args.cover else None,
            toc=True if args.toc else None,
            chapter_page_break=True if args.chapter_page_break else None,
            page_num_style=args.page_num_style,
        )
        print(f"[OK] Berkas Word berhasil dikompilasi dari Markdown: {saved_doc}")
        if args.pdf or args.preview or args.target_pages:
            pdf_out = convert_docx_to_pdf(
                saved_doc,
                footnote_size_pt=args.footnote_size,
                footnote_line_spacing=args.footnote_spacing,
            )
            if pdf_out:
                print(f"[OK] Berkas PDF berhasil diekspor: {pdf_out}")
                if args.target_pages or args.preview:
                    report_page_count(pdf_out, target_pages=args.target_pages)
                if args.preview:
                    imgs = render_pdf_to_images(pdf_out)
                    print(f"[OK] Berhasil merender {len(imgs)} gambar pratinjau:")
                    for img in imgs:
                        print(f"     -> {img}")
        if args.verify:
            v = verify_docx_structure(saved_doc)
            print(f"[Verify XML] {v}")
            if not v["ok"]:
                raise SystemExit(1)
    else:
        parser.print_help()
