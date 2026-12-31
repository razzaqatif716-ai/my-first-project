"""Create a PDF product catalogue from a CSV file, matching photos by SKU.

Usage: python catalogue.py [products.csv] [catalogue.pdf]
"""
import csv
import sys
from pathlib import Path

from reportlab.lib.colors import HexColor, white
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import ImageReader, simpleSplit
from reportlab.pdfgen import canvas

# ---- Settings you can change ----
TITLE = "Product Catalogue"
COMPANY = "Sample Foods"
CONTACT = "hello@example.com"
COLUMNS, ROWS = 4, 4
PHOTO_FOLDER = Path(__file__).parent / "photos"

DARK, GREY, PALE = HexColor("#1F2A24"), HexColor("#6B736E"), HexColor("#F1F0EA")
STORAGE_COLOURS = {
    "frozen": HexColor("#2F6DA8"),
    "chilled": HexColor("#2E8B7A"),
    "dry": HexColor("#A8752F"),
}
REQUIRED = ["sku", "name", "category", "packing", "storage", "active"]

PAGE_W, PAGE_H = A4
MARGIN, GAP, BANNER_H, FOOTER_H = 32, 10, 62, 34
CARD_W = (PAGE_W - 2 * MARGIN - (COLUMNS - 1) * GAP) / COLUMNS
CARD_H = (PAGE_H - BANNER_H - FOOTER_H - 14 - (ROWS - 1) * GAP) / ROWS


def load_products(path):
    """Return active products grouped by category, in the order of the file."""
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        missing = [c for c in REQUIRED if c not in (reader.fieldnames or [])]
        if missing:
            sys.exit(f"Missing column(s) in {path}: {', '.join(missing)}")
        rows = [{k: (r[k] or "").strip() for k in REQUIRED} for r in reader]
    groups, seen = {}, set()
    for row in rows:
        if row["active"].lower() != "yes":
            continue
        if row["sku"] in seen:
            sys.exit(f"SKU used twice: {row['sku']}")
        seen.add(row["sku"])
        groups.setdefault(row["category"], []).append(row)
    if not groups:
        sys.exit("No active products found.")
    return groups


def find_photo(sku):
    for ext in (".jpg", ".jpeg", ".png"):
        path = PHOTO_FOLDER / f"{sku}{ext}"
        if path.exists():
            return path
    return None


def draw_cover(pdf, groups):
    pdf.setFillColor(DARK)
    pdf.rect(0, 0, PAGE_W, PAGE_H, stroke=0, fill=1)
    pdf.setFillColor(white)
    pdf.setFont("Helvetica", 15)
    pdf.drawString(MARGIN + 16, PAGE_H - 90, COMPANY)
    pdf.setFont("Helvetica-Bold", 42)
    y = PAGE_H - 330
    for line in simpleSplit(TITLE, "Helvetica-Bold", 42, PAGE_W - 120):
        pdf.drawString(MARGIN + 16, y, line)
        y -= 48
    pdf.setFont("Helvetica", 13)
    for category, items in groups.items():
        y -= 22
        pdf.drawString(MARGIN + 16, y, f"{category}  ({len(items)})")
    pdf.drawString(MARGIN + 16, 60, CONTACT)
    pdf.showPage()


def draw_page_frame(pdf, category, page):
    pdf.setFillColor(DARK)
    pdf.rect(0, PAGE_H - BANNER_H, PAGE_W, BANNER_H, stroke=0, fill=1)
    pdf.setFillColor(white)
    pdf.setFont("Helvetica-Bold", 22)
    pdf.drawString(MARGIN, PAGE_H - 39, category)
    pdf.setFillColor(GREY)
    pdf.setFont("Helvetica", 8)
    pdf.drawString(MARGIN, 16, f"{COMPANY}  |  {CONTACT}")
    pdf.drawRightString(PAGE_W - MARGIN, 16, str(page))


def draw_card(pdf, item, x, top):
    photo_h = CARD_H - 62
    photo = find_photo(item["sku"])
    if photo:
        pdf.drawImage(ImageReader(str(photo)), x, top - photo_h, CARD_W, photo_h,
                      preserveAspectRatio=True, mask="auto")
    else:
        pdf.setFillColor(PALE)
        pdf.rect(x, top - photo_h, CARD_W, photo_h, stroke=0, fill=1)
        pdf.setFillColor(GREY)
        pdf.setFont("Helvetica", 8)
        pdf.drawCentredString(x + CARD_W / 2, top - photo_h / 2, "Photo to add")

    y = top - photo_h - 12
    pdf.setFillColor(GREY)
    pdf.setFont("Helvetica", 8)
    pdf.drawString(x, y, item["sku"])
    storage = item["storage"].lower()
    pdf.setFillColor(STORAGE_COLOURS.get(storage, GREY))
    pdf.setFont("Helvetica-Bold", 8)
    pdf.drawRightString(x + CARD_W, y, storage.capitalize())

    pdf.setFillColor(DARK)
    pdf.setFont("Helvetica-Bold", 9.5)
    lines = simpleSplit(item["name"], "Helvetica-Bold", 9.5, CARD_W)
    if len(lines) > 2:
        print(f"Note: name shortened to 2 lines for {item['sku']}")
        lines = [lines[0], lines[1] + "..."]
    for line in lines:
        y -= 12
        pdf.drawString(x, y, line)
    pdf.setFillColor(GREY)
    pdf.setFont("Helvetica", 8)
    pdf.drawString(x, y - 12, item["packing"])


def build(source, output):
    groups = load_products(source)
    pdf = canvas.Canvas(str(output), pagesize=A4)
    pdf.setTitle(f"{COMPANY} - {TITLE}")
    draw_cover(pdf, groups)
    page, per_page = 1, COLUMNS * ROWS
    for category, items in groups.items():
        for start in range(0, len(items), per_page):
            page += 1
            draw_page_frame(pdf, category, page)
            for i, item in enumerate(items[start:start + per_page]):
                row, col = divmod(i, COLUMNS)
                draw_card(pdf, item, MARGIN + col * (CARD_W + GAP),
                          PAGE_H - BANNER_H - 14 - row * (CARD_H + GAP))
            pdf.showPage()
    pdf.save()
    products = [p for items in groups.values() for p in items]
    no_photo = [p["sku"] for p in products if not find_photo(p["sku"])]
    print(f"Created {output}: {len(products)} products, {page} pages")
    if no_photo:
        print(f"{len(no_photo)} without a photo: {', '.join(no_photo)}")


if __name__ == "__main__":
    args = sys.argv[1:]
    build(args[0] if args else "products.csv",
          args[1] if len(args) > 1 else "catalogue.pdf")
