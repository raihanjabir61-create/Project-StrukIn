"""Build the concise ~25-page academic Final Project Report (DOCX) for StrukIn."""

from pathlib import Path
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Inches, Pt, RGBColor

ROOT = Path(r"c:\Users\ASUS\Downloads\Project Pemlan")
ASSETS = ROOT / "docs" / "report_assets"
USER_UPLOADS = Path(
    r"C:\Users\ASUS\.gemini\antigravity\brain\b483300b-b998-4188-b6e6-a683ee14bfd7\.user_uploaded"
)
OUT_DOCX = ROOT / "docs" / "LAPORAN_FINAL_PROJECT_STRUKIN_25HAL.docx"

NAVY = RGBColor(0x1E, 0x3A, 0x5F)
DARK = RGBColor(0x1E, 0x29, 0x3B)
MUTED = RGBColor(0x47, 0x55, 0x69)

FIG_COUNTER = 0
TBL_COUNTER = 0


def set_cell_shading(cell, fill_hex: str) -> None:
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def set_cell_margins(cell, top=55, bottom=55, left=90, right=90) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m, val in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def add_page_number_footer(section) -> None:
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run1 = p.add_run("Laporan Final Project Pemrograman Lanjut — StrukIn   |   Halaman ")
    run1.font.name = "Cambria"
    run1.font.size = Pt(9.5)
    run1.font.color.rgb = MUTED

    fldChar1 = parse_xml(r'<w:fldChar %s w:fldCharType="begin"/>' % nsdecls("w"))
    instrText = parse_xml(r'<w:instrText %s xml:space="preserve"> PAGE </w:instrText>' % nsdecls("w"))
    fldChar2 = parse_xml(r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls("w"))
    fldChar3 = parse_xml(r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls("w"))
    r = p.add_run()
    r.font.name = "Cambria"
    r.font.size = Pt(9.5)
    r._r.append(fldChar1)
    r._r.append(instrText)
    r._r.append(fldChar2)
    r._r.append(fldChar3)


def configure_document() -> Document:
    doc = Document()
    sec = doc.sections[0]
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(2.5)
    sec.bottom_margin = Cm(2.5)
    sec.left_margin = Cm(3.0)
    sec.right_margin = Cm(2.5)
    sec.different_first_page_header_footer = True
    add_page_number_footer(sec)

    normal = doc.styles["Normal"]
    normal.font.name = "Cambria"
    normal.font.size = Pt(12)
    normal.font.color.rgb = DARK
    normal.paragraph_format.line_spacing = 1.5
    normal.paragraph_format.space_after = Pt(5)
    normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    for level, size, sb, sa in [
        ("Heading 1", 14, 12, 5),
        ("Heading 2", 12.5, 9, 3),
        ("Heading 3", 11.5, 6, 2),
    ]:
        st = doc.styles[level]
        st.font.name = "Cambria"
        st.font.size = Pt(size)
        st.font.bold = True
        st.font.color.rgb = NAVY
        st.paragraph_format.space_before = Pt(sb)
        st.paragraph_format.space_after = Pt(sa)
        st.paragraph_format.line_spacing = 1.2
        st.paragraph_format.keep_with_next = True

    return doc


def add_p(doc: Document, text: str, bold: bool = False, italic: bool = False, align=WD_ALIGN_PARAGRAPH.JUSTIFY):
    p = doc.add_paragraph()
    p.alignment = align
    r = p.add_run(text)
    r.bold = bold
    r.italic = italic
    r.font.name = "Cambria"
    r.font.size = Pt(12)
    return p


def add_bullets(doc: Document, items: list[str]):
    for item in items:
        p = doc.add_paragraph(style="List Bullet")
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.space_after = Pt(3)
        r = p.add_run(item)
        r.font.name = "Cambria"
        r.font.size = Pt(12)


def add_numbered(doc: Document, items: list[str]):
    for item in items:
        p = doc.add_paragraph(style="List Number")
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.space_after = Pt(3)
        r = p.add_run(item)
        r.font.name = "Cambria"
        r.font.size = Pt(12)


def add_code(doc: Document, filename: str, code: str):
    p_lbl = add_p(doc, f"Potongan Kode — {filename}", bold=True)
    p_lbl.paragraph_format.space_after = Pt(2)
    p_lbl.paragraph_format.keep_with_next = True
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.cell(0, 0)
    set_cell_shading(cell, "F1F5F9")
    set_cell_margins(cell, top=70, bottom=70, left=110, right=110)
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.line_spacing = 1.1
    p.paragraph_format.space_after = Pt(0)
    r = p.add_run(code.strip("\n"))
    r.font.name = "Consolas"
    r.font.size = Pt(8.5)
    r.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)


def add_table(doc: Document, title: str, headers: list[str], rows: list[list[str]], col_widths=None):
    global TBL_COUNTER
    TBL_COUNTER += 1
    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.space_before = Pt(6)
    cap.paragraph_format.space_after = Pt(2)
    cap.paragraph_format.keep_with_next = True
    rc = cap.add_run(f"Tabel {TBL_COUNTER}. {title}")
    rc.bold = True
    rc.font.name = "Cambria"
    rc.font.size = Pt(10.5)

    tbl = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    tbl.style = "Table Grid"
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER

    for j, h in enumerate(headers):
        c = tbl.cell(0, j)
        set_cell_shading(c, "1E3A5F")
        set_cell_margins(c, top=55, bottom=55, left=80, right=80)
        p = c.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.line_spacing = 1.1
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(h)
        r.bold = True
        r.font.name = "Cambria"
        r.font.size = Pt(9.5)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        if col_widths:
            c.width = Cm(col_widths[j])

    for i, row in enumerate(rows):
        bg = "F8FAFC" if i % 2 == 1 else "FFFFFF"
        for j, val in enumerate(row):
            c = tbl.cell(i + 1, j)
            set_cell_shading(c, bg)
            set_cell_margins(c, top=45, bottom=45, left=80, right=80)
            p = c.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.line_spacing = 1.1
            p.paragraph_format.space_after = Pt(0)
            r = p.add_run(str(val))
            r.font.name = "Cambria"
            r.font.size = Pt(9.5)
            if col_widths:
                c.width = Cm(col_widths[j])
    return TBL_COUNTER


