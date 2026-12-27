"""Generate clean, high-resolution academic diagrams for StrukIn Final Project Report."""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = Path(r"c:\Users\ASUS\Downloads\Project Pemlan\docs\report_assets")
OUT_DIR.mkdir(parents=True, exist_ok=True)


def get_font(size: int, bold: bool = False):
    candidates = [
        r"C:\Windows\Fonts\cambriab.ttf" if bold else r"C:\Windows\Fonts\cambria.ttc",
        r"C:\Windows\Fonts\seguisb.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                continue
    return ImageFont.load_default()


FONT_TITLE = get_font(28, bold=True)
FONT_HDR = get_font(20, bold=True)
FONT_BODY = get_font(17, bold=False)
FONT_SMALL = get_font(15, bold=False)

BG = "#FFFFFF"
NAVY = "#1E3A5F"
BLUE = "#2563EB"
LIGHT_BLUE = "#EFF6FF"
TEAL = "#0F766E"
LIGHT_TEAL = "#F0FDFA"
SLATE = "#334155"
BORDER = "#94A3B8"
AMBER = "#B45309"
LIGHT_AMBER = "#FFFBEB"


def draw_box(draw, xy, title, lines=None, fill=LIGHT_BLUE, outline=NAVY, title_color=NAVY):
    x1, y1, x2, y2 = xy
    draw.rounded_rectangle([x1, y1, x2, y2], radius=12, fill=fill, outline=outline, width=3)
    draw.text((x1 + 16, y1 + 12), title, fill=title_color, font=FONT_HDR)
    if lines:
        y = y1 + 44
        for line in lines:
            draw.text((x1 + 16, y), line, fill=SLATE, font=FONT_SMALL)
            y += 22


def draw_arrow(draw, start, end, color=NAVY, width=3, label=None):
    x1, y1 = start
    x2, y2 = end
    draw.line([x1, y1, x2, y2], fill=color, width=width)
    # Arrowhead
    import math
    angle = math.atan2(y2 - y1, x2 - x1)
    ah = 14
    p1 = (x2 - ah * math.cos(angle - math.pi / 6), y2 - ah * math.sin(angle - math.pi / 6))
    p2 = (x2 - ah * math.cos(angle + math.pi / 6), y2 - ah * math.sin(angle + math.pi / 6))
    draw.polygon([(x2, y2), p1, p2], fill=color)
    if label:
        mx, my = (x1 + x2) // 2, (y1 + y2) // 2
        draw.text((mx + 6, my - 20), label, fill=color, font=FONT_SMALL)


def make_architecture_diagram():
    w, h = 1500, 920
    img = Image.new("RGB", (w, h), BG)
    d = ImageDraw.Draw(img)
    d.text((40, 24), "Arsitektur Sistem Terintegrasi StrukIn", fill=NAVY, font=FONT_TITLE)

    # Frontend
    draw_box(
        d, (40, 90, 440, 390),
        "Frontend (Next.js 15 / TypeScript)",
        [
            "- Halaman Auth (/login, /register)",
            "- Dashboard & Laporan (/dashboard, /reports)",
            "- Scan & Review (/receipts/upload, /review)",
            "- CRUD Transaksi (/transactions)",
            "- Real-Time Monitoring (/monitoring)",
            "- Benchmark CSR & SSR (/csr, /ssr)",
        ],
        fill=LIGHT_BLUE, outline=BLUE, title_color=BLUE
    )

    # WebSocket Server
    draw_box(
        d, (40, 460, 440, 740),
        "WebSocket Server (Node.js + Socket.IO)",
        [
            "- Port 4000 (websocket-server/src/server.js)",
            "- Tracking online_count klien aktif",
            "- Event client_connected & disconnected",
            "- Timestamp ISO-8601 & riwayat pesan",
            "- Server Push otomatis setiap 5 detik",
        ],
        fill=LIGHT_TEAL, outline=TEAL, title_color=TEAL
    )

    # Backend FastAPI
    draw_box(
        d, (540, 90, 1040, 560),
        "Backend REST API (FastAPI / Python 3.12)",
        [
            "1. Presentation Layer (presentation/routes/*)",
            "   Validasi Pydantic, Bearer Auth, Global Error Handler",
            "2. Business Logic Layer (business_logic/services/*)",
            "   Aturan Bisnis, Perhitungan Total Deterministik,",
            "   AuditService + MemoryLogTracker (namedtuple/Counter/set)",
            "3. Data Access Layer (data_access/repositories/*)",
            "   Repository Pattern + SQLAlchemy ORM",
            "4. Receipt Processing & Retry/Fallback",
            "   OpenCV Preprocessor, IOCRProvider, IReceiptExtractor,",
            "   IAIEvaluator, RetryExecutor (maks 3x backoff + JSONL)",
        ],
        fill="#F8FAFC", outline=NAVY, title_color=NAVY
    )

    # OCR & AI Adapters
    draw_box(
        d, (1120, 90, 1460, 390),
        "OCR & AI Adapters (SOLID)",
        [
            "- SmartLocalOCRProvider (auto)",
            "- RapidOCRProvider (ONNX)",
            "- TesseractOCRProvider (lokal)",
            "- GeminiVisionOCRProvider (opsional)",
            "- MockOCRProvider (pengujian)",
            "- RuleBasedReceiptExtractor",
            "- MockAIEvaluator / StrictEvaluator",
        ],
        fill=LIGHT_AMBER, outline=AMBER, title_color=AMBER
    )

    # PostgreSQL
    draw_box(
        d, (540, 640, 1040, 860),
        "Database Relasional (PostgreSQL + Alembic)",
        [
            "- Tabel: users, categories, receipts, transactions,",
            "  transaction_items, audit_logs",
            "- Migrasi: 0001_initial_schema & 0002_tx_cost_breakdown",
            "- Isolasi kepemilikan data berdasarkan user_id",
        ],
        fill=LIGHT_BLUE, outline=NAVY, title_color=NAVY
    )

    # Storage & Logs
    draw_box(
        d, (1120, 460, 1460, 740),
        "Storage & Structured Logs",
        [
            "- storage/receipts/ (Foto struk upload)",
            "- logs/retry_fallback.jsonl (Log JSON)",
            "- .env (SECRET_TOKEN, DATABASE_URL,",
            "  OCR_PROVIDER, GEMINI_API_KEY)",
        ],
        fill="#F1F5F9", outline=SLATE, title_color=SLATE
    )

    draw_arrow(d, (440, 220), (540, 220), label="REST JSON")
    draw_arrow(d, (240, 390), (240, 460), label="Socket.IO")
    draw_arrow(d, (1040, 230), (1120, 230), label="IOCR / IAI")
    draw_arrow(d, (790, 560), (790, 640), label="SQLAlchemy")
    draw_arrow(d, (1040, 510), (1120, 510), label="File & JSONL")

    img.save(OUT_DIR / "diagram_architecture.png")


def make_erd_diagram():
    w, h = 1500, 920
    img = Image.new("RGB", (w, h), BG)
    d = ImageDraw.Draw(img)
    d.text((40, 24), "Entity Relationship Diagram (ERD) Database StrukIn (PostgreSQL)", fill=NAVY, font=FONT_TITLE)

    draw_box(d, (40, 100, 420, 340), "users", [
        "PK id : Integer",
        "   name : String(120)",
        "   email : String(180) UNIQUE",
        "   password_hash : String(255)",
        "   created_at : DateTime",
    ])
    draw_box(d, (540, 100, 960, 340), "receipts", [
        "PK id : Integer",
        "FK user_id -> users.id",
        "   file_path, original_filename",
        "   processing_status, source_type",
        "   ocr_raw_text, extracted_json",
        "   evaluation_json, fallback_activated",
    ])
    draw_box(d, (1060, 100, 1460, 320), "categories", [
        "PK id : Integer",
        "FK user_id -> users.id (Nullable)",
        "   name : String(100)",
        "   is_default : Boolean",
    ])
    draw_box(d, (480, 430, 1020, 820), "transactions", [
        "PK id : Integer",
        "FK user_id -> users.id",
        "FK receipt_id -> receipts.id (Nullable)",
        "FK category_id -> categories.id",
        "   store_name, transaction_date, notes",
        "   items_subtotal : Numeric(14,2)",
        "   discount_amount : Numeric(14,2)",
        "   tax_amount : Numeric(14,2)",
        "   service_charge : Numeric(14,2)",
        "   other_charges : Numeric(14,2)",
        "   rounding_amount : Numeric(14,2)",
        "   total_amount : Numeric(14,2)",
    ], fill=LIGHT_TEAL, outline=TEAL, title_color=TEAL)
    draw_box(d, (1080, 460, 1460, 720), "transaction_items", [
        "PK id : Integer",
        "FK transaction_id -> transactions.id",
        "   item_name : String(200)",
        "   quantity : Integer",
        "   unit_price : Numeric(14,2)",
        "   subtotal : Numeric(14,2)",
    ])
    draw_box(d, (40, 460, 420, 740), "audit_logs", [
        "PK id : Integer",
        "FK user_id -> users.id (Nullable)",
        "   ip_address : String(64)",
        "   endpoint : String(255)",
        "   method : String(16)",
        "   status_code : Integer",
        "   action : String(120)",
    ])

    draw_arrow(d, (420, 200), (540, 200), label="1:N")
    draw_arrow(d, (750, 340), (750, 430), label="1:0..1")
    draw_arrow(d, (1240, 320), (1020, 490), label="1:N")
    draw_arrow(d, (1020, 580), (1080, 580), label="1:N")
    draw_arrow(d, (230, 340), (230, 460), label="1:N")
    draw_arrow(d, (350, 340), (480, 480), label="1:N")

    img.save(OUT_DIR / "diagram_erd.png")


def make_receipt_flow_diagram():
    w, h = 1500, 540
    img = Image.new("RGB", (w, h), BG)
    d = ImageDraw.Draw(img)
    d.text((40, 24), "Alur Pemrosesan Struk hingga Dashboard & Laporan", fill=NAVY, font=FONT_TITLE)

    steps = [
        ("1. Upload", ["Foto struk", "JPG/PNG/WEBP"]),
        ("2. Validasi", ["Format & ukuran", "Simpan storage/"]),
        ("3. OpenCV", ["Auto-crop, CLAHE", "Upscale / denoise"]),
        ("4. OCR + Retry", ["SmartLocal/Rapid", "Tesseract/Gemini"]),
        ("5. Ekstraksi", ["RuleExtractor", "Item & biaya"]),
        ("6. Evaluator", ["IAIEvaluator", "GradingSummary"]),
        ("7. Review UI", ["Koreksi user", "Rumus vs Total"]),
        ("8. PostgreSQL", ["Simpan transaksi", "Update Dashboard"]),
    ]

    bw, bh = 160, 140
    for idx, (title, lines) in enumerate(steps):
        row = idx // 4
        col = idx % 4
        x1 = 50 + col * 360
        y1 = 100 + row * 220
        draw_box(d, (x1, y1, x1 + bw + 90, y1 + bh), title, lines)
        if col < 3:
            draw_arrow(d, (x1 + bw + 90, y1 + bh // 2), (x1 + 360, y1 + bh // 2))
    # Connector from step 4 (row 0, col 3) to step 5 (row 1, col 0)
    draw_arrow(d, (50 + 3 * 360 + 125, 240), (50 + 125, 320))

    img.save(OUT_DIR / "diagram_receipt_flow.png")


def make_use_case_diagram():
    w, h = 1300, 760
    img = Image.new("RGB", (w, h), BG)
    d = ImageDraw.Draw(img)
    d.text((40, 24), "Use Case Diagram Sistem StrukIn", fill=NAVY, font=FONT_TITLE)

    # System boundary
    d.rounded_rectangle([260, 80, 1020, 710], radius=16, fill="#F8FAFC", outline=NAVY, width=3)
    d.text((540, 95), "Sistem Web StrukIn", fill=NAVY, font=FONT_HDR)

    # Actors
    draw_box(d, (30, 260, 210, 380), "Pengguna", ["Aktor Utama"], fill=LIGHT_BLUE, outline=BLUE)
    draw_box(d, (1070, 260, 1260, 400), "Sistem StrukIn", ["OCR, AI, Retry,", "Audit & WS"], fill=LIGHT_TEAL, outline=TEAL)

    cases = [
        "UC-01: Registrasi & Login",
        "UC-02: Upload Foto Struk",
        "UC-03: Proses OCR, Ekstraksi & Evaluasi",
        "UC-04: Review & Koreksi Hasil Struk",
        "UC-05: CRUD Transaksi & Kategori",
        "UC-06: Lihat Dashboard & Laporan Bulanan",
        "UC-07: Monitoring WebSocket & Audit Log",
        "UC-08: Uji Perbandingan CSR & SSR",
    ]
    for i, uc in enumerate(cases):
        y = 145 + i * 68
        d.ellipse([360, y, 920, y + 52], fill="#FFFFFF", outline=BLUE, width=2)
        d.text((410, y + 14), uc, fill=SLATE, font=FONT_BODY)
        d.line([210, 320, 360, y + 26], fill=SLATE, width=2)
        if i in (1, 2, 3, 6):
            d.line([920, y + 26, 1070, 330], fill=TEAL, width=2)

    img.save(OUT_DIR / "diagram_use_case.png")


def make_activity_diagram():
    w, h = 1400, 620
    img = Image.new("RGB", (w, h), BG)
    d = ImageDraw.Draw(img)
    d.text((40, 24), "Activity Diagram Alur Scan Struk hingga Penyimpanan Transaksi", fill=NAVY, font=FONT_TITLE)

    lanes = [
        ("Pengguna", 80),
        ("Frontend (Next.js)", 240),
        ("Backend (FastAPI)", 400),
    ]
    for name, y in lanes:
        d.rectangle([30, y, 1360, y + 145], outline=BORDER, width=2)
        d.text((45, y + 55), name, fill=NAVY, font=FONT_HDR)

    nodes = [
        (260, 110, "Pilih & Upload\nFoto Struk"),
        (260, 270, "Kirim POST\n/receipts/upload"),
        (260, 430, "Validasi, OpenCV,\nOCR, AI + Retry"),
        (600, 270, "Tampilkan Form\nReview & Peringatan"),
        (600, 110, "Koreksi Item,\nBiaya & Total"),
        (940, 270, "Kirim POST\n/receipts/{id}/confirm"),
        (940, 430, "Hitung Total & Simpan\nke PostgreSQL"),
    ]
    for x, y, txt in nodes:
        d.rounded_rectangle([x, y, x + 260, y + 85], radius=10, fill=LIGHT_BLUE, outline=BLUE, width=2)
        d.text((x + 16, y + 18), txt, fill=SLATE, font=FONT_SMALL)

    draw_arrow(d, (390, 195), (390, 270))
    draw_arrow(d, (390, 355), (390, 430))
    draw_arrow(d, (520, 470), (730, 355))
    draw_arrow(d, (730, 270), (730, 195))
    draw_arrow(d, (860, 150), (1070, 270))
    draw_arrow(d, (1070, 355), (1070, 430))

    img.save(OUT_DIR / "diagram_activity.png")


if __name__ == "__main__":
    make_architecture_diagram()
    make_erd_diagram()
    make_receipt_flow_diagram()
    make_use_case_diagram()
    make_activity_diagram()
    print("Generated 5 diagrams in", OUT_DIR)
