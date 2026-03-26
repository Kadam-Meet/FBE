from fastapi import APIRouter
import re

router = APIRouter(prefix="/voice", tags=["Voice"])


@router.post("/parse")
def parse_voice(data: dict):

    transcript = data.get("transcript", "").lower()

    # detect amount
    amount_match = re.search(r"\d+\.?\d*", transcript)
    amount = float(amount_match.group()) if amount_match else 0

    category = "other"

    if "food" in transcript or "lunch" in transcript or "dinner" in transcript:
        category = "food"
    elif "uber" in transcript or "taxi" in transcript or "fuel" in transcript:
        category = "transport"
    elif "amazon" in transcript or "shopping" in transcript:
        category = "shopping"
    elif "movie" in transcript or "netflix" in transcript:
        category = "entertainment"
    elif "bill" in transcript or "rent" in transcript:
        category = "bills"

    return {
        "transcript": transcript,
        "parsedExpense": {
            "amount": amount,
            "category": category,
            "description": transcript
        },
        "confidence": 0.85
    }