def add_figure(doc: Document, img_path: Path, title: str, note: str, width_in: float = 5.1):
    global FIG_COUNTER
    FIG_COUNTER += 1
    if img_path.exists():
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.space_before = Pt(4)
        p_img.paragraph_format.space_after = Pt(2)
        p_img.paragraph_format.keep_with_next = True
        p_img.add_run().add_picture(str(img_path), width=Inches(width_in))

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_after = Pt(1)
    rc = p_cap.add_run(f"Gambar {FIG_COUNTER}. {title}")
    rc.bold = True
    rc.font.name = "Cambria"
    rc.font.size = Pt(10.5)

    p_note = doc.add_paragraph()
    p_note.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_note.paragraph_format.space_after = Pt(5)
    rn = p_note.add_run(note)
    rn.italic = True
    rn.font.name = "Cambria"
    rn.font.size = Pt(9.5)
    rn.font.color.rgb = MUTED
    return FIG_COUNTER


def add_placeholder(doc: Document, text: str):
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    c = tbl.cell(0, 0)
    set_cell_shading(c, "FFFBEB")
    set_cell_margins(c, top=70, bottom=70, left=100, right=100)
    p = c.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(0)
    r = p.add_run(text)
    r.italic = True
    r.bold = True
    r.font.name = "Cambria"
    r.font.size = Pt(10)
    r.font.color.rgb = RGBColor(0x92, 0x40, 0x0E)


def add_toc_field(doc: Document):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    run = p.add_run()
    fldChar1 = parse_xml(r'<w:fldChar %s w:fldCharType="begin"/>' % nsdecls("w"))
    instrText = parse_xml(r'<w:instrText %s xml:space="preserve"> TOC \o "1-2" \h \z \u </w:instrText>' % nsdecls("w"))
    fldChar2 = parse_xml(r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls("w"))
    fldChar3 = parse_xml(r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls("w"))
    run._r.append(fldChar1)
    run._r.append(instrText)
    run._r.append(fldChar2)
    run._r.append(fldChar3)


def build_bagian_awal(doc: Document):
    for _ in range(2):
        doc.add_paragraph()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("LAPORAN FINAL PROJECT\nMATA KULIAH PEMROGRAMAN LANJUT")
    r.bold = True
    r.font.name = "Cambria"
    r.font.size = Pt(15)
    r.font.color.rgb = NAVY

    doc.add_paragraph()
    p2 = doc.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r2 = p2.add_run(
        "PENGEMBANGAN APLIKASI WEB STRUKIN\nUNTUK PENCATATAN DAN MONITORING PENGELUARAN OTOMATIS\nBERBASIS OCR DAN ARTIFICIAL INTELLIGENCE"
    )
    r2.bold = True
    r2.font.name = "Cambria"
    r2.font.size = Pt(14)

    p3 = doc.add_paragraph()
    p3.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r3 = p3.add_run("“StrukIn — Foto Struk, Jadi Laporan Keuangan”")
    r3.italic = True
    r3.font.name = "Cambria"
    r3.font.size = Pt(12.5)
    r3.font.color.rgb = MUTED

    for _ in range(4):
        doc.add_paragraph()

    p4 = doc.add_paragraph()
    p4.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r4 = p4.add_run(
        "Disusun Oleh:\n[Nama Lengkap Mahasiswa]  |  NIM: [NIM Mahasiswa]\n\n"
        "Dosen Pengampu / Asisten Praktikum:\n[Nama Dosen / Asisten Praktikum]\n\n"
        "[Program Studi] — [Fakultas]\n[Nama Perguruan Tinggi]\n2026"
    )
    r4.font.name = "Cambria"
    r4.font.size = Pt(11.5)
    doc.add_page_break()

    doc.add_heading("HALAMAN JUDUL & LEMBAR PENGESAHAN", level=1)
    add_p(
        doc,
        "Laporan Final Project Pemrograman Lanjut berjudul “Pengembangan Aplikasi Web StrukIn untuk Pencatatan dan Monitoring Pengeluaran Otomatis Berbasis OCR dan Artificial Intelligence” disusun oleh [Nama Mahasiswa] (NIM: [NIM Mahasiswa]) dan telah diperiksa serta disahkan pada [Hari, Tanggal Pengesahan].",
    )
    add_table(
        doc,
        "Lembar Persetujuan dan Pengesahan",
        ["Peran", "Nama & Nomor Induk", "Tanda Tangan"],
        [
            ["Mahasiswa Penyusun", "[Nama Mahasiswa]\nNIM: [NIM]", "\n( ______________________ )"],
            ["Dosen Pengampu / Asisten", "[Nama Dosen / Asisten]\nNIP/NIDN: [Nomor Induk]", "\n( ______________________ )"],
        ],
    )

    doc.add_heading("KATA PENGANTAR", level=1)
    add_p(
        doc,
        "Puji syukur penulis panjatkan kepada Tuhan Yang Maha Esa atas terselesaikannya laporan Final Project Pemrograman Lanjut berjudul “Pengembangan Aplikasi Web StrukIn untuk Pencatatan dan Monitoring Pengeluaran Otomatis Berbasis OCR dan Artificial Intelligence”. Aplikasi ini mengintegrasikan OCR, ekstraksi aturan, AI Evaluator, perhitungan total deterministik, PostgreSQL, WebSocket, serta perbandingan CSR/SSR dalam satu sistem utuh. Penulis menyadari laporan ini masih memerlukan kelengkapan bukti tangkapan layar uji browser tertentu dan terbuka terhadap kritik membangun.",
    )
    add_p(doc, "[Kota], Desember 2026 — Penulis", align=WD_ALIGN_PARAGRAPH.RIGHT)
    doc.add_page_break()

    doc.add_heading("DAFTAR ISI", level=1)
    add_toc_field(doc)
    doc.add_heading("DAFTAR GAMBAR & DAFTAR TABEL", level=2)
    add_bullets(doc, [
        "Gambar 1–5: Use Case, Activity Diagram, Arsitektur Sistem, ERD (6 Tabel), dan Alur Pemrosesan Struk (Bab III).",
        "Gambar 6–8: Tampilan Halaman Review Struk, Dashboard Pengeluaran, dan Laporan Bulanan (Bab IV).",
        "Tabel 1–10: Pengesahan, Kebutuhan Fungsional, Tabel DB, Endpoint API, Pemetaan 10 Materi, Lighthouse CSR vs SSR, OCR Struk Nyata, Retry/Fallback, Evaluasi 10 Materi, dan Daftar Bukti Belum Lengkap.",
    ])
    doc.add_page_break()


