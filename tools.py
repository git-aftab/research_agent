from langchain.tools import tool
import requests
from bs4 import BeautifulSoup
from tavily import TavilyClient
from rich import print
from urllib.parse import urlparse

import os
from dotenv import load_dotenv
load_dotenv()

tavily = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))

@tool
def web_Search(query: str) -> str:
    """Search the web and return titles, URLs, and snippets for non-PDF sources."""

    data = tavily.search(query=query, max_results=5)
    out = []

    for r in data['results']:
        url = r.get("url", "")
        path = urlparse(url).path.lower()
        if path.endswith(".pdf"):
            continue
        out.append(
            f"Title: {r.get('title', 'Untitled')}\nURL: {url}\nSnippet: {r.get('content', '')[:300]}\n"
        )

    if not out:
        return "No non-PDF search results were found."

    return "\n ----- \n".join(out)

# tavilyResults = web_Search.invoke("What are the recent news of AI?")

# print(tavilyResults)



@tool
def scrape_url(url: str) -> str:
    """Scrape and return clean text content from a given URL."""

    print(f"\n[SCRAPER] Starting: {url}")

    try:
        res = requests.get(
            url,
            timeout=10,
            headers={"User-Agent": "Mozilla/5.0"}
        )

        print(f"[SCRAPER] HTTP Status: {res.status_code}")

        res.raise_for_status()

        content_type = res.headers.get("Content-Type", "").lower()
        if "application/pdf" in content_type or urlparse(res.url).path.lower().endswith(".pdf"):
            return "This URL points to a PDF, which the current scraper does not support."

        soup = BeautifulSoup(res.text, "lxml")

        for tag in soup([
            "script", "style", "nav", "footer",
            "header", "aside", "noscript"
        ]):
            tag.decompose()

        main = soup.find("article") or soup.find("main") or soup.body

        if not main:
            return "No readable content found."

        content = main.get_text(separator=" ", strip=True)

        print(f"[SCRAPER] Extracted {len(content)} characters")

        return content[:2500]

    except requests.RequestException as e:
        print(f"[SCRAPER ERROR] {e}")
        return f"Could not scrape URL: {str(e)}"

# bSoupResults = scrape_url.invoke("https://aimlinsights.com/ai-is-moving-fast-again-biggest-ai-updates-today")

# print(bSoupResults)
