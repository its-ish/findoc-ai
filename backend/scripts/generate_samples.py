from pathlib import Path

import pandas as pd
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

OUT = Path(__file__).resolve().parents[2] / "sample_data"
OUT.mkdir(exist_ok=True)

# Fictional invoices. All names and GSTINs are made up.
INVOICES = [
    # supplier, gstin, number, date, taxable, cgst, sgst, igst, total
    ("Sunrise Traders", "33AAAAA0000A1Z5", "INV-001", "05-10-2026", 100000, 9000, 9000, 0, 118000),
    ("Bluewave Supplies", "33BBBBB1111B1Z5", "BW-2045", "12-10-2026", 50000, 0, 0, 9000, 59000),
    # deliberate error: total should be 23600
    ("Greenfield Agro", "33CCCCC2222C1Z5", "GA/77", "18-10-2026", 20000, 1800, 1800, 0, 24000),
    ("Apex Technologies","33DDDDD3333D1Z5","AT-105","22-10-2026",30000,2700,2700,0,35400),
]


def make_invoice_pdf(row):
    supplier, gstin, number, date, taxable, cgst, sgst, igst, total = row
    safe_name = number.replace("/", "-")
    c = canvas.Canvas(str(OUT / f"invoice_{safe_name}.pdf"), pagesize=A4)
    y = 800
    lines = [
        supplier,
        f"GSTIN: {gstin}",
        "TAX INVOICE",
        f"Invoice No: {number}",
        f"Invoice Date: {date}",
        "",
        f"Taxable Amount: {taxable:.2f}",
        f"CGST: {cgst:.2f}",
        f"SGST: {sgst:.2f}",
        f"IGST: {igst:.2f}",
        f"Total Amount: {total:.2f}",
    ]
    for line in lines:
        c.drawString(60, y, line)
        y -= 22
    c.save()


for row in INVOICES:
    make_invoice_pdf(row)

cols = ["supplier", "invoice_no", "taxable", "cgst", "sgst", "igst", "total"]

# Purchase register (our books)
register = pd.DataFrame(
    [
        ("Sunrise Traders", "INV-001", 100000, 9000, 9000, 0, 118000),
        ("Bluewave Supplies", "BW-2045", 50000, 0, 0, 9000, 59000),
        ("Greenfield Agro", "GA/77", 20000, 1800, 1800, 0, 23600),
        ("Sunrise Traders", "INV-002", 40000, 3600, 3600, 0, 47200),
        ("Sunrise Traders", "INV-002", 40000, 3600, 3600, 0, 47200),  # duplicate
    ],
    columns=cols,
)

# Supplier statement (their books)
statement = pd.DataFrame(
    [
        ("Sunrise Traders Pvt Ltd", "INV-001", 100000, 9000, 9000, 0, 118000),
        ("Bluewave Supplies", "BW-2045", 50000, 0, 0, 9500, 59500),  # amount mismatch
        ("Greenfield Agro", "GA/77", 20000, 1800, 1800, 0, 23600),
        ("Sunrise Traders", "INV-003", 10000, 900, 900, 0, 11800),  # missing in register
    ],
    columns=cols,
)

register.to_excel(OUT / "purchase_register.xlsx", index=False)
statement.to_csv(OUT / "supplier_statement.csv", index=False)
print("Sample files written to", OUT)