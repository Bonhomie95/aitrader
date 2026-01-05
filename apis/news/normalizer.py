from typing import List, Dict, Any

def normalize_news(items: List[Dict[str, Any]], max_items: int = 8) -> List[Dict[str, Any]]:
    """
    Deduplicate and compact headlines for LLM consumption.
    """
    seen = set()
    out: List[Dict[str, Any]] = []

    for it in items:
        title = (it.get("title") or "").strip()
        if not title:
            continue
        key = title.lower()
        if key in seen:
            continue
        seen.add(key)

        out.append({
            "title": title[:160],
            "summary": (it.get("summary") or "")[:240],
            "publisher": it.get("publisher", ""),
            "published_at": it.get("published_at"),
        })
        if len(out) >= max_items:
            break

    return out
