from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from pymongo import MongoClient
import os

app = FastAPI(title="RAG Scraper API")

MONGO_URL = os.getenv("MONGO_URL", "mongodb://mongo:27017")
mongo = MongoClient(MONGO_URL)
db = mongo["rag_scraper"]

@app.get("/")
def root():
    return {"status": "ok", "message": "RAG Scraper API running"}

@app.get("/cleaned")
def list_cleaned(limit: int = 20):
    docs = list(db.cleaned_pages.find().limit(limit))
    for d in docs:
        d["_id"] = str(d["_id"])
    return JSONResponse(docs)

@app.get("/raw")
def list_raw(limit: int = 20):
    docs = list(db.raw_pages.find().limit(limit))
    for d in docs:
        d["_id"] = str(d["_id"])
    return JSONResponse(docs)
