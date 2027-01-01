import time
from typing import List, Dict
from fastapi import FastAPI
from ddgs import DDGS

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

