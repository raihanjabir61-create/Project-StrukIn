"""Implementasi MockAIEvaluator untuk evaluasi kualitas & konsistensi ekstraksi (Materi 7)."""

import re
from decimal import Decimal

from app.business_logic.interfaces.ai_evaluator import GradingSummary, IAIEvaluator

BAD_ITEM_NAME_RE = re.compile(r"^\d+\s*[xX×*]\s*@?\s*[\d.,]+")


class MockAIEvaluator(IAIEvaluator):
    """Evaluator yang menilai kelengkapan field, validitas nama/qty/harga, dan konsistensi nominal."""

    def evaluate(self, extracted_data: dict, reference_data: dict | None = None) -> GradingSummary:
        score = 0.0
        issues: list[str] = []

        store_name = (extracted_data.get("store_name") or "").strip()
        if store_name and store_name != "Toko Tidak Diketahui":
            score += 0.15
        else:
            issues.append("nama toko belum teridentifikasi")

        unidentified = set(extracted_data.get("unidentified_fields") or [])
        if extracted_data.get("transaction_date") and "transaction_date" not in unidentified:
            score += 0.15
        else:
            issues.append("tanggal transaksi perlu diperiksa")

        items = extracted_data.get("items") or []
        valid_items = 0
        for item in items:
            name = (item.get("item_name") or "").strip()
            qty = Decimal(str(item.get("quantity") or 0))
            unit = Decimal(str(item.get("unit_price") or 0))
            sub = Decimal(str(item.get("subtotal") or 0))
            is_placeholder = "Periksa Manual" in name or "Periksa Rincian" in name
            is_qty_as_name = bool(BAD_ITEM_NAME_RE.match(name))
            math_ok = qty > 0 and unit >= 0 and abs((qty * unit) - sub) <= Decimal("5")
            if name and not is_placeholder and not is_qty_as_name and math_ok:
                valid_items += 1

        if items and valid_items == len(items):
            score += 0.35
        elif valid_items > 0:
            score += 0.18
            issues.append("sebagian nama/qty/subtotal item perlu diperiksa")
        else:
            issues.append("daftar barang belum terbaca akurat")

        items_sub = sum((Decimal(str(it.get("subtotal") or 0)) for it in items), Decimal("0.00"))
        printed_sub = extracted_data.get("printed_subtotal")
        if printed_sub is not None:
            if abs(items_sub - Decimal(str(printed_sub))) <= Decimal("50"):
                score += 0.15
            else:
                issues.append("jumlah item berbeda dengan subtotal struk")
        elif valid_items > 0:
            score += 0.15

        total_amount = Decimal(str(extracted_data.get("total_amount") or 0))
        receipt_total = extracted_data.get("receipt_total")
        if total_amount > 0:
            if receipt_total is None or abs(total_amount - Decimal(str(receipt_total))) <= Decimal("50"):
                score += 0.20
            else:
                score += 0.05
                issues.append("total akhir berbeda dengan total struk")
        else:
            issues.append("total transaksi belum terdeteksi")

        score = round(min(max(score, 0.0), 1.0), 2)

        if score >= 0.85 and not issues:
            grade, status = "A", "Akurat"
        elif score >= 0.65:
            grade, status = "B", "Perlu Pemeriksaan"
        elif score >= 0.40:
            grade, status = "C", "Perlu Pemeriksaan"
        else:
            grade, status = "D", "Ekstraksi Tidak Lengkap"

        if not issues:
            notes = "Evaluasi: seluruh field utama, rincian item, dan total struk konsisten."
        else:
            notes = "Evaluasi: perlu pemeriksaan pada " + ", ".join(issues) + "."

        return GradingSummary(grade=grade, similarity_score=score, status=status, notes=notes)
