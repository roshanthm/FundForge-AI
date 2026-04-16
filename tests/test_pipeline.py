"""
AstraFlow AI — Pipeline Integration Tests
"""

from __future__ import annotations

import json
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
import pytest_asyncio
from httpx import AsyncClient

from app.main import app
from app.utils import (
    build_record_id,
    clean_text,
    normalize_funding_amount,
    safe_json_parse,
)
from app.validator import FundingValidator


# ── Utility tests ──────────────────────────────────────────────────────────────


class TestUtils:
    def test_clean_text(self):
        raw = "  Hello   World  \n\n   "
        assert clean_text(raw) == "Hello World"

    def test_safe_json_parse_valid(self):
        raw = '{"company_name": "Stripe", "funding_amount": "$1B"}'
        result = safe_json_parse(raw)
        assert result["company_name"] == "Stripe"

    def test_safe_json_parse_with_fence(self):
        raw = '```json\n{"company_name": "Plaid"}\n```'
        result = safe_json_parse(raw)
        assert result["company_name"] == "Plaid"

    def test_safe_json_parse_invalid(self):
        assert safe_json_parse("not json at all") is None
        assert safe_json_parse("") is None

    def test_normalize_funding_amount(self):
        assert normalize_funding_amount("$50M") == "$50,000,000"
        assert normalize_funding_amount("$1.5B") == "$1,500,000,000"
        assert normalize_funding_amount("500K") == "$500,000"
        assert normalize_funding_amount(None) is None

    def test_build_record_id_deterministic(self):
        id1 = build_record_id("Stripe", "2024-01-15")
        id2 = build_record_id("Stripe", "2024-01-15")
        id3 = build_record_id("Plaid", "2024-01-15")
        assert id1 == id2
        assert id1 != id3


# ── Validator tests ────────────────────────────────────────────────────────────


class TestValidator:
    def setup_method(self):
        self.validator = FundingValidator()

    def test_text_contains_value_exact(self):
        assert self.validator._text_contains_value("Stripe", "Stripe raised $1B today")
        assert not self.validator._text_contains_value("Plaid", "Stripe raised $1B today")

    def test_text_contains_value_token(self):
        # "Anthropic" appears as partial token match
        assert self.validator._text_contains_value(
            "Anthropic Inc.", "anthropic raised $750 million"
        )

    def test_required_field_missing(self):
        from app.validator import ValidationResult
        result = ValidationResult(is_valid=True)
        record = {"company_name": None, "funding_amount": "$1B"}
        self.validator._check_required_fields(record, result)
        assert not result.is_valid
        assert any("company_name" in e for e in result.errors)

    @pytest.mark.asyncio
    async def test_validate_good_record(self):
        record = {
            "company_name": "TechCorp",
            "funding_amount": "$10M",
            "investors": ["Sequoia Capital"],
            "date": "2024-01-15",
            "source_url": "https://example.com/article",
        }
        article_text = (
            "TechCorp announced today that it raised $10M in seed funding. "
            "Sequoia Capital led the round."
        )
        result = await self.validator.validate(record, article_text, check_url=False)
        assert result.is_valid

    @pytest.mark.asyncio
    async def test_validate_rejects_hallucinated_company(self):
        record = {
            "company_name": "FakeCompanyXYZ",
            "funding_amount": "$10M",
            "investors": [],
            "source_url": "https://example.com",
        }
        article_text = "Stripe raised $1B from Sequoia today."
        result = await self.validator.validate(record, article_text, check_url=False)
        assert not result.is_valid

    @pytest.mark.asyncio
    async def test_validate_investor_traceability(self):
        record = {
            "company_name": "Stripe",
            "investors": ["FakeVC", "AlsoFakeVC", "NonExistentCapital", "MadeUpFund"],
            "source_url": "https://example.com",
        }
        article_text = "Stripe raised $1B. The round was led by Sequoia Capital."
        result = await self.validator.validate(record, article_text, check_url=False)
        # >50% investors unverifiable → should fail
        assert not result.is_valid


# ── Extractor tests (mocked LLM) ──────────────────────────────────────────────


