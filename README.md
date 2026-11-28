# FinDoc AI

**Intelligent financial document processing and reconciliation platform.**

FinDoc AI helps Finance and Accounts teams cut manual work. It extracts data from invoice PDFs, validates GST arithmetic with deterministic Python, reconciles a purchase register against a supplier statement, tracks supplier advances, and answers questions about the records through an AI assistant. All numbers come from SQL and Python. The LLM only chooses which query to run and phrases the result.

![Dashboard](docs/dashboard.png)

## Problem statement

Accounts teams spend hours retyping invoice details, checking that CGST + SGST + taxable amount equals the invoice total, and matching their books against supplier statements line by line. These checks are repetitive and error-prone, and mistakes lead to wrong tax-credit claims and supplier disputes.

## Features

| Module | What it does |
|---|---|
| Document upload | Upload PDF, XLSX and CSV files. Validates type and size (10 MB), shows processing status. |
| Data extraction | Reads text from PDF invoices and parses supplier, GSTIN, invoice number, date, taxable amount, CGST, SGST, IGST and total. The user reviews and corrects every extraction before saving. |
| GST validation | Rule-based arithmetic checks (CGST = SGST, no mixed tax types, total = taxable + GST, standard-rate warning, GSTIN format). Each problem comes with a reason. |
| Supplier reconciliation | Compares a purchase register with a supplier statement. Reports matched, amount-mismatch, missing (either side) and duplicate invoices, with a reason for each row. |
| Advance reconciliation | Total received, adjusted, remaining and outstanding per supplier. Flags over-adjusted advances. |
| AI assistant | Natural-language questions answered from the database, with the supporting records shown. Declines when the data does not exist. |
| Dashboard | Totals, GST breakdown, reconciliation counts and remaining advance. |

**Design rule:** LLMs handle language, Python handles math. Gemini never calculates a number and never sees raw documents.

## Technology stack

- **Frontend:** React, Vite, JavaScript, Tailwind CSS, Recharts, React Router
- **Backend:** Python 3.12, FastAPI, Pydantic, SQLAlchemy
- **Database:** PostgreSQL
- **Document processing:** PyMuPDF, Pandas, OpenPyXL
- **AI:** Google Gemini API (model set in `.env`)
- **Testing:** pytest (19 unit tests)

## Architecture

```mermaid
flowchart LR
    UI["React UI<br/>Dashboard, Upload, Invoices,<br/>Reconciliation, Advances, Assistant"]
    API["FastAPI backend"]
    subgraph Services
        EX["Extraction<br/>PyMuPDF, Pandas"]
        GST["GST validation<br/>pure Python"]
        REC["Reconciliation<br/>matching rules"]
        ADV["Advances<br/>pure Python"]
        TOOLS["Assistant tools<br/>SQL + Python"]
    end
    DB[("PostgreSQL")]
    FILES["uploads/ folder"]
    LLM["Gemini API<br/>routing + wording only"]

    UI -->|REST / JSON| API
    API --> EX
    API --> GST
    API --> REC
    API --> ADV
    API --> TOOLS
    EX --> FILES
    API --> DB
    TOOLS --> DB
    TOOLS -. tool name + result .-> LLM
```

**How the assistant works:**
1. Gemini reads the question and picks one tool from a fixed list (or none).
2. Python runs the SQL query or calculation for that tool.
3. Gemini phrases the result in one or two sentences.
4. The UI shows the sentence, the data, and the supporting records.

If no tool matches, or the data does not exist, the assistant says it has no information.

## Screenshots

| | |
|---|---|
| ![Invoice validation](docs/invoice-validation-error.png) | ![Reconciliation](docs/reconciliation-results.png) |
| GST validation flags a wrong invoice total | Reconciliation with a reason for every row |
| ![Advances](docs/advances.png) | ![Assistant](docs/assistant-mismatch.png) |
| Advance reconciliation, over-adjustment flagged | Assistant answer with supporting records |

![Assistant declining](docs/assistant-declines.png)

*The assistant declines questions outside the uploaded records.*

## Installation

**Prerequisites:** Python 3.12, Node.js 20+, PostgreSQL, Git. Tested on Windows.

```powershell
git clone https://github.com/its-ish/findoc-ai.git
cd findoc-ai
```

**1. Database.** Create an empty database:

```sql
CREATE DATABASE findoc;
```

**2. Backend.**

```powershell
cd backend
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
```

Edit `backend\.env` and set your PostgreSQL password and (optionally) a Gemini API key:

```
DATABASE_URL=postgresql+psycopg://postgres:YOUR_PASSWORD@localhost:5432/findoc
GEMINI_API_KEY=your-key-here
GEMINI_MODEL=gemini-3.5-flash-lite
```

