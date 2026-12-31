# Product Catalogue Generator

Turns a simple product list (CSV) into a print-ready A4 PDF catalogue.

- 4 items per row and 4 rows per page, grouped by category
- Finds each product photo by its SKU
- Shows whether an item is frozen, chilled or dry
- Leaves out inactive products
- Lists the products that still need a photo

All products in this repo are made-up samples.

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

## Product list columns

| Column | Example |
| --- | --- |
| sku | PA001 |
| name | Spaghetti |
| category | Pasta |
| packing | 12 x 500 g |
| storage | frozen, chilled or dry |
| active | yes or no |
