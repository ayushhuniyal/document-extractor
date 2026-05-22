import os
from typing import Any, Dict

import requests
from fastapi import FastAPI, File, HTTPException, UploadFile
from pydantic import BaseModel, HttpUrl

NANONETS_API_KEY = os.environ["NANONETS_API_KEY"]
NANONETS_ENDPOINT = "https://extraction-api.nanonets.com/api/v1/extract/sync"

app = FastAPI(
    title="Document Extractor",
    description="Extract structured data from any unstructured PDF using Nanonets OCR.",
)


class ExtractionRequest(BaseModel):
    pdf_url: HttpUrl


def _send_to_nanonets(pdf_bytes: bytes, filename: str) -> Dict[str, Any]:
    files = {"file": (filename, pdf_bytes, "application/pdf")}
    data = {"output_format": "json"}
    try:
        response = requests.post(
            NANONETS_ENDPOINT,
            headers={"Authorization": f"Bearer {NANONETS_API_KEY}"},
            files=files,
            data=data,
            timeout=60,
        )
        response.raise_for_status()
    except requests.RequestException as e:
        status = getattr(e.response, "status_code", None) if hasattr(e, "response") else None
        detail = getattr(e.response, "text", str(e)) if hasattr(e, "response") else str(e)
        raise HTTPException(
            status_code=502,
            detail=f"Nanonets API error (HTTP {status}): {detail}",
        )
    return response.json()


@app.post("/extract")
def extract(request: ExtractionRequest) -> Dict[str, Any]:
    pdf_url = str(request.pdf_url)

    print(f"[1/3] Downloading PDF from {pdf_url}")
    try:
        download = requests.get(
            pdf_url,
            headers={
                "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
                "Accept": "application/pdf,*/*",
                "Accept-Encoding": "gzip, deflate, br",
            },
            timeout=30,
        )
        download.raise_for_status()
    except requests.RequestException as e:
        raise HTTPException(status_code=400, detail=f"Failed to download PDF: {e}")

    pdf_bytes = download.content
    print(f"[2/2] Downloaded {len(pdf_bytes)} bytes — sending to Nanonets OCR")
    return _send_to_nanonets(pdf_bytes, "document.pdf")


@app.post("/extract/file")
async def extract_file(file: UploadFile = File(...)) -> Dict[str, Any]:
    print(f"[1/2] Received uploaded file: {file.filename} ({file.content_type})")
    pdf_bytes = await file.read()
    print(f"[2/2] Read {len(pdf_bytes)} bytes — sending to Nanonets OCR")
    result = _send_to_nanonets(pdf_bytes, file.filename or "document.pdf")
    print(f"Extraction complete — returning structured JSON to client")
    return result
