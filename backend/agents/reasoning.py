import json
import os
import re
from typing import Dict, List, Optional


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


def _tokenize(text: str) -> List[str]:
    return re.findall(r"[a-zA-Z0-9]+", text.lower())


def _extract_invention_elements(invention: str, max_elements: int = 6) -> List[str]:
    text = invention.lower()
    seeded_patterns = [
        "wearable wristband",
        "optical sensors",
        "machine learning",
        "real time",
        "glucose levels",
        "computer vision",
        "autonomous drone",
        "risk score",
        "clinical imaging",
        "edge camera",
    ]
    elements: List[str] = []
    for pattern in seeded_patterns:
        if pattern in text:
            elements.append(pattern)

    stop = {
        "that",
        "with",
        "from",
        "into",
        "using",
        "uses",
        "use",
        "system",
        "device",
        "based",
        "real",
        "time",
        "data",
        "this",
        "your",
        "and",
        "for",
        "the",
    }
    tokens = [t for t in _tokenize(invention) if len(t) >= 4 and t not in stop]
    for i in range(len(tokens) - 1):
        phrase = f"{tokens[i]} {tokens[i + 1]}"
        if phrase not in elements:
            elements.append(phrase)
        if len(elements) >= max_elements:
            break

    while len(elements) < 4 and tokens:
        candidate = tokens[len(elements) % len(tokens)]
        if candidate not in elements:
            elements.append(candidate)
        else:
            break

    return elements[:max_elements]


def _classify_overlap(exact_matches: int, related_matches: int) -> str:
    if exact_matches >= 2 or (exact_matches >= 1 and related_matches >= 2):
        return "High"
    if exact_matches >= 1 or related_matches >= 1:
        return "Medium"
    return "Low"


def _build_element_comparison(invention: str, patents: List[Dict]) -> List[Dict]:
    elements = _extract_invention_elements(invention, max_elements=6)
    comparison: List[Dict] = []
    for element in elements:
        words = [w for w in _tokenize(element) if len(w) >= 3]
        best = None
        best_score = -1
        best_exact = 0
        best_related = 0
        for patent in patents:
            text = f"{patent.get('title', '')} {patent.get('abstract', '')}".lower()
            exact = sum(1 for w in words if w in text)
            related = sum(1 for w in words if any(tok.startswith(w[:4]) for tok in _tokenize(text)))
            score = (exact * 2) + related
            if score > best_score:
                best_score = score
                best = patent
                best_exact = exact
                best_related = related
        if not best:
            continue
        overlap = _classify_overlap(best_exact, best_related)
        comparison.append(
            {
                "element": element,
                "matched_patent_id": best["id"],
                "overlap": overlap,
                "reason": (
                    f"The retrieved patent describes related technical context for '{element}' "
                    f"with {best_exact} direct term matches."
                ),
            }
        )
    return comparison[:6]


def _build_evidence(patents: List[Dict], invention_keywords: List[str]) -> List[Dict]:
    evidence: List[Dict] = []
    normalized_keywords = [k.strip().lower() for k in invention_keywords if k and k.strip()]
    for patent in patents[:5]:
        text = f"{patent.get('title', '')} {patent.get('abstract', '')}".lower()
        matched_terms = [k for k in normalized_keywords if k in text]
        if len(matched_terms) >= 3:
            overlap = "High"
        elif len(matched_terms) >= 1:
            overlap = "Medium"
        else:
            overlap = "Low"
        reason = (
            f"This patent shares matched terms: {', '.join(matched_terms)}."
            if matched_terms
            else "This patent has only broad domain overlap with the invention description."
        )
        evidence.append(
            {
                "patent_id": patent["id"],
                "matched_terms": matched_terms,
                "overlap": overlap,
                "reason": reason,
            }
        )
    return evidence


def _fallback_reasoning(invention: str, patents: List[Dict], query: Optional[Dict] = None) -> Dict:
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
    invention_keywords = (query or {}).get("keywords", []) if query else []
    if not invention_keywords:
        invention_keywords = [t for t in _tokenize(invention) if len(t) >= 5][:6]
    element_comparison = _build_element_comparison(invention, patents)
    evidence = _build_evidence(patents, invention_keywords)
    return {
        "summary": summary,
        "similarities": similarities,
        "differences": differences,
        "risk": risk,
        "confidence": confidence,
        "citations": citations,
        "element_comparison": element_comparison,
        "evidence": evidence,
    }


def reasoning_agent(invention: str, patents: List[Dict], query: Optional[Dict] = None) -> Dict:
    fallback = _fallback_reasoning(invention, patents, query=query)
    if not has_openai_key():
        return fallback

    patents_json = json.dumps(patents, ensure_ascii=False)
    query_json = json.dumps(query or {}, ensure_ascii=False)
    prompt = f"""You are the Reasoning Agent for PatentCopilot.

You compare a user's invention against similar patent abstracts.

You are not giving legal advice.
You are producing a demo level novelty risk analysis.

User invention:
{invention}

Similar patents:
{patents_json}

Query context:
{query_json}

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
  ],
  "element_comparison": [
    {{
      "element": "invention element",
      "matched_patent_id": "patent id",
      "overlap": "High or Medium or Low",
      "reason": "why this element overlaps"
    }}
  ],
  "evidence": [
    {{
      "patent_id": "patent id",
      "matched_terms": ["term1", "term2"],
      "overlap": "High or Medium or Low",
      "reason": "why this patent is evidence"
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

        element_comparison = parsed.get("element_comparison", [])
        if not isinstance(element_comparison, list):
            element_comparison = []
        cleaned_elements = []
        for row in element_comparison:
            element = str(row.get("element", "")).strip()
            matched_patent_id = str(row.get("matched_patent_id", "")).strip()
            overlap = str(row.get("overlap", "")).title()
            reason = str(row.get("reason", "")).strip()
            if matched_patent_id in allowed_ids and element and reason:
                if overlap not in {"High", "Medium", "Low"}:
                    overlap = "Medium"
                cleaned_elements.append(
                    {
                        "element": element,
                        "matched_patent_id": matched_patent_id,
                        "overlap": overlap,
                        "reason": reason,
                    }
                )
        parsed["element_comparison"] = cleaned_elements or fallback["element_comparison"]

        evidence = parsed.get("evidence", [])
        if not isinstance(evidence, list):
            evidence = []
        cleaned_evidence = []
        for row in evidence:
            pid = str(row.get("patent_id", "")).strip()
            matched_terms = row.get("matched_terms", [])
            if not isinstance(matched_terms, list):
                matched_terms = []
            matched_terms = [str(term).strip() for term in matched_terms if str(term).strip()]
            overlap = str(row.get("overlap", "")).title()
            reason = str(row.get("reason", "")).strip()
            if pid in allowed_ids and reason:
                if overlap not in {"High", "Medium", "Low"}:
                    overlap = "Medium"
                cleaned_evidence.append(
                    {
                        "patent_id": pid,
                        "matched_terms": matched_terms,
                        "overlap": overlap,
                        "reason": reason,
                    }
                )
        parsed["evidence"] = cleaned_evidence or fallback["evidence"]
        return parsed
    except Exception:
        return fallback
