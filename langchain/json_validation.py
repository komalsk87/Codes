import json
import re
from typing import Literal
from pydantic import BaseModel, Field, ValidationError


class SupportTicket(BaseModel):
    category: Literal["billing", "bug", "feature_request", "other"]
    severity: int = Field(ge=1, le=5)
    summary: str = Field(min_length=5, max_length=160)


def extract_json_block(raw_text: str) -> str:
    """Strip markdown fences or surrounding commentary if present."""
    fenced = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", raw_text)
    if fenced:
        return fenced.group(1).strip()
    start, end = raw_text.find("{"), raw_text.rfind("}")
    return raw_text[start : end + 1].strip() if start != -1 and end != -1 else raw_text.strip()


def parse_ticket_with_retry(llm_call_fn, user_message: str, max_retries: int = 2) -> SupportTicket:
    prompt = (
        "Extract a support ticket as JSON with keys: "
        'category ("billing"|"bug"|"feature_request"|"other"), '
        "severity (1-5), summary (<=160 chars). Return ONLY JSON.\n"
        f"Message: {user_message}"
    )
    last_error = ""

    for attempt in range(max_retries + 1):
        current_prompt = (
            prompt
            if attempt == 0
            else f"{prompt}\n\nPrevious attempt failed with:\n{last_error}\nFix the JSON and return ONLY valid JSON."
        )
        raw_output = llm_call_fn(current_prompt)
        try:
            cleaned = extract_json_block(raw_output)
            data = json.loads(cleaned)
            return SupportTicket.model_validate(data)
        except (json.JSONDecodeError, ValidationError) as exc:
            last_error = str(exc)

    raise ValueError(f"Failed to produce valid SupportTicket after {max_retries + 1} attempts: {last_error}")