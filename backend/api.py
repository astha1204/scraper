# from fastapi import FastAPI, HTTPException
# from fastapi.middleware.cors import CORSMiddleware
# from pydantic import BaseModel
# from typing import List
# import uuid
# import asyncio
# from datetime import datetime
# import json
# import os
# from pymongo import MongoClient

# from scraper import WebScraperSpider

# app = FastAPI(title="Web Crawler API")

# # Enable CORS
# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["*"],
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# # MongoDB connection
# client = MongoClient("mongodb://localhost:27017/")
# db = client["webscraper"]
# collection = db["webcrawler"]  # stores job + page data

# # In-memory job status cache
# crawl_jobs = {}

# # ===============================
# # Request Models
# # ===============================
# class CrawlRequest(BaseModel):
#     seed_urls: List[str]
#     max_depth: int = 1
#     same_domain: bool = True
#     delay: float = 0.5
#     output_format: str = "all"  # "pdf" or "all"

# class SearchRequest(BaseModel):
#     query: str

# # ===============================
# # API Endpoints
# # ===============================
# @app.get("/health")
# async def health_check():
#     return {"status": "healthy", "timestamp": datetime.now().isoformat()}


# @app.post("/crawl/start")
# async def start_crawl(request: CrawlRequest):
#     if not request.seed_urls:
#         raise HTTPException(status_code=400, detail="At least one seed URL is required")

#     job_id = f"job-{uuid.uuid4().hex[:8]}"
#     spider = WebScraperSpider(request.seed_urls, output_format=request.output_format)

#     crawl_jobs[job_id] = {
#         "status": "running",
#         "started_at": datetime.now().isoformat(),
#         "seed_urls": request.seed_urls,
#         "max_depth": request.max_depth,
#         "same_domain": request.same_domain,
#         "delay": request.delay,
#         "progress": 0,
#         "output_files": {},
#     }

#     # Insert initial job into Mongo
#     collection.insert_one({
#         "job_id": job_id,
#         "status": "running",
#         "started_at": datetime.now(),
#         "seed_urls": request.seed_urls,
#         "output_files": {},
#         "pages": [],
#     })

#     asyncio.create_task(run_crawl_job(job_id, spider, request))
#     return {"job_id": job_id, "status": "started"}


# # async def run_crawl_job(job_id: str, spider: WebScraperSpider, request: CrawlRequest):
# #     try:
# #         if request.max_depth > 0:
# #             spider.crawl(request.seed_urls[0], max_pages=10 * request.max_depth)
# #         else:
# #             spider.scrape()

# #         saved_files = spider.save_data()

# #         crawl_jobs[job_id]["status"] = "completed"
# #         crawl_jobs[job_id]["completed_at"] = datetime.now().isoformat()
# #         crawl_jobs[job_id]["pages_scraped"] = len(spider.scraped_data)
# #         crawl_jobs[job_id]["output_files"] = saved_files or {}

# #         # Update MongoDB
# #         collection.update_one(
# #             {"job_id": job_id},
# #             {"$set": {
# #                 "status": "completed",
# #                 "completed_at": datetime.now(),
# #                 "pages_scraped": len(spider.scraped_data),
# #                 "output_files": saved_files,
# #                 "pages": spider.scraped_data,
# #             }}
# #         )
# #     except Exception as e:
# #         crawl_jobs[job_id]["status"] = "failed"
# #         crawl_jobs[job_id]["error"] = str(e)
# #         crawl_jobs[job_id]["failed_at"] = datetime.now().isoformat()

# #         collection.update_one(
# #             {"job_id": job_id},
# #             {"$set": {"status": "failed", "error": str(e), "failed_at": datetime.now()}}
# #         )

# async def run_crawl_job(job_id: str, spider: WebScraperSpider, request: CrawlRequest):
#     try:
#         # Run crawler
#         if request.max_depth > 0:
#             spider.crawl(request.seed_urls[0], max_pages=10 * request.max_depth)
#         else:
#             spider.scrape()

#         # Save results (JSON + PDF)
#         saved_files = spider.save_data()

#         # Update in-memory status
#         crawl_jobs[job_id]["status"] = "completed"
#         crawl_jobs[job_id]["completed_at"] = datetime.now().isoformat()
#         crawl_jobs[job_id]["pages_scraped"] = len(spider.scraped_data)
#         crawl_jobs[job_id]["output_files"] = saved_files or {}

