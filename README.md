# Document Extractor

A FastAPI service that extracts structured JSON from any unstructured PDF — invoices, bank statements, contracts, and more — using the Nanonets OCR-3 API, with keys inferred automatically from document content.

## Install

```bash
pip install -r requirements.txt
```

Set your API key:

```bash
export NANONETS_API_KEY="your_key_here"
```

## Run

```bash
uvicorn main:app --reload
```

Interactive docs available at `http://localhost:8000/docs`.

## Endpoints

### POST /extract

Accepts a JSON body with a publicly accessible PDF URL.

```bash
curl -X POST http://localhost:8000/extract \
  -H "Content-Type: application/json" \
  -d '{"pdf_url": "https://..."}'
```

### POST /extract/file

Accepts a local PDF file upload. Useful for testing without a public URL.

```bash
curl -X POST http://localhost:8000/extract/file \
  -F "file=@/path/to/document.pdf"
```

## Examples

The following outputs were captured from live API calls. Notice that the JSON schema differs across document types — Nanonets infers the structure automatically based on document content, with no hardcoded fields in the service.

---

### Invoice (slicedinvoices.com)

**URL:** https://slicedinvoices.com/pdf/wordpress-pdf-invoice-plugin-sample.pdf

```bash
curl -X POST http://localhost:8000/extract \
  -H "Content-Type: application/json" \
  -d '{"pdf_url": "https://slicedinvoices.com/pdf/wordpress-pdf-invoice-plugin-sample.pdf"}'
```

```json
{
  "invoice_details": {
    "invoice_number": "INV-3337",
    "order_number": "12345",
    "invoice_date": "January 25, 2016",
    "due_date": "January 31, 2016",
    "total_due": 93.5
  },
  "from": {
    "name": "DEMO - Sliced Invoices",
    "address": "Suite 5A-1204, 123 Somewhere Street, Your City AZ 12345",
    "email": "admin@slicedinvoices.com"
  },
  "to": {
    "name": "Test Business",
    "address": "123 Somewhere St, Melbourne, VIC 3000",
    "email": "test@test.com"
  },
  "line_items": [
    {
      "hrs_qty": 1,
      "service": "Web Design",
      "description": "This is a sample description...",
      "rate_price": 85,
      "adjust": "0.00%",
      "sub_total": 85
    }
  ],
  "totals": {
    "sub_total": 85,
    "tax": 8.5,
    "total": 93.5
  },
  "payment_info": {
    "bank_name": "ANZ Bank",
    "account_number": "1234 1234",
    "bsb_number": "4321 432"
  },
  "status": "Paid"
}
```

---

### Bank Statement (commercebank.com)

**URL:** https://www.commercebank.com/-/media/cb/pdf/personal/bank/statement_sample1.pdf?revision=54d56c85-b8e2-40a4-bd17-e09697b71bc6&modified=20211119170100

```bash
curl -X POST http://localhost:8000/extract \
  -H "Content-Type: application/json" \
  -d '{"pdf_url": "https://www.commercebank.com/-/media/cb/pdf/personal/bank/statement_sample1.pdf?revision=54d56c85-b8e2-40a4-bd17-e09697b71bc6&modified=20211119170100"}'
```

```json
{
  "bank_info": {
    "name": "Commerce Bank",
    "address": "1000 Walnut, Kansas City MO 64106-3686",
    "customer_service_phone": "816-234-2265"
  },
  "customer_info": {
    "name": "Jane Customer",
    "address": "1234 Anywhere Dr., Small Town, MO 12345-6789"
  },
  "statement_details": {
    "primary_account_number": "000009752",
    "statement_date": "June 5, 2003",
    "page_number": 1
  },
  "account_summary": {
    "account_name": "CONNECTIONS CHECKING",
    "account_number": "000009752",
    "beginning_balance": 7126.11,
    "deposits_and_other_credits": 3615.08,
    "atm_withdrawals_and_debits": -20,
    "ending_balance": 10521.19
  },
  "deposits_and_other_credits": [
    {
      "description": "Deposit",
      "ref_nbr": "130012345",
      "date_credited": "05-15",
      "amount": 3615.08
    }
  ],
  "checks_paid": [
    { "date_paid": "05-12", "check_number": "1001", "amount": 75 },
    { "date_paid": "05-18", "check_number": "1002", "amount": 30 },
    { "date_paid": "05-24", "check_number": "1003", "amount": 200 }
  ],
  "total_checks_paid": 305
}
```

---

### Membership Invoice (brilliantdirectories.com)

**URL:** https://www.brilliantdirectories.com/wp-content/uploads/2018/08/Downloadable-PDF-Invoices-Add-On-Samples.pdf

```bash
curl -X POST http://localhost:8000/extract \
  -H "Content-Type: application/json" \
  -d '{"pdf_url": "https://www.brilliantdirectories.com/wp-content/uploads/2018/08/Downloadable-PDF-Invoices-Add-On-Samples.pdf"}'
```

```json
{
  "invoice_details": {
    "invoice_number": "13594027",
    "date": "06/23/2018",
    "status": ["PAID", "UNPAID", "CANCELLED"]
  },
  "business_info": {
    "name": "Your Business Name",
    "address": "1 Main St., Beverly Hills, CA 90210",
    "phone": "+1 (800) 555-5555",
    "email": "email@yourdomain.com"
  },
  "invoiced_to": {
    "name": "John Smith",
    "address": "123 Oak Ave., Los Angeles, CA 90017"
  },
  "line_items": [
    {
      "description": "Premium Membership - Monthly",
      "total": "USD $50.00"
    },
    {
      "description": "Promotional Code: 25OFF - 25.00% Recurring Discount",
      "total": "USD $-12.50"
    }
  ],
  "summary": {
    "sub_total": "USD $37.50",
    "credit": "USD $0.00",
    "total": "USD $37.50"
  },
  "transactions": [
    {
      "transaction_date": "06/23/2018",
      "transaction_id": "ch_9CdwKtEDJAI2k4ZEVqkl0xQr",
      "amount": "USD $37.50"
    }
  ]
}
```

---

## Scale note

The Nanonets sync endpoint (`/api/v1/extract/sync`) processes documents synchronously and is well-suited for PDFs up to ~5 pages. For higher page counts or bulk workloads, the natural next step is Nanonets' async endpoint, which returns a job ID that you poll for completion.
