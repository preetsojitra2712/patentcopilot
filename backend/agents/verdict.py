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

    return {
        "summary": str(reasoning.get("summary", "")).strip(),
        "similarities": reasoning.get("similarities", []),
        "differences": reasoning.get("differences", []),
        "risk": risk,
        "confidence": round(confidence, 4),
        "citations": cleaned,
    }
