"""Page classifier for LeadForge AI.

Automatically classifies crawled pages into predefined categories.
"""

from __future__ import annotations

from typing import Optional

from bs4 import BeautifulSoup

from core.crawler import CrawledPage, PageType
from utils.logging_config import get_logger

logger = get_logger(__name__)


class PageClassifier:
    """Classifies pages into predefined types based on URL and content."""

    # URL patterns for classification
    HOMEPAGE_PATTERNS = [
        lambda url: url.rstrip("/").count("/") <= 2,
        lambda url: url.endswith("/") and url.count("/") <= 3,
    ]

    PRODUCT_PATTERNS = [
        "/products/",
        "/product/",
        "/item/",
    ]

    COLLECTION_PATTERNS = [
        "/collections/",
        "/collection/",
        "/categories/",
        "/category/",
        "/shop/",
    ]

    BLOG_PATTERNS = [
        "/blogs/",
        "/blog/",
        "/articles/",
        "/article/",
        "/news/",
        "/journal/",
    ]

    FAQ_PATTERNS = [
        "/faq",
        "/faqs",
        "/frequently-asked",
        "/help/faq",
    ]

    CONTACT_PATTERNS = [
        "/contact",
        "/contact-us",
        "/get-in-touch",
        "/reach-us",
    ]

    POLICY_PATTERNS = [
        "/privacy",
        "/privacy-policy",
        "/terms",
        "/terms-of-service",
        "/terms-and-conditions",
        "/refund",
        "/refund-policy",
        "/shipping",
        "/shipping-policy",
        "/returns",
        "/return-policy",
        "/policies",
    ]

    ABOUT_PATTERNS = [
        "/about",
        "/about-us",
        "/our-story",
        "/our-team",
    ]

    SEARCH_PATTERNS = [
        "/search",
        "/s/",
        "/search?",
    ]

    def classify(self, page: CrawledPage) -> PageType:
        """Classify a crawled page.

        Args:
            page: The crawled page to classify.

        Returns:
            PageType classification.
        """
        url_lower = page.url.lower()

        # Check URL patterns first
        page_type = self._classify_by_url(url_lower)
        if page_type != PageType.UNKNOWN:
            return page_type

        # Fall back to content-based classification
        return self._classify_by_content(page)

    def _classify_by_url(self, url: str) -> PageType:
        """Classify page by URL patterns.

        Args:
            url: Lowercase URL.

        Returns:
            PageType classification.
        """
        # Check patterns in order of specificity
        for pattern in self.PRODUCT_PATTERNS:
            if pattern in url:
                return PageType.PRODUCT

        for pattern in self.COLLECTION_PATTERNS:
            if pattern in url:
                return PageType.COLLECTION

        for pattern in self.BLOG_PATTERNS:
            if pattern in url:
                return PageType.BLOG

        for pattern in self.FAQ_PATTERNS:
            if pattern in url:
                return PageType.FAQ

        for pattern in self.CONTACT_PATTERNS:
            if pattern in url:
                return PageType.CONTACT

        for pattern in self.POLICY_PATTERNS:
            if pattern in url:
                return PageType.POLICY

        for pattern in self.ABOUT_PATTERNS:
            if pattern in url:
                return PageType.ABOUT

        for pattern in self.SEARCH_PATTERNS:
            if pattern in url:
                return PageType.SEARCH

        # Homepage check (least specific)
        for pattern in self.HOMEPAGE_PATTERNS:
            if pattern(url):
                return PageType.HOMEPAGE

        return PageType.UNKNOWN

    def _classify_by_content(self, page: CrawledPage) -> PageType:
        """Classify page by content analysis.

        Args:
            page: The crawled page.

        Returns:
            PageType classification.
        """
        if not page.html:
            return PageType.UNKNOWN

        try:
            soup = BeautifulSoup(page.html, "lxml")

            # Check for product indicators
            if self._has_product_indicators(soup):
                return PageType.PRODUCT

            # Check for collection indicators
            if self._has_collection_indicators(soup):
                return PageType.COLLECTION

            # Check for blog indicators
            if self._has_blog_indicators(soup):
                return PageType.BLOG

            # Check for FAQ indicators
            if self._has_faq_indicators(soup):
                return PageType.FAQ

            # Check for contact indicators
            if self._has_contact_indicators(soup):
                return PageType.CONTACT

            # Check for policy indicators
            if self._has_policy_indicators(soup):
                return PageType.POLICY

            # Check for about indicators
            if self._has_about_indicators(soup):
                return PageType.ABOUT

        except Exception as e:
            logger.warning(f"Content classification failed: {e}")

        return PageType.UNKNOWN

    def _has_product_indicators(self, soup: BeautifulSoup) -> bool:
        """Check if page has product indicators."""
        # Check for product schema
        for script in soup.find_all("script", type="application/ld+json"):
            if "Product" in script.get_text():
                return True

        # Check for product-specific elements
        product_selectors = [
            '[itemtype*="schema.org/Product"]',
            ".product",
            ".product-details",
            ".product-info",
            "#product",
            ".product-single",
        ]

        for selector in product_selectors:
            if soup.select_one(selector):
                return True

        return False

    def _has_collection_indicators(self, soup: BeautifulSoup) -> bool:
        """Check if page has collection indicators."""
        for script in soup.find_all("script", type="application/ld+json"):
            if "CollectionPage" in script.get_text() or "ItemList" in script.get_text():
                return True

        collection_selectors = [
            '[itemtype*="schema.org/CollectionPage"]',
            ".collection",
            ".collection-list",
            ".product-grid",
            ".product-list",
        ]

        for selector in collection_selectors:
            if soup.select_one(selector):
                return True

        return False

    def _has_blog_indicators(self, soup: BeautifulSoup) -> bool:
        """Check if page has blog indicators."""
        for script in soup.find_all("script", type="application/ld+json"):
            if "BlogPosting" in script.get_text() or "Blog" in script.get_text():
                return True

        blog_selectors = [
            '[itemtype*="schema.org/BlogPosting"]',
            ".article",
            ".blog-post",
            ".post-content",
        ]

        for selector in blog_selectors:
            if soup.select_one(selector):
                return True

        return False

    def _has_faq_indicators(self, soup: BeautifulSoup) -> bool:
        """Check if page has FAQ indicators."""
        for script in soup.find_all("script", type="application/ld+json"):
            if "FAQPage" in script.get_text():
                return True

        faq_selectors = [
            '[itemtype*="schema.org/FAQPage"]',
            ".faq",
            ".faqs",
            ".accordion",
        ]

        for selector in faq_selectors:
            if soup.select_one(selector):
                return True

        return False

    def _has_contact_indicators(self, soup: BeautifulSoup) -> bool:
        """Check if page has contact indicators."""
        contact_selectors = [
            ".contact",
            ".contact-form",
            "#contact",
            '[itemtype*="schema.org/ContactPage"]',
        ]

        for selector in contact_selectors:
            if soup.select_one(selector):
                return True

        # Check for contact form elements
        if soup.find("form") and any(
            word in soup.get_text().lower() for word in ["contact", "message", "inquiry"]
        ):
            return True

        return False

    def _has_policy_indicators(self, soup: BeautifulSoup) -> bool:
        """Check if page has policy indicators."""
        policy_keywords = [
            "privacy policy",
            "terms of service",
            "terms and conditions",
            "refund policy",
            "shipping policy",
            "return policy",
        ]

        text = soup.get_text().lower()
        return any(keyword in text for keyword in policy_keywords)

    def _has_about_indicators(self, soup: BeautifulSoup) -> bool:
        """Check if page has about indicators."""
        about_keywords = ["about us", "our story", "our team", "who we are"]

        text = soup.get_text().lower()
        return any(keyword in text for keyword in about_keywords)
