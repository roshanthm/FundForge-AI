# FundForge AI

FundForge AI is an autonomous funding intelligence system that transforms unstructured startup funding data into verified, structured insights.

## 🚀 Overview

The system continuously collects funding news, extracts key information using AI, validates authenticity, and stores clean, deduplicated data for analysis and retrieval.

This is not a data scraper — it is a full intelligence pipeline.

## ⚡ Key Features

- Real-time funding data extraction
- AI-powered structured parsing
- Zero-hallucination validation layer
- Source verification (no broken or fake data)
- Vector-based deduplication (Qdrant)
- Enriched company insights
- Automated data export

## 🧠 Architecture

Pipeline flow:

Scraping → AI Extraction → Validation → Enrichment → Vector Storage → Export

## 🛠 Tech Stack

- FastAPI (Backend)
- BeautifulSoup + aiohttp (Scraping)
- LLM APIs (AI extraction)
- Sentence Transformers (Embeddings)
- Qdrant (Vector database)
- Google Sheets API (Output)

## 🎯 Core Principle

> If data cannot be verified, it is rejected.

## ⚙️ Setup

1. Create virtual environment  
2. Install dependencies  
3. Start Qdrant (Docker)  
4. Add API keys in `.env`  
5. Run server:
