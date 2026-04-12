# auditflow
AI-powered system that automates receipt processing, expense categorization, and policy-based approval using OCR, automation, and intelligent workflows.

**Core Pipeline Functions to Implement:**

1.  **Data Collection Layer (`scraper.py`):**
    * Function to fetch raw HTML/text from provided startup news URLs or RSS feeds.
    * Must bypass basic bot protections and extract the main article body cleanly.

2.  **AI Extraction Layer (`extractor.py`):**
    * Prompt the AI to parse the unstructured text and return a strict JSON schema: `{"company_name": "", "funding_amount": "", "investors": [], "date": ""}`.
    * Must handle missing data gracefully (return `null` instead of guessing).