def build_bab1(doc: Document):
    doc.add_heading("BAB I — PENDAHULUAN", level=1)

    doc.add_heading("1.1 Latar Belakang", level=2)
    add_p(
        doc,
        "Pencatatan pengeluaran pribadi secara manual dari struk belanja menyita waktu dan rentan kesalahan ketik pada nama barang, kuantitas, harga satuan, diskon, pajak, service charge, maupun total akhir. Ketika struk menumpuk dari berbagai toko, pengguna kesulitan mengelompokkan transaksi per kategori dan memantau laporan pengeluaran berkala. Teknologi Optical Character Recognition (OCR) dan Artificial Intelligence (AI) membantu membaca teks struk secara otomatis, namun tetap berisiko salah baca pada cetakan thermal pudar. Oleh sebab itu, StrukIn menerapkan pendekatan human-in-the-loop: OCR dan ekstraksi aturan menyusun data awal, pengguna memeriksa serta mengoreksi pada halaman review, dan backend menghitung total akhir secara deterministik sambil mengintegrasikan sepuluh materi praktikum Pemrograman Lanjut.",
    )

    doc.add_heading("1.2 Identifikasi & Rumusan Masalah", level=2)
    add_bullets(doc, [
        "Bagaimana merancang StrukIn agar mampu membaca foto struk (berbagai format minimarket, kafe, restoran) dan mengekstrak item serta komponen biaya secara terstruktur?",
        "Bagaimana menjamin ketepatan perhitungan total akhir melalui validasi pengguna dan perhitungan deterministik di backend PostgreSQL?",
        "Bagaimana mengintegrasikan sepuluh materi praktikum Pemrograman Lanjut secara nyata dan mengevaluasi hasil uji OCR, retry/fallback, WebSocket, serta CSR vs SSR?",
    ])

    doc.add_heading("1.3 Batasan Masalah, Tujuan & Manfaat", level=2)
    add_bullets(doc, [
        "Batasan: Aplikasi web akademik (Next.js, FastAPI, PostgreSQL, Node.js Socket.IO) untuk pengeluaran pribadi; upload JPG/PNG/WEBP maks 5 MB; OCR & AI bukan sumber kebenaran mutlak; perhitungan uang memakai Python Decimal di backend.",
        "Tujuan & Manfaat: Mempercepat pencatatan pengeluaran dari struk, mencegah kehilangan item/biaya, menyajikan dashboard serta laporan bulanan, dan membuktikan implementasi 10 materi praktikum untuk Oral Code Defense.",
    ])

    doc.add_heading("1.4 Tahapan Metodologi Pengembangan", level=2)
    add_numbered(doc, [
        "Perencanaan & Analisis: Penyusunan StrukIn_Project_Brief_AI.md, PRD.md, USE-CASE.md, ARCHITECTURE.md, ERD.md, dan TEST-PLAN.md.",
        "Setup Git & Lingkungan: Inisialisasi branch main, fitur terpisah (feat/audit-log, feat/database, feat/api, feat/websocket, feat/csr-ssr) dengan merge --no-ff, tag v1.0.0, .gitignore, dan .env.example.",
        "Implementasi Backend & Database: Model SQLAlchemy 6 tabel, migrasi Alembic (0001_initial_schema & 0002_add_transaction_cost_breakdown), 3-layer architecture, Audit Log, AI Evaluator, dan Retry/Fallback.",
        "Implementasi Frontend & WebSocket: Halaman Next.js (/dashboard, /receipts/upload, /receipts/[id]/review, /transactions, /reports, /monitoring, /csr, /ssr) dan server Node.js + Socket.IO.",
        "Revisi Pipeline OCR & Total Deterministik: Perbaikan OpenCV preprocessing, SmartLocalOCRProvider, RuleBasedReceiptExtractor, dan review UI (branch fix/ocr-and-totals, commit 854bdf0).",
        "Pengujian & Dokumentasi: Eksekusi ruff, pytest, vitest, next build, uji foto struk nyata di storage/receipts/, dan penyusunan laporan akhir.",
    ])


def build_bab2(doc: Document):
    doc.add_heading("BAB II — LANDASAN TEORI DAN TEKNOLOGI", level=1)
    groups = [
        ("2.1 Stack Aplikasi Web (Python, TypeScript, Next.js, FastAPI, REST API, Pydantic)",
         "StrukIn memisahkan frontend Next.js 15.5.31 (TypeScript/React App Router untuk CSR dan SSR) dengan backend FastAPI (Python 3.12) melalui REST API JSON dan dokumentasi Swagger UI (/docs). Pydantic v2 memvalidasi skema request/response serta output AI Evaluator."),
        ("2.2 Basis Data Relasional (PostgreSQL, SQLAlchemy ORM, Alembic)",
         "PostgreSQL menjamin integritas referensial Foreign Key dan presisi angka keuangan Numeric(14, 2). SQLAlchemy ORM memetakan 6 entitas dan mencegah SQL Injection, sedangkan Alembic mengelola evolusi skema secara terversi (revisi 0001 dan 0002)."),
        ("2.3 Paradigma OOP, Prinsip SOLID, Immutable Data Structure & Audit Log",
         "Kode backend menerapkan SRP, OCP, LSP, ISP, dan DIP melalui abstraksi abc.ABC dan constructor injection. Audit Log memadukan namedtuple LogEntry (immutable), Counter (frekuensi status), defaultdict(list) (endpoint per status), dan set (IP unik) di MemoryLogTracker bersama tabel audit_logs."),
        ("2.4 Pipeline OCR, Ekstraksi Informasi, AI Evaluator, serta Retry & Fallback",
         "Citra struk diproses dengan OpenCV/Pillow lalu dibaca oleh RapidOCRProvider, TesseractOCRProvider, atau GeminiVisionOCRProvider. RuleBasedReceiptExtractor memetakan item dan komponen biaya, IAIEvaluator memvalidasi kelengkapan (GradingSummary), dan RetryExecutor menangani error sementara (maks 3x exponential backoff) sebelum mengaktifkan fallback."),
        ("2.5 Real-Time WebSocket (Socket.IO) serta CSR, SSR & Google Lighthouse",
         "Node.js + Socket.IO menyediakan komunikasi full-duplex (online_count dan server push 5 detik). Sementara itu, perbandingan Client-Side Rendering (/csr) dan Server-Side Rendering (/ssr) dievaluasi via Google Lighthouse berdasarkan metrik FCP, LCP, TBT, CLS, Speed Index, dan Performance Score."),
    ]
    for title, body in groups:
        doc.add_heading(title, level=2)
        add_p(doc, body)


