import os
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

EXPORT_PDF_DIR = "exports/pdf"

def export_pdf(scan_data):
    os.makedirs(EXPORT_PDF_DIR, exist_ok=True)
    filename = f"systemlens_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    path = os.path.join(EXPORT_PDF_DIR, filename)

    c = canvas.Canvas(path, pagesize=A4)
    width, height = A4
    y = height - 50

    c.setFont("Helvetica-Bold", 18)
    c.drawString(40, y, "SystemLens-j14 Hardware Report")

    y -= 28
    c.setFont("Helvetica", 10)
    c.drawString(40, y, "Only detected live data is shown. Missing values are marked Not Available.")

    y -= 30

    def write_line(text):
        nonlocal y
        if y < 60:
            c.showPage()
            y = height - 50
            c.setFont("Helvetica", 9)
        c.drawString(45, y, str(text)[:110])
        y -= 14

    def write_section(title, data):
        nonlocal y
        if y < 80:
            c.showPage()
            y = height - 50

        c.setFont("Helvetica-Bold", 13)
        c.drawString(40, y, title)
        y -= 20

        c.setFont("Helvetica", 9)

        if isinstance(data, dict):
            for key, value in data.items():
                write_line(f"{key}: {value}")
        else:
            write_line(data)

        y -= 12

    for section, data in scan_data.items():
        write_section(section.upper(), data)

    c.save()
    return path
