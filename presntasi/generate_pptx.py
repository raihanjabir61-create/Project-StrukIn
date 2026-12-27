"""Generate the 7-slide 16:9 startup-style product showcase PPTX for StrukIn."""

from pathlib import Path
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(r"c:\Users\ASUS\Downloads\Project Pemlan")
OUT_PPTX = ROOT / "presntasi" / "StrukIn_Alur_Penggunaan.pptx"

USER_UPLOADS = Path(
    r"C:\Users\ASUS\.gemini\antigravity\brain\b483300b-b998-4188-b6e6-a683ee14bfd7\.user_uploaded"
)
IMG_REVIEW = USER_UPLOADS / "media_1798387529393_cc2df528.jpg"
IMG_DASHBOARD = USER_UPLOADS / "media_1797538402416_88ed767d.png"
IMG_REPORTS = USER_UPLOADS / "media_1797538429514_dccfd250.png"
IMG_RECEIPT = ROOT / "storage" / "receipts" / "663bbf80fec24b37bda69d016377ca55.jpeg"

# StrukIn Visual Identity
CANVAS = RGBColor(0xF5, 0xF7, 0xF6)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
FOREST = RGBColor(0x0F, 0x3D, 0x3E)
EMERALD = RGBColor(0x0D, 0x7C, 0x66)
MINT = RGBColor(0xEE, 0xF5, 0xF3)
INK = RGBColor(0x0F, 0x17, 0x2A)
MUTED = RGBColor(0x64, 0x74, 0x8B)
BORDER = RGBColor(0xCB, 0xD5, 0xE1)
AMBER_BG = RGBColor(0xFF, 0xFB, 0xEB)
AMBER_TX = RGBColor(0x92, 0x40, 0x0E)

FONT = "Segoe UI"


def set_bg(slide, color: RGBColor) -> None:
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_rect(slide, left, top, width, height, fill_color: RGBColor, line_color: RGBColor | None = None, rounded: bool = True):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(shape_type, Inches(left), Inches(top), Inches(width), Inches(height))
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill_color
    if line_color:
        shp.line.color.rgb = line_color
        shp.line.width = Pt(1)
    else:
        shp.line.fill.background()
    if rounded:
        try:
            shp.adjustments[0] = 0.06
        except Exception:
            pass
    return shp


def add_text(
    slide,
    left,
    top,
    width,
    height,
    text: str,
    size: int = 14,
    bold: bool = False,
    color: RGBColor = INK,
    align=PP_ALIGN.LEFT,
):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.04)
    tf.margin_right = Inches(0.04)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    p = tf.paragraphs[0]
    p.alignment = align
    r = p.add_run()
    r.text = text
    r.font.name = FONT
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.color.rgb = color
    return tb


def add_badge(slide, left, top, width, text: str, bg_color=MINT, text_color=EMERALD):
    shp = add_rect(slide, left, top, width, 0.34, bg_color, rounded=True)
    tf = shp.text_frame
    tf.word_wrap = False
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = text
    r.font.name = FONT
    r.font.size = Pt(10)
    r.font.bold = True
    r.font.color.rgb = text_color
    return shp


def add_slide_header(slide, tag: str, title: str, slide_num: int):
    add_badge(slide, 0.65, 0.42, 2.2, tag, bg_color=MINT, text_color=EMERALD)
    add_text(slide, 0.65, 0.84, 10.5, 0.55, title, size=26, bold=True, color=FOREST)
    add_text(
        slide,
        11.8,
        0.44,
        0.9,
        0.3,
        f"0{slide_num} / 07",
        size=10,
        bold=True,
        color=MUTED,
        align=PP_ALIGN.RIGHT,
    )


def add_screenshot_frame(slide, left, top, width, height, img_path: Path, caption: str):
    add_rect(slide, left, top, width, height, WHITE, line_color=BORDER, rounded=True)
    # Browser top dots
    add_rect(slide, left + 0.02, top + 0.02, width - 0.04, 0.28, MINT, rounded=False)
    add_text(slide, left + 0.14, top + 0.04, width - 0.28, 0.24, caption, size=9, bold=True, color=FOREST)
    if img_path.exists():
        slide.shapes.add_picture(
            str(img_path),
            Inches(left + 0.08),
            Inches(top + 0.34),
            width=Inches(width - 0.16),
            height=Inches(height - 0.42),
        )
    else:
        add_placeholder_box(slide, left + 0.12, top + 0.4, width - 0.24, height - 0.5, f"[Screenshot {caption}]")


def add_placeholder_box(slide, left, top, width, height, label: str):
    shp = add_rect(slide, left, top, width, height, AMBER_BG, line_color=RGBColor(0xF5, 0x9E, 0x0B), rounded=True)
    tf = shp.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = label
    r.font.name = FONT
    r.font.size = Pt(11)
    r.font.bold = True
    r.font.color.rgb = AMBER_TX


def add_arrow_chip(slide, left, top, width, text: str, bg=FOREST, fg=WHITE):
    shp = add_rect(slide, left, top, width, 0.46, bg, rounded=True)
    tf = shp.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = text
    r.font.name = FONT
    r.font.size = Pt(10.5)
    r.font.bold = True
    r.font.color.rgb = fg
    return shp


def build_slide_1(prs: Presentation):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide, FOREST)

    # Logo pill
    add_rect(slide, 0.75, 0.9, 0.55, 0.55, EMERALD, rounded=True)
    add_text(slide, 0.75, 0.95, 0.55, 0.45, "S", size=22, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    add_text(slide, 1.42, 1.0, 3.0, 0.35, "PRODUCT SHOWCASE", size=11, bold=True, color=RGBColor(0xA7, 0xF3, 0xD0))

    add_text(slide, 0.75, 1.75, 5.4, 0.9, "STRUKIN", size=48, bold=True, color=WHITE)
    add_text(
        slide,
        0.75,
        2.68,
        5.5,
        0.55,
        "Foto Struk, Jadi Laporan Keuangan.",
        size=20,
        bold=True,
        color=RGBColor(0x6E, 0xE7, 0xB7),
    )
    add_text(
        slide,
        0.75,
        3.45,
        5.3,
        1.4,
        "Aplikasi pengelolaan keuangan yang membantu pengguna mengubah foto struk belanja menjadi catatan transaksi dan laporan pengeluaran secara lebih praktis.",
        size=14,
        color=RGBColor(0xE2, 0xE8, 0xF0),
    )

    # Bottom tech/flow pills
    add_badge(slide, 0.75, 5.45, 1.65, "OCR + Ekstraksi", bg_color=EMERALD, text_color=WHITE)
    add_badge(slide, 2.55, 5.45, 1.75, "Review & Koreksi", bg_color=RGBColor(0x16, 0x4E, 0x4F), text_color=WHITE)
    add_badge(slide, 4.45, 5.45, 1.55, "Export PDF", bg_color=RGBColor(0x16, 0x4E, 0x4F), text_color=WHITE)

    # Right Mockup Frame with real Review screenshot
    add_screenshot_frame(slide, 6.45, 1.05, 6.25, 5.4, IMG_REVIEW, "app.strukin — Pratinjau Aplikasi Web")


def build_slide_2(prs: Presentation):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide, CANVAS)
    add_slide_header(slide, "TAHAP 1 — AUTENTIKASI", "Mulai Menggunakan StrukIn", 2)

    # Left: 4 concise points
    points = [
        ("1. Buat Akun (Register)", "Pengguna mendaftar dengan nama, email, dan password minimal 6 karakter."),
        ("2. Data Terisolasi Aman", "Setiap akun memiliki ruang penyimpanan struk dan transaksi pribadi."),
        ("3. Masuk (Login)", "Login memakai email & password terdaftar untuk mendapatkan token sesi."),
        ("4. Akses Dashboard", "Setelah autentikasi berhasil, pengguna langsung diarahkan ke Dashboard."),
    ]
    y = 1.65
    for head, desc in points:
        add_rect(slide, 0.65, y, 4.85, 0.96, WHITE, line_color=BORDER, rounded=True)
        add_text(slide, 0.85, y + 0.12, 4.45, 0.28, head, size=12.5, bold=True, color=FOREST)
        add_text(slide, 0.85, y + 0.42, 4.45, 0.45, desc, size=10.5, color=MUTED)
        y += 1.08

    # Right: Placeholders for Login & Register + Flow Diagram
    add_placeholder_box(
        slide, 5.85, 1.65, 3.3, 3.65,
        "[Sisipkan Screenshot Asli Halaman /register di sini]"
    )
    add_placeholder_box(
        slide, 9.35, 1.65, 3.3, 3.65,
        "[Sisipkan Screenshot Asli Halaman /login di sini]"
    )

    # Flow diagram: Register -> Login -> Dashboard
    add_rect(slide, 5.85, 5.55, 6.8, 1.05, WHITE, line_color=BORDER, rounded=True)
    add_text(slide, 6.05, 5.62, 3.0, 0.25, "Alur Autentikasi", size=10, bold=True, color=MUTED)
    add_arrow_chip(slide, 6.1, 5.95, 1.85, "Register Akun", bg=MINT, fg=FOREST)
    add_text(slide, 8.0, 6.02, 0.35, 0.3, "→", size=16, bold=True, color=EMERALD, align=PP_ALIGN.CENTER)
    add_arrow_chip(slide, 8.35, 5.95, 1.85, "Login Akun", bg=EMERALD, fg=WHITE)
    add_text(slide, 10.25, 6.02, 0.35, 0.3, "→", size=16, bold=True, color=EMERALD, align=PP_ALIGN.CENTER)
    add_arrow_chip(slide, 10.6, 5.95, 1.85, "Dashboard", bg=FOREST, fg=WHITE)


