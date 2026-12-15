from io import BytesIO
from textwrap import wrap
from reportlab.pdfgen.canvas import Canvas

def report(lines):
    buf = BytesIO()
    pdf = Canvas(buf)
    y = 790
    for line in lines:
        for part in wrap(str(line), 85):
            if y < 50:
                pdf.showPage()
                y = 790
            pdf.setFillColorRGB(.04,.32,.31)
            pdf.setFont('Helvetica-Bold' if y==790 else 'Helvetica', 15 if y==790 else 11)
            pdf.drawString(45, y, part.encode('latin1','replace').decode('latin1'))
            y -= 21
        y -= 6
    pdf.save()
    return buf.getvalue()