def build_bab3(doc: Document):
    doc.add_page_break()
    doc.add_heading("BAB III — ANALISIS DAN PERANCANGAN SISTEM", level=1)

    doc.add_heading("3.1 Gambaran Umum, Kebutuhan Fungsional & Nonfungsional", level=2)
    add_p(
        doc,
        "StrukIn melibatkan dua aktor: Pengguna (registrasi, login, upload struk, review/koreksi, CRUD transaksi & kategori, melihat dashboard/laporan) dan Sistem (OCR, ekstraksi, evaluasi AI, retry/fallback, audit log, dan broadcast WebSocket). Secara nonfungsional, sistem menerapkan hashing PBKDF2-HMAC-SHA256, token HMAC-SHA256 via SECRET_TOKEN, isolasi user_id di backend, serta Python Decimal.",
    )
    add_table(
        doc,
        "Daftar Kebutuhan Fungsional StrukIn",
        ["Kode", "Kebutuhan Fungsional", "Endpoint / Halaman Terkait"],
        [
            ["FR-01", "Registrasi, login, dan profil pengguna (Bearer token)", "POST /api/auth/register, /login, GET /me"],
            ["FR-02", "Upload foto struk (validasi format & ukuran maks 5 MB)", "POST /api/receipts/upload (/receipts/upload)"],
            ["FR-03", "OpenCV, OCR, ekstraksi biaya, evaluasi AI, retry/fallback", "ReceiptProcessingService + RetryExecutor"],
            ["FR-04", "Review, peringatan konsistensi, dan koreksi hasil struk", "/receipts/[id]/review, POST /confirm"],
            ["FR-05", "CRUD transaksi, kategori, dan rincian komponen biaya", "/api/transactions, /api/categories"],
            ["FR-06", "Dashboard ringkasan & laporan pengeluaran bulanan", "/api/dashboard/*, /api/reports/*"],
            ["FR-07", "Audit log in-memory & PostgreSQL", "GET /api/audit-logs"],
            ["FR-08", "Real-time monitoring WebSocket & benchmark CSR/SSR", "websocket-server (:4000), /monitoring, /csr, /ssr"],
        ],
        col_widths=[1.6, 8.2, 5.2],
    )

    doc.add_heading("3.2 Use Case & Activity Diagram", level=2)
    add_figure(doc, ASSETS / "diagram_use_case.png", "Use Case Diagram Sistem StrukIn", "Interaksi aktor Pengguna dan Sistem StrukIn pada 8 use case utama.", width_in=5.0)
    add_figure(doc, ASSETS / "diagram_activity.png", "Activity Diagram Alur Scan Struk hingga Penyimpanan Transaksi", "Alur lintas Pengguna, Frontend Next.js, dan Backend FastAPI.", width_in=5.2)

    doc.add_heading("3.3 Arsitektur Sistem & Perancangan Database (ERD)", level=2)
    add_figure(doc, ASSETS / "diagram_architecture.png", "Arsitektur Sistem Terintegrasi StrukIn", "Pemisahan Frontend Next.js, Backend FastAPI 3-Layer, PostgreSQL, OCR/AI, dan Node.js Socket.IO.", width_in=5.2)
    add_figure(doc, ASSETS / "diagram_erd.png", "Entity Relationship Diagram (ERD) Database StrukIn", "Enam tabel PostgreSQL beserta kolom rincian biaya hasil migrasi Alembic 0002.", width_in=5.2)
    add_table(
        doc,
        "Ringkasan Tabel Database PostgreSQL StrukIn",
        ["Tabel", "PK & FK", "Fungsi Utama"],
        [
            ["users", "PK id", "Profil pengguna dan hash password"],
            ["categories", "PK id; FK user_id", "Kategori pengeluaran bawaan dan custom"],
            ["receipts", "PK id; FK user_id", "Path file struk, teks OCR, JSON ekstraksi, evaluasi, status fallback"],
            ["transactions", "PK id; FK user_id, receipt_id, category_id", "Header transaksi, items_subtotal, discount, tax, service, other_charges, rounding, total_amount"],
            ["transaction_items", "PK id; FK transaction_id", "Rincian barang, kuantitas, harga satuan, dan subtotal"],
            ["audit_logs", "PK id; FK user_id", "Riwayat aktivitas & HTTP request permanen"],
        ],
        col_widths=[3.0, 4.5, 7.5],
    )

    doc.add_heading("3.4 Perancangan API & Alur Pemrosesan Struk", level=2)
    add_table(
        doc,
        "Daftar Endpoint REST API FastAPI StrukIn",
        ["Method", "Endpoint", "Fungsi", "Status"],
        [
            ["GET", "/health", "Status API dan koneksi PostgreSQL", "200"],
            ["POST / GET", "/api/auth/register, /login, /me", "Autentikasi dan profil pengguna", "201 / 200"],
            ["GET/POST/PUT/DEL", "/api/categories, /{id}", "CRUD kategori pengeluaran", "200 / 201"],
            ["POST / GET / DEL", "/api/receipts/upload, /{id}/result, /{id}/confirm", "Upload, OCR/AI, review, konfirmasi", "201 / 200"],
            ["POST/GET/PUT/DEL", "/api/transactions, /{id}", "CRUD transaksi & detail item", "201 / 200"],
            ["GET", "/api/dashboard/public-overview, /summary, /categories, /trends", "Ringkasan CSR/SSR & dashboard", "200"],
            ["GET", "/api/reports/monthly, /transactions, /api/audit-logs", "Laporan bulanan & audit log", "200"],
        ],
        col_widths=[2.8, 5.8, 4.8, 1.6],
    )
    add_figure(doc, ASSETS / "diagram_receipt_flow.png", "Alur Pemrosesan Struk hingga Dashboard & Laporan", "Tahapan dari upload foto hingga perhitungan deterministik dan pembaruan laporan.", width_in=4.8)


