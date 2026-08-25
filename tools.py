import urllib.error
import urllib.request

from ddgs import DDGS
from langchain.tools import tool

USER_AGENT = "Mozilla/5.0 (compatible; niche-research/1.0)"


@tool
def fetch_text_from_url(url: str) -> str:
    """Fetch the document from a URL."""
    req = urllib.request.Request(
        url,
        headers={"User-Agent": USER_AGENT},
    )
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            raw = resp.read()
    except urllib.error.URLError as e:
        return f"Fetch failed: {e}"
    text = raw.decode("utf-8", errors="replace")
    return text


def _search(query: str, max_results: int = 6) -> list[dict]:
    with DDGS() as client:
        return list(client.text(query, max_results=max_results, region="ru-ru"))


def _format_hits(hits: list[dict]) -> str:
    if not hits:
        return "- ничего не найдено"
    lines = []
    for hit in hits:
        title = (hit.get("title") or "").strip()
        href = (hit.get("href") or "").strip()
        body = (hit.get("body") or "").strip()
        lines.append(f"- {title} ({href}): {body}")
    return "\n".join(lines)


@tool
def analyze_market_niche(query: str) -> str:
    """Маркетинговый анализ ниши по запросу.

    Вызывай этот tool, когда пользователь просит разобрать рынок, нишу,
    конкурентов, ЦА, позиционирование или рекламные каналы.
    Не выдумывай цифры рынка — опирайся на найденные сниппеты.
    """
    query = (query or "").strip()
    if not query:
        return "Пустой запрос: укажи нишу, продукт или рынок."

    searches = [
        query,
        f"{query} рынок конкуренты",
        f"{query} целевая аудитория",
        f"{query} реклама каналы продвижение",
    ]

    sections = [f"Запрос: {query}", ""]
    all_hits: list[dict] = []
    seen_urls: set[str] = set()

    for search_query in searches:
        try:
            hits = _search(search_query)
        except Exception as e:
            if "No results found" in str(e):
                hits = []
            else:
                sections.append(f"## Поиск: {search_query}\n- ошибка поиска: {e}\n")
                continue
        unique = []
        for hit in hits:
            href = (hit.get("href") or "").strip()
            if href and href in seen_urls:
                continue
            if href:
                seen_urls.add(href)
            unique.append(hit)
            all_hits.append(hit)
        sections.append(f"## Поиск: {search_query}\n{_format_hits(unique)}\n")

    if not all_hits:
        sections.append(
            "Данных недостаточно: поиск не вернул источников. "
            "Не оценивай размер рынка и доли без внешних фактов."
        )
        return "\n".join(sections)

    sections.append(
        "Собери ответ только из этих сниппетов: кто аудитория, какие игроки, "
        "какие каналы продвижения и какие пробелы в данных. "
        "Размер рынка, доли и бюджеты указывай только если они явно есть в источниках."
    )
    return "\n".join(sections)


TOOLS = [fetch_text_from_url, analyze_market_niche]
