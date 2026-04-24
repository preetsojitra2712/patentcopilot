import json
import os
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


def _fallback_reasoning(invention: str, patents: List[Dict]) -> Dict:
    top_score = patents[0]["score"] if patents else 0.0
    if top_score > 0.78:
        risk = "High"
        confidence = 0.82
    elif top_score >= 0.55:
        risk = "Medium"
        confidence = 0.72
    else:
        risk = "Low"
        confidence = 0.62

    top_titles = [p["title"] for p in patents[:3]]
    summary = (
        f"The invention was compared against the closest patents in the local index. "
        f"Top overlaps were found with {', '.join(top_titles) if top_titles else 'related prior art'}, "
        f"resulting in a {risk.lower()} similarity risk estimate for this demo analysis."
    )

    similarities = [
        "Uses machine-assisted decision logic similar to retrieved prior art.",
        "Shares overlapping application domain and system-level objectives.",
        "Includes implementation components that appear in comparable patent abstracts.",
    ]
    differences = [
        f"The invention description emphasizes: {invention[:120]}...",
        "Retrieved patents describe adjacent implementations rather than exact architectural replicas.",
    ]
    citations = [
        {
            "patent_id": p["id"],
            "reason": f"Close semantic overlap with the invention in domain and technical mechanism ({p['title']}).",
        }
        for p in patents[:3]
    ]
    return {
        "summary": summary,
        "similarities": similarities,
        "differences": differences,
        "risk": risk,
        "confidence": confidence,
        "citations": citations,
    }


def reasoning_agent(invention: str, patents: List[Dict]) -> Dict:
    fallback = _fallback_reasoning(invention, patents)
    if not has_openai_key():
        return fallback

    patents_json = json.dumps(patents, ensure_ascii=False)
    prompt = f"""You are the Reasoning Agent for PatentCopilot.

You compare a user's invention against similar patent abstracts.

You are not giving legal advice.
You are producing a demo level novelty risk analysis.

User invention:
{invention}

Similar patents:
{patents_json}

Return JSON only with exactly this schema:

{{
  "summary": "short paragraph explaining the overall comparison",
  "similarities": [
    "specific similarity 1",
    "specific similarity 2",
    "specific similarity 3"
  ],
  "differences": [
    "specific difference 1",
    "specific difference 2"
  ],
  "risk": "Low or Medium or High",
  "confidence": 0.0,
  "citations": [
    {{
      "patent_id": "patent id",
      "reason": "why this patent matters"
    }}
  ]
}}

Rules:
1. Cite only patents from the provided list.
2. Keep language clear and founder demo friendly.
3. Do not make legal claims.
4. Do not say patent infringement is certain.
5. Risk should mean similarity risk, not legal risk.
6. Return valid JSON only.
7. Do not include markdown."""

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
        allowed_ids = {p["id"] for p in patents}

        citations = parsed.get("citations", [])
        if not isinstance(citations, list):
            citations = []
        cleaned_citations = []
        for c in citations:
            pid = str(c.get("patent_id", "")).strip()
            reason = str(c.get("reason", "")).strip()
            if pid in allowed_ids and reason:
                cleaned_citations.append({"patent_id": pid, "reason": reason})
        parsed["citations"] = cleaned_citations or fallback["citations"]

        parsed["summary"] = str(parsed.get("summary", fallback["summary"])).strip() or fallback["summary"]
        parsed["similarities"] = parsed.get("similarities", fallback["similarities"])
        parsed["differences"] = parsed.get("differences", fallback["differences"])
        parsed["risk"] = str(parsed.get("risk", fallback["risk"])).title()
        try:
            parsed["confidence"] = float(parsed.get("confidence", fallback["confidence"]))
        except Exception:
            parsed["confidence"] = fallback["confidence"]
        return parsed
    except Exception:
        return fallback
