
import re
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer,
    Table, TableStyle, HRFlowable
)

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "docs" / "report_draft.md"
OUTPUT = ROOT / "report.pdf"

styles = getSampleStyleSheet()

styles.add(ParagraphStyle(
    name="ReportTitle", parent=styles["Title"],
    fontSize=18, leading=22, alignment=TA_CENTER,
    textColor=colors.HexColor("#17365D"), spaceAfter=10
))
styles.add(ParagraphStyle(
    name="Section", parent=styles["Heading1"],
    fontSize=13, leading=16, spaceBefore=9, spaceAfter=5,
    textColor=colors.HexColor("#17365D"), keepWithNext=True
))
styles.add(ParagraphStyle(
    name="Subsection", parent=styles["Heading2"],
    fontSize=10.5, leading=13, spaceBefore=6, spaceAfter=3,
    textColor=colors.HexColor("#24476B"), keepWithNext=True
))
styles.add(ParagraphStyle(
    name="BodySmall", parent=styles["BodyText"],
    fontSize=8, leading=10, spaceAfter=4
))
styles.add(ParagraphStyle(
    name="BulletSmall", parent=styles["BodyText"],
    fontSize=7.8, leading=9.5, leftIndent=12,
    firstLineIndent=-8, spaceAfter=2
))
styles.add(ParagraphStyle(
    name="TableCell", parent=styles["BodyText"],
    fontSize=6.5, leading=8
))
styles.add(ParagraphStyle(
    name="TableHeader", parent=styles["BodyText"],
    fontName="Helvetica-Bold", fontSize=6.5,
    leading=8, textColor=colors.white
))


def format_text(text):
    text = escape(text.strip())
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<i>\1</i>", text)
    text = re.sub(r"`([^`]+)`", r'<font name="Courier">\1</font>', text)
    return text


def parse_cells(line):
    return [x.strip() for x in line.strip().strip("|").split("|")]


def is_separator(line):
    return all(
        re.fullmatch(r":?-{3,}:?", cell.replace(" ", ""))
        for cell in parse_cells(line)
    )


def footer(canvas, document):
    canvas.saveState()
    canvas.setFont("Helvetica", 7)
    canvas.setFillColor(colors.grey)
    canvas.drawString(
        18 * mm, 10 * mm,
        "BankingPromptOps | BITS WILP GenAI Part B"
    )
    canvas.drawRightString(
        A4[0] - 18 * mm, 10 * mm,
        f"Page {document.page}"
    )
    canvas.restoreState()


def build_content(markdown):
    lines = markdown.splitlines()
    story = []
    i = 0
    first_title = True

    while i < len(lines):
        line = lines[i].strip()

        if not line:
            i += 1
            continue

        # Markdown tables
        if line.startswith("|"):
            table_lines = []

            while i < len(lines) and lines[i].strip().startswith("|"):
                table_lines.append(lines[i].strip())
                i += 1

            rows = []

            for index, row in enumerate(table_lines):
                if is_separator(row):
                    continue

                style = "TableHeader" if index == 0 else "TableCell"
                rows.append([
                    Paragraph(format_text(cell), styles[style])
                    for cell in parse_cells(row)
                ])

            if rows:
                column_count = max(len(row) for row in rows)

                for row in rows:
                    row.extend(
                        [Paragraph("", styles["TableCell"])]
                        * (column_count - len(row))
                    )

                available_width = A4[0] - 36 * mm
                column_width = available_width / column_count

                table = Table(
                    rows,
                    colWidths=[column_width] * column_count,
                    repeatRows=1
                )

                table.setStyle(TableStyle([
                    ("BACKGROUND", (0, 0), (-1, 0),
                     colors.HexColor("#24476B")),
                    ("GRID", (0, 0), (-1, -1), 0.3, colors.grey),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("LEFTPADDING", (0, 0), (-1, -1), 3),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 3),
                    ("TOPPADDING", (0, 0), (-1, -1), 3),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1),
                     [colors.white, colors.HexColor("#F3F6F9")]),
                ]))

                story.extend([Spacer(1, 3), table, Spacer(1, 5)])

            continue

        # Headings
        heading = re.match(r"^(#{1,3})\s+(.*)$", line)

        if heading:
            level = len(heading.group(1))
            title = format_text(heading.group(2))

            if level == 1 and first_title:
                story.append(Paragraph(title, styles["ReportTitle"]))
                first_title = False
            elif level == 1:
                story.append(Paragraph(title, styles["Section"]))
            else:
                story.append(Paragraph(title, styles["Subsection"]))

            i += 1
            continue

        # Horizontal separator
        if line in ("---", "***", "___"):
            story.append(HRFlowable(
                width="100%", thickness=0.5,
                color=colors.grey, spaceBefore=3, spaceAfter=5
            ))
            i += 1
            continue

        # Bullets and numbered lists
        bullet = re.match(r"^[-*+]\s+(.*)", line)
        numbered = re.match(r"^\d+[.)]\s+(.*)", line)

        if bullet or numbered:
            item = (bullet or numbered).group(1)
            marker = "• " if bullet else "– "
            story.append(Paragraph(
                marker + format_text(item),
                styles["BulletSmall"]
            ))
            i += 1
            continue

        # Blockquotes
        if line.startswith(">"):
            story.append(Paragraph(
                format_text(line.lstrip("> ")),
                styles["BodySmall"]
            ))
            i += 1
            continue

        # Normal paragraphs
        paragraph = [line]
        i += 1

        while i < len(lines):
            next_line = lines[i].strip()

            if (
                not next_line
                or next_line.startswith(("#", "|", ">", "---"))
                or re.match(r"^[-*+]\s+", next_line)
                or re.match(r"^\d+[.)]\s+", next_line)
            ):
                break

            paragraph.append(next_line)
            i += 1

        story.append(Paragraph(
            format_text(" ".join(paragraph)),
            styles["BodySmall"]
        ))

    return story


def main():
    if not SOURCE.exists():
        raise FileNotFoundError(f"Report source missing: {SOURCE}")

    document = SimpleDocTemplate(
        str(OUTPUT),
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=14 * mm,
        bottomMargin=17 * mm,
        title="BankingPromptOps - GenAI Part B",
        author="Group 4"
    )

    document.build(
        build_content(SOURCE.read_text(encoding="utf-8")),
        onFirstPage=footer,
        onLaterPages=footer
    )

    print(f"\nPDF created: {OUTPUT}")
    print(f"Total pages: {document.page}")

    if document.page <= 8:
        print("PASS: Within the 8-page submission limit.")
    else:
        print("WARNING: PDF exceeds the 8-page limit.")


if __name__ == "__main__":
    main()
