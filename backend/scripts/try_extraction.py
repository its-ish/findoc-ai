from pathlib import Path

from app.services.extraction import extract_pdf_text, extract_table

SAMPLES = Path(__file__).resolve().parents[2] / "sample_data"

print(extract_pdf_text(str(SAMPLES / "invoice_GA-77.pdf")))
print(extract_table(str(SAMPLES / "purchase_register.xlsx"))[:2])
print(extract_table(str(SAMPLES / "supplier_statement.csv"))[:2])