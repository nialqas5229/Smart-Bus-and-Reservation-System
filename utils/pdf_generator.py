from datetime import datetime


def _escape_pdf_text(value):
    text = str(value if value is not None else "")
    return text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def generate_ticket_pdf(path, lines):
    """Write a simple text ticket PDF to path."""
    y = 760
    commands = ["BT", "/F1 13 Tf", "72 760 Td", "17 TL"]
    for index, line in enumerate(lines):
        if index == 0:
            commands.append(f"({_escape_pdf_text(line)}) Tj")
        else:
            commands.append(f"T* ({_escape_pdf_text(line)}) Tj")
    commands.append("ET")
    stream = "\n".join(commands)

    objects = [
        "1 0 obj << /Type /Catalog /Pages 2 0 R >> endobj",
        "2 0 obj << /Type /Pages /Kids [3 0 R] /Count 1 >> endobj",
        "3 0 obj << /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >> endobj",
        "4 0 obj << /Type /Font /Subtype /Type1 /BaseFont /Helvetica >> endobj",
        f"5 0 obj << /Length {len(stream.encode('latin-1', 'replace'))} >> stream\n{stream}\nendstream endobj",
    ]

    pdf = "%PDF-1.4\n"
    offsets = []
    for obj in objects:
        offsets.append(len(pdf.encode("latin-1", "replace")))
        pdf += obj + "\n"

    xref = len(pdf.encode("latin-1", "replace"))
    pdf += f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n"
    for offset in offsets:
        pdf += f"{offset:010d} 00000 n \n"
    pdf += f"trailer << /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF"

    with open(path, "wb") as handle:
        handle.write(pdf.encode("latin-1", "replace"))


def format_generated_date():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
