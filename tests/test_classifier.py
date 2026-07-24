"""Tests for classifier module."""

from __future__ import annotations

import pytest

from core.classifier import PageClassifier
from core.crawler import CrawledPage, PageType


def test_classifier_init() -> None:
    """Test PageClassifier initialization."""
    classifier = PageClassifier()
    assert classifier is not None


def test_classify_by_url_product() -> None:
    """Test classification of product URL."""
    classifier = PageClassifier()
    page = CrawledPage(
        url="https://example.com/products/test-product",
        normalized_url="https://example.com/products/test-product",
    )
    result = classifier.classify(page)
    assert result == PageType.PRODUCT


def test_classify_by_url_collection() -> None:
    """Test classification of collection URL."""
    classifier = PageClassifier()
    page = CrawledPage(
        url="https://example.com/collections/summer",
        normalized_url="https://example.com/collections/summer",
    )
    result = classifier.classify(page)
    assert result == PageType.COLLECTION


def test_classify_by_url_blog() -> None:
    """Test classification of blog URL."""
    classifier = PageClassifier()
    page = CrawledPage(
        url="https://example.com/blogs/news/test-post",
        normalized_url="https://example.com/blogs/news/test-post",
    )
    result = classifier.classify(page)
    assert result == PageType.BLOG


def test_classify_by_url_faq() -> None:
    """Test classification of FAQ URL."""
    classifier = PageClassifier()
    page = CrawledPage(
        url="https://example.com/pages/faq",
        normalized_url="https://example.com/pages/faq",
    )
    result = classifier.classify(page)
    assert result == PageType.FAQ


def test_classify_by_url_contact() -> None:
    """Test classification of contact URL."""
    classifier = PageClassifier()
    page = CrawledPage(
        url="https://example.com/pages/contact-us",
        normalized_url="https://example.com/pages/contact-us",
    )
    result = classifier.classify(page)
    assert result == PageType.CONTACT


def test_classify_by_url_policy() -> None:
    """Test classification of policy URL."""
    classifier = PageClassifier()
    page = CrawledPage(
        url="https://example.com/pages/privacy-policy",
        normalized_url="https://example.com/pages/privacy-policy",
    )
    result = classifier.classify(page)
    assert result == PageType.POLICY


def test_classify_by_url_about() -> None:
    """Test classification of about URL."""
    classifier = PageClassifier()
    page = CrawledPage(
        url="https://example.com/pages/about-us",
        normalized_url="https://example.com/pages/about-us",
    )
    result = classifier.classify(page)
    assert result == PageType.ABOUT


def test_classify_by_url_search() -> None:
    """Test classification of search URL."""
    classifier = PageClassifier()
    page = CrawledPage(
        url="https://example.com/search?q=test",
        normalized_url="https://example.com/search?q=test",
    )
    result = classifier.classify(page)
    assert result == PageType.SEARCH


def test_classify_by_url_homepage() -> None:
    """Test classification of homepage URL."""
    classifier = PageClassifier()
    page = CrawledPage(
        url="https://example.com/",
        normalized_url="https://example.com/",
    )
    result = classifier.classify(page)
    assert result == PageType.HOMEPAGE


def test_classify_by_url_unknown() -> None:
    """Test classification of unknown URL."""
    classifier = PageClassifier()
    page = CrawledPage(
        url="https://example.com/some-random-page",
        normalized_url="https://example.com/some-random-page",
    )
    result = classifier.classify(page)
    assert result == PageType.UNKNOWN


def test_classify_by_content_product() -> None:
    """Test content-based classification for product."""
    classifier = PageClassifier()
    html = """
    <html>
    <head>
        <script type="application/ld+json">
        {"@type": "Product", "name": "Test Product"}
        </script>
    </head>
    <body>
        <div class="product-details">Product info</div>
    </body>
    </html>
    """
    page = CrawledPage(
        url="https://example.com/some-page",
        normalized_url="https://example.com/some-page",
        html=html,
    )
    result = classifier._classify_by_content(page)
    assert result == PageType.PRODUCT


def test_classify_by_content_no_html() -> None:
    """Test content classification with no HTML."""
    classifier = PageClassifier()
    page = CrawledPage(
        url="https://example.com/some-page",
        normalized_url="https://example.com/some-page",
        html=None,
    )
    result = classifier._classify_by_content(page)
    assert result == PageType.UNKNOWN
