"""Implementasi SmartLocalOCRProvider dengan penilaian confidence & konsistensi struktural."""

import re
from app.business_logic.exceptions import TransientServiceError
from app.business_logic.interfaces.ocr_provider import IOCRProvider
from app.receipt_processing.rapid_ocr import RapidOCRProvider
from app.receipt_processing.tesseract_ocr import TesseractOCRProvider


def _assess_ocr_quality(text: str, confidence: float | None = None) -> dict:
    """Menilai kualitas hasil OCR berdasarkan confidence, rasio noise, dan konsistensi struktur struk.

    Tidak menganggap banyaknya baris teks sebagai bukti akurat; justru menghukum baris sampah
    (noise) dan memeriksa keberadaan pasangan item-harga serta ringkasan total yang bernominal.
    """
    if not text or len(text.strip()) < 10:
        return {"score": 0.0, "confident": False, "item_lines": 0, "has_summary_amount": False}

    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    if not lines:
        return {"score": 0.0, "confident": False, "item_lines": 0, "has_summary_amount": False}

    # Hitung baris item yang wajar (mengandung huruf DAN angka harga, bukan sekadar angka/simbol acak)
    item_like = 0
    noise_lines = 0
    for ln in lines:
        alnum = sum(ch.isalnum() for ch in ln)
        if alnum < 2 or (alnum / max(len(ln), 1)) < 0.35:
            noise_lines += 1
        elif re.search(r"[A-Za-z]{2,}", ln) and re.search(r"\d{3,}", ln):
            item_like += 1

    has_summary_amount = bool(
        re.search(
            r"(?:total|subtotal|grand\s*total|tunai|bayar)[^\n\d]{0,12}[\d.,]{3,}",
            text,
            re.IGNORECASE,
        )
    )
    noise_ratio = noise_lines / len(lines)
    conf_val = confidence if confidence is not None else 0.78

    # Skor 0.0 - 1.0 berbasis konsistensi + confidence
    structure_score = 0.0
    if item_like >= 1:
        structure_score += 0.30
    if item_like >= 2:
        structure_score += 0.15
    if has_summary_amount:
        structure_score += 0.25
    structure_score -= min(0.30, noise_ratio * 0.5)

    total_score = round(max(0.0, min(1.0, (conf_val * 0.45) + structure_score)), 4)
    is_confident = (
        total_score >= 0.70
        and (confidence is None or confidence >= 0.72)
        and has_summary_amount
        and item_like >= 1
    )
    return {
        "score": total_score,
        "confident": is_confident,
        "item_lines": item_like,
        "has_summary_amount": has_summary_amount,
    }


def _score_ocr_quality(text: str, confidence: float | None = None) -> int:
    """Wrapper skor integer 0-100 untuk kompatibilitas inspeksi kualitas."""
    return int(round(_assess_ocr_quality(text, confidence)["score"] * 100))


class SmartLocalOCRProvider(IOCRProvider):
    """Memilih hasil OCR lokal terbaik antara RapidOCR dan Tesseract tanpa menggandakan teks."""

    def __init__(
        self,
        primary: IOCRProvider | None = None,
        secondary: IOCRProvider | None = None,
    ) -> None:
        self._primary = primary or RapidOCRProvider()
        self._secondary = secondary or TesseractOCRProvider()
        self.last_selected_provider: str | None = None
        self.last_quality_score: float | None = None
        self.last_confidence: float | None = None

    @property
    def provider_name(self) -> str:
        return "smart_local"

    def extract_text(self, image_path: str) -> str:
        errors: list[str] = []
        candidates: list[tuple[str, str, float, float | None]] = []

        try:
            primary_text = self._primary.extract_text(image_path).strip()
            primary_conf = getattr(self._primary, "last_confidence", None)
            assessment = _assess_ocr_quality(primary_text, primary_conf)
            if primary_text:
                candidates.append(
                    (self._primary.provider_name, primary_text, assessment["score"], primary_conf)
                )
            if assessment["confident"]:
                self.last_selected_provider = self._primary.provider_name
                self.last_quality_score = assessment["score"]
                self.last_confidence = primary_conf
                return primary_text
        except TransientServiceError as exc:
            errors.append(f"{self._primary.provider_name}: {exc}")

        try:
            secondary_text = self._secondary.extract_text(image_path).strip()
            secondary_conf = getattr(self._secondary, "last_confidence", None)
            sec_assessment = _assess_ocr_quality(secondary_text, secondary_conf)
            if secondary_text:
                candidates.append(
                    (self._secondary.provider_name, secondary_text, sec_assessment["score"], secondary_conf)
                )
        except TransientServiceError as exc:
            errors.append(f"{self._secondary.provider_name}: {exc}")

        if candidates:
            # Pilih SATU hasil terbaik (tidak pernah menggabungkan 2 hasil OCR)
            best_name, best_text, best_score, best_conf = max(candidates, key=lambda c: c[2])
            if len(best_text) >= 10:
                self.last_selected_provider = best_name
                self.last_quality_score = best_score
                self.last_confidence = best_conf
                return best_text

        raise TransientServiceError(
            "Seluruh OCR lokal gagal membaca teks struk (" + "; ".join(errors) + ")"
        )
