# auditflow
AI-powered system that automates receipt processing, expense categorization, and policy-based approval using OCR, automation, and intelligent workflows.

**Core Pipeline Functions to Implement:**

1.  **Data Collection Layer (`scraper.py`):**
    * Function to fetch raw HTML/text from provided startup news URLs or RSS feeds.
    * Must bypass basic bot protections and extract the main article body cleanly.

2.  **AI Extraction Layer (`extractor.py`):**
    * Prompt the AI to parse the unstructured text and return a strict JSON schema: `{"company_name": "", "funding_amount": "", "investors": [], "date": ""}`.
    * Must handle missing data gracefully (return `null` instead of guessing).





🚀 AstraFlow AI — Project Prompt (Hackathon Ready)

Project Name: AstraFlow AI

Category: Autonomous AI Systems / Funding Intelligence

🧠 What This Project Does

AstraFlow AI is an autonomous funding intelligence engine that discovers, verifies, enriches, and organizes startup funding data from the internet into structured, decision-ready insights.

It transforms unstructured, noisy web data → into trusted, validated intelligence.

🎯 Core Objective

Build a reliable AI system that:



Finds real-time startup funding announcements

Extracts structured data using AI

Verifies authenticity (no hallucinations, no broken links)

Enriches with additional company insights

Stores data for retrieval and deduplication

Outputs clean datasets for users

⚙️ Tools & Technologies Used

Lyzr AI → AI agent for structured data extraction

Qdrant → Vector database for memory, search, and deduplication

Python (FastAPI / Flask) → Backend system

BeautifulSoup / Requests → Web scraping

Google Sheets API → Data export and visualization

Embedding Models (OpenAI / Sentence Transformers) → Convert data into vectors

🔄 System Workflow

Data Collection

Scrapes or fetches funding news from selected sources

AI Extraction (Lyzr AI)

Converts raw text into structured fields:

Company Name

Funding Amount

Investors

Date

Validation Layer (Key Innovation)

Checks if source links are valid (no 404 errors)

Confirms extracted data exists in the source

Rejects incomplete or hallucinated outputs

Enrichment Layer

Adds company website and basic contact info

Enhances dataset usefulness

Memory & Retrieval (Qdrant)

Stores embeddings for:

Duplicate detection

Smart search queries

Output Layer

Exports clean, verified data to Google Sheets

🔥 Key Features

Real-time funding discovery

Zero-hallucination pipeline (strict validation rules)

Source-traceable data (every entry is verifiable)

AI-powered structured extraction

Vector-based memory and search

Clean, ready-to-use datasets

💡 Unique Value Proposition

Unlike traditional platforms, AstraFlow AI prioritizes:



Trust over generation

Verification over assumption

Usable intelligence over raw data

🧠 Problem It Solves

Startup funding data online is:



Scattered

Unstructured

Often unreliable

AstraFlow AI solves this by delivering:

👉 Accurate, verified, and structured funding intelligence in one place

⚡ One-Line Pitch

“AstraFlow AI turns messy funding data from the internet into verified, decision-ready intelligence using autonomous AI agents.”
