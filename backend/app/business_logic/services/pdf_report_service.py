"""Service pembuat dokumen PDF Laporan Keuangan StrukIn menggunakan ReportLab."""

from datetime import date, datetime
from decimal import Decimal
from io import BytesIO

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

INDONESIAN_MONTHS = {
    1: "Januari",
    2: "Februari",
    3: "Maret",
    4: "April",
    5: "Mei",
    6: "Juni",
    7: "Juli",
    8: "Agustus",
    9: "September",
    10: "Oktober",
    11: "November",
    12: "Desember",
}


def format_rupiah_id(amount: Decimal | float | int) -> str:
    """Memformat angka menjadi mata uang Rupiah (Rp 123.456)."""
    val = int(Decimal(str(amount or 0)).quantize(Decimal("1")))
    sign = "-" if val < 0 else ""
    formatted = f"{abs(val):,}".replace(",", ".")
    return f"{sign}Rp {formatted}"


def format_tanggal_id(d: date) -> str:
    """Memformat tanggal menjadi format Indonesia (mis. 24 Desember 2026)."""
    return f"{d.day} {INDONESIAN_MONTHS.get(d.month, str(d.month))} {d.year}"


class _NumberedCanvas(canvas.Canvas):
    """Canvas khusus untuk menampilkan nomor halaman 'Halaman X dari Y'."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states: list[dict] = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        total_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self._draw_footer(total_pages)
            super().showPage()
        super().save()

    def _draw_footer(self, page_count: int) -> None:
        self.saveState()
        self.setFont("Helvetica", 8.5)
        self.setFillColor(colors.HexColor("#64748B"))
        self.drawString(1.8 * cm, 1.2 * cm, "StrukIn — Foto Struk, Jadi Laporan Keuangan")
        self.drawRightString(
            A4[0] - 1.8 * cm,
            1.2 * cm,
            f"Halaman {self._pageNumber} dari {page_count}",
        )
        self.restoreState()


class PdfReportService:
    """Menghasilkan dokumen PDF laporan keuangan dari data transaksi aktual di database."""

    PRIMARY = colors.HexColor("#0F3D3E")
    ACCENT = colors.HexColor("#0D7C66")
    SURFACE = colors.HexColor("#F1F5F4")
    BORDER = colors.HexColor("#CBD5E1")
    INK = colors.HexColor("#0F172A")
    MUTED = colors.HexColor("#475569")

    def generate_financial_report(
        self,
        *,
        user_name: str,
        period_label: str,
        category_label: str,
        total_expense: Decimal,
        transaction_count: int,
        average_expense: Decimal,
        category_rows: list[dict],
        transactions: list[dict],
    ) -> bytes:
        buffer = BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            leftMargin=1.8 * cm,
            rightMargin=1.8 * cm,
            topMargin=1.8 * cm,
            bottomMargin=2.0 * cm,
            title="Laporan Keuangan StrukIn",
            author="StrukIn",
        )

        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            "StrukInTitle",
            parent=styles["Heading1"],
            fontName="Helvetica-Bold",
            fontSize=16,
            leading=20,
            textColor=self.PRIMARY,
            spaceAfter=2,
        )
        subtitle_style = ParagraphStyle(
            "StrukInSub",
            parent=styles["Normal"],
            fontName="Helvetica",
            fontSize=9.5,
            leading=13,
            textColor=self.MUTED,
        )
        section_style = ParagraphStyle(
            "StrukInSection",
            parent=styles["Heading2"],
            fontName="Helvetica-Bold",
            fontSize=11.5,
            leading=15,
            textColor=self.PRIMARY,
            spaceBefore=12,
            spaceAfter=6,
        )
        body_style = ParagraphStyle(
            "StrukInBody",
            parent=styles["Normal"],
            fontName="Helvetica",
            fontSize=9.5,
            leading=14,
            textColor=self.INK,
        )
        cell_style = ParagraphStyle(
            "StrukInCell",
            parent=styles["Normal"],
            fontName="Helvetica",
            fontSize=8.5,
            leading=11,
            textColor=self.INK,
        )

        elements = []
        now = datetime.now()
        created_str = (
            f"{format_tanggal_id(now.date())}, {now.strftime('%H:%M')} WIB"
        )

        # A. Header Identitas StrukIn
        header_table = Table(
            [
                [
                    Paragraph("<b>StrukIn</b> — Foto Struk, Jadi Laporan Keuangan", subtitle_style),
                    Paragraph(f"Dibuat: {created_str}", subtitle_style),
                ],
                [
                    Paragraph("LAPORAN KEUANGAN", title_style),
                    Paragraph(
                        f"<b>Pengguna:</b> {user_name}<br/>"
                        f"<b>Periode:</b> {period_label}<br/>"
                        f"<b>Kategori:</b> {category_label}",
                        subtitle_style,
                    ),
                ],
            ],
            colWidths=[9.5 * cm, 7.9 * cm],
        )
        header_table.setStyle(
            TableStyle(
                [
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("LINEBELOW", (0, 1), (-1, 1), 1.5, self.PRIMARY),
                    ("BOTTOMPADDING", (0, 1), (-1, 1), 10),
                ]
            )
        )
        elements.append(header_table)
        elements.append(Spacer(1, 10))

        # B. Ringkasan Keuangan
        elements.append(Paragraph("Ringkasan Keuangan", section_style))
        summary_table = Table(
            [
                [
                    Paragraph("<b>Total Pengeluaran</b>", subtitle_style),
                    Paragraph("<b>Jumlah Transaksi</b>", subtitle_style),
                    Paragraph("<b>Rata-Rata Transaksi</b>", subtitle_style),
                    Paragraph("<b>Jumlah Kategori</b>", subtitle_style),
                ],
                [
                    Paragraph(f"<b>{format_rupiah_id(total_expense)}</b>", body_style),
                    Paragraph(f"<b>{transaction_count}</b>", body_style),
                    Paragraph(f"<b>{format_rupiah_id(average_expense)}</b>", body_style),
                    Paragraph(f"<b>{len(category_rows)}</b>", body_style),
                ],
            ],
            colWidths=[4.8 * cm, 4.0 * cm, 4.8 * cm, 3.8 * cm],
        )
        summary_table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, -1), self.SURFACE),
                    ("BOX", (0, 0), (-1, -1), 0.75, self.BORDER),
                    ("INNERGRID", (0, 0), (-1, -1), 0.5, self.BORDER),
                    ("TOPPADDING", (0, 0), (-1, -1), 7),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
                    ("LEFTPADDING", (0, 0), (-1, -1), 8),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                ]
            )
        )
        elements.append(summary_table)

        # C. Ringkasan Kategori
        elements.append(Paragraph("Ringkasan per Kategori", section_style))
        if not category_rows:
            elements.append(
                Paragraph(
                    "Tidak ada data kategori karena belum terdapat transaksi pada periode ini.",
                    body_style,
                )
            )
        else:
            cat_data = [
                ["Kategori", "Jumlah Transaksi", "Total Pengeluaran", "Persentase"],
            ]
            for row in category_rows:
                pct = (
                    (Decimal(str(row["total_amount"])) / total_expense * Decimal("100")).quantize(
                        Decimal("0.1")
                    )
                    if total_expense > 0
                    else Decimal("0.0")
                )
                cat_data.append(
                    [
                        Paragraph(str(row["category_name"]), cell_style),
                        f"{row['transaction_count']}x",
                        format_rupiah_id(row["total_amount"]),
                        f"{pct}%",
                    ]
                )
            cat_table = Table(
                cat_data,
                colWidths=[6.8 * cm, 3.4 * cm, 4.6 * cm, 2.6 * cm],
                repeatRows=1,
            )
            cat_table.setStyle(self._grid_table_style(align_right_cols=[1, 2, 3]))
            elements.append(cat_table)

        # D. Rincian Transaksi
        elements.append(Paragraph("Rincian Transaksi", section_style))
        if not transactions:
            elements.append(
                Paragraph(
                    "Belum ada transaksi yang tercatat pada periode dan filter kategori yang dipilih.",
                    body_style,
                )
            )
        else:
            tx_data = [["No.", "Tanggal", "Nama Toko", "Kategori", "Total Transaksi"]]
            for idx, tx in enumerate(transactions, start=1):
                tx_date = tx["transaction_date"]
                if isinstance(tx_date, str):
                    tx_date = date.fromisoformat(tx_date)
                tx_data.append(
                    [
                        str(idx),
                        format_tanggal_id(tx_date),
                        Paragraph(str(tx["store_name"]), cell_style),
                        Paragraph(str(tx["category_name"]), cell_style),
                        format_rupiah_id(tx["total_amount"]),
                    ]
                )
            tx_table = Table(
                tx_data,
                colWidths=[1.1 * cm, 3.5 * cm, 5.4 * cm, 3.8 * cm, 3.6 * cm],
                repeatRows=1,
            )
            tx_table.setStyle(self._grid_table_style(align_right_cols=[4], center_cols=[0]))
            elements.append(tx_table)

        # E. Kesimpulan berbasis data aktual
        elements.append(Paragraph("Kesimpulan", section_style))
        if transaction_count == 0 or not category_rows:
            conclusion = (
                f"Pada periode {period_label} (filter kategori: {category_label}), "
                "belum terdapat transaksi pengeluaran yang tercatat di dalam sistem StrukIn."
            )
        else:
            top = category_rows[0]
            top_pct = (
                (Decimal(str(top["total_amount"])) / total_expense * Decimal("100")).quantize(
                    Decimal("0.1")
                )
                if total_expense > 0
                else Decimal("0.0")
            )
            conclusion = (
                f"Selama periode {period_label}, tercatat {transaction_count} transaksi "
                f"dengan total pengeluaran sebesar {format_rupiah_id(total_expense)} dan rata-rata "
                f"{format_rupiah_id(average_expense)} per transaksi. Kategori pengeluaran terbesar "
                f"adalah {top['category_name']} sebesar {format_rupiah_id(top['total_amount'])} "
                f"({top_pct}% dari total pengeluaran, {top['transaction_count']} transaksi)."
            )
        elements.append(Paragraph(conclusion, body_style))

        doc.build(elements, canvasmaker=_NumberedCanvas)
        return buffer.getvalue()

    def _grid_table_style(
        self,
        *,
        align_right_cols: list[int] | None = None,
        center_cols: list[int] | None = None,
    ) -> TableStyle:
        cmds = [
            ("BACKGROUND", (0, 0), (-1, 0), self.PRIMARY),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, 0), 9),
            ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
            ("FONTSIZE", (0, 1), (-1, -1), 8.5),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, self.SURFACE]),
            ("GRID", (0, 0), (-1, -1), 0.5, self.BORDER),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ("LEFTPADDING", (0, 0), (-1, -1), 6),
            ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ]
        for col in align_right_cols or []:
            cmds.append(("ALIGN", (col, 0), (col, -1), "RIGHT"))
        for col in center_cols or []:
            cmds.append(("ALIGN", (col, 0), (col, -1), "CENTER"))
        return TableStyle(cmds)
