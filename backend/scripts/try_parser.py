from pathlib import Path

from app.services.extraction import extract_pdf_text
from app.services.field_parser import parse_invoice_text

SAMPLES = Path(__file__).resolve().parents[2] / "sample_data"

for pdf in sorted(SAMPLES.glob("invoice_*.pdf")):
    print(pdf.name)
    for key, value in parse_invoice_text(extract_pdf_text(str(pdf))).items():
        print(f"  {key}: {value}")