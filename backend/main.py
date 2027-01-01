import time
import os
from pathlib import Path
from typing import List, Dict
from fastapi import FastAPI
from ddgs import DDGS
import groq
import requests
from dotenv import load_dotenv
from bs4 import BeautifulSoup
from urllib.parse import urlparse

load_dotenv(dotenv_path=Path(__file__).with_name(".env.local"))

app = FastAPI()

model = groq.Groq(api_key=os.getenv("GROQ_API_KEY_1"))

@app.get("/")
def read_root():
    return {"Hello": "World"}


@app.get("/web-search/{topic}")
def web_search(topic: str) -> List[Dict] | None:
    ddgs = DDGS()
    results = None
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

@app.get("/full-search/{query}")
def full_search(query: str):
    PROMPT = f"""
    user question: {query}
    task: return best search query seprated by comma to answer user question very efficiently and accurately. 
    """
    response = model.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[{"role": "user", "content": PROMPT}],
    )
    queries = [q.strip() for q in response.choices[0].message.content.split(",")]

    # now search results for each query and return the best website that we should look
    search_results = []
    for q in queries:
        results = web_search(q)
        if results:
            search_results.append(results)

    PROMPT_2 = f"""
    user question: {query}
    search_results: {search_results}
    task: now you have to return best website link by seeing their title and body and which site can answer best and authetic and efficienlty of user's question.
            return best top links by comma seprated."""

    response_2 = model.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[{"role": "user", "content": PROMPT_2}],
    )

    links = [link.strip() for link in response_2.choices[0].message.content.strip().split(",")]

    # now extract the content of each link and return the best content
    extracted_contents = []
    for link in links:
        content = extract_website(link)
        if content:
            extracted_contents.append(content)

    return extracted_contents