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
WEBSITE = "www.example.com"
COLUMNS, ROWS = 4, 4
PHOTO_FOLDER = Path(__file__).parent / "photos"
COVER_PHOTO = PHOTO_FOLDER / "cover.jpg"  # optional
BRANDS_FILE = Path(__file__).parent / "brands.csv"  # optional

DARK, GREY, PALE = HexColor("#1F2A24"), HexColor("#6B736E"), HexColor("#F1F0EA")
WHEAT = HexColor("#D9B45B")
STORAGE_COLOURS = {
    "frozen": HexColor("#2F6DA8"),
    "chilled": HexColor("#2E8B7A"),
    "dry": HexColor("#A8752F"),
}
REQUIRED = ["sku", "name", "brand", "category", "packing", "storage", "active"]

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


def load_brands(groups):
    """Return (brand, introduction) pairs for brands that are in the catalogue."""
    if not BRANDS_FILE.exists():
        return []
    used = {p["brand"] for items in groups.values() for p in items}
    with open(BRANDS_FILE, newline="", encoding="utf-8-sig") as f:
        rows = [(r["brand"].strip(), r["introduction"].strip())
                for r in csv.DictReader(f)]
    return [row for row in rows if row[0] in used]


def draw_strands(pdf, bottom, top):
    """Draw loose strands of pasta across the page."""
    pdf.saveState()
    area = pdf.beginPath()
    area.rect(0, bottom, PAGE_W, top - bottom)
    pdf.clipPath(area, stroke=0)
    pdf.setStrokeColor(WHEAT)
    pdf.setLineWidth(3.2)
    middle, height = (bottom + top) / 2, top - bottom
    for i in range(26):
        shift = (i - 13) * 7.5 * height / 488
        pdf.bezier(-20, middle + shift * 2.1,
                   PAGE_W * 0.35, middle + height * 0.75 - shift * 1.6,
                   PAGE_W * 0.6, middle - height * 0.75 + shift * 0.4,
                   PAGE_W + 20, middle + shift * 1.9)
    pdf.restoreState()


def draw_cover(pdf):
    pdf.setFillColor(DARK)
    pdf.rect(0, 0, PAGE_W, PAGE_H, stroke=0, fill=1)
    picture_bottom = PAGE_H * 0.42
    if COVER_PHOTO.exists():
        image = ImageReader(str(COVER_PHOTO))
        w, h = image.getSize()
        scale = max(PAGE_W / w, (PAGE_H - picture_bottom) / h)
        pdf.saveState()
        area = pdf.beginPath()
        area.rect(0, picture_bottom, PAGE_W, PAGE_H - picture_bottom)
        pdf.clipPath(area, stroke=0)
        pdf.drawImage(image, (PAGE_W - w * scale) / 2,
                      (PAGE_H + picture_bottom - h * scale) / 2, w * scale, h * scale)
        pdf.restoreState()
    else:
        draw_strands(pdf, picture_bottom, PAGE_H)
    pdf.setFillColor(white)
    y = picture_bottom - 74
    pdf.setFont("Helvetica-Bold", 46)
    for line in simpleSplit(TITLE, "Helvetica-Bold", 46, PAGE_W - 2 * MARGIN):
        pdf.drawString(MARGIN, y, line)
        y -= 50
    pdf.setFont("Helvetica", 17)
    pdf.drawString(MARGIN, 48, COMPANY)
    pdf.showPage()


def draw_contents(pdf, groups, starts, page):
    draw_page_frame(pdf, "Contents", page)
    y = PAGE_H - BANNER_H - 56
    for category, items in groups.items():
        pdf.setFillColor(DARK)
        pdf.setFont("Helvetica-Bold", 15)
        pdf.drawString(MARGIN, y, category)
        pdf.drawRightString(PAGE_W - MARGIN, y, str(starts[category]))
        pdf.setFillColor(GREY)
        pdf.setFont("Helvetica", 10)
        pdf.drawString(MARGIN, y - 15, f"{len(items)} products")
        pdf.linkRect("", category, (MARGIN, y - 22, PAGE_W - MARGIN, y + 16),
                     relative=0, Border="[0 0 0]")
        y -= 46
    y -= 6
    pdf.setFont("Helvetica-Bold", 10)
    x = MARGIN
    for storage, colour in STORAGE_COLOURS.items():
        pdf.setFillColor(colour)
        pdf.rect(x, y, 9, 9, stroke=0, fill=1)
        pdf.drawString(x + 14, y + 1, storage.capitalize())
        x += 80
    pdf.showPage()


def draw_brands(pdf, brands, page):
    draw_page_frame(pdf, "Our brands", page)
    y = PAGE_H - BANNER_H - 56
    for brand, introduction in brands:
        pdf.setFillColor(DARK)
        pdf.setFont("Helvetica-Bold", 15)
        pdf.drawString(MARGIN, y, brand)
        pdf.setFillColor(GREY)
        pdf.setFont("Helvetica", 11)
        for line in simpleSplit(introduction, "Helvetica", 11, PAGE_W * 0.7)[:3]:
            y -= 17
            pdf.drawString(MARGIN, y, line)
        y -= 42
    pdf.showPage()


def draw_back(pdf):
    pdf.setFillColor(DARK)
    pdf.rect(0, 0, PAGE_W, PAGE_H, stroke=0, fill=1)
    draw_strands(pdf, PAGE_H * 0.7, PAGE_H)
    pdf.setFillColor(white)
    pdf.setFont("Helvetica-Bold", 30)
    pdf.drawString(MARGIN, 128, COMPANY)
    pdf.setFont("Helvetica", 14)
    pdf.drawString(MARGIN, 96, CONTACT)
    pdf.drawString(MARGIN, 74, WEBSITE)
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
    photo_h = CARD_H - 72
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
    pdf.drawString(x, y - 22, item["brand"])


def build(source, output):
    groups = load_products(source)
    brands = load_brands(groups)
    per_page = COLUMNS * ROWS
    first = 4 if brands else 3
    starts, page = {}, first
    for category, items in groups.items():
        starts[category] = page
        page += -(-len(items) // per_page)

    pdf = canvas.Canvas(str(output), pagesize=A4)
    pdf.setTitle(f"{COMPANY} - {TITLE}")
    draw_cover(pdf)
    draw_contents(pdf, groups, starts, 2)
    if brands:
        draw_brands(pdf, brands, 3)
    page = first
    for category, items in groups.items():
        pdf.bookmarkPage(category)
        pdf.addOutlineEntry(category, category)
        for start in range(0, len(items), per_page):
            draw_page_frame(pdf, category, page)
            for i, item in enumerate(items[start:start + per_page]):
                row, col = divmod(i, COLUMNS)
                draw_card(pdf, item, MARGIN + col * (CARD_W + GAP),
                          PAGE_H - BANNER_H - 14 - row * (CARD_H + GAP))
            pdf.showPage()
            page += 1
    draw_back(pdf)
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
