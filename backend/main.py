import time
from typing import List, Dict
from fastapi import FastAPI
from ddgs import DDGS
import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse

app = FastAPI()


@app.get("/")
def read_root():
    return {"Hello": "World"}


@app.get("/web-search/{topic}")
def web_search(topic: str) -> List[Dict]:
    ddgs = DDGS()
    try:
        results = ddgs.text(topic, max_results=10, backend="bing,brave,yahoo")
    except:
        pass # if error come do nothing 
    finally:
        time.sleep(3) 
    return results

@app.get("/extract-website/{url:path}")
def extract_website(url: str) -> Dict | None:
    url = url.strip()
    if not url:
        return None

    if not urlparse(url).scheme:
        url = f"https://{url}"

    parsed_url = urlparse(url)
    if parsed_url.scheme not in ("http", "https") or not parsed_url.netloc:
        return None

    try:
        response = requests.get(url, timeout=15)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")
        soup_html_content = str(soup)

        for element in soup(["script", "style", "noscript", "template"]):
            element.decompose()
        soup_text_content = soup.get_text(separator=" ", strip=True)
    except requests.RequestException:
        return None

    return {
        "url": url,
        "text_content": soup_text_content,
        "html_content": soup_html_content
    }