def build_slide_3(prs: Presentation):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide, CANVAS)
    add_slide_header(slide, "TAHAP 2 — PUSAT KEUANGAN", "Semua Informasi Keuangan dalam Satu Dashboard", 3)

    # Left: Real Dashboard screenshot
    add_screenshot_frame(slide, 0.65, 1.6, 7.75, 5.15, IMG_DASHBOARD, "localhost:3000/dashboard — Dashboard Pengeluaran")

    # Right: Callout cards for actual features
    features = [
        ("Ringkasan Pengeluaran", "Menampilkan total pengeluaran dan rata-rata nominal per transaksi secara otomatis."),
        ("Jumlah & Tren Transaksi", "Memantau banyaknya transaksi tercatat dan grafik pengeluaran per periode."),
        ("Statistik per Kategori", "Mengelompokkan pengeluaran berdasarkan kategori (Makanan, Hiburan, Lainnya)."),
        ("Aktivitas Terbaru & Navigasi", "Daftar transaksi terkini serta akses cepat ke Scan Struk, Transaksi, dan Laporan."),
    ]
    y = 1.6
    for idx, (title, body) in enumerate(features, start=1):
        add_rect(slide, 8.65, y, 4.0, 1.15, WHITE, line_color=BORDER, rounded=True)
        add_badge(slide, 8.82, y + 0.14, 0.42, f"0{idx}", bg_color=FOREST, text_color=WHITE)
        add_text(slide, 9.34, y + 0.14, 3.15, 0.28, title, size=12, bold=True, color=FOREST)
        add_text(slide, 8.82, y + 0.50, 3.65, 0.55, body, size=10.5, color=MUTED)
        y += 1.30