def build_bab4(doc: Document):
    doc.add_page_break()
    doc.add_heading("BAB IV — IMPLEMENTASI SISTEM", level=1)

    doc.add_heading("4.1 Lingkungan & Struktur Proyek Aktual", level=2)
    add_p(
        doc,
        "Aplikasi dikembangkan di Windows 11 menggunakan Python 3.12 (FastAPI, SQLAlchemy 2, Alembic, Pydantic v2, OpenCV, RapidOCR, PyTesseract, Pytest, Ruff), Node.js 22 (Next.js 15.5.31, TypeScript, Tailwind CSS, Framer Motion, Socket.IO, Vitest), dan PostgreSQL (strukin_db). Struktur folder dibagi menjadi backend/app/ (presentation, business_logic, data_access, receipt_processing, ai_evaluator, audit_log, retry_fallback, models, schemas), frontend/app/, websocket-server/src/server.js, docs/, logs/, dan storage/receipts/.",
    )

    doc.add_heading("4.2 Implementasi Antarmuka Pengguna", level=2)
    add_p(
        doc,
        "Antarmuka mencakup halaman autentikasi (/login, /register), /dashboard, /receipts/upload, /receipts/[id]/review (koreksi item, diskon, pajak, service, biaya lain, pembulatan, dan peringatan selisih), /transactions, /transactions/[id], /reports, /monitoring, serta /csr dan /ssr.",
    )
    add_figure(doc, USER_UPLOADS / "media_1797528670271_a64bba05.png", "Tampilan Halaman Review & Koreksi Hasil Struk", "Tangkapan layar antarmuka /receipts/[id]/review sebelum penambahan panel rincian biaya revisi terbaru.", width_in=4.4)
    add_figure(doc, USER_UPLOADS / "media_1797538402416_88ed767d.png", "Tampilan Halaman Dashboard Pengeluaran StrukIn", "Menampilkan ringkasan pengeluaran, kategori, dan transaksi terbaru.", width_in=4.4)
    add_figure(doc, USER_UPLOADS / "media_1797538429514_dccfd250.png", "Tampilan Halaman Laporan Pengeluaran Periode", "Ringkasan pengeluaran terfilter per bulan dan tahun.", width_in=4.4)

    doc.add_heading("4.3 Implementasi Backend, Database, OCR & Ekstraksi", level=2)
    add_p(
        doc,
        "Pada backend/app/main.py, middleware HTTP merekam seluruh request ke MemoryLogTracker, sementara backend/app/presentation/dependencies.py menginjeksikan repository SQLAlchemy, OCR provider, extractor, dan evaluator. Revisi terbaru di image_preprocessor.py menjaga tepi kiri/kanan struk (skip crop jika area_ratio > 0.88 + margin proporsional) dan menambahkan enhance_for_rapidocr (upscale + CLAHE ringan). SmartLocalOCRProvider mengevaluasi kualitas RapidOCR dan melakukan fallback ke TesseractOCRProvider bila kualitas rendah. RuleBasedReceiptExtractor mendukung simbol '×', membersihkan barcode 8–14 digit, membaca item 2 baris minimarket, memisahkan diskon item vs diskon struk, mendeteksi tax_included agar tidak dihitung ganda, dan mengisi unidentified_fields serta warnings. Perhitungan total akhir dijalankan secara deterministik oleh TransactionService.calculate_grand_total dan disimpan pada kolom tabel transactions hasil migrasi Alembic 0002.",
    )

    doc.add_heading("4.4 Implementasi AI Evaluator, Retry/Fallback, WebSocket, CSR/SSR & Git", level=2)
    add_p(
        doc,
        "MockAIEvaluator dan StrictCompletenessEvaluator mengimplementasikan IAIEvaluator dengan output GradingSummary tervalidasi Pydantic. RetryExecutor menangani TransientServiceError hingga maksimal 3 kali retry dengan jeda eksponensial dan mencatat log JSONL ke logs/retry_fallback.jsonl. Server Node.js + Socket.IO (websocket-server/src/server.js) mengelola online_count, event koneksi/putus, dan server push 5 detik ke /monitoring. Halaman /csr mengambil data di browser (useEffect) dengan loading/error state, sedangkan /ssr merender HTML lengkap di server (force-dynamic). Pengelolaan versi memakai Git branch --no-ff, tag v1.0.0 dan backup-sebelum-perbaikan-ocr, serta GitHub Actions (.github/workflows/ci.yml).",
    )


