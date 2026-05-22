# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

General-purpose document extraction platform. Accepts any unstructured PDF (invoices, bank statements, contracts, etc.) and returns a structured JSON with keys automatically inferred by Nanonets OCR-3. No fields are hardcoded.

## Architecture

- **Single file** — `main.py` contains the FastAPI app and all extraction logic.
- **Flow** — download PDF bytes from the provided URL, send as multipart/form-data to Nanonets, return the raw extracted JSON to the client.

## Running the API

```bash
pip install -r requirements.txt
uvicorn main:app --reload
```

Interactive docs available at `http://localhost:8000/docs`.

## Environment

- `NANONETS_API_KEY` — Bearer token for the Nanonets OCR-3 API. No model_id needed.

## Key Conventions

- Nanonets OCR-3 sync endpoint: `POST https://extraction-api.nanonets.com/api/v1/extract/sync`
- Auth: `Authorization: Bearer <NANONETS_API_KEY>` — no model_id.
- Request format: multipart/form-data using `files=` and `data=` in requests (NOT a JSON body). Sending a JSON body causes a 422 "output_format field required, input null" error.
  ```python
  files = {"file": ("document.pdf", pdf_bytes, "application/pdf")}
  data = {"output_format": "json"}
  ```
- No `json_options` — Nanonets infers keys automatically from document content.
- The response is returned as-is to the client; no field mapping or schema enforcement.
- Python 3.9: use `Optional[X]`, not `X | None`.
