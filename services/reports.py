from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

ASSET_DIR = Path(__file__).resolve().parent.parent / "assets" / "reports"
ASSET_DIR.mkdir(parents=True, exist_ok=True)


def create_pdf_report(title: str, lines: list[str], filename: str) -> str:
    path = ASSET_DIR / filename
    pdf = canvas.Canvas(str(path), pagesize=A4)
    width, height = A4
    pdf.setFont("Helvetica-Bold", 16)
    pdf.drawString(40, height - 50, title)
    pdf.setFont("Helvetica", 11)
    y = height - 80
    for line in lines:
        pdf.drawString(40, y, line[:120])
        y -= 18
        if y < 50:
            pdf.showPage()
            y = height - 50
    pdf.save()
    return str(path)
