#!/usr/bin/env python3
"""
bedah_tugas.py - Ekstraktor & Penganalisis Instruksi Tugas Akademik

Skrip otomatis untuk membedah berkas instruksi tugas kuliah (PDF, DOCX, TXT, MD,
atau teks langsung), mengekstrak batasan halaman, jenis dokumen, format sitasi,
rubrik penilaian, dan rumusan masalah, lalu menyusun Action Plan terstruktur.

Penggunaan:
    python scripts/bedah_tugas.py instruksi.pdf
    python scripts/bedah_tugas.py instruksi.docx --json
    python scripts/bedah_tugas.py "Buatkan makalah hukum pidana 10 halaman spasi 1.5 footnote"
    python scripts/bedah_tugas.py --tes
"""

import re
import json
import argparse
from datetime import datetime
from pathlib import Path
from typing import Dict, Any


def extract_text_from_file(file_path: str) -> str:
    """Mengekstrak teks dari file .pdf, .docx, .txt, atau .md."""
    p = Path(file_path)
    if not p.exists():
        raise FileNotFoundError(f"Berkas tidak ditemukan: {file_path}")

    suffix = p.suffix.lower()
    if suffix in [".txt", ".md"]:
        return p.read_text(encoding="utf-8", errors="ignore")
    elif suffix == ".pdf":
        import pypdfium2 as pdfium
        pdf = pdfium.PdfDocument(str(p))
        text_chunks = []
        for page in pdf:
            text_chunks.append(page.get_textpage().get_text_range())
        return "\n".join(text_chunks)
    elif suffix in [".docx", ".doc"]:
        import docx
        doc = docx.Document(str(p))
        paras = [p.text for p in doc.paragraphs if p.text.strip()]
        for table in doc.tables:
            for row in table.rows:
                paras.append(" | ".join(cell.text.strip() for cell in row.cells if cell.text.strip()))
        return "\n".join(paras)
    else:
        # Percobaan baca sebagai teks mentah
        return p.read_text(encoding="utf-8", errors="ignore")


