"""Implementasi RapidOCRProvider (PaddleOCR ONNX lokal) dengan preprocessing & confidence tracking."""

from app.business_logic.exceptions import TransientServiceError
from app.business_logic.interfaces.ocr_provider import IOCRProvider
from app.receipt_processing.image_preprocessor import (
    deskew_receipt,
    detect_and_warp_receipt,
    enhance_for_rapidocr,
    enhance_for_shadow_and_faded_thermal,
    load_oriented_rgb,
    split_long_receipt_strips,
)


class RapidOCRProvider(IOCRProvider):
    """Provider OCR lokal berbasis deep learning (RapidOCR / PaddleOCR ONNX)."""

    def __init__(self) -> None:
        self._engine = None
        self.last_confidence: float | None = None

    @property
    def provider_name(self) -> str:
        return "rapidocr"

    def _get_engine(self):
        if self._engine is None:
            from rapidocr_onnxruntime import RapidOCR

            engine = RapidOCR()
            # Matikan angle classifier agar angka pendek seperti "999.000" tidak terbalik 180 derajat
            engine.use_angle_cls = False
            self._engine = engine
        return self._engine

    @staticmethod
    def _group_boxes_into_lines(result: list) -> tuple[str, float | None]:
        """Mengelompokkan kotak teks ke baris horizontal serta menghitung rata-rata confidence."""
        items: list[tuple[float, float, float, str]] = []
        scores: list[float] = []
        for box, text, score in result:
            clean_text = (text or "").strip()
            if not clean_text:
                continue
            try:
                scores.append(float(score))
            except (TypeError, ValueError):
                pass
            ys = [pt[1] for pt in box]
            xs = [pt[0] for pt in box]
            y_center = sum(ys) / len(ys)
            x_left = min(xs)
            height = max(ys) - min(ys)
            items.append((y_center, x_left, height, clean_text))

        if not items:
            return "", None

        items.sort(key=lambda item: (item[0], item[1]))

        lines: list[list[tuple[float, str]]] = []
        current_y: float | None = None
        current_tol: float = 14.0

        for y_center, x_left, height, text in items:
            if current_y is None or abs(y_center - current_y) > current_tol:
                lines.append([(x_left, text)])
                current_y = y_center
                current_tol = max(12.0, height * 0.75)
            else:
                lines[-1].append((x_left, text))

        formatted_lines = [
            " ".join(t for _, t in sorted(line, key=lambda pair: pair[0]))
            for line in lines
        ]
        mean_conf = round(sum(scores) / len(scores), 4) if scores else None
        return "\n".join(formatted_lines).strip(), mean_conf

    def _run_on_image(self, engine, rgb) -> tuple[str, float | None]:
        strips = split_long_receipt_strips(rgb)
        if len(strips) == 1:
            enhanced = enhance_for_rapidocr(rgb)
            result, _ = engine(enhanced)
            return self._group_boxes_into_lines(result) if result else ("", None)

        # Struk panjang (>2400px): proses per strip dengan offset Y dan deduplikasi area overlap
        merged_boxes: list[tuple[list, str, float]] = []
        seen_signatures: list[tuple[float, float, str]] = []

        for y_offset, strip in strips:
            enhanced = enhance_for_rapidocr(strip)
            result, _ = engine(enhanced)
            if not result:
                continue
            for box, text, score in result:
                clean = (text or "").strip()
                if not clean:
                    continue
                shifted_box = [[pt[0], pt[1] + y_offset] for pt in box]
                yc = sum(pt[1] for pt in shifted_box) / len(shifted_box)
                xc = sum(pt[0] for pt in shifted_box) / len(shifted_box)
                is_dup = any(
                    abs(yc - sy) < 16.0 and abs(xc - sx) < 40.0 and st == clean
                    for sy, sx, st in seen_signatures
                )
                if not is_dup:
                    seen_signatures.append((yc, xc, clean))
                    merged_boxes.append((shifted_box, clean, score))

        return self._group_boxes_into_lines(merged_boxes)

    def extract_text(self, image_path: str) -> str:
        try:
            rgb = load_oriented_rgb(image_path)
            warped = deskew_receipt(detect_and_warp_receipt(rgb))
            engine = self._get_engine()
            text, conf = self._run_on_image(engine, warped)

            # Jika hasil minim atau confidence rendah, uji normalisasi bayangan/thermal
            if len(text.splitlines()) < 3 or len(text) < 40 or (conf is not None and conf < 0.65):
                shadow_fixed = enhance_for_shadow_and_faded_thermal(warped)
                alt_res, _ = engine(shadow_fixed)
                alt_text, alt_conf = self._group_boxes_into_lines(alt_res) if alt_res else ("", None)
                if (alt_conf or 0.0) > (conf or 0.0) and len(alt_text.splitlines()) >= len(text.splitlines()):
                    text, conf = alt_text, alt_conf

            if not text:
                raw_res, _ = engine(rgb)
                text, conf = self._group_boxes_into_lines(raw_res) if raw_res else ("", None)

            self.last_confidence = conf
            return text
        except Exception as exc:
            raise TransientServiceError(f"Gagal menjalankan RapidOCR: {exc}") from exc
