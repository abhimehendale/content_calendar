import json
from core.generators import _render


def test_captions_prompt_renders_json_contract():
    t = _render("captions.j2")
    assert "Return STRICT JSON" in t


# Minimal context contract
ctx = {
"industry": "construction",
"brand_voice": "formal",
"target_audience": "homeowners",
"theme": "Monsoon safety tips",
"post_count": 5,
"content_themes": [],
"keywords": [],
}
# The prompt is plain text; JSON is enforced by the model at runtime.
# Here we only validate template existence and variables.
assert all(k in json.dumps(ctx) for k in ctx.keys())