Tables are created automatically on first start.

```powershell
uvicorn app.main:app --reload
```

API docs: http://127.0.0.1:8000/docs

**3. Frontend** (new terminal).

```powershell
cd frontend
npm install
npm run dev
```

Open http://localhost:5173

> **Note:** the backend only accepts requests from `http://localhost:5173`. If Vite starts on another port (5174, for example), another process is using 5173. Stop it, or you will see "Failed to fetch" in the browser.

**4. Tests.**

```powershell
cd backend
python -m pytest -v
```

The assistant needs a free Gemini API key from Google AI Studio. Without one, every other feature works and the assistant returns an error message. Model names change often, which is why the model is a setting.

## Sample data

All data in `sample_data/` is fictional.

- `invoice_*.pdf`: four fake invoices, including one with a deliberately wrong total
- `purchase_register.xlsx` and `supplier_statement.csv`: a register and statement with a planted duplicate, a missing invoice, an amount mismatch, and a supplier-name variation
- Regenerate them with `python scripts\generate_samples.py` from `backend`

Try it: upload an invoice PDF on the Upload page, review it on the Invoices page, then run the two sample files on the Reconciliation page.

## Sample outputs

**GST validation** of the wrong invoice:

```json
{
  "total_gst": 3600,
  "is_valid": false,
  "issues": [{
    "severity": "error",
    "code": "TOTAL_MISMATCH",
    "message": "Invoice total is 24000.00 but taxable (20000.00) + GST (3600.00) = 23600.00."
  }],
  "note": "Arithmetic validation only. This is not a legal GST compliance check."
}
```

**Reconciliation** of the sample files:

| Status | Supplier | Invoice | Reason |
|---|---|---|---|
| MATCHED | Sunrise Traders | INV-001 | All amounts agree. |
| AMOUNT_MISMATCH | Bluewave Supplies | BW-2045 | igst: register 9000 vs statement 9500; total: register 59000 vs statement 59500 |
| MATCHED | Greenfield Agro | GA/77 | All amounts agree. |
| DUPLICATE | Sunrise Traders | INV-002 | Same supplier and invoice number as row 5 in the register. |
| MISSING_IN_STATEMENT | Sunrise Traders | INV-002 | Invoice INV-002 is in the register but not in the statement. |
| MISSING_IN_REGISTER | Sunrise Traders | INV-003 | Invoice INV-003 is in the statement but not in the register. |

## API overview

| Endpoint | Purpose |
|---|---|
| `POST /documents/upload` | Upload a PDF, XLSX or CSV |
| `POST /documents/{id}/extract` | Extract fields from a PDF into a draft invoice |
| `GET /invoices`, `PUT /invoices/{id}` | List invoices, save corrections |
| `GET /invoices/{id}/validate` | Run GST validation |
| `POST /reconciliation/run` | Upload register and statement, run matching |
| `GET /reconciliation/{run_id}` | Results with reasons |
| `POST /advances`, `GET /advances/summary` | Record advances, per-supplier summary |
| `GET /dashboard` | Dashboard figures |
| `POST /assistant/ask` | Ask a question about the records |

## Limitations

- **Extraction is rule-based** and works on documents laid out as "Label: value". Other layouts may need correction on the review screen. Scanned PDFs (images) are not supported, and OCR is not implemented.
- **GST validation is arithmetic only.** It does not check GSTIN registration, legal rates for goods, or tax-credit eligibility.
- **Reconciliation expects the sample columns:** `supplier`, `invoice_no`, `taxable`, `cgst`, `sgst`, `igst`, `total`. Supplier names are normalized (case, punctuation, company suffixes) but never merged on fuzzy similarity. Same invoice number under a different supplier name is flagged for review.
- **The dashboard shows only the latest reconciliation run.**
- **Advance "outstanding"** is simplified: invoiced minus adjusted per supplier. Adjustments are not linked to specific invoices.
- **Uploading the same PDF twice** creates a duplicate invoice.
- **Schema changes** need manual migration, since the tables are created with `create_all` and no Alembic.
- **No authentication.** This is a local portfolio project.
- **Free Gemini tier:** Google may use free-tier content to improve its products, so use only fictional data. The assistant has six fixed question types, and wording can vary between runs, while the numbers do not.

## Future improvements

- OCR for scanned invoices (Tesseract)
- Column mapping for registers with different headers
- Linking advance adjustments to specific invoices
- Reconciliation history on the dashboard
- Duplicate-upload detection
- Alembic migrations and Docker setup
- Authentication and per-user data

## License

MIT