def build_bab5(doc: Document):
    doc.add_page_break()
    doc.add_heading("BAB V — PENERAPAN SEPULUH MATERI PRAKTIKUM", level=1)

    add_table(
        doc,
        "Pemetaan Sepuluh Materi Praktikum dalam Kode StrukIn",
        ["Materi", "Komponen / File Utama di Repository", "Pengujian"],
        [
            ["1. Immutable & Audit Log", "LogEntry, ILogTracker, MemoryLogTracker, AuditService, audit_logs", "test_materi1_audit_log.py"],
            ["2. Lima Prinsip SOLID", "interfaces/*, ReceiptProcessingService, Mock/StrictEvaluator, OCR adapters", "test_materi2_solid.py"],
            ["3. Git & Env Config", ".gitignore, .env.example, config.py (SECRET_TOKEN), .github/workflows/ci.yml", "git log / tag / branch"],
            ["4. Layered Architecture", "presentation/, business_logic/, data_access/, exceptions.py", "test_api_integration.py"],
            ["5. Database PostgreSQL", "models/entities.py, database/session.py, alembic/versions/0001 & 0002", "test_api_integration.py"],
            ["6. REST API & Pydantic", "presentation/routes/*.py, schemas/*.py, Swagger /docs", "test_api_integration.py"],
            ["7. AI Evaluator", "IAIEvaluator, GradingSummary, MockAIEvaluator, StrictCompletenessEvaluator", "test_materi7_evaluator.py"],
            ["8. Retry & Fallback", "RetryExecutor, TransientServiceError, logs/retry_fallback.jsonl", "test_materi8_retry_fallback.py"],
            ["9. WebSocket Real-Time", "websocket-server/src/server.js, frontend/app/monitoring/page.tsx", "Uji 2 klien (Manual)"],
            ["10. CSR, SSR & Lighthouse", "frontend/app/csr/page.tsx, frontend/app/ssr/page.tsx, BenchmarkDashboardView", "Vitest & Lighthouse"],
        ],
        col_widths=[3.8, 7.2, 4.0],
    )

    materi_items = [
        ("5.1 Materi 1 — Python Immutable Data Structure & Audit Log",
         "Tujuan: Mencatat, mengelompokkan, dan menganalisis aktivitas HTTP serta menyimpannya ke DB. Konsep: namedtuple LogEntry (immutable), abc.ABC ILogTracker, Counter (frekuensi status 200/404/500), defaultdict(list) (endpoint per status), set (IP unik), serta tabel audit_logs. File: log_tracker.py, memory_tracker.py, audit_service.py, audit_routes.py. Cara kerja: Middleware di main.py merekam setiap request ke shared_memory_tracker, sementara AuditService menyimpan aksi penting ke PostgreSQL. Hasil: test_materi1_audit_log.py lulus (Terpenuhi dan terverifikasi)."),
        ("5.2 Materi 2 — Lima Prinsip SOLID",
         "Tujuan: Menjaga kode modular dan mudah diperluas. Penerapan: SRP (pemisahan service, extractor, evaluator, repository); OCP (penambahan SmartLocalOCRProvider, RapidOCRProvider, GeminiVisionOCRProvider, dan StrictCompletenessEvaluator tanpa mengubah ReceiptProcessingService); LSP (seluruh adapter mematuhi kontrak tanpa isinstance()); ISP (interface spesifik IOCRProvider, IReceiptExtractor, IAIEvaluator, ILogTracker); DIP (constructor injection via dependencies.py). Hasil: test_materi2_solid.py lulus (Terpenuhi dan terverifikasi)."),
        ("5.3 Materi 3 — Git Version Control & Environment Configuration",
         "Tujuan: Mengelola versi kode terstruktur dan mengamankan rahasia konfigurasi. Penerapan: Branch main, feat/* di-merge dengan --no-ff, fix/ocr-and-totals (854bdf0), tag v1.0.0 dan backup-sebelum-perbaikan-ocr; .gitignore melindungi .venv/, .env, node_modules/, .next/; config.py memuat SECRET_TOKEN dan DATABASE_URL via python-dotenv; CI berjalan di .github/workflows/ci.yml. Hasil: Terverifikasi pada repository Git (Terpenuhi dan terverifikasi)."),
        ("5.4 Materi 4 — Layered Architecture & Error Handling",
         "Tujuan: Memisahkan tanggung jawab presentation, business_logic, dan data_access serta menangani error bisnis. Penerapan: presentation/routes/* & exception_handlers.py menangkap domain error (ReceiptNotFoundError, InvalidReceiptFileError, OwnershipError) menjadi HTTP status yang tepat; business_logic menegakkan aturan minimal 1 item, qty > 0, harga >= 0, dan total deterministik. Hasil: test_api_integration.py lulus (Terpenuhi dan terverifikasi)."),
        ("5.5 Materi 5 — Database Design & Integration (PostgreSQL)",
         "Tujuan: Menyimpan data permanen secara relasional. Penerapan: 6 tabel SQLAlchemy pada entities.py (users, categories, receipts, transactions, transaction_items, audit_logs), migrasi Alembic 0001 dan 0002 sudah dijalankan di PostgreSQL strukin_db, dengan isolasi kepemilikan user_id pada setiap operasi CRUD dan dashboard. Hasil: Teruji via Alembic dan test_api_integration.py (Terpenuhi dan terverifikasi)."),
        ("5.6 Materi 6 — REST API & Pydantic dengan FastAPI",
         "Tujuan: Menyediakan endpoint tervalidasi dan terdokumentasi otomatis. Penerapan: Endpoint POST/GET/PUT/DELETE pada 6 router dengan skema Pydantic di schemas/*.py dan Swagger UI di http://localhost:8000/docs. Hasil: Pengujian request valid (200/201) dan invalid (422/401/403/404) lulus di pytest (Terpenuhi dan terverifikasi; lengkapi screenshot /docs)."),
        ("5.7 Materi 7 — AI Evaluator dengan Pydantic & Abstract Interface",
         "Tujuan: Evaluasi otomatis hasil ekstraksi bebas vendor. Penerapan: IAIEvaluator dan skema GradingSummary (grade A–D, similarity_score 0.0–1.0, notes) diimplementasikan oleh MockAIEvaluator dan StrictCompletenessEvaluator. Hasil: test_materi7_evaluator.py memverifikasi output valid, ValidationError, dan substitusi evaluator (Terpenuhi dan terverifikasi)."),
        ("5.8 Materi 8 — Retry, Exponential Backoff & Fallback",
         "Tujuan: Menangani kegagalan layanan sementara secara aman. Penerapan: RetryExecutor mengulang maksimal 3 kali (jeda base_delay * 2^(attempt-1)), menulis structured JSON log ke logs/retry_fallback.jsonl, lalu mengaktifkan fallback bertanda fallback_activated=True. Hasil: 4 skenario wajib lulus di test_materi8_retry_fallback.py (Terpenuhi dan terverifikasi)."),
    ]
    for h, body in materi_items:
        doc.add_heading(h, level=2)
        add_p(doc, body)

    add_code(
        doc,
        "backend/app/audit_log/memory_tracker.py & retry_executor.py (Ringkasan Materi 1 & 8)",
        """class MemoryLogTracker(ILogTracker):
    def __init__(self) -> None:
        self._history: list[LogEntry] = []
        self._status_counts: Counter[int] = Counter()
        self._endpoints_by_status: defaultdict[int, list[str]] = defaultdict(list)
        self._unique_ips: set[str] = set()

# RetryExecutor: delay = self.base_delay * (2 ** (attempt - 1)), max_retries = 3""",
    )

    doc.add_heading("5.9 Materi 9 — WebSocket & Real-Time Monitoring", level=2)
    add_p(
        doc,
        "Server Node.js + Socket.IO (websocket-server/src/server.js, port 4000) melacak online_count, memancarkan event client_connected/client_disconnected dengan timestamp ISO-8601, dan menjalankan setInterval tiap 5 detik untuk event server_update ke halaman /monitoring. Status: Terimplementasi penuh dan lolos next build, namun bukti screenshot uji 2 tab browser bersamaan masih perlu dilengkapi.",
    )
    add_placeholder(doc, "[Sisipkan Screenshot Pengujian WebSocket 2 Tab Browser di Halaman /monitoring di sini]")

    doc.add_heading("5.10 Materi 10 — CSR, SSR & Google Lighthouse", level=2)
    add_p(
        doc,
        "Halaman /csr melakukan fetch data di browser setelah mount, sedangkan /ssr merender HTML lengkap di server Next.js. Keduanya memakai BenchmarkDashboardView agar perbandingan adil.",
    )
    add_table(
        doc,
        "Hasil Pengujian Lighthouse CSR vs SSR",
        ["Metrik", "CSR (/csr)", "SSR (/ssr)"],
        [
            ["Performance Score", "62", "70"],
            ["First Contentful Paint (FCP)", "5,0 s", "2,9 s"],
            ["Largest Contentful Paint (LCP)", "5,0 s", "2,9 s"],
            ["Total Blocking Time (TBT)", "190 ms", "500 ms"],
            ["Cumulative Layout Shift (CLS)", "0", "0,001"],
            ["Speed Index", "8,9 s", "8,5 s"],
        ],
        col_widths=[6.0, 4.5, 4.5],
    )
    add_p(
        doc,
        "Analisis Objektif & Catatan Fast 3G: SSR unggul pada FCP/LCP (2,9 s vs 5,0 s) dan Performance Score (70 vs 62) karena konten awal sudah tersedia pada HTML dari server, namun memiliki TBT lebih tinggi (500 ms vs 190 ms). Pengaturan throttling Fast 3G dan screenshot asli Lighthouse belum terlampir di repository sehingga perlu dikonfirmasi bersama lampiran gambar.",
    )
    add_placeholder(doc, "[Sisipkan Screenshot Hasil Audit Lighthouse Halaman /csr dan /ssr (Fast 3G) di sini]")


