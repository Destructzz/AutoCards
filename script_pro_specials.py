from io import BytesIO

from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from pypdf import PdfReader, PdfWriter

# ===== вход/выход =====
INPUT_PDF = "Папилин_Николай_МихайловичeQjr.pdf"
OUTPUT_PDF = "Папилин_Николай_Михайлович_new.pdf"

# ===== текст =====
TEXT = 'ООО "Домодедовский пивоваренный завод"'

# ===== шрифт (кириллица) =====
FONT_PATH = "/usr/share/fonts/noto/NotoSans-Regular.ttf"
FONT_NAME = "NotoSans"
pdfmetrics.registerFont(TTFont(FONT_NAME, FONT_PATH))

# ===== размер страницы (как у тебя) =====
PAGE_W, PAGE_H = 255, 368

# ===== позиция текста =====
X = 80
Y = 29
FONT_SIZE = 7


def main():
    # слой с текстом
    packet = BytesIO()
    c = canvas.Canvas(packet, pagesize=(PAGE_W, PAGE_H))
    c.setFont(FONT_NAME, FONT_SIZE)
    c.drawString(X, Y, TEXT)
    c.save()
    packet.seek(0)

    # накладываем на pdf
    overlay = PdfReader(packet)
    background = PdfReader(INPUT_PDF)

    writer = PdfWriter()
    page = background.pages[0]
    page.merge_page(overlay.pages[0])
    writer.add_page(page)

    with open(OUTPUT_PDF, "wb") as f:
        writer.write(f)

    print("✅ Готово:", OUTPUT_PDF)


if __name__ == "__main__":
    main()
