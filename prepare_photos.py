"""Remove photo backgrounds so all product pictures match.

Usage: python prepare_photos.py          (new photos only)
       python prepare_photos.py --all    (do every photo again)
"""
import sys
from pathlib import Path

from PIL import Image, ImageOps
from rembg import new_session, remove

HERE = Path(__file__).parent
ORIGINALS, PHOTOS = HERE / "originals", HERE / "photos"
SIZE, BORDER = 900, 40
MODEL = "isnet-general-use"  # small, and runs on a normal computer


def clean(source, target, session):
    with Image.open(source) as opened:
        photo = ImageOps.exif_transpose(opened).convert("RGB")
    cut = remove(photo, session=session)
    # Ignore faint leftovers when finding the edges of the product.
    box = cut.getchannel("A").point(lambda a: 255 if a > 20 else 0).getbbox()
    if not box:
        return False
    cut = ImageOps.contain(cut.crop(box), (SIZE - 2 * BORDER, SIZE - 2 * BORDER))
    page = Image.new("RGB", (SIZE, SIZE), "white")
    page.paste(cut, ((SIZE - cut.width) // 2, (SIZE - cut.height) // 2), cut)
    page.save(target, quality=90)
    return True


def main():
    if not ORIGINALS.exists():
        sys.exit("Make a folder named 'originals' and put your photos in it.")
    PHOTOS.mkdir(exist_ok=True)
    sources = sorted(p for p in ORIGINALS.iterdir()
                     if p.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp"))
    todo = [p for p in sources
            if "--all" in sys.argv or not (PHOTOS / f"{p.stem}.jpg").exists()]
    session = new_session(MODEL) if todo else None
    for source in todo:
        done = clean(source, PHOTOS / f"{source.stem}.jpg", session)
        print(f"{source.name}: {'done' if done else 'no product found, skipped'}")
    print(f"{len(todo)} photo(s) checked, {len(sources) - len(todo)} already done")


if __name__ == "__main__":
    main()