def analyze_assignment_text(text: str) -> Dict[str, Any]:
    """Menganalisis teks instruksi tugas dan mengekstrak parameter akademik kunci."""
    t_lower = text.lower()

    # 1. Deteksi Jenis Dokumen
    jenis = "Makalah Kuliah"  # Default
    if re.search(r"\b(?:skripsi|tugas akhir|ta\b|skripsi bab|bab iv|bab v)\b", t_lower):
        jenis = "Skripsi / Tugas Akhir"
    elif re.search(r"\b(?:makalah|paper kuliah)\b", t_lower):
        jenis = "Makalah Kuliah"
    elif re.search(r"\b(?:imrad|manuskrip|artikel jurnal|paper jurnal)\b", t_lower) or (re.search(r"\b(?:paper|jurnal)\b", t_lower) and not re.search(r"\b(?:rujukan|daftar pustaka|sitasi|referensi)\s+jurnal\b", t_lower)):
        jenis = "Paper Jurnal Ilmiah (IMRaD)"
    elif re.search(r"\b(?:analisis hukum|kasus posisi|putusan|legal memo|memorandum hukum)\b", t_lower):
        jenis = "Analisis Kasus Hukum"
    elif re.search(r"\b(?:proposal|usulan penelitian)\b", t_lower):
        jenis = "Proposal Penelitian"
    elif re.search(r"\b(?:cjr|cbr|critical journal review|critical book review|bedah buku)\b", t_lower):
        jenis = "CJR / CBR"
    elif re.search(r"\b(?:esai|essay|opini)\b", t_lower):
        jenis = "Esai Akademik"
    elif re.search(r"\b(?:laporan praktikum|laporan lab)\b", t_lower):
        jenis = "Laporan Praktikum"

    # 2. Deteksi Target Halaman / Kata
    target_hal = None
    target_kata = None

    # Cari pola halaman: "10 halaman", "10-15 hlm", "minimal 8 hal"
    m_hal = re.search(r"(\d+)\s*(?:-|s\.?d\.?|sampai)?\s*(\d+)?\s*(?:halaman|hlm|hal\b)", t_lower)
    if m_hal:
        if m_hal.group(2):
            target_hal = f"{m_hal.group(1)}–{m_hal.group(2)} halaman"
        else:
            target_hal = f"{m_hal.group(1)} halaman"

    # Cari pola kata: "3000 kata", "2500-3000 kata"
    m_kata = re.search(r"(\d+[\d.,]*)\s*(?:-|s\.?d\.?|sampai)?\s*(\d+[\d.,]*)?\s*(?:kata|words\b)", t_lower)
    if m_kata:
        if m_kata.group(2):
            target_kata = f"{m_kata.group(1)}–{m_kata.group(2)} kata"
        else:
            target_kata = f"{m_kata.group(1)} kata"

    # 3. Deteksi Gaya Sitasi
    sitasi = "APA 7th"  # Default akademik
    if "footnote" in t_lower or "catatan kaki" in t_lower or "chicago" in t_lower:
        sitasi = "Chicago Notes-Bibliography (Footnote Resmi Word)"
    elif "ieee" in t_lower:
        sitasi = "IEEE (Numbered [1])"
    elif "harvard" in t_lower:
        sitasi = "Harvard"
    elif "apa" in t_lower:
        sitasi = "APA 7th"
    elif jenis == "Analisis Kasus Hukum":
        sitasi = "Chicago Notes-Bibliography (Footnote Resmi Word)"

    # 4. Deteksi Tipografi & Spasi
    font = "Times New Roman, 12 pt"
    m_font = re.search(r"(times new roman|arial|calibri)\s*(\d+\s*pt)?", t_lower)
    if m_font:
        f_name = m_font.group(1).title()
        f_size = m_font.group(2) if m_font.group(2) else "12 pt"
        font = f"{f_name}, {f_size}"

    spasi = "1.5"
    if "spasi 1.5" in t_lower or "spasi 1,5" in t_lower or "1.5 spasi" in t_lower or "1,5 spasi" in t_lower:
        spasi = "1.5"
    elif "spasi 1.15" in t_lower or "spasi 1,15" in t_lower:
        spasi = "1.15"
    elif "spasi 1" in t_lower or "spasi tunggal" in t_lower or "single space" in t_lower:
        spasi = "1.0 (Tunggal)"
    elif "spasi 2" in t_lower or "double space" in t_lower:
        spasi = "2.0 (Ganda)"

    margin = "Kiri 4 cm, Atas 4 cm, Kanan 3 cm, Bawah 3 cm"
    if "margin 3 3 3 3" in t_lower or "margin 3 cm" in t_lower:
        margin = "3-3-3-3 cm"

    # 4b. Deteksi Preset Kampus (sinkron dengan export_docx.py & campus-guide.md)
    preset_kampus = "skripsi-4433"
    campus_patterns = [
        ("ui-skripsi",    r"\b(?:universitas indonesia|\bui\b)\b"),
        ("itb-ta",        r"\b(?:institut teknologi bandung|\bitb\b)\b"),
        ("ugm-skripsi",   r"\b(?:universitas gadjah mada|\bugm\b)\b"),
        ("its-skripsi",   r"\b(?:institut teknologi sepuluh nopember|\bits\b)\b"),
        ("unpad-skripsi", r"\b(?:universitas padjadjaran|\bunpad\b)\b"),
        ("ub-skripsi",    r"\b(?:universitas brawijaya|\bub\b)\b"),
        ("undip-skripsi", r"\b(?:universitas diponegoro|\bundip\b)\b"),
        ("unair-skripsi", r"\b(?:universitas airlangga|\bunair\b)\b"),
        ("ipb-ppki",      r"\b(?:ipb university|institut pertanian bogor|\bipb\b|ppki)\b"),
        ("telkom-ta",     r"\b(?:telkom university|tel-u)\b"),
    ]
    for pid, pat in campus_patterns:
        if re.search(pat, t_lower):
            preset_kampus = pid
            break

    # 5. Deteksi Pertanyaan / Rumusan Masalah / Poin Instruksi
    pertanyaan = []
    lines = text.split("\n")
    for line in lines:
        l_str = line.strip()
        if re.search(r"^(?:\d+[\.)]|[-*•]|[a-d][\.)]|\?)\s*", l_str) and len(l_str) > 10:
            if any(k in l_str.lower() for k in ["jelaskan", "analisis", "bagaimana", "apakah", "uraikan", "sebutkan", "diskusikan", "tujuan"]):
                pertanyaan.append(l_str)
        elif l_str.endswith("?") and len(l_str) > 15:
            pertanyaan.append(l_str)

    # 6. Deteksi Kriteria Penilaian / Rubrik
    rubrik = []
    for line in lines:
        l_str = line.strip()
        if any(r in l_str.lower() for r in ["bobot", "persen", "%", "rubrik", "penilaian", "orisinalitas", "plagiarisme", "turnitin"]):
            if len(l_str) > 10:
                rubrik.append(l_str)

    return {
        "jenis_dokumen": jenis,
        "target_halaman": target_hal or "Belum ditentukan (Wajib konfirmasi ke pengguna)",
        "target_kata": target_kata or "Menyesuaikan target halaman",
        "gaya_sitasi": sitasi,
        "tipografi": {
            "font": font,
            "spasi": spasi,
            "margin": margin,
            "preset_kampus": preset_kampus
        },
        "pertanyaan_soal": pertanyaan[:6],
        "rubrik_penilaian": rubrik[:5],
        "panjang_teks_sumber": len(text)
    }


