"""Optional Claude calls. Every agent works without them (rules only).

Claude is used when ANTHROPIC_API_KEY / ANTHROPIC_AUTH_TOKEN is set, or MONEYTRAIL_AI=1
after `ant auth login`. Set MONEYTRAIL_AI=0 to force rules only.
"""
import json
import os

MODEL = "claude-opus-5-5"


def enabled():
    flag = os.environ.get("MONEYTRAIL_AI")
    if flag is not None:
        return flag == "1"
    return bool(os.environ.get("ANTHROPIC_API_KEY") or os.environ.get("ANTHROPIC_AUTH_TOKEN"))


def ask_json(content, schema, effort="low"):
    """One Claude call that must return JSON matching `schema`. Returns a dict."""
    import anthropic

    client = anthropic.Anthropic()
    response = client.beta.messages.create(
        model=MODEL,
        max_tokens=16000,
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",  # if Claude declines, the API retries on a fallback model
        output_config={"effort": effort, "format": {"type": "json_schema", "schema": schema}},
        messages=[{"role": "user", "content": content}],
    )
    if response.stop_reason == "refusal":
        raise RuntimeError("Claude declined the request")
    if response.stop_reason == "max_tokens":
        raise RuntimeError("Claude's answer was cut off")
    text = next(b.text for b in response.content if b.type == "text")
    return json.loads(text)
