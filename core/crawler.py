"""Crawler interface and Firecrawl implementation for LeadForge AI.

Provides abstraction for web crawling with Firecrawl as the primary implementation.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from typing import TYPE_CHECKING, Any
from uuid import UUID

from pydantic import BaseModel

if TYPE_CHECKING:
    from bs4 import BeautifulSoup
from tenacity import retry, stop_after_attempt, wait_exponential

from config import settings
from utils.logging_config import get_logger

logger = get_logger(__name__)


class CrawlStatus(str, Enum):
    """Crawl status enumeration."""

    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    PARTIAL = "partial"


class PageType(str, Enum):
    """Page type classification."""

    HOMEPAGE = "homepage"
    PRODUCT = "product"
    COLLECTION = "collection"
    BLOG = "blog"
    FAQ = "faq"
    CONTACT = "contact"
    POLICY = "policy"
    ABOUT = "about"
    SEARCH = "search"
    UNKNOWN = "unknown"


@dataclass
class CrawledPage:
    """Represents a crawled page with all extracted data."""

    url: str
    normalized_url: str | None = None
    html: str | None = None
    markdown: str | None = None
    text_content: str | None = None
    title: str | None = None
    meta_description: str | None = None
    canonical_url: str | None = None
    status_code: int | None = None
    content_type: str | None = None
    page_type: PageType = PageType.UNKNOWN
    is_homepage: bool = False
    is_redirect: bool = False
    redirect_url: str | None = None
    redirect_chain: list[str] | None = None
    images: list[dict[str, Any]] | None = None
    internal_links: list[str] | None = None
    external_links: list[str] | None = None
    h1_tags: list[str] | None = None
    h2_tags: list[str] | None = None
    h3_tags: list[str] | None = None
    has_json_ld: bool = False
    json_ld_types: list[str] | None = None
    og_title: str | None = None
    og_description: str | None = None
    og_image: str | None = None
    twitter_title: str | None = None
    twitter_description: str | None = None
    twitter_image: str | None = None
    word_count: int | None = None
    raw_metadata: dict[str, Any] | None = None


@dataclass
class CrawlResult:
    """Result of a crawl operation."""

    store_id: UUID
    status: CrawlStatus
    pages: list[CrawledPage] = field(default_factory=list)
    total_pages: int = 0
    pages_crawled: int = 0
    error_message: str | None = None
    started_at: str | None = None
    completed_at: str | None = None


class CrawlerInterface(ABC):
    """Abstract interface for web crawlers."""

    @abstractmethod
    async def crawl(self, store_url: str, store_id: UUID) -> CrawlResult:
        """Crawl a store and return all pages.

        Args:
            store_url: The store URL to crawl.
            store_id: The store database ID.

        Returns:
            CrawlResult with all crawled pages.
        """
        pass

    @abstractmethod
    async def crawl_single_page(self, url: str) -> CrawledPage | None:
        """Crawl a single page.

        Args:
            url: The URL to crawl.

        Returns:
            CrawledPage or None if failed.
        """
        pass


class FirecrawlCrawler(CrawlerInterface):
    """Firecrawl-based crawler implementation."""

    def __init__(self, use_cache: bool = True, cache_ttl: int = 604800) -> None:
        """Initialize Firecrawl crawler.

        Args:
            use_cache: Whether to use caching for crawl results.
            cache_ttl: Cache TTL in seconds (default: 7 days).
        """
        self.api_key = settings.firecrawl_api_key
        self.base_url = settings.firecrawl_base_url
        self.timeout = settings.firecrawl_timeout
        self.max_retries = settings.firecrawl_max_retries
        self.max_pages = settings.crawler_max_pages
        self.max_depth = settings.crawler_max_depth
        self.use_cache = use_cache
        self.cache_ttl = cache_ttl

        # Initialize cache if enabled
        self._cache: dict[str, Any] = {}
        if use_cache:
            try:
                from utils.cache import CrawlCache
                self._crawl_cache = CrawlCache()
            except ImportError:
                logger.warning("Cache module not available, caching disabled")
                self._crawl_cache = None
        else:
            self._crawl_cache = None

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        reraise=True,
    )
    async def _firecrawl_request(self, endpoint: str, payload: dict[str, Any]) -> dict[str, Any]:
        """Make a request to Firecrawl API with retry logic.

        Args:
            endpoint: API endpoint.
            payload: Request payload.

        Returns:
            Response JSON.
        """
        import httpx

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(
                f"{self.base_url}/{endpoint}",
                json=payload,
                headers=headers,
            )
            response.raise_for_status()
            return response.json()

    async def crawl(self, store_url: str, store_id: UUID) -> CrawlResult:
        """Crawl a store using Firecrawl deep crawl.

        Args:
            store_url: The store URL to crawl.
            store_id: The store database ID.

        Returns:
            CrawlResult with all crawled pages.
        """
        import uuid
        from datetime import datetime

        logger.info(f"Starting crawl for store: {store_url}")

        result = CrawlResult(
            store_id=store_id,
            status=CrawlStatus.IN_PROGRESS,
            started_at=datetime.now().isoformat(),
        )

        try:
            # Use Firecrawl deep crawl
            crawl_payload = {
                "url": store_url,
                "maxDepth": self.max_depth,
                "maxPages": self.max_pages,
                "allowExternalLinks": False,
                "includePaths": ["*"],
                "excludePaths": ["/admin/*", "/cart/*", "/checkout/*"],
            }

            crawl_response = await self._firecrawl_request("v1/crawl", crawl_payload)
            crawl_id = crawl_response.get("id")

            if not crawl_id:
                result.status = CrawlStatus.FAILED
                result.error_message = "Failed to initiate crawl"
                return result

            # Poll for completion
            pages_data = await self._poll_crawl_status(crawl_id)

            # Process pages
            for page_data in pages_data:
                page = self._process_crawled_page(page_data)
                if page:
                    result.pages.append(page)

            result.total_pages = len(pages_data)
            result.pages_crawled = len(result.pages)
            result.status = CrawlStatus.COMPLETED if result.pages_crawled > 0 else CrawlStatus.FAILED
            result.completed_at = datetime.now().isoformat()

            logger.info(f"Crawl completed: {result.pages_crawled} pages from {store_url}")

        except Exception as e:
            logger.error(f"Crawl failed for {store_url}: {e}")
            result.status = CrawlStatus.FAILED
            result.error_message = str(e)
            result.completed_at = datetime.now().isoformat()

        return result

    async def _poll_crawl_status(self, crawl_id: str) -> list[dict[str, Any]]:
        """Poll Firecrawl for crawl completion.

        Args:
            crawl_id: The crawl ID to poll.

        Returns:
            List of crawled page data.
        """
        import asyncio

        max_polls = 60  # 5 minutes max
        poll_interval = 5  # 5 seconds

        for _ in range(max_polls):
            try:
                response = await self._firecrawl_request(f"v1/crawl/{crawl_id}", {})
                status = response.get("status")

                if status == "completed":
                    return response.get("data", [])
                elif status == "failed":
                    logger.error(f"Crawl {crawl_id} failed")
                    return []

                await asyncio.sleep(poll_interval)

            except Exception as e:
                logger.warning(f"Polling error for crawl {crawl_id}: {e}")
                await asyncio.sleep(poll_interval)

        logger.warning(f"Crawl {crawl_id} timed out")
        return []

    async def crawl_single_page(self, url: str) -> CrawledPage | None:
        """Crawl a single page using Firecrawl.

        Args:
            url: The URL to crawl.

        Returns:
            CrawledPage or None if failed.
        """
        # Check cache first
        if self._crawl_cache:
            cached = self._crawl_cache.get_crawl_result(url, "single")
            if cached:
                logger.debug(f"Cache hit for single page: {url}")
                # Filter out keys that are not CrawledPage fields
                valid_fields = {f.name for f in CrawledPage.__dataclass_fields__.values()}
                filtered = {k: v for k, v in cached.items() if k in valid_fields}
                return CrawledPage(**filtered)

        try:
            payload = {
                "url": url,
                "formats": ["html", "markdown", "rawHtml", "metadata"],
            }

            response = await self._firecrawl_request("v1/scrape", payload)
            page_data = response.get("data", {})

            page = self._process_crawled_page(page_data)

            # Cache the result
            if page and self._crawl_cache:
                # Store the processed page data, not raw Firecrawl response
                page_dict = {
                    "url": page.url,
                    "normalized_url": page.normalized_url,
                    "html": page.html,
                    "markdown": page.markdown,
                    "text_content": page.text_content,
                    "title": page.title,
                    "meta_description": page.meta_description,
                    "canonical_url": page.canonical_url,
                    "status_code": page.status_code,
                    "content_type": page.content_type,
                    "page_type": page.page_type.value if page.page_type else None,
                    "is_homepage": page.is_homepage,
                    "is_redirect": page.is_redirect,
                    "redirect_url": page.redirect_url,
                    "images": page.images,
                    "internal_links": page.internal_links,
                    "external_links": page.external_links,
                    "h1_tags": page.h1_tags,
                    "h2_tags": page.h2_tags,
                    "h3_tags": page.h3_tags,
                    "has_json_ld": page.has_json_ld,
                    "json_ld_types": page.json_ld_types,
                    "word_count": page.word_count,
                    "raw_metadata": page.raw_metadata,
                }
                self._crawl_cache.set_crawl_result(url, "single", page_dict)

            return page

        except Exception as e:
            logger.error(f"Failed to crawl single page {url}: {e}")
            return None

    def _process_crawled_page(self, page_data: dict[str, Any]) -> CrawledPage | None:
        """Process raw Firecrawl page data into CrawledPage.

        Args:
            page_data: Raw page data from Firecrawl.

        Returns:
            CrawledPage or None if processing failed.
        """
        try:
            url = page_data.get("url", "")
            if not url:
                return None

            metadata = page_data.get("metadata", {})
            html = page_data.get("html", "")
            markdown = page_data.get("markdown", "")

            # Extract text content from markdown
            text_content = markdown if markdown else ""

            # Calculate word count
            word_count = len(text_content.split()) if text_content else 0

            # Extract links
            from bs4 import BeautifulSoup

            soup = BeautifulSoup(html, "lxml") if html else None
            internal_links: list[str] = []
            external_links: list[str] = []

            if soup:
                for link in soup.find_all("a", href=True):
                    href = link["href"]
                    if href.startswith("http"):
                        external_links.append(href)
                    elif href.startswith("/"):
                        internal_links.append(href)

            # Extract images
            images: list[dict[str, Any]] = []
            if soup:
                for img in soup.find_all("img"):
                    images.append({
                        "src": img.get("src", ""),
                        "alt": img.get("alt", ""),
                        "title": img.get("title", ""),
                    })

            # Extract headings
            h1_tags: list[str] = []
            h2_tags: list[str] = []
            h3_tags: list[str] = []

            if soup:
                for h1 in soup.find_all("h1"):
                    h1_tags.append(h1.get_text(strip=True))
                for h2 in soup.find_all("h2"):
                    h2_tags.append(h2.get_text(strip=True))
                for h3 in soup.find_all("h3"):
                    h3_tags.append(h3.get_text(strip=True))

            # Extract JSON-LD
            has_json_ld = False
            json_ld_types: list[str] = []
            if soup:
                for script in soup.find_all("script", type="application/ld+json"):
                    try:
                        import json
                        data = json.loads(script.string)
                        if isinstance(data, dict):
                            json_ld_types.append(data.get("@type", "Unknown"))
                        has_json_ld = True
                    except (json.JSONDecodeError, AttributeError):
                        pass

            # Determine page type
            page_type = self._classify_page_type(url, metadata, soup)

            return CrawledPage(
                url=url,
                normalized_url=url.lower().strip().rstrip("/"),
                html=html,
                markdown=markdown,
                text_content=text_content,
                title=metadata.get("title"),
                meta_description=metadata.get("description"),
                canonical_url=metadata.get("canonical"),
                status_code=page_data.get("statusCode"),
                content_type=metadata.get("contentType"),
                page_type=page_type,
                is_homepage=page_type == PageType.HOMEPAGE,
                images=images if images else None,
                internal_links=internal_links if internal_links else None,
                external_links=external_links if external_links else None,
                h1_tags=h1_tags if h1_tags else None,
                h2_tags=h2_tags if h2_tags else None,
                h3_tags=h3_tags if h3_tags else None,
                has_json_ld=has_json_ld,
                json_ld_types=json_ld_types if json_ld_types else None,
                word_count=word_count,
                raw_metadata=page_data,
            )

        except Exception as e:
            logger.error(f"Failed to process crawled page: {e}")
            return None

    def _classify_page_type(
        self, url: str, metadata: dict[str, Any], soup: BeautifulSoup | None
    ) -> PageType:
        """Classify page type based on URL and content.

        Args:
            url: Page URL.
            metadata: Page metadata.
            soup: Parsed HTML.

        Returns:
            PageType classification.
        """
        url_lower = url.lower()

        # Homepage detection
        if url_lower.endswith("/") or url_lower.count("/") <= 3:
            if not any(x in url_lower for x in ["/products/", "/collections/", "/blogs/", "/pages/"]):
                return PageType.HOMEPAGE

        # Product detection
        if "/products/" in url_lower or "/product/" in url_lower:
            return PageType.PRODUCT

        # Collection detection
        if "/collections/" in url_lower or "/collection/" in url_lower:
            return PageType.COLLECTION

        # Blog detection
        if "/blogs/" in url_lower or "/blog/" in url_lower or "/articles/" in url_lower:
            return PageType.BLOG

        # FAQ detection
        if "/faq" in url_lower or "/frequently-asked" in url_lower:
            return PageType.FAQ

        # Contact detection
        if "/contact" in url_lower or "/contact-us" in url_lower:
            return PageType.CONTACT

        # Policy detection
        if any(x in url_lower for x in ["/privacy", "/terms", "/refund", "/shipping", "/returns", "/policies"]):
            return PageType.POLICY

        # About detection
        if "/about" in url_lower or "/about-us" in url_lower:
            return PageType.ABOUT

        # Search detection
        if "/search" in url_lower or "/s/" in url_lower:
            return PageType.SEARCH

        return PageType.UNKNOWN
