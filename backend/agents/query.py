import json
import os
import re
from typing import Dict, List


def has_openai_key() -> bool:
    key = (os.getenv("OPENAI_API_KEY") or "").strip()
    return bool(key)


def safe_json_parse(text: str, fallback: Dict) -> Dict:
    try:
        return json.loads(text)
    except Exception:
        try:
            start = text.find("{")
            end = text.rfind("}") + 1
            return json.loads(text[start:end])
        except Exception:
            return fallback


def _fallback_keywords(invention: str, max_keywords: int = 5) -> List[str]:
    stop_words = {
        "the",
        "and",
        "for",
        "with",
        "that",
        "this",
        "from",
        "into",
        "using",
        "uses",
        "use",
        "system",
        "method",
        "device",
        "based",
        "real",
        "time",
        "data",
    }
    tokens = re.findall(r"[a-zA-Z0-9\-]+", invention.lower())
    ranked = []
    seen = set()
    for token in tokens:
        if len(token) < 4 or token in stop_words:
            continue
        if token not in seen:
            seen.add(token)
            ranked.append(token)
    if not ranked:
        ranked = ["invention", "technology", "automation", "analytics", "system"]
    return ranked[:max_keywords]


def query_agent(invention: str) -> Dict:
    fallback = {
        "keywords": _fallback_keywords(invention),
        "domain": "General Technology",
        "search_query": invention,
    }

    if not has_openai_key():
        return fallback

    prompt = f"""You are the Query Agent for a patent analysis system.

Your job is to extract search ready patent concepts from the user's invention.

Return JSON only.

Input invention:
{invention}

Return exactly this JSON schema:

{{
  "keywords": ["keyword 1", "keyword 2", "keyword 3", "keyword 4", "keyword 5"],
  "domain": "short domain name",
  "search_query": "one concise search query"
}}

Rules:
1. Keywords must be technical and patent searchable.
2. Domain must be short.
3. Do not include markdown.
4. Do not include explanations.
5. Return valid JSON only."""

    try:
        from openai import OpenAI

        client = OpenAI()
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You return valid JSON only."},
                {"role": "user", "content": prompt},
            ],
            temperature=0.2,
        )
        content = response.choices[0].message.content or ""
        parsed = safe_json_parse(content, fallback)
        keywords = parsed.get("keywords")
        if not isinstance(keywords, list) or not keywords:
            parsed["keywords"] = fallback["keywords"]
        parsed["keywords"] = [str(k).strip() for k in parsed["keywords"][:5] if str(k).strip()]
        parsed["domain"] = str(parsed.get("domain", fallback["domain"])).strip() or fallback["domain"]
        parsed["search_query"] = (
            str(parsed.get("search_query", fallback["search_query"])).strip() or fallback["search_query"]
        )
        return parsed
    except Exception:
        return fallback
