"""Pengujian akurasi OCR, SmartLocalOCRProvider, struk panjang >100 item, dan dataset anotasi manual."""

from decimal import Decimal
import numpy as np

from app.business_logic.interfaces.ocr_provider import IOCRProvider
from app.receipt_processing.image_preprocessor import split_long_receipt_strips
from app.receipt_processing.rule_extractor import RuleBasedReceiptExtractor
from app.receipt_processing.smart_ocr import SmartLocalOCRProvider, _assess_ocr_quality


class _ConfidenceStubOCR(IOCRProvider):
    def __init__(self, name: str, text: str, conf: float | None) -> None:
        self._name = name
        self._text = text
        self.last_confidence = conf

    @property
    def provider_name(self) -> str:
        return self._name

    def extract_text(self, image_path: str) -> str:
        return self._text


def test_smart_ocr_rejects_noisy_high_line_count_and_does_not_merge() -> None:
    noisy_many_lines = "\n".join(["### --- *** @@@"] * 30 + ["12345"] * 10)
    clean_tesseract = "TOKO SINAR\nTanggal: 2026-12-20\nAir Mineral 2x 5.000\nTOTAL 10.000"

    assert _assess_ocr_quality(noisy_many_lines, confidence=0.45)["confident"] is False

    smart = SmartLocalOCRProvider(
        primary=_ConfidenceStubOCR("rapidocr", noisy_many_lines, conf=0.45),
        secondary=_ConfidenceStubOCR("tesseract", clean_tesseract, conf=0.88),
    )
    out = smart.extract_text("dummy.jpg")
    assert out == clean_tesseract
    assert smart.last_selected_provider == "tesseract"
    # Pastikan tidak menggabungkan teks primary & secondary
    assert "###" not in out


def test_long_receipt_105_items_strip_splitting_and_extraction() -> None:
    # 1. Uji pemecahan gambar struk sangat panjang (>2400px) dengan overlap tanpa memotong atas/bawah
    tall_rgb = np.full((3800, 720, 3), 245, dtype=np.uint8)
    strips = split_long_receipt_strips(tall_rgb, strip_height=1600, overlap=240)
    assert len(strips) >= 3
    assert strips[0][0] == 0
    assert strips[-1][0] + strips[-1][1].shape[0] == 3800

    # 2. Uji ekstraksi 105 item sekaligus tanpa batas/pemotongan & verifikasi total deterministik
    lines = ["SUPERMARKET BESAR NUSANTARA", "2026-12-27"]
    expected_total = Decimal("0.00")
    for i in range(1, 106):
        qty = (i % 3) + 1
        unit = 2000 + (i * 100)
        sub = qty * unit
        expected_total += Decimal(sub)
        lines.append(f"BARANG KE-{i} 500ML {qty} x {unit:,}".replace(",", "."))
    lines.append(f"Subtotal 105 Produk {int(expected_total):,}".replace(",", "."))
    lines.append(f"Total {int(expected_total):,}".replace(",", "."))

    data = RuleBasedReceiptExtractor().extract_data("\n".join(lines))
    assert len(data["items"]) == 105
    assert Decimal(data["items_subtotal"]) == expected_total
    assert Decimal(data["total_amount"]) == expected_total
    assert data["discrepancy_amount"] == "0.00"
    # Nama produk yang mengandung angka ("500ML") harus tetap utuh
    assert "500ML" in data["items"][0]["item_name"]
