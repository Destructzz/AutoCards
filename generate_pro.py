import os
import re
import json
import secrets
import string
from io import BytesIO

from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit
from pypdf import PdfReader, PdfWriter

# ==== вход/выход ====
INPUT_JSON = "./pro.json"
OUT_DIR = "./result"

TEMPLATES = {
    "ГЭ": "./work/Главный эксперт 9x13.pdf",
    "Технические эксперты МКАГ": "./work/Технический_администратор_площадки_9x13.pdf",
    "Оценивающие КО" : "./work/Эксперт 9x13.pdf",
    "Индустриальные эксперты" : "./work/Индустриальный эксперт 9x13-3.pdf",
}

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


def rand_str(length: int,
             alphabet: str = string.ascii_letters + string.digits) -> str:
    """
    Генерирует криптостойкую случайную строку заданной длины.
    По умолчанию: A-Z a-z 0-9
    """
    if length < 0:
        raise ValueError("length must be >= 0")
    return ''.join(secrets.choice(alphabet) for _ in range(length))

def render_badge(record: dict, template_path: str) -> str:
    os.makedirs(OUT_DIR, exist_ok=True)

    # Размер 9x13см, как у тебя сейчас
    PAGE_W, PAGE_H = 255, 368

    # Координаты (как у тебя сейчас)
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
    out_name = f"{base}{rand_str(4)}.pdf"
    out_path = os.path.join(OUT_DIR, out_name)

    with open(out_path, "wb") as f:
        writer.write(f)

    return out_path




def main():
    # --- загрузка json ---
    with open(INPUT_JSON, "r", encoding="utf-8") as f:
        data = json.load(f)

    # --- проверка шаблона ГЭ ---
    ge_template = TEMPLATES.get("Индустриальные эксперты")
    if not ge_template or not os.path.exists(ge_template):
        raise RuntimeError(f"Не найден шаблон для Индустриальные эксперты: {ge_template}")

    made = 0
    skipped = 0

    for record in data:
        # делаем пока только ГЭ
        if record.get("role") != "Индустриальные эксперты":
            skipped += 1
            continue

        out_path = render_badge(record, ge_template)
        made += 1
        print("✅", out_path)

    print(f"\nГотово. Сделано Оценивающие Индустриальные эксперты: {made}, пропущено других ролей: {skipped}")

    out_files = [f for f in os.listdir(OUT_DIR) if f.lower().endswith(".pdf")]
    print(f"📦 Файлов в {OUT_DIR}: {len(out_files)}")



if __name__ == "__main__":
    main()
