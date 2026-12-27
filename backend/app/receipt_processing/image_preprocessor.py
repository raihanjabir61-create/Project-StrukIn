"""Utilitas preprocessing gambar struk berbasis OpenCV (orientasi, crop aman, deskew, kontras)."""

from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageOps


def load_oriented_rgb(image_path: str | Path) -> np.ndarray:
    """Membaca gambar dengan koreksi orientasi EXIF kamera HP dalam format RGB."""
    with Image.open(image_path) as img:
        oriented = ImageOps.exif_transpose(img).convert("RGB")
        return np.array(oriented)


def _order_box_points(box: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Mengurutkan 4 titik sudut kotak: top-left, top-right, bottom-right, bottom-left."""
    s = box.sum(axis=1)
    diff = np.diff(box, axis=1)
    tl = box[np.argmin(s)]
    br = box[np.argmax(s)]
    tr = box[np.argmin(diff)]
    bl = box[np.argmax(diff)]
    return tl, tr, br, bl


def detect_and_warp_receipt(rgb: np.ndarray) -> np.ndarray:
    """Mendeteksi area kertas struk dan meluruskan perspektifnya dengan margin aman.

    Jika kertas sudah memenuhi hampir seluruh frame (>88%) atau menyentuh tepi gambar,
    mengembalikan gambar RGB asli agar huruf di pinggir struk tidak terpotong.
    """
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    h, w = gray.shape
    if h < 100 or w < 100:
        return rgb

    blur = cv2.GaussianBlur(gray, (21, 21), 0)
    _, mask = cv2.threshold(blur, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        return rgb

    largest = max(contours, key=cv2.contourArea)
    area_ratio = cv2.contourArea(largest) / float(h * w)
    if area_ratio < 0.15 or area_ratio > 0.88:
        return rgb

    rect = cv2.minAreaRect(largest)
    box = cv2.boxPoints(rect)
    tl, tr, br, bl = _order_box_points(box)

    # Margin aman proporsional agar karakter di tepi kertas (termasuk atas/bawah) tidak terpotong
    pad_x = max(24.0, float(w) * 0.03)
    pad_y = max(32.0, float(h) * 0.03)
    tl = np.array([max(0.0, tl[0] - pad_x), max(0.0, tl[1] - pad_y)], dtype=np.float32)
    tr = np.array([min(float(w - 1), tr[0] + pad_x), max(0.0, tr[1] - pad_y)], dtype=np.float32)
    br = np.array([min(float(w - 1), br[0] + pad_x), min(float(h - 1), br[1] + pad_y)], dtype=np.float32)
    bl = np.array([max(0.0, bl[0] - pad_x), min(float(h - 1), bl[1] + pad_y)], dtype=np.float32)

    width = int(max(np.linalg.norm(br - bl), np.linalg.norm(tr - tl)))
    height = int(max(np.linalg.norm(tr - br), np.linalg.norm(tl - bl)))
    if width < 100 or height < 100:
        return rgb

    src = np.array([tl, tr, br, bl], dtype=np.float32)
    dst = np.array(
        [[0, 0], [width - 1, 0], [width - 1, height - 1], [0, height - 1]],
        dtype=np.float32,
    )
    matrix = cv2.getPerspectiveTransform(src, dst)
    return cv2.warpPerspective(
        rgb,
        matrix,
        (width, height),
        flags=cv2.INTER_CUBIC,
        borderMode=cv2.BORDER_REPLICATE,
    )


def deskew_receipt(rgb: np.ndarray) -> np.ndarray:
    """Meluruskan kemiringan kecil teks struk (-10° s.d. +10°) agar kolom kiri-kanan sejajar."""
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    inv = cv2.bitwise_not(gray)
    _, thresh = cv2.threshold(inv, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    # Gabungkan huruf secara horizontal agar membentuk blok baris teks
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (25, 3))
    dilated = cv2.dilate(thresh, kernel, iterations=1)
    coords = np.column_stack(np.where(dilated > 0))
    if len(coords) < 200:
        return rgb

    angle = cv2.minAreaRect(coords)[-1]
    if angle < -45:
        angle = -(90 + angle)
    elif angle > 45:
        angle = 90 - angle
    else:
        angle = -angle

    if abs(angle) < 1.0 or abs(angle) > 10.0:
        return rgb

    h, w = rgb.shape[:2]
    center = (w / 2.0, h / 2.0)
    matrix = cv2.getRotationMatrix2D(center, angle, 1.0)
    return cv2.warpAffine(
        rgb,
        matrix,
        (w, h),
        flags=cv2.INTER_CUBIC,
        borderMode=cv2.BORDER_REPLICATE,
    )


def enhance_for_shadow_and_faded_thermal(rgb: np.ndarray) -> np.ndarray:
    """Mengatasi bayangan tidak merata dan cetakan thermal pudar dengan normalisasi iluminasi."""
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    _, w = gray.shape
    if w < 800:
        scale = 1000.0 / float(w)
        gray = cv2.resize(gray, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)

    denoised = cv2.bilateralFilter(gray, 5, 45, 45)
    bg = cv2.GaussianBlur(denoised, (55, 55), 0)
    norm = cv2.divide(denoised, bg, scale=255)
    norm = cv2.normalize(norm, None, 0, 255, cv2.NORM_MINMAX)
    return cv2.cvtColor(norm, cv2.COLOR_GRAY2RGB)


def enhance_for_rapidocr(rgb: np.ndarray) -> np.ndarray:
    """Meningkatkan resolusi gambar kecil, kontras lokal, dan ketajaman tanpa merusak baris."""
    _, w = rgb.shape[:2]
    out = rgb
    if w < 600:
        scale = 800.0 / float(w)
        out = cv2.resize(out, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)

    # Tingkatkan kontras pencahayaan pada channel L (LAB) secara lembut
    lab = cv2.cvtColor(out, cv2.COLOR_RGB2LAB)
    l_chan, a_chan, b_chan = cv2.split(lab)
    clahe = cv2.createCLAHE(clipLimit=1.5, tileGridSize=(8, 8))
    l_chan = clahe.apply(l_chan)
    enhanced = cv2.cvtColor(cv2.merge((l_chan, a_chan, b_chan)), cv2.COLOR_LAB2RGB)

    # Penajaman ringan (unsharp mask) agar angka kecil (450, 81.300) lebih tegas
    blurred = cv2.GaussianBlur(enhanced, (0, 0), sigmaX=1.2)
    sharpened = cv2.addWeighted(enhanced, 1.3, blurred, -0.3, 0)
    return sharpened


def normalize_for_tesseract(rgb: np.ndarray) -> np.ndarray:
    """Menyiapkan gambar grayscale dengan pencahayaan merata dan tajam untuk Tesseract OCR."""
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    _, w = gray.shape
    if w < 1600:
        scale = 1600.0 / float(w)
        gray = cv2.resize(gray, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)

    bg = cv2.GaussianBlur(gray, (65, 65), 0)
    norm = cv2.divide(gray, bg, scale=255)
    norm = cv2.normalize(norm, None, 0, 255, cv2.NORM_MINMAX)

    # Penajaman ringan agar angka dan huruf tipis lebih terbaca Tesseract
    blurred = cv2.GaussianBlur(norm, (0, 0), sigmaX=1.0)
    return cv2.addWeighted(norm, 1.25, blurred, -0.25, 0)


def split_long_receipt_strips(
    rgb: np.ndarray, strip_height: int = 1600, overlap: int = 240
) -> list[tuple[int, np.ndarray]]:
    """Memecah struk panjang (>2400px, misal 100+ item) menjadi potongan tumpang-tindih.

    Setiap potongan mengembalikan (y_offset, strip_rgb) agar koordinat Y dapat
    direkonstruksi ulang tanpa memotong baris di perbatasan.
    """
    h, _ = rgb.shape[:2]
    if h <= 2400:
        return [(0, rgb)]

    strips: list[tuple[int, np.ndarray]] = []
    step = max(400, strip_height - overlap)
    y = 0
    while y < h:
        y_end = min(h, y + strip_height)
        strips.append((y, rgb[y:y_end]))
        if y_end >= h:
            break
        y += step
    return strips
