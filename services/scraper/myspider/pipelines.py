from pymongo import MongoClient
import os

class MongoPipeline:
    def __init__(self):
        mongo_url = os.getenv("MONGO_URL", "mongodb://mongo:27017")
        self.client = MongoClient(mongo_url)
        self.db = self.client["rag_scraper"]

    def process_item(self, item, spider):
        # Save raw HTML (or truncated) to raw_pages
        self.db.raw_pages.update_one(
            {"url": item.get("url")},
            {"$set": {"url": item.get("url"), "html": item.get("html")}}, upsert=True
        )
        return item
