import os
import re
import json
import sys
from io import BytesIO

from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit
from pypdf import PdfReader, PdfWriter

# ==== вход/выход ====
OUT_DIR = "./result"

TEMPLATE_PATH = "./work/Эксперт - наставник 9x13.pdf"

BOTTOM_TEXT = "Геопространственная цифровая инженерия"

# ==== шрифт с кириллицей ====
FONT_CANDIDATES = [
    "/usr/share/fonts/noto/NotoSans-Regular.ttf",
    "C:/Windows/Fonts/arial.ttf",
    "C:/Windows/Fonts/Arial.ttf",
    "C:/Windows/Fonts/calibri.ttf",
    "C:/Windows/Fonts/Calibri.ttf",
]

FONT_NAME = "CustomFont"
FONT_PATH = next((p for p in FONT_CANDIDATES if os.path.exists(p)), None)
if not FONT_PATH:
    raise RuntimeError(
        "Не найден шрифт. Укажи путь к .ttf в FONT_CANDIDATES."
    )

pdfmetrics.registerFont(TTFont(FONT_NAME, FONT_PATH))


def safe_filename(s: str) -> str:
    s = re.sub(r"\s+", "_", str(s).strip())
    s = re.sub(r"[^0-9A-Za-zА-Яа-яЁё_\-]+", "", s)
    return s or "badge"


def draw_wrapped(c, x, y_top, max_width, text, font_name, font_size, leading=10, max_lines=2):
    if not text:
        return
    lines = simpleSplit(str(text), font_name, font_size, max_width)
    lines = lines[:max_lines]
    y = y_top
    for line in lines:
        c.drawString(x, y, line)
        y -= leading


def render_badge(record: dict, template_path: str, out_path: str):
    # Размер 9x13см
    PAGE_W, PAGE_H = 255, 368

    # Координаты (как в других шаблонах 9x13)
    X = 80
    Y_SURNAME = 149
    Y_NAME = 121
    Y_PATR = 93
    Y_COMP = 66

    NAME_FONT_SIZE = 10
    COMP_FONT_SIZE = 8

    packet = BytesIO()
    c = canvas.Canvas(packet, pagesize=(PAGE_W, PAGE_H))

    c.setFont(FONT_NAME, NAME_FONT_SIZE)
    c.drawString(X, Y_SURNAME, record.get("surname", ""))
    c.drawString(X, Y_NAME, record.get("name", ""))
    c.drawString(X, Y_PATR, record.get("patronymic", ""))

    c.setFont(FONT_NAME, COMP_FONT_SIZE)
    draw_wrapped(
        c,
        x=X,
        y_top=Y_COMP,
        max_width=160,
        text=BOTTOM_TEXT,
        font_name=FONT_NAME,
        font_size=COMP_FONT_SIZE,
        leading=10,
        max_lines=2,
    )

    c.save()
    packet.seek(0)

    overlay = PdfReader(packet)
    background = PdfReader(template_path)

    writer = PdfWriter()
    page = background.pages[0]
    page.merge_page(overlay.pages[0])
    writer.add_page(page)

    with open(out_path, "wb") as f:
        writer.write(f)


def unique_path(base_path: str) -> str:
    if not os.path.exists(base_path):
        return base_path
    root, ext = os.path.splitext(base_path)
    i = 2
    while True:
        candidate = f"{root}_{i}{ext}"
        if not os.path.exists(candidate):
            return candidate
        i += 1


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Укажи путь к json: python generate_expert.py <json>")

    input_json = sys.argv[1]

    if not os.path.exists(TEMPLATE_PATH):
        raise RuntimeError(f"Не найден шаблон: {TEMPLATE_PATH}")

    if not os.path.exists(input_json):
        raise RuntimeError(f"Не найден json: {input_json}")

    with open(input_json, "r", encoding="utf-8") as f:
        data = json.load(f)

    os.makedirs(OUT_DIR, exist_ok=True)

    made = 0
    for record in data:
        fio = f"{record.get('surname','')}_{record.get('name','')}_{record.get('patronymic','')}"
        base = safe_filename(fio)
        out_path = os.path.join(OUT_DIR, f"{base}.pdf")
        out_path = unique_path(out_path)

        render_badge(record, TEMPLATE_PATH, out_path)
        made += 1
        print("✅", out_path)

    print(f"\nГотово. Сделано: {made}")


if __name__ == "__main__":
    main()