def generate_action_plan(data: Dict[str, Any]) -> str:
    """Menghasilkan Action Plan siap eksekusi dalam format Markdown."""
    yr_now = datetime.now().year
    rentang_5th = f"{yr_now - 4}–{yr_now}"
    preset_id = data["tipografi"].get("preset_kampus", "skripsi-4433")

    lines = [
        "# Rencana Kerja Penulisan Akademik (Action Plan)",
        "",
        f"**Jenis Dokumen**: {data['jenis_dokumen']}",
        f"**Target Volume**: {data['target_halaman']} | {data['target_kata']}",
        f"**Gaya Sitasi**: {data['gaya_sitasi']}",
        f"**Standar Format**: Font {data['tipografi']['font']}, Spasi {data['tipografi']['spasi']}, Margin {data['tipografi']['margin']} (Preset: `{preset_id}`)",
        "",
        "---",
        "",
        "## 1. Sistematika Struktur yang Disiapkan"
    ]

    if data["jenis_dokumen"] == "Makalah Kuliah":
        lines.extend([
            "- **BAB I PENDAHULUAN**: Latar Belakang Masalah, Rumusan Masalah, Tujuan Penulisan.",
            "- **BAB II PEMBAHASAN**: Subbab sejajar 1-ke-1 dengan butir Rumusan Masalah.",
            "- **BAB III PENUTUP**: Kesimpulan (paragraf deskriptif mengalir menjawab rumusan masalah) dan Saran.",
            f"- **DAFTAR PUSTAKA**: Rujukan 5 tahun terakhir ({rentang_5th}), hanging indent 1.27 cm."
        ])
    elif data["jenis_dokumen"] == "Analisis Kasus Hukum":
        lines.extend([
            "- **A. KASUS POSISI**: Duduk perkara konkret dan kronologi fakta relevan.",
            "- **B. ISU HUKUM (LEGAL ISSUES)**: Identifikasi pertentangan norma atau pelanggaran.",
            "- **C. DASAR HUKUM & DOKTRIN**: Peraturan perundang-undangan (LNRI/TLNRI) dan yurisprudensi relevan.",
            "- **D. ANALISIS PENERAPAN HUKUM**: Silogisme hukum terhadap unsur-unsur pasal.",
            "- **E. KESIMPULAN & REKOMENDASI**: Jawaban lugas atas isu hukum yang dianalisis."
        ])
    else:
        lines.extend([
            "- Ikuti panduan baku di `references/templates.md` sesuai kategori jenis dokumen."
        ])

    if data["pertanyaan_soal"]:
        lines.extend(["", "## 2. Butir Masalah / Soal Kunci yang Harus Dijawab"])
        for idx, q in enumerate(data["pertanyaan_soal"], 1):
            lines.append(f"{idx}. {q}")

    if data["rubrik_penilaian"]:
        lines.extend(["", "## 3. Poin Kritis Rubrik / Penekanan Dosen"])
        for r in data["rubrik_penilaian"]:
            lines.append(f"- {r}")

    lines.extend([
        "",
        "## 4. Alur Eksekusi Agen",
        f"1. Riset literatur terverifikasi (Mendeley MCP + `openalex.py cari \"...\" --5tahun`) dengan rentang dinamis {rentang_5th}.",
        "2. Penulisan naskah alami humanis bebas pola AI dan bebas tanda em-dash (`—`).",
        "3. Audit kualitas lokal: `periksa.py`, `periksa.py --cek-sitasi`, dan `metrik.py`.",
        f"4. Kompilasi dokumen via `scripts/export_docx.py --preset {preset_id} --pdf --preview --verify` (anti-bug tema Word, real headings Shift+Enter TNR 12 pt, 0 pt spacing paragraf, native footnotes TNR 10 pt spasi 1.0, dan tabel APA).",
        "5. Tinjau visual PNG setiap halaman sebelum diserahkan."
    ])

    return "\n".join(lines)


