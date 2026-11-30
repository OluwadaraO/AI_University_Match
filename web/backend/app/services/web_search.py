import os
import logging

from urllib.parse import urlparse
from dotenv import load_dotenv
from tavily import TavilyClient

load_dotenv()

logger = logging.getLogger(__name__)


def get_search_client():
    api_key = os.getenv("TAVILY_API_KEY")

    if not api_key:
        raise ValueError("TAVILY_API_KEY is not configured.")

    return TavilyClient(api_key=api_key)


def search_university_sources(
    query: str,
    max_results: int = 5,
    domains: list[str] | None = None,
    include_raw_content: bool = False,
    search_depth: str = "basic",
) -> list[dict]:

    client = get_search_client()

    options = {
        "query": query,
        "search_depth": search_depth,
        "max_results": max_results,
        "include_raw_content": include_raw_content,
    }

    if domains:
        options["include_domains"] = domains

    response = client.search(**options)

    sources = []
    seen_urls = set()

    for result in response.get("results", []):

        url = result.get("url", "")
        parsed = urlparse(url)
        hostname = (parsed.hostname or "").lower()

        if parsed.scheme != "https":
            continue

        if not hostname.endswith(".edu"):
            continue

        if url in seen_urls:
            continue

        seen_urls.add(url)

        sources.append({
            "title": result.get("title", ""),
            "url": url,
            "domain": hostname,
            "content": result.get("content", ""),
            "raw_content": result.get("raw_content") or "",
            "score": result.get("score"),
        })

    logger.info(
        "Retrieved %s educational sources for query: %s",
        len(sources),
        query,
    )

    return sources