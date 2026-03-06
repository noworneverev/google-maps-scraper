"""Tests for data models."""

import pytest
from pydantic import ValidationError

from gmaps_scraper.models import PlaceDetails, Review, ScrapeConfig, ScrapeResult


class TestPlaceDetails:
    def test_create_empty(self):
        place = PlaceDetails()
        assert place.name is None
        assert place.rating is None
        assert place.review_count is None
        assert place.permanently_closed is False

    def test_create_with_values(self):
        place = PlaceDetails(
            name="灘温泉 六甲道店",
            rating=4.2,
            review_count=128,
            address="兵庫県神戸市灘区",
            phone="078-XXX-XXXX",
            latitude=34.7123,
            longitude=135.2345,
        )
        assert place.name == "灘温泉 六甲道店"
        assert place.rating == 4.2
        assert place.review_count == 128
        assert place.latitude == 34.7123

    def test_serialization(self):
        place = PlaceDetails(name="Test", rating=4.0)
        data = place.model_dump()
        assert data["name"] == "Test"
        assert data["rating"] == 4.0

    def test_json_roundtrip(self):
        place = PlaceDetails(name="Test Place", rating=3.5, review_count=50)
        json_str = place.model_dump_json()
        restored = PlaceDetails.model_validate_json(json_str)
        assert restored.name == "Test Place"
        assert restored.rating == 3.5


class TestReview:
    def test_create_review(self):
        review = Review(
            author="田中太郎",
            rating=5,
            text="とても良かったです",
            time="2 months ago",
        )
        assert review.author == "田中太郎"
        assert review.rating == 5

    def test_empty_review(self):
        review = Review()
        assert review.author is None


class TestScrapeResult:
    def test_success_result(self):
        result = ScrapeResult(
            input_url="https://google.com/maps/search/?api=1&query=test",
            place=PlaceDetails(name="Test"),
            success=True,
        )
        assert result.success is True
        assert result.place.name == "Test"
        assert result.scraped_at is not None

    def test_error_result(self):
        result = ScrapeResult(
            input_url="https://google.com/maps/search/?api=1&query=test",
            success=False,
            error="Timeout",
        )
        assert result.success is False
        assert result.error == "Timeout"


class TestScrapeConfig:
    def test_defaults(self):
        config = ScrapeConfig()
        assert config.concurrency == 5
        assert config.headless is True
        assert config.language is None
        assert config.max_retries == 3

    def test_custom_config(self):
        config = ScrapeConfig(
            concurrency=10,
            headless=False,
            language="zh-TW",
            proxy="http://proxy:8080",
        )
        assert config.concurrency == 10
        assert config.proxy == "http://proxy:8080"

    def test_concurrency_validation(self):
        with pytest.raises(ValidationError):
            ScrapeConfig(concurrency=0)
        with pytest.raises(ValidationError):
            ScrapeConfig(concurrency=100)