def run_self_test():
    """Uji mandiri modul ekstraktor."""
    print("=== Menjalankan Uji Mandiri bedah_tugas.py ===")
    sample_text = """
    Tugas Mata Kuliah: Hukum Perbankan dan Transaksi Digital
    Dosen Pengampu: Dr. H. Soedirman, S.H., M.H.
    Ketentuan Penulisan:
    1. Buatlah makalah akademik minimal 12 halaman (tidak termasuk cover dan dafpus).
    2. Format penulisan: Times New Roman 12 pt, spasi 1.5, margin 4-4-3-3 cm.
    3. Sitasi wajib menggunakan catatan kaki (footnote) resmi Word.
    4. Rumusan Masalah:
       a. Bagaimana penerapan prinsip kehati-hatian dalam penyelenggaraan bank digital di Indonesia?
       b. Apakah regulasi Otoritas Jasa Keuangan saat ini telah memadai dalam memitigasi risiko keamanan siber?
    5. Bobot penilaian: Orisinalitas analisis (40%), Kekuatan rujukan jurnal 5 tahun terakhir (30%), Kerapian format (30%).
    Turnitin maksimal 15%.
    """
    hasil = analyze_assignment_text(sample_text)
    print(f"Jenis Dokumen  : {hasil['jenis_dokumen']}")
    print(f"Target Halaman : {hasil['target_halaman']}")
    print(f"Gaya Sitasi    : {hasil['gaya_sitasi']}")
    print(f"Font & Spasi   : {hasil['tipografi']['font']}, Spasi {hasil['tipografi']['spasi']}")
    print(f"Jumlah Soal    : {len(hasil['pertanyaan_soal'])}")
    print(f"Jumlah Rubrik  : {len(hasil['rubrik_penilaian'])}")

    assert hasil["jenis_dokumen"] == "Makalah Kuliah"
    assert "12 halaman" in hasil["target_halaman"]
    assert "Footnote" in hasil["gaya_sitasi"]
    assert len(hasil["pertanyaan_soal"]) >= 2
    assert len(hasil["rubrik_penilaian"]) >= 1

    action_plan = generate_action_plan(hasil)
    print("\n--- Contoh Action Plan yang Dihasilkan ---")
    print(action_plan[:400] + "...\n")
    print("[OK] Semua tes ekstraksi bedah_tugas.py LULUS!")


def main():
    parser = argparse.ArgumentParser(description="Ekstraktor & Penganalisis Instruksi Tugas Kuliah")
    parser.add_argument("input", nargs="?", help="Jalur berkas (.pdf, .docx, .txt, .md) atau teks tugas")
    parser.add_argument("--json", action="store_true", help="Keluarkan hasil dalam format JSON")
    parser.add_argument("--tes", action="store_true", help="Jalankan uji mandiri")
    args = parser.parse_args()

    if args.tes:
        run_self_test()
        return

    if not args.input:
        parser.print_help()
        return

    # Periksa apakah input adalah file atau teks langsung
    in_path = Path(args.input)
    if in_path.exists() and in_path.is_file():
        text = extract_text_from_file(str(in_path))
    else:
        text = args.input

    data = analyze_assignment_text(text)

    if args.json:
        print(json.dumps(data, indent=2, ensure_ascii=False))
    else:
        print(generate_action_plan(data))


if __name__ == "__main__":
    main()
