import os

from urllib.parse import urlparse
from dotenv import load_dotenv
from tavily import TavilyClient

load_dotenv()

api_key = os.getenv("TAVILY_API_KEY")

if not api_key:
    raise ValueError("TAVILY_API_KEY is not configured.")

client = TavilyClient(api_key=api_key)

response = client.search(
    query=(
        "site:.edu US universities offering undergraduate Biology "
        "international freshman admission requirements "
        "for Nigerian WAEC students"
    ),
    search_depth="basic",
    max_results=10,
)

results = []

for result in response.get("results", []):
    hostname = urlparse(result["url"]).hostname or ""

    if hostname.lower().endswith(".edu"):
        results.append(result)

print(f"\nFound {len(results)} educational domain results.")

for result in results:
    print("\nTITLE:", result["title"])
    print("URL:", result["url"])
    print("CONTENT:", result["content"])
    print("-" * 60)