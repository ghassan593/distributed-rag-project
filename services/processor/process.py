import time
from pymongo import MongoClient
from readability import Document
from bs4 import BeautifulSoup
import re
import os

MONGO_URL = os.getenv("MONGO_URL", "mongodb://mongo:27017")
mongo = MongoClient(MONGO_URL)
db = mongo["rag_scraper"]

print("Processor started — will poll raw_pages and create cleaned_pages every 5s")

while True:
    # get unprocessed raw pages - here demos will have 'html' and be in raw_pages
    raw = db.raw_pages.find().limit(10)
    for r in raw:
        url = r.get("url")
        html = r.get("html", "")
        if not html:
            continue
        # Simple extraction using readability
        try:
            doc = Document(html)
            summary_html = doc.summary()
            soup = BeautifulSoup(summary_html, "lxml")
            text = soup.get_text(separator=" ", strip=True)
        except Exception:
            soup = BeautifulSoup(html, "lxml")
            text = soup.get_text(separator=" ", strip=True)
        text = re.sub(r"\s+", " ", text).strip()
        cleaned = {
            "url": url,
            "clean_text": text,
            "title": r.get("title", ""),
            "processed_at": None
        }
        # Insert to cleaned collection if not already exists for url
        if db.cleaned_pages.find_one({"url": url}) is None:
            db.cleaned_pages.insert_one(cleaned)
            print(f"Processed and inserted cleaned page for {url}")
    time.sleep(5)
