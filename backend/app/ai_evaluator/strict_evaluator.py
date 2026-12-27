"""Implementasi alternatif IAIEvaluator dengan pemeriksaan konsistensi ketat (Materi 2 & 7)."""

import re
from decimal import Decimal

from app.business_logic.interfaces.ai_evaluator import GradingSummary, IAIEvaluator

BAD_ITEM_NAME_RE = re.compile(r"^\d+\s*[xX×*]\s*@?\s*[\d.,]+")


class StrictCompletenessEvaluator(IAIEvaluator):
    """Evaluator ketat yang memeriksa validitas nama item, qty × harga, subtotal, dan total struk."""

    def evaluate(self, extracted_data: dict, reference_data: dict | None = None) -> GradingSummary:
        items = extracted_data.get("items") or []
        store_name = (extracted_data.get("store_name") or "").strip()
        has_store = bool(store_name) and store_name != "Toko Tidak Diketahui"
        unidentified = set(extracted_data.get("unidentified_fields") or [])
        has_date = bool(extracted_data.get("transaction_date")) and "transaction_date" not in unidentified

        valid_items = 0
        for item in items:
            name = (item.get("item_name") or "").strip()
            qty = Decimal(str(item.get("quantity") or 0))
            unit = Decimal(str(item.get("unit_price") or 0))
            sub = Decimal(str(item.get("subtotal") or 0))
            bad_name = (
                not name
                or "Periksa Manual" in name
                or "Periksa Rincian" in name
                or bool(BAD_ITEM_NAME_RE.match(name))
            )
            if not bad_name and qty > 0 and unit >= 0 and abs((qty * unit) - sub) <= Decimal("5"):
                valid_items += 1

        all_items_valid = len(items) > 0 and valid_items == len(items)
        subtotal_sum = sum((Decimal(str(item.get("subtotal") or 0)) for item in items), Decimal("0.00"))
        printed_sub = extracted_data.get("printed_subtotal")
        sub_matches = (
            all_items_valid
            and (printed_sub is None or abs(subtotal_sum - Decimal(str(printed_sub))) <= Decimal("50"))
        )

        total_amount = Decimal(str(extracted_data.get("total_amount") or 0))
        disc = Decimal(str(extracted_data.get("discount_amount") or 0))
        tax = Decimal(str(extracted_data.get("tax_amount") or 0))
        svc = Decimal(str(extracted_data.get("service_charge") or 0))
        other = Decimal(str(extracted_data.get("other_charges") or 0))
        rnd = Decimal(str(extracted_data.get("rounding_amount") or 0))
        tax_inc = bool(extracted_data.get("tax_included"))
        expected_total = subtotal_sum - disc + (Decimal("0.00") if tax_inc else tax + svc) + other + rnd
        receipt_total = extracted_data.get("receipt_total")
        total_matches = (
            total_amount > 0
            and abs(expected_total - total_amount) <= Decimal("50")
            and (receipt_total is None or abs(total_amount - Decimal(str(receipt_total))) <= Decimal("50"))
        )

        score = (
            (0.20 if has_store else 0.0)
            + (0.15 if has_date else 0.0)
            + (0.35 if all_items_valid else (0.15 if valid_items > 0 else 0.0))
            + (0.15 if sub_matches else 0.0)
            + (0.15 if total_matches else 0.0)
        )
        score = round(score, 2)

        if score >= 0.90 and all_items_valid and sub_matches and total_matches:
            grade, status = "A", "Akurat"
        elif score >= 0.70:
            grade, status = "B", "Perlu Pemeriksaan"
        elif score >= 0.45:
            grade, status = "C", "Perlu Pemeriksaan"
        else:
            grade, status = "D", "Ekstraksi Tidak Lengkap"

        note_suffix = (
            "Seluruh item, subtotal, dan total konsisten."
            if status == "Akurat"
            else "Terdapat item atau nominal yang perlu diperiksa."
        )
        return GradingSummary(
            grade=grade,
            similarity_score=score,
            status=status,
            notes=f"Evaluasi ketat (simulasi): {note_suffix}",
        )
