import json
import time
from typing import Any
from openai import OpenAI
from .config import settings


client = OpenAI(api_key=settings.OPENAI_API_KEY)


JSON_REPAIR_INSTRUCTIONS = (
"Return ONLY valid minified JSON. No commentary, no markdown, no code fences."
)


def _responses_call(messages: list[dict[str, str]], model: str = "gpt-4.1-mini") -> str:
    resp = client.responses.create(model=model, input=messages)
    # Responses API: content can be in different parts
    if resp.output_text is not None:
        return resp.output_text
    # Fallback: join text segments (rare)
    parts = []
    for item in resp.output: # type: ignore[attr-defined]
        if getattr(item, "type", None) == "message":
            for c in item.content:
                if c.type == "text":
                    parts.append(c.text)
    
    return "".join(parts)




def _safe_json_parse(raw: str) -> Any:
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        # Try one repair attempt via a system nudge
        repair = client.responses.create(model="gpt-4.1-mini", input=[
            {"role": "system", "content": JSON_REPAIR_INSTRUCTIONS},
            {"role": "user", "content": raw},
        ])
        txt = repair.output_text or "{}"
    return json.loads(txt)




def generate_ideas_and_captions(*, template: str, context: dict, model: str = "gpt-4.1-mini") -> list[dict]:
    messages = [{"role": "system", "content": template},{"role": "user", "content": json.dumps(context)},]
    raw = _responses_call(messages, model=model)
    data = _safe_json_parse(raw)
    if not isinstance(data, list):
        raise ValueError("Expected a JSON array of posts")
    return data




def generate_hashtags(*, template: str, context: dict, model: str = "gpt-4.1-mini") -> dict:
    messages = [{"role": "system", "content": template},{"role": "user", "content": json.dumps(context)},]
    raw = _responses_call(messages, model=model)
    data = _safe_json_parse(raw)
    if not isinstance(data, dict):
        raise ValueError("Expected a JSON object for hashtags")
    return data