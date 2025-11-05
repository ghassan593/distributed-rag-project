from pymongo import MongoClient
from bs4 import BeautifulSoup

class MongoPipeline:
    def __init__(self):
        self.client = MongoClient("mongodb://localhost:27017")
        self.db = self.client["scraper_db"]
        self.collection = self.db["scraped_data"]  # cleaned data stored here

    def clean_html(self, html):
        soup = BeautifulSoup(html, "lxml")
        # Remove script and style tags
        for script_or_style in soup(["script", "style"]):
            script_or_style.decompose()
        # Get text and normalize whitespace
        text = " ".join(soup.get_text(separator=" ").split())
        return text

    def process_item(self, item, spider):
        # Clean the raw HTML
        item["cleaned_text"] = self.clean_html(item["raw_html"])
        # Store in MongoDB
        self.collection.insert_one(dict(item))
        return item
