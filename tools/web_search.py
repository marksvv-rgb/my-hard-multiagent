try:
    from ddgs import DDGS
except ImportError:
    from duckduckgo_search import DDGS


def search_web(query: str, max_results: int = 5) -> list[dict]:
    ddgs = DDGS()
    return list(ddgs.text(query, max_results=max_results))


def format_results(results: list[dict]) -> str:
    if not results:
        return "Результаты поиска не найдены."
    parts = []
    for i, r in enumerate(results, 1):
        title = r.get("title", "")
        body = r.get("body", "")
        href = r.get("href", "")
        parts.append(f"{i}. {title}\n{body}\nИсточник: {href}")
    return "\n\n".join(parts)