def build_slide_4(prs: Presentation):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide, CANVAS)
    add_slide_header(slide, "TAHAP 3 — SCAN & OCR", "Dari Foto Struk Menjadi Data Transaksi", 4)

    # Top flow strip: 5 steps
    steps = [
        "1. Buka Upload",
        "2. Pilih Foto Struk",
        "3. Validasi File",
        "4. OpenCV & OCR",
        "5. Ekstraksi Data",
    ]
    x = 0.65
    for i, st in enumerate(steps):
        bg = FOREST if i in (0, 4) else (EMERALD if i == 3 else MINT)
        fg = WHITE if i in (0, 3, 4) else FOREST
        add_arrow_chip(slide, x, 1.58, 2.22, st, bg=bg, fg=fg)
        if i < 4:
            add_text(slide, x + 2.22, 1.64, 0.26, 0.32, "→", size=14, bold=True, color=EMERALD, align=PP_ALIGN.CENTER)
        x += 2.48

    # Bottom left: Upload page placeholder + honest OCR disclaimer
    add_placeholder_box(
        slide, 0.65, 2.35, 5.2, 3.25,
        "[Sisipkan Screenshot Asli Halaman /receipts/upload di sini]\n(Area Drag-and-Drop, Preview Foto, & Progress OCR)"
    )
    add_rect(slide, 0.65, 5.78, 5.2, 1.05, AMBER_BG, line_color=RGBColor(0xF5, 0x9E, 0x0B), rounded=True)
    add_text(
        slide,
        0.85,
        5.9,
        4.8,
        0.82,
        "Catatan Penting: Pembacaan OCR tidak selalu 100% sempurna pada struk pudar atau terlipat. Karena itu, hasil ekstraksi selalu diarahkan ke tahap Review sebelum disimpan.",
        size=10.5,
        bold=True,
        color=AMBER_TX,
    )

    # Bottom right: Real receipt photo + Upload -> OCR -> Extraction visual
    add_screenshot_frame(slide, 6.1, 2.35, 3.2, 4.48, IMG_RECEIPT, "Contoh Foto Struk Asli")

    add_rect(slide, 9.55, 2.35, 3.1, 4.48, WHITE, line_color=BORDER, rounded=True)
    add_text(slide, 9.75, 2.55, 2.7, 0.35, "Hasil Ekstraksi Awal", size=13, bold=True, color=FOREST)
    extracted_preview = [
        ("Nama Toko & Tanggal", "Diidentifikasi dari header struk"),
        ("Daftar Barang", "Memisahkan nama, qty, harga, subtotal"),
        ("Komponen Biaya", "Diskon, Pajak, Service, Pembulatan"),
        ("Evaluasi Kelengkapan", "Menandai field yang perlu diperiksa"),
    ]
    ey = 3.05
    for k, v in extracted_preview:
        add_rect(slide, 9.75, ey, 2.7, 0.82, MINT, rounded=True)
        add_text(slide, 9.9, ey + 0.1, 2.4, 0.25, k, size=11, bold=True, color=FOREST)
        add_text(slide, 9.9, ey + 0.38, 2.4, 0.38, v, size=9.5, color=MUTED)
        ey += 0.92


def build_slide_5(prs: Presentation):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide, CANVAS)
    add_slide_header(slide, "TAHAP 4 — HUMAN-IN-THE-LOOP", "Periksa dan Koreksi Sebelum Menyimpan", 5)

    # Left: Real Review screenshot from project
    add_screenshot_frame(slide, 0.65, 1.58, 7.85, 5.25, IMG_REVIEW, "localhost:3000/receipts/[id]/review — Halaman Review Aktual")

    # Right: Editable fields & user control message
    add_rect(slide, 8.75, 1.58, 3.9, 3.7, WHITE, line_color=BORDER, rounded=True)
    add_text(slide, 8.95, 1.75, 3.5, 0.32, "Field yang Dapat Dikoreksi", size=13, bold=True, color=FOREST)
    fields = [
        "• Nama toko & tanggal transaksi",
        "• Nama barang & kategori",
        "• Quantity & harga satuan",
        "• Subtotal item & diskon/pajak/service",
        "• Total akhir transaksi",
    ]
    add_text(slide, 8.95, 2.15, 3.5, 2.9, "\n".join(fields), size=11.5, color=INK)

    add_rect(slide, 8.75, 5.45, 3.9, 1.38, FOREST, rounded=True)
    add_text(
        slide,
        8.95,
        5.6,
        3.5,
        1.1,
        "Kendali Penuh di Tangan Pengguna\nPengguna dapat mengubah, menambah, atau menghapus item sebelum klik Konfirmasi & Simpan Transaksi.",
        size=11,
        bold=True,
        color=WHITE,
    )


