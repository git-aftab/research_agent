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
    """Search the web for recent and reliable information on a topic. Returns Ttiles, URLs and snippets."""

    data = tavily.search(query=query, max_results=5)
    out = []

    for r in data['results']:
        out.append(
            f"Title: {r["title"]}\nURL: {r['url']}\nSnippet: {r['content'][:300]}\n"
        )

    return "\n ----- \n".join(out)

tavilyResults = web_Search.invoke("What are the recent news of AI?")

print(tavilyResults)


@tool
def scrape_url(url: str)-> str:
    """Scrape and return clean text content from a given URL for deeper reading"""
    try:
        res = requests.get(url, timeout=8, headers = {"User-Agent": "Mozilla/5.0"})
        soup = BeautifulSoup(res.text, "html.parser")

        for tag in soup(['script', "style", "nav", "footer"]):
            tag.decompose()

        return soup.get_text(separator=" ", strip=True)[:3000]

    except Exception as e:
        return f"Could not scrape URL: {str(e)}"

bSoupResults = scrape_url.invoke("https://aimlinsights.com/ai-is-moving-fast-again-biggest-ai-updates-today")

print(bSoupResults)