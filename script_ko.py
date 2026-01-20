import os
import re
from io import BytesIO

from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit
from pypdf import PdfReader, PdfWriter


# ===== ОДНА запись (оставь ту, что тестируешь) =====
record = {
    "surname": "Викулина",
    "name": "Елена",
    "patronymic": "Ивановна",
    "competence": "Разработчик мехатронных систем реабилитации (экзоскелеты)",
    "role": "Оценивающие КО",
}

# ===== шаблоны =====
TEMPLATES = {
    "ГЭ": "./work/Главный эксперт 9x13.pdf",
    "Технические эксперты МКАГ": "./work/Технический_администратор_площадки_9x13.pdf",
    "Оценивающие КО" : "./work/Эксперт 9x13.pdf",
}

OUT_DIR = "./result"

# ==== шрифт с кириллицей ====
FONT_PATH = "/usr/share/fonts/noto/NotoSans-Regular.ttf"
FONT_NAME = "NotoSans"
pdfmetrics.registerFont(TTFont(FONT_NAME, FONT_PATH))


def safe_filename(s: str) -> str:
    s = re.sub(r"\s+", "_", s.strip())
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


def main():
    role = record.get("role", "")
    template_path = TEMPLATES.get(role)
    if not template_path:
        raise RuntimeError(f"Нет шаблона для роли: {role}")
    if not os.path.exists(template_path):
        raise RuntimeError(f"Не найден шаблон: {template_path}")

    os.makedirs(OUT_DIR, exist_ok=True)

    # ===== размер 9x13 см =====
    PAGE_W, PAGE_H = 255, 368

    # ===== координаты (ВЗЯТЫ ИЗ МАССОВОГО СКРИПТА) =====
    X = 80
    Y_SURNAME = 149
    Y_NAME = 121
    Y_PATR = 93
    Y_COMP = 66

    NAME_FONT_SIZE = 10
    COMP_FONT_SIZE = 8

    # --- слой с текстом ---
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
        text=record.get("competence", ""),
        font_name=FONT_NAME,
        font_size=COMP_FONT_SIZE,
        leading=10,
        max_lines=2,
    )

    c.save()
    packet.seek(0)

    # --- наложение на шаблон ---
    overlay = PdfReader(packet)
    background = PdfReader(template_path)

    writer = PdfWriter()
    page = background.pages[0]
    page.merge_page(overlay.pages[0])
    writer.add_page(page)

    fio = f"{record.get('surname','')}_{record.get('name','')}_{record.get('patronymic','')}"
    base = safe_filename(fio)
    out_path = os.path.join(OUT_DIR, f"{base}.pdf")

    with open(out_path, "wb") as f:
        writer.write(f)

    print("✅ Готово:", out_path)


if __name__ == "__main__":
    main()