def build_slide_6(prs: Presentation):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide, CANVAS)
    add_slide_header(slide, "TAHAP 5 — KELOLA & LAPORAN", "Pantau Pengeluaran dengan Lebih Mudah", 6)

    # Top-left: Transactions placeholder
    add_placeholder_box(
        slide, 0.65, 1.6, 5.8, 2.55,
        "[Sisipkan Screenshot Asli Halaman /transactions di sini]\n(Daftar Transaksi, Filter, Pencarian, & Detail Drawer)"
    )

    # Top-right: Real Reports screenshot
    add_screenshot_frame(slide, 6.7, 1.6, 5.95, 3.55, IMG_REPORTS, "localhost:3000/reports — Laporan Pengeluaran")

    # Bottom-left: Summary points
    add_rect(slide, 0.65, 4.35, 5.8, 2.45, WHITE, line_color=BORDER, rounded=True)
    add_text(slide, 0.88, 4.5, 5.3, 0.3, "Pengelolaan & Pemantauan", size=13, bold=True, color=FOREST)
    add_text(
        slide,
        0.88,
        4.88,
        5.3,
        1.75,
        "• Transaksi tersimpan dapat dilihat, dicari, diedit, atau dihapus.\n"
        "• Laporan menampilkan ringkasan pengeluaran per periode & kategori.\n"
        "• Filter periode: Bulan Ini, Bulan Lalu, 3/6 Bulan, Tahun Ini, & Rentang Khusus.",
        size=11,
        color=INK,
    )

    # Bottom-right: Export PDF real feature highlight
    add_rect(slide, 6.7, 5.32, 5.95, 1.48, MINT, line_color=EMERALD, rounded=True)
    add_badge(slide, 6.9, 5.48, 1.55, "FITUR TERSEDIA", bg_color=EMERALD, text_color=WHITE)
    add_text(slide, 8.6, 5.50, 3.85, 0.32, "Export Laporan Keuangan ke PDF", size=13, bold=True, color=FOREST)
    add_text(
        slide,
        6.9,
        5.90,
        5.55,
        0.78,
        "Menghasilkan dokumen PDF resmi (ReportLab) langsung dari data PostgreSQL: berisi ringkasan metrik, rincian transaksi, persentase kategori, dan kesimpulan.",
        size=10.5,
        color=INK,
    )


def build_slide_7(prs: Presentation):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide, CANVAS)
    add_slide_header(slide, "END-TO-END USER JOURNEY", "Satu Alur, Pengelolaan Keuangan Lebih Praktis.", 7)

    # 8-step visual journey in 2 clean rows (4 + 4)
    journey = [
        "1. REGISTER / LOGIN",
        "2. DASHBOARD",
        "3. UPLOAD FOTO STRUK",
        "4. OCR & EKSTRAKSI",
        "5. REVIEW & KOREKSI",
        "6. SIMPAN TRANSAKSI",
        "7. MONITORING LAPORAN",
        "8. EXPORT PDF",
    ]
    for idx, label in enumerate(journey):
        row = idx // 4
        col = idx % 4
        x = 0.65 + col * 3.10
        y = 1.65 + row * 1.10
        bg = FOREST if idx in (0, 7) else (EMERALD if idx in (3, 4) else WHITE)
        fg = WHITE if idx in (0, 3, 4, 7) else FOREST
        border = None if idx in (0, 3, 4, 7) else BORDER
        shp = add_rect(slide, x, y, 2.75, 0.72, bg, line_color=border, rounded=True)
        tf = shp.text_frame
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = label
        r.font.name = FONT
        r.font.size = Pt(11)
        r.font.bold = True
        r.font.color.rgb = fg
        if col < 3:
            add_text(slide, x + 2.75, y + 0.18, 0.35, 0.35, "→", size=15, bold=True, color=EMERALD, align=PP_ALIGN.CENTER)

    # Connector arrow row 1 -> row 2
    add_text(slide, 11.15, 2.38, 0.4, 0.35, "↓", size=16, bold=True, color=EMERALD, align=PP_ALIGN.CENTER)

    # Conclusion card
    add_rect(slide, 0.65, 4.05, 12.0, 1.45, MINT, line_color=EMERALD, rounded=True)
    add_text(
        slide,
        1.0,
        4.28,
        11.3,
        1.0,
        "“StrukIn membantu mengubah struk belanja fisik menjadi informasi keuangan digital yang lebih terstruktur, sehingga pengguna dapat mencatat dan memantau pengeluaran dengan lebih praktis.”",
        size=15,
        bold=True,
        color=FOREST,
        align=PP_ALIGN.CENTER,
    )

    # Closing THANK YOU
    add_rect(slide, 0.65, 5.75, 12.0, 1.05, FOREST, rounded=True)
    add_text(
        slide,
        0.65,
        5.92,
        12.0,
        0.7,
        "THANK YOU.",
        size=30,
        bold=True,
        color=WHITE,
        align=PP_ALIGN.CENTER,
    )


def main():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    build_slide_1(prs)
    build_slide_2(prs)
    build_slide_3(prs)
    build_slide_4(prs)
    build_slide_5(prs)
    build_slide_6(prs)
    build_slide_7(prs)

    OUT_PPTX.parent.mkdir(parents=True, exist_ok=True)
    prs.save(OUT_PPTX)
    print(f"Saved {len(prs.slides)} slides to {OUT_PPTX}")


if __name__ == "__main__":
    main()