def build_bab6(doc: Document):
    doc.add_page_break()
    doc.add_heading("BAB VI — PENGUJIAN DAN EVALUASI SISTEM", level=1)

    doc.add_heading("6.1 Hasil Pengujian Otomatis (Backend & Frontend)", level=2)
    add_bullets(doc, [
        "Backend Linter (ruff check app tests): All checks passed!",
        "Backend Unit & Integration Tests (pytest -v): 27 passed (termasuk 9 uji format struk nyata pada test_receipt_extractor_real_formats.py).",
        "Frontend Unit Test (vitest run): 1 passed (1) pada BenchmarkDashboardView.test.tsx.",
        "Frontend Production Build (next build): 13 route terkompilasi sukses tanpa error.",
    ])

    doc.add_heading("6.2 Hasil Pengujian OCR pada Foto Struk Nyata (storage/receipts/)", level=2)
    add_table(
        doc,
        "Hasil Pengujian OCR Sebelum vs Sesudah Perbaikan",
        ["Foto Struk", "Sebelum Perbaikan", "Sesudah Perbaikan"],
        [
            ["Pasar Kopi Indonesia\n(53d538c5...jpeg)", "2 item (Rp49.000), 1 item hilang, Service & Pembulatan terlewat", "3 item (items_subtotal=77.000), service_charge=3.850, rounding=150, total=81.000"],
            ["Pasar Kopi (crop)\n(e6331aa2...jpeg)", "Tepi kiri terpotong -> 6 item salah, total=238.850", "3 item (77.000), service_charge=3.850, rounding=150, total=81.000"],
            ["Grand Hertasning\n(93fc34e3...jpeg)", "Barcode menempel ke qty -> 10 item, total=3411810812124642790", "11 item terbaca, items_subtotal=144.000, total=144.000"],
            ["Alfamart (7b08...png)", "6 item, total=38.000", "6 item terbaca, items_subtotal=38.000, total=38.000"],
        ],
        col_widths=[4.0, 5.5, 5.5],
    )
    add_p(
        doc,
        "Keterbatasan Nyata: Pada foto Pasar Kopi Indonesia (53d538c5...jpeg), cetakan thermal yang pudar membuat RapidOCR membaca Pembulatan sebagai 150 (aslinya 450) dan TOTAL sebagai 81.000 (aslinya 81.300). Oleh karena itu, koreksi manual pada /receipts/[id]/review tetap esensial.",
    )

    doc.add_heading("6.3 Pengujian Retry/Fallback & Evaluasi Pemenuhan 10 Materi", level=2)
    add_table(
        doc,
        "Hasil Pengujian 4 Skenario Retry, Exponential Backoff, dan Fallback",
        ["Skenario", "Hasil Aktual", "Status"],
        [
            ["1. Sukses percobaan ke-1", "Berhasil tanpa delay, fallback_activated=False", "Lulus"],
            ["2. Gagal sementara 2x -> sukses ke-3", "Jeda backoff 0.5s lalu 1.0s, akhirnya sukses", "Lulus"],
            ["3. Retry habis (maks 3x retry)", "4 percobaan tercatat di JSONL, fallback aktif", "Lulus"],
            ["4. Error permanen (InvalidReceiptFileError)", "Langsung gagal tanpa retry", "Lulus"],
        ],
        col_widths=[5.5, 7.5, 2.0],
    )
    add_table(
        doc,
        "Evaluasi Pemenuhan Sepuluh Materi Praktikum",
        ["No.", "Materi", "Bukti Pengujian", "Status"],
        [
            ["1–8", "Audit Log, SOLID, Git/Env, Layered, PostgreSQL, REST API, AI Evaluator, Retry/Fallback", "ruff, 27 pytest, git log, alembic upgrade head", "Terpenuhi dan terverifikasi"],
            ["9", "WebSocket Real-Time Monitoring", "Kode selesai; screenshot 2 klien belum ada", "Terimplementasi tetapi bukti belum lengkap"],
            ["10", "CSR, SSR & Lighthouse", "Data metrik ada; screenshot & bukti Fast 3G belum ada", "Terimplementasi tetapi bukti belum lengkap"],
        ],
        col_widths=[1.2, 5.2, 4.8, 3.8],
    )


