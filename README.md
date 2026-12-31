# Product Catalogue Generator

Turns a simple product list (CSV) into a print-ready A4 PDF catalogue.

- Cover, contents page with clickable links, brand introductions and back page
- 4 items per row and 4 rows per page, grouped by category
- Finds each product photo by its SKU
- Shows whether an item is frozen, chilled or dry
- Leaves out inactive products
- Lists the products that still need a photo
- Can remove photo backgrounds, so all pictures match

All products and brands in this repo are made-up samples.

## How to use

1. Install Python 3, then run:

   ```
   pip install -r requirements.txt
   ```

2. Edit `products.csv` (you can open it in Excel or Google Sheets, then save it as CSV).
3. Make a folder named `photos` next to `catalogue.py` and put your JPG or PNG photos in it, named by SKU, for example `PA001.jpg`.
4. Create the catalogue:

   ```
   python catalogue.py
   ```

The result is `catalogue.pdf`. To change the title, company name or contact, edit the settings at the top of `catalogue.py`.

## Clean up photos (optional)

This removes the background from each photo and puts the product on white.

1. Run `pip install -r requirements-photos.txt`.
2. Put the original photos in a folder named `originals`, named by SKU.
3. Run `python prepare_photos.py`. The clean photos are saved in `photos`.

The first run downloads the background removal model, so it needs internet. Your photos stay on your computer. Check each result before printing.

## Cover and brands

- For a photo on the cover, save it as `photos/cover.jpg`. Without one, a pasta drawing is used.
- Edit `brands.csv` to change the brand introductions. Delete the file to leave that page out.

## Product list columns

| Column | Example |
| --- | --- |
| sku | PA001 |
| name | Spaghetti |
| brand | Pastificio Esempio |
| category | Pasta |
| packing | 12 x 500 g |
| storage | frozen, chilled or dry |
| active | yes or no |

## Built with

- [ReportLab](https://pypi.org/project/reportlab/) creates the PDF
- [rembg](https://github.com/danielgatis/rembg) removes photo backgrounds
- [Pillow](https://github.com/python-pillow/Pillow) crops and resizes photos
- [Claude](https://claude.ai) helped write the code
