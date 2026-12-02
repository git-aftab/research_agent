from langchain.tools import tool
import requests
from bs4 import BeautifulSoup
from tavily import TavilyClient
from rich import print

import os
from dotenv import load_dotenv
load_dotenv()

tavily = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))

@tool
def web_Search(query: str) -> str:
    """Search the web for recent and reliable information on a topic. Returns Ttiles, URLs and snippets. Exclude pdf sources"""

    data = tavily.search(query=query, max_results=1)
    out = []

    for r in data['results']:
        out.append(
            f"Title: {r["title"]}\nURL: {r['url']}\nSnippet: {r['content'][:300]}\n"
        )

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