def build_bab7_8_lampiran(doc: Document):
    doc.add_page_break()
    doc.add_heading("BAB VII — PANDUAN PENGGUNAAN APLIKASI", level=1)
    add_numbered(doc, [
        "Persiapan: Jalankan PostgreSQL, Backend FastAPI (:8000), WebSocket Server (:4000), dan Frontend Next.js (:3000).",
        "Registrasi & Login: Daftar akun pada /register lalu masuk melalui /login.",
        "Upload & Proses Struk: Unggah foto struk (JPG/PNG/WEBP <= 5 MB) pada /receipts/upload untuk menjalankan OpenCV, OCR, ekstraksi biaya, dan evaluasi AI.",
        "Review, Koreksi & Simpan: Periksa item, diskon, pajak, service, biaya lain, pembulatan, dan peringatan pada /receipts/[id]/review sebelum klik 'Konfirmasi & Simpan Transaksi'.",
        "Kelola Transaksi, Dashboard & Laporan: Kelola data pada /transactions dan /transactions/[id], pantau ringkasan di /dashboard, dan filter laporan bulanan di /reports.",
        "Monitoring & CSR/SSR: Pantau WebSocket real-time di /monitoring serta bandingkan rendering di /csr dan /ssr.",
    ])

    doc.add_heading("BAB VIII — KESIMPULAN DAN SARAN", level=1)
    doc.add_heading("8.1 Kesimpulan", level=2)
    add_bullets(doc, [
        "StrukIn berhasil dibangun dengan integrasi Next.js, FastAPI, PostgreSQL, dan Node.js Socket.IO untuk mencatat pengeluaran dari foto struk secara semi-otomatis dengan perhitungan total deterministik di backend.",
        "Delapan materi praktikum (Materi 1–8) telah terverifikasi penuh melalui pengujian otomatis, sementara Materi 9 dan 10 telah terimplementasi dan menunggu pelengkapan screenshot uji 2 klien serta Lighthouse Fast 3G.",
        "Perbaikan pipeline OCR meningkatkan ekstraksi item dan komponen biaya pada foto struk nyata di storage/receipts/, dengan tetap menjaga peran koreksi pengguna pada cetakan thermal pudar.",
    ])
    doc.add_heading("8.2 Saran", level=2)
    add_p(
        doc,
        "Melengkapi screenshot Swagger UI, WebSocket 2 tab, dan Lighthouse Fast 3G sebelum pengumpulan, serta melanjutkan ke tahap hosting publik (Vercel + Railway/Render/VPS) apabila fasilitas tersedia.",
    )

    doc.add_heading("DAFTAR PUSTAKA", level=1)
    add_bullets(doc, [
        "FastAPI (https://fastapi.tiangolo.com/), Pydantic V2 (https://docs.pydantic.dev/), SQLAlchemy 2.0 (https://docs.sqlalchemy.org/), Alembic (https://alembic.sqlalchemy.org/), PostgreSQL (https://www.postgresql.org/docs/).",
        "Next.js Documentation (https://nextjs.org/docs), Socket.IO Documentation (https://socket.io/docs/), Chrome Lighthouse (https://developer.chrome.com/docs/lighthouse/).",
        "Martin, R. C. (2017). Clean Architecture: A Craftsman's Guide to Software Structure and Design. Prentice Hall.",
    ])
    doc.add_page_break()

    doc.add_heading("LAMPIRAN", level=1)
    add_table(
        doc,
        "Daftar Bukti yang Masih Perlu Dilengkapi Sebelum Pengumpulan",
        ["No.", "Jenis Bukti", "Lokasi Penyisipan"],
        [
            ["1", "Identitas Mahasiswa & Dosen", "Halaman Sampul & Lembar Pengesahan"],
            ["2", "Screenshot Swagger UI (/docs)", "Subbab 5.6 / Lampiran"],
            ["3", "Screenshot WebSocket 2 Tab (/monitoring)", "Subbab 5.9 (online_count & push 5 detik)"],
            ["4", "Screenshot Lighthouse /csr & /ssr (Fast 3G)", "Subbab 5.10"],
            ["5", "Screenshot PostgreSQL & GitHub Actions CI", "Lampiran Tambahan"],
        ],
        col_widths=[1.0, 5.8, 8.2],
    )
    add_code(
        doc,
        "Panduan Menjalankan Aplikasi & Pengujian",
        """cd backend && alembic upgrade head && uvicorn app.main:app --reload --port 8000
cd websocket-server && npm install && npm start
cd frontend && npm install && npm run dev
# Uji Otomatis: cd backend && ruff check app tests && pytest -v | cd frontend && npm test && npm run build""",
    )


def main():
    doc = configure_document()
    build_bagian_awal(doc)
    build_bab1(doc)
    build_bab2(doc)
    build_bab3(doc)
    build_bab4(doc)
    build_bab5(doc)
    build_bab6(doc)
    build_bab7_8_lampiran(doc)
    doc.save(OUT_DOCX)
    print("Saved DOCX:", OUT_DOCX)


if __name__ == "__main__":
    main()