#         # Update MongoDB (with upsert)
#         collection.update_one(
#             {"job_id": job_id},
#             {"$set": {
#                 "status": "completed",
#                 "completed_at": datetime.now(),  # or .isoformat() for string
#                 "pages_scraped": len(spider.scraped_data),
#                 "output_files": saved_files,
#                 "pages": spider.scraped_data,
#             }},
#             upsert=True
#         )

#     except Exception as e:
#         # Update in-memory
#         crawl_jobs[job_id]["status"] = "failed"
#         crawl_jobs[job_id]["error"] = str(e)
#         crawl_jobs[job_id]["failed_at"] = datetime.now().isoformat()

#         # Update MongoDB
#         collection.update_one(
#             {"job_id": job_id},
#             {"$set": {
#                 "status": "failed",
#                 "error": str(e),
#                 "failed_at": datetime.now()
#             }},
#             upsert=True
#         )



# @app.get("/crawl/status/{job_id}")
# async def get_crawl_status(job_id: str):
#     job = collection.find_one(
#         {"job_id": job_id},
#         {"_id": 0, "pages": 0}   # exclude scraped page content
#     )
#     if not job:
#         raise HTTPException(status_code=404, detail="Job not found")
#     return job

# @app.post("/search")
# async def search_data(request: SearchRequest):
#     if not request.query.strip():
#         raise HTTPException(status_code=400, detail="Search query is required")

#     # Search MongoDB
#     cursor = collection.find(
#         {"pages.paragraphs": {"$regex": request.query, "$options": "i"}},
#         {"_id": 0, "job_id": 1, "pages.url": 1, "pages.title": 1, "pages.paragraphs": 1}
#     )

#     results = []
#     for doc in cursor:
#         for page in doc.get("pages", []):
#             if request.query.lower() in " ".join(page.get("paragraphs", [])).lower():
#                 results.append({
#                     "job_id": doc["job_id"],
#                     "url": page.get("url"),
#                     "title": page.get("title"),
#                     "snippet": " ".join(page.get("paragraphs", [])[:2])[:250]
#                 })

#     return {"query": request.query, "results": results, "total_matches": len(results)}


# @app.get("/jobs")
# async def list_jobs():
#     jobs = list(collection.find({}, {"_id": 0, "job_id": 1, "status": 1, "seed_urls": 1, "pages_scraped": 1}))
#     return {"jobs": jobs}

# @app.get("/search")
# def search_data(job_id: str, keyword: str):
#     # Fetch job data from MongoDB
#     job = collection.find_one({"job_id": job_id}, {"pages": 1})
#     if not job or "pages" not in job:
#         return {"error": "Job not found or no pages scraped"}

#     # Case-insensitive keyword search
#     results = []
#     for page in job["pages"]:
#         if keyword.lower() in page.get("text", "").lower():
#             results.append({
#                 "url": page.get("url"),
#                 "text_snippet": page.get("text", "")[:200],  # first 200 chars preview
#                 "links": page.get("links", []),
#                 "images": page.get("images", []),
#             })

#     return {
#         "job_id": job_id,
#         "keyword": keyword,
#         "results_count": len(results),
#         "results": results,
#     }


from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List
import uuid
import asyncio
from datetime import datetime
from pymongo import MongoClient

from scraper import WebScraperSpider

app = FastAPI(title="Web Crawler API")

# ===============================
# CORS
# ===============================
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],       # allow all origins (frontend, etc.)
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ===============================
# MongoDB connection
# ===============================
client = MongoClient("mongodb://localhost:27017/")
db = client["webscraper"]
collection = db["webcrawler"]  # stores job + page data

# ===============================
# In-memory job status cache
# ===============================
crawl_jobs = {}

# ===============================
# Request Models
# ===============================
class CrawlRequest(BaseModel):
    seed_urls: List[str]
    max_depth: int = 1
    same_domain: bool = True
    delay: float = 0.5
    output_format: str = "all"  # "pdf" or "all"

class SearchRequest(BaseModel):
    query: str


