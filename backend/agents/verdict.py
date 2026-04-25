from typing import Dict, List


def verdict_agent(reasoning: Dict, patents: List[Dict]) -> Dict:
    risk = str(reasoning.get("risk", "Medium")).title()
    if risk not in {"Low", "Medium", "High"}:
        risk = "Medium"

    try:
        confidence = float(reasoning.get("confidence", 0.7))
    except Exception:
        confidence = 0.7
    confidence = max(0.0, min(1.0, confidence))

    citations = reasoning.get("citations", [])
    if not isinstance(citations, list):
        citations = []
    cleaned = []
    for c in citations:
        pid = str(c.get("patent_id", "")).strip()
        reason = str(c.get("reason", "")).strip()
        if pid and reason:
            cleaned.append({"patent_id": pid, "reason": reason})
    if not cleaned:
        cleaned = [
            {
                "patent_id": p["id"],
                "reason": f"High semantic relevance to the invention concept ({p['title']}).",
            }
            for p in patents[:2]
        ]

    element_comparison = reasoning.get("element_comparison", [])
    if not isinstance(element_comparison, list):
        element_comparison = []
    cleaned_elements = []
    for row in element_comparison:
        element = str(row.get("element", "")).strip()
        matched_patent_id = str(row.get("matched_patent_id", "")).strip()
        overlap = str(row.get("overlap", "Medium")).title()
        reason = str(row.get("reason", "")).strip()
        if overlap not in {"High", "Medium", "Low"}:
            overlap = "Medium"
        if element and matched_patent_id and reason:
            cleaned_elements.append(
                {
                    "element": element,
                    "matched_patent_id": matched_patent_id,
                    "overlap": overlap,
                    "reason": reason,
                }
            )
    if not cleaned_elements:
        cleaned_elements = [
            {
                "element": p["title"].split(" using ")[0][:64],
                "matched_patent_id": p["id"],
                "overlap": "Medium",
                "reason": f"Fallback comparison mapped to top retrieved patent ({p['title']}).",
            }
            for p in patents[:3]
        ]

    evidence = reasoning.get("evidence", [])
    if not isinstance(evidence, list):
        evidence = []
    cleaned_evidence = []
    for row in evidence:
        patent_id = str(row.get("patent_id", "")).strip()
        matched_terms = row.get("matched_terms", [])
        if not isinstance(matched_terms, list):
            matched_terms = []
        matched_terms = [str(term).strip() for term in matched_terms if str(term).strip()]
        overlap = str(row.get("overlap", "Medium")).title()
        reason = str(row.get("reason", "")).strip()
        if overlap not in {"High", "Medium", "Low"}:
            overlap = "Medium"
        if patent_id and reason:
            cleaned_evidence.append(
                {
                    "patent_id": patent_id,
                    "matched_terms": matched_terms,
                    "overlap": overlap,
                    "reason": reason,
                }
            )
    if not cleaned_evidence:
        cleaned_evidence = [
            {
                "patent_id": p["id"],
                "matched_terms": [],
                "overlap": "Low",
                "reason": "Fallback evidence row created from top retrieved patent.",
            }
            for p in patents[:3]
        ]

    similarities = reasoning.get("similarities", [])
    if not isinstance(similarities, list):
        similarities = [str(similarities)]
    similarities = [str(item).strip() for item in similarities if str(item).strip()]

    differences = reasoning.get("differences", [])
    if not isinstance(differences, list):
        differences = [str(differences)]
    differences = [str(item).strip() for item in differences if str(item).strip()]

    return {
        "summary": str(reasoning.get("summary", "")).strip(),
        "similarities": similarities,
        "differences": differences,
        "risk": risk,
        "confidence": round(confidence, 4),
        "citations": cleaned,
        "element_comparison": cleaned_elements,
        "evidence": cleaned_evidence,
    }
