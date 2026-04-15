import os
import io
import re
import shutil
from datetime import datetime

from fastapi import APIRouter, UploadFile, File, HTTPException
import pytesseract
from PIL import Image

router = APIRouter(prefix="/receipt", tags=["Receipt"])

# Configure tesseract path: env variable for local Windows setups, default to /usr/bin/tesseract for Linux (Render)
#tesseract_cmd = os.getenv("TESSERACT_CMD", "/usr/bin/tesseract")
pytesseract.pytesseract.tesseract_cmd = "/usr/bin/tesseract"


def _normalize_amount(raw: str) -> float | None:
    cleaned = raw.replace(",", "").strip()
    try:
        return float(cleaned)
    except ValueError:
        return None


def _is_likely_identifier_number(raw_value: str) -> bool:
    digits_only = re.sub(r"\D", "", raw_value)
    # Very long integer-only values are usually IDs (GST/FSSAI/bill no/phone), not amounts.
    return len(digits_only) >= 8 and "." not in raw_value


def _is_noise_line_for_amount(line: str) -> bool:
    lowered = line.lower()
    noise_markers = (
        "gstin",
        "fssai",
        "lic",
        "license",
        "bill no",
        "invoice",
        "order no",
        "cashier",
        "phone",
        "mobile",
        "table",
    )
    return any(marker in lowered for marker in noise_markers)


def _extract_amount(text: str) -> float | None:
    # Prefer totals/subtotals over line-item prices.
    # Comprehensive patterns covering various receipt formats
    total_pattern_keywords = [
        r"grand\s*total",
        r"total\s*(?:amount)?",
        r"net\s*(?:amount)?",
        r"amount\s*(?:payable|due)",
        r"(?:payable|due)\s*amount",
        r"final\s*amount",
        r"balance\s*(?:payable|due)",
        r"(?:pay|paid)",
        r"total\s*bill",
        r"bill\s*amount",
    ]
    
    # Build regex pattern to match any total keyword followed by an amount.
    # OCR often inserts noisy symbols between label and value, so allow non-digits.
    keyword_pattern = "|".join(total_pattern_keywords)
    total_pattern = rf"(?:{keyword_pattern})\b[^0-9]{{0,20}}([0-9][0-9,]*\.?[0-9]{{0,2}})"

    # Search for total keywords, preferring matches closer to end of text (more likely to be the final total)
    total_matches = []
    for line_num, line in enumerate(text.splitlines()):
        if _is_noise_line_for_amount(line):
            continue

        lowered = line.lower()
        for match in re.finditer(total_pattern, lowered, flags=re.IGNORECASE):
            raw_value = match.group(1)
            if _is_likely_identifier_number(raw_value):
                continue

            amount = _normalize_amount(raw_value)
            if amount is not None and 0 < amount < 10_000_000:
                total_matches.append((line_num, amount))

    # If we found total pattern matches, return the last one (most likely final amount)
    if total_matches:
        return total_matches[-1][1]

    # If no total keyword found, extract all amounts and intelligently select the final one
    all_amounts = []
    for line in text.splitlines():
        if _is_noise_line_for_amount(line):
            continue

        for match in re.finditer(r"([0-9][0-9,]*\.?[0-9]{0,2})\b", line):
            raw_value = match.group(1)
            if _is_likely_identifier_number(raw_value):
                continue

            amount = _normalize_amount(raw_value)
            if amount is not None and 0 < amount < 10_000_000:
                all_amounts.append(amount)

    if not all_amounts:
        return None

    # Prefer values that look like totals and avoid tiny unit-price noise.
    candidates = [value for value in all_amounts if value >= 10]
    if candidates:
        return max(candidates)
    return max(all_amounts)


def _extract_date(text: str) -> str | None:
    patterns = [
        r"\b(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})\b",
        r"\b(\d{4}[/-]\d{1,2}[/-]\d{1,2})\b",
    ]

    for pattern in patterns:
        match = re.search(pattern, text)
        if not match:
            continue

        raw = match.group(1)
        for fmt in ("%d/%m/%Y", "%d-%m-%Y", "%d/%m/%y", "%d-%m-%y", "%Y/%m/%d", "%Y-%m-%d"):
            try:
                return datetime.strptime(raw, fmt).date().isoformat()
            except ValueError:
                continue

    return None


def _extract_description(text: str) -> str:
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    for line in lines[:8]:
        lowered = line.lower()
        if any(skip in lowered for skip in ("invoice", "bill", "receipt", "order no", "date", "gst", "tax")):
            continue
        if len(line) >= 3:
            return line[:120]
    return "Receipt purchase"


def _suggest_category(text: str) -> str:
    lowered = text.lower()
    if any(k in lowered for k in ("grocery", "mart", "supermarket", "restaurant", "food", "cafe", "swiggy", "zomato")):
        return "food"
    if any(k in lowered for k in ("uber", "ola", "petrol", "fuel", "diesel", "bus", "metro", "taxi")):
        return "transport"
    if any(k in lowered for k in ("amazon", "flipkart", "shopping", "store")):
        return "shopping"
    if any(k in lowered for k in ("movie", "cinema", "netflix", "spotify")):
        return "entertainment"
    if any(k in lowered for k in ("electricity", "water", "internet", "broadband", "bill", "rent")):
        return "bills"
    if any(k in lowered for k in ("hospital", "clinic", "pharmacy", "medical")):
        return "health"
    if any(k in lowered for k in ("school", "college", "course", "tuition", "book")):
        return "education"
    return "other"


@router.post("/scan")
async def scan_receipt(file: UploadFile = File(...)):
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Only image files are allowed")

    try:
        # Validate OCR engine availability before processing image.
        configured_cmd = pytesseract.pytesseract.tesseract_cmd
        cmd_exists = bool(configured_cmd and os.path.exists(configured_cmd))
        on_path = bool(shutil.which("tesseract"))
        if not cmd_exists and not on_path:
            raise HTTPException(
                status_code=400,
                detail=(
                    "OCR processing failed: tesseract is not installed or it's not in your PATH. "
                    "Install Tesseract or set TESSERACT_CMD to the executable path."
                ),
            )

        contents = await file.read()
        if not contents:
            raise HTTPException(status_code=400, detail="Uploaded file is empty")

        image = Image.open(io.BytesIO(contents))
        image = image.convert("RGB")

        text = pytesseract.image_to_string(image)
    except HTTPException:
        raise
    except pytesseract.TesseractNotFoundError as exc:
        raise HTTPException(
            status_code=400,
            detail=(
                "OCR processing failed: tesseract is not installed or it's not in your PATH. "
                "Install Tesseract or set TESSERACT_CMD to the executable path."
            ),
        ) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"OCR processing failed: {str(exc)}") from exc

    amount = _extract_amount(text)
    suggested_date = _extract_date(text)
    suggested_description = _extract_description(text)
    suggested_category = _suggest_category(text)

    return {
        "extractedText": text,
        "suggestedAmount": amount,
        "suggestedCategory": suggested_category,
        "suggestedDescription": suggested_description,
        "suggestedDate": suggested_date,
        "confidence": 0.85
    }