# ===============================
# API Endpoints
# ===============================
@app.get("/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}


@app.post("/crawl/start")
async def start_crawl(request: CrawlRequest):
    if not request.seed_urls:
        raise HTTPException(status_code=400, detail="At least one seed URL is required")

    job_id = f"job-{uuid.uuid4().hex[:8]}"
    spider = WebScraperSpider(request.seed_urls, output_format=request.output_format)

    crawl_jobs[job_id] = {
        "status": "running",
        "started_at": datetime.now().isoformat(),
        "seed_urls": request.seed_urls,
        "max_depth": request.max_depth,
        "same_domain": request.same_domain,
        "delay": request.delay,
        "progress": 0,
        "output_files": {},
    }

    # Insert initial job into Mongo
    collection.insert_one({
        "job_id": job_id,
        "status": "running",
        "started_at": datetime.now().isoformat(),
        "seed_urls": request.seed_urls,
        "output_files": {},
        "pages": [],
    })

    # run crawl in background
    asyncio.create_task(run_crawl_job(job_id, spider, request))
    return {"job_id": job_id, "status": "started"}


async def run_crawl_job(job_id: str, spider: WebScraperSpider, request: CrawlRequest):
    try:
        # Run crawler (non-blocking thread)
        if request.max_depth > 0:
            await asyncio.to_thread(spider.crawl, request.seed_urls[0], 10 * request.max_depth)
        else:
            await asyncio.to_thread(spider.scrape)

        # Save results (JSON + PDF)
        saved_files = spider.save_data()

        # Update in-memory status
        crawl_jobs[job_id]["status"] = "completed"
        crawl_jobs[job_id]["completed_at"] = datetime.now().isoformat()
        crawl_jobs[job_id]["pages_scraped"] = len(spider.scraped_data)
        crawl_jobs[job_id]["output_files"] = saved_files or {}

        # Update MongoDB
        collection.update_one(
            {"job_id": job_id},
            {"$set": {
                "status": "completed",
                "completed_at": datetime.now().isoformat(),
                "pages_scraped": len(spider.scraped_data),
                "output_files": saved_files,
                "pages": spider.scraped_data,
            }},
            upsert=True
        )

    except Exception as e:
        # Update in-memory
        crawl_jobs[job_id]["status"] = "failed"
        crawl_jobs[job_id]["error"] = str(e)
        crawl_jobs[job_id]["failed_at"] = datetime.now().isoformat()

        # Update MongoDB
        collection.update_one(
            {"job_id": job_id},
            {"$set": {
                "status": "failed",
                "error": str(e),
                "failed_at": datetime.now().isoformat(),
            }},
            upsert=True
        )


@app.get("/crawl/status/{job_id}")
async def get_crawl_status(job_id: str):
    job = collection.find_one(
        {"job_id": job_id},
        {"_id": 0, "pages": 0}   # exclude scraped page content for status
    )
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job


# -------------------------------
# GLOBAL SEARCH (across all jobs)
# -------------------------------
@app.post("/search")
async def global_search(request: SearchRequest):
    if not request.query.strip():
        raise HTTPException(status_code=400, detail="Search query is required")

    cursor = collection.find(
        {"pages.paragraphs": {"$regex": request.query, "$options": "i"}},
        {"_id": 0, "job_id": 1, "pages.url": 1, "pages.title": 1, "pages.paragraphs": 1}
    )

    results = []
    for doc in cursor:
        for page in doc.get("pages", []):
            if request.query.lower() in " ".join(page.get("paragraphs", [])).lower():
                results.append({
                    "job_id": doc["job_id"],
                    "url": page.get("url"),
                    "title": page.get("title"),
                    "snippet": " ".join(page.get("paragraphs", [])[:2])[:250]
                })

    return {"query": request.query, "results": results, "total_matches": len(results)}


# -------------------------------
# JOB-SPECIFIC SEARCH
# -------------------------------
@app.get("/search/job")
def job_search(job_id: str, keyword: str):
    job = collection.find_one({"job_id": job_id}, {"pages": 1, "_id": 0})
    if not job or "pages" not in job:
        return {"error": "Job not found or no pages scraped"}

    results = []
    for page in job["pages"]:
        text = page.get("text", "")
        if keyword.lower() in text.lower():
            results.append({
                "url": page.get("url"),
                "text_snippet": text[:200],
                "links": page.get("links", []),
                "images": page.get("images", []),
            })

    return {
        "job_id": job_id,
        "keyword": keyword,
        "results_count": len(results),
        "results": results,
    }


@app.get("/jobs")
async def list_jobs():
    jobs = list(collection.find(
        {},
        {"_id": 0, "job_id": 1, "status": 1, "seed_urls": 1, "pages_scraped": 1}
    ))
    return {"jobs": jobs}
