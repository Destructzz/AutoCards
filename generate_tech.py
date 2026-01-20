import os
import re
import json
from io import BytesIO

from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from pypdf import PdfReader, PdfWriter

INPUT_JSON = "./clean_badges_final.json"
OUT_DIR = "./result"

ROLE_FILTER = "Технические эксперты МКАГ"

TEMPLATES = {
    "ГЭ": "./work/Главный эксперт 9x13.pdf",
    "Технические эксперты МКАГ": "./work/Технический_администратор_площадки_9x13.pdf",
}

# ===== шрифт =====
FONT_PATH = "/usr/share/fonts/noto/NotoSans-Regular.ttf"
FONT_NAME = "NotoSans"
pdfmetrics.registerFont(TTFont(FONT_NAME, FONT_PATH))


def safe_filename(s: str) -> str:
    s = re.sub(r"\s+", "_", str(s).strip())
    s = re.sub(r"[^0-9A-Za-zА-Яа-яЁё_\-]+", "", s)
    return s or "badge"


def render_one(record: dict, template_path: str, out_path: str):
    # ===== размер 9x13 см =====
    PAGE_W, PAGE_H = 255, 368

    # ===== координаты (твои) =====
    X = 80
    Y_SURNAME = 119
    Y_NAME = 91
    Y_PATR = 63

    FONT_SIZE = 10

    packet = BytesIO()
    c = canvas.Canvas(packet, pagesize=(PAGE_W, PAGE_H))

    c.setFont(FONT_NAME, FONT_SIZE)
    c.drawString(X, Y_SURNAME, record.get("surname", ""))
    c.drawString(X, Y_NAME, record.get("name", ""))
    c.drawString(X, Y_PATR, record.get("patronymic", ""))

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
    """Если файл уже есть — добавляем _2, _3 ..."""
    if not os.path.exists(base_path):
        return base_path
    root, ext = os.path.splitext(base_path)
    i = 2
    while True:
        p = f"{root}_{i}{ext}"
        if not os.path.exists(p):
            return p
        i += 1


def main():
    template_path = TEMPLATES.get(ROLE_FILTER)
    if not template_path:
        raise RuntimeError(f"Нет шаблона для роли: {ROLE_FILTER}")
    if not os.path.exists(template_path):
        raise RuntimeError(f"Не найден шаблон: {template_path}")

    with open(INPUT_JSON, "r", encoding="utf-8") as f:
        data = json.load(f)

    os.makedirs(OUT_DIR, exist_ok=True)

    made = 0
    skipped = 0

    for record in data:
        if record.get("role") != ROLE_FILTER:
            skipped += 1
            continue

        fio = f"{record.get('surname','')}_{record.get('name','')}_{record.get('patronymic','')}"
        base = safe_filename(fio)
        out_path = os.path.join(OUT_DIR, f"{base}.pdf")
        out_path = unique_path(out_path)

        render_one(record, template_path, out_path)
        made += 1
        print("✅", out_path)

    print(f"\nГотово. Сделано '{ROLE_FILTER}': {made}, пропущено остальных: {skipped}")


if __name__ == "__main__":
    main()
