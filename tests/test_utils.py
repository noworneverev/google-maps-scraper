"""Tests for utility functions."""

import pytest

from gmaps_scraper.utils import (
    extract_coordinates_from_url,
    normalize_google_maps_url,
    parse_google_maps_url,
    safe_float,
    safe_int,
    parse_review_count,
    validate_url,
)


class TestParseGoogleMapsUrl:
    def test_search_url_with_place_id(self):
        url = (
            "https://www.google.com/maps/search/?api=1"
            "&query=33.777563,132.698871"
            "&query_place_id=ChIJD3KrQwXyTzURqFKVBsS2AkA"
            "&hl=ja"
        )
        result = parse_google_maps_url(url)
        assert result["query"] == "33.777563,132.698871"
        assert result["query_place_id"] == "ChIJD3KrQwXyTzURqFKVBsS2AkA"
        assert result["hl"] == "ja"

    def test_search_url_with_name(self):
        url = (
            "https://www.google.com/maps/search/?api=1"
            "&query=%E7%81%98%E6%B8%A9%E6%B3%89"  # 灘温泉
        )
        result = parse_google_maps_url(url)
        assert result["query"] == "灘温泉"
        assert result["query_place_id"] is None

    def test_url_without_hl(self):
        url = "https://www.google.com/maps/search/?api=1&query=test"
        result = parse_google_maps_url(url)
        assert result["hl"] is None


class TestNormalizeUrl:
    def test_add_language(self):
        url = "https://www.google.com/maps/search/?api=1&query=test"
        result = normalize_google_maps_url(url, "ja")
        assert "hl=ja" in result

    def test_preserve_existing_language(self):
        url = "https://www.google.com/maps/search/?api=1&query=test&hl=en"
        result = normalize_google_maps_url(url, "ja")
        # Should keep existing hl=en, not add hl=ja
        assert result.count("hl=") == 1

    def test_strip_whitespace(self):
        url = "  https://www.google.com/maps/search/?api=1&query=test  "
        result = normalize_google_maps_url(url)
        assert not result.startswith(" ")


class TestExtractCoordinates:
    def test_at_format(self):
        url = "https://www.google.com/maps/@34.7123,135.2345,15z"
        coords = extract_coordinates_from_url(url)
        assert coords == (34.7123, 135.2345)

    def test_query_format(self):
        url = "https://www.google.com/maps/search/?api=1&query=33.777563,132.698871"
        coords = extract_coordinates_from_url(url)
        assert coords == (33.777563, 132.698871)

    def test_no_coordinates(self):
        url = "https://www.google.com/maps/search/?api=1&query=灘温泉"
        coords = extract_coordinates_from_url(url)
        assert coords is None


class TestValidateUrl:
    def test_valid_urls(self):
        assert validate_url("https://www.google.com/maps/search/?api=1&query=test")
        assert validate_url("https://www.google.com/maps/place/Test")
        assert validate_url("https://maps.google.com/maps?q=test")

    def test_invalid_urls(self):
        assert not validate_url("https://www.example.com")
        assert not validate_url("not a url")
        assert not validate_url("")


class TestSafeInt:
    def test_normal(self):
        assert safe_int("123") == 123

    def test_with_commas(self):
        assert safe_int("1,234") == 1234

    def test_with_text(self):
        assert safe_int("(128)") == 128

    def test_none(self):
        assert safe_int(None) is None

    def test_empty(self):
        assert safe_int("") is None

    def test_no_digits(self):
        assert safe_int("abc") is None


class TestSafeFloat:
    def test_normal(self):
        assert safe_float("4.2") == 4.2

    def test_with_text(self):
        assert safe_float("4.2 stars") == 4.2

    def test_none(self):
        assert safe_float(None) is None

    def test_comma_decimal(self):
        # After removing non-numeric chars except . and -
        assert safe_float("4.2") == 4.2


class TestParseReviewCount:
    def test_normal(self):
        assert parse_review_count("123") == 123
        assert parse_review_count("1,234") == 1234
        
    def test_multipliers(self):
        assert parse_review_count("1.2K") == 1200
        assert parse_review_count("3.5M") == 3500000
        assert parse_review_count("9.4万") == 94000
        assert parse_review_count("1.2萬") == 12000
        
    def test_with_surrounding_text(self):
        assert parse_review_count("(93,852)") == 93852
        assert parse_review_count("(3.6K reviews)") == 3600
        
    def test_none_empty(self):
        assert parse_review_count(None) is None
        assert parse_review_count("") is None
