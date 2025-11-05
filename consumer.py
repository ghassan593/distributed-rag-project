from kafka import KafkaConsumer
import json
import requests
from pymongo import MongoClient
from bs4 import BeautifulSoup

# MongoDB
client = MongoClient("mongodb://localhost:27017")
db = client["scraper_db"]
collection = db["scraped_data"]

consumer = KafkaConsumer(
    'scrape-topic',
    bootstrap_servers='localhost:9092',
    auto_offset_reset='earliest',
    group_id='scraper-group',
    value_deserializer=lambda x: json.loads(x.decode('utf-8'))
)

for message in consumer:
    url = message.value['url']
    print(f"Scraping: {url}")
    r = requests.get(url)
    soup = BeautifulSoup(r.text, 'lxml')
    cleaned_text = soup.get_text(strip=True)
    collection.insert_one({"url": url, "raw_html": r.text, "cleaned_text": cleaned_text})
