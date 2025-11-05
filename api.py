from fastapi import FastAPI, HTTPException, Header, Request
from pymongo import MongoClient
from time import time
from prometheus_fastapi_instrumentator import Instrumentator


app = FastAPI(title="Distributed RAG Scraper API")

instrumentator = Instrumentator()
instrumentator.instrument(app).expose(app, endpoint="/metrics")



# ------------------ Configuration ------------------
API_KEY = "demo123"
RATE_LIMIT = 5  # max requests per IP per minute
TIME_WINDOW = 60  # seconds
request_times = {}  # stores timestamps for rate limiting

# Connect to MongoDB
client = MongoClient("mongodb://localhost:27017")
db = client["scraper_db"]
collection = db["scraped_data"]

# ------------------ Helper Functions ------------------
def verify_api_key(x_api_key: str):
    if x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail="Invalid API Key")

def check_rate_limit(ip: str):
    now = time()
    if ip not in request_times:
        request_times[ip] = []
    # remove timestamps older than 60 seconds
    request_times[ip] = [t for t in request_times[ip] if now - t < 60]
    if len(request_times[ip]) >= RATE_LIMIT:
        raise HTTPException(status_code=429, detail="Too many requests, try later")
    request_times[ip].append(now)

# ------------------ Endpoints ------------------
@app.get("/raw-data")
def get_raw_data(request: Request, x_api_key: str = Header(...)):
    verify_api_key(x_api_key)
    check_rate_limit(request.client.host)
    items = list(collection.find({}, {"_id": 0, "url": 1, "raw_html": 1}))
    return {"data": items}

@app.get("/cleaned-data")
def get_cleaned_data(request: Request, x_api_key: str = Header(...)):
    verify_api_key(x_api_key)
    check_rate_limit(request.client.host)
    items = list(collection.find({}, {"_id": 0, "url": 1, "cleaned_text": 1}))
    return {"data": items}

@app.get("/search")
def search_data(request: Request, keyword: str, x_api_key: str = Header(...)):
    verify_api_key(x_api_key)
    check_rate_limit(request.client.host)
    results = list(collection.find(
        {"cleaned_text": {"$regex": keyword, "$options": "i"}},
        {"_id": 0, "url": 1, "cleaned_text": 1}
    ))
    return {"data": results}

@app.get("/query")
def query_data(request: Request, q: str, x_api_key: str = Header(...)):
    verify_api_key(x_api_key)
    check_rate_limit(request.client.host)
    # Placeholder for RAG module
    result = f"Query received: '{q}'. RAG module placeholder result."
    return {"query": q, "answer": result}

@app.get("/health")
def health_check():
    return {"status": "API is running"}