class TestExtractor:
    @pytest.mark.asyncio
    async def test_extract_valid_response(self):
        from app.extractor import FundingExtractor
        extractor = FundingExtractor()

        mock_response = json.dumps({
            "company_name": "Acme AI",
            "funding_amount": "$25M",
            "funding_round": "series-a",
            "investors": ["Andreessen Horowitz", "Y Combinator"],
            "date": "2024-03-15",
            "country": "United States",
            "source_url": None,
            "summary": "Acme AI raised $25M Series A.",
        })

        with patch.object(extractor, "_call_llm", new=AsyncMock(return_value=mock_response)):
            result = await extractor.extract("Acme AI raised $25M...", "https://test.com")

        assert result is not None
        assert result["company_name"] == "Acme AI"
        assert result["source_url"] == "https://test.com"  # always overridden
        assert result["funding_amount"] == "$25,000,000"

    @pytest.mark.asyncio
    async def test_extract_returns_none_on_invalid_json(self):
        from app.extractor import FundingExtractor
        extractor = FundingExtractor()

        with patch.object(extractor, "_call_llm", new=AsyncMock(return_value="not json")):
            result = await extractor.extract("Some text", "https://test.com")

        assert result is None


# ── API endpoint tests ─────────────────────────────────────────────────────────


@pytest.mark.asyncio
class TestAPIEndpoints:
    @pytest_asyncio.fixture
    async def client(self):
        async with AsyncClient(app=app, base_url="http://test") as client:
            yield client

    async def test_health_endpoint(self, client):
        with (
            patch("app.main.get_vector_store") as mock_store,
            patch("app.qdrant_db.get_embedding_model") as mock_embed,
        ):
            mock_store_instance = AsyncMock()
            mock_store_instance.get_record_count = AsyncMock(return_value=42)
            mock_store.return_value = mock_store_instance
            mock_embed.return_value = MagicMock()

            resp = await client.get("/health")

        assert resp.status_code == 200
        data = resp.json()
        assert data["status"] == "healthy"

    async def test_process_endpoint_rejects_bad_url(self, client):
        resp = await client.post(
            "/process",
            json={"url": "not-a-valid-url"},
        )
        assert resp.status_code == 422

    async def test_records_endpoint(self, client):
        with patch("app.main.get_vector_store") as mock_store:
            mock_instance = AsyncMock()
            mock_instance.get_all_records = AsyncMock(return_value=[{"company_name": "Test"}])
            mock_instance.get_record_count = AsyncMock(return_value=1)
            mock_store.return_value = mock_instance

            resp = await client.get("/records?limit=10")

        assert resp.status_code == 200
        data = resp.json()
        assert "records" in data
        assert data["total"] == 1


# ── Scraper tests ──────────────────────────────────────────────────────────────


class TestScraper:
    def test_extract_text_strips_scripts(self):
        from app.scraper import _extract_text

        html = """
        <html><body>
          <script>alert('ads')</script>
          <nav>Menu items</nav>
          <article>
            <h1>Startup raises $50M</h1>
            <p>The startup announced a $50M Series B round today.</p>
          </article>
          <footer>Footer content</footer>
        </body></html>
        """
        title, text = _extract_text(html)
        assert "Startup raises $50M" in text
        assert "alert" not in text  # script removed

    def test_is_valid_url(self):
        from app.scraper import _is_valid_url

        assert _is_valid_url("https://techcrunch.com/article")
        assert _is_valid_url("http://example.com")
        assert not _is_valid_url("not-a-url")
        assert not _is_valid_url("ftp://example.com")


# ── Qdrant merge tests ─────────────────────────────────────────────────────────


class TestVectorStore:
    def test_merge_records_combines_sources(self):
        from app.qdrant_db import VectorStore

        existing = {
            "company_name": "Stripe",
            "funding_amount": "$1B",
            "investors": ["Sequoia"],
            "source_url": "https://source1.com",
            "tags": ["Fintech"],
        }
        incoming = {
            "company_name": "Stripe",
            "funding_amount": "$1B",
            "investors": ["Andreessen Horowitz"],
            "source_url": "https://source2.com",
            "tags": ["SaaS"],
        }

        merged = VectorStore._merge_records(existing, incoming)

        assert "https://source1.com" in merged["sources"]
        assert "https://source2.com" in merged["sources"]
        assert "Sequoia" in merged["investors"]
        assert "Andreessen Horowitz" in merged["investors"]
        assert "Fintech" in merged["tags"]
        assert "SaaS" in merged["tags"]
