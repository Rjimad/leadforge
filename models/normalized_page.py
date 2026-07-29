"""Normalized Page model for LeadForge AI.

All analyzers operate on this shared normalized Page model rather than
raw HTML or database models directly.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from bs4 import BeautifulSoup
    from core.crawler import PageType


@dataclass
class NormalizedPage:
    """Shared normalized page model used by all analyzers.

    This model provides a consistent interface for analyzers regardless
    of the source (crawled HTML, database, etc.).
    """

    # Core identity
    url: str
    normalized_url: str | None = None
    page_type: PageType | None = None
    store_id: str | None = None
    page_id: str | None = None

    # Basic content
    title: str | None = None
    meta_description: str | None = None
    canonical_url: str | None = None
    html: str | None = None
    text_content: str | None = None
    markdown: str | None = None
    word_count: int | None = None

    # Crawl metadata
    status_code: int | None = None
    content_type: str | None = None
    is_redirect: bool = False
    redirect_url: str | None = None

    # Parsed content (pre-parsed for analyzer efficiency)
    h1_tags: list[str] = field(default_factory=list)
    h2_tags: list[str] = field(default_factory=list)
    h3_tags: list[str] = field(default_factory=list)
    images: list[dict[str, Any]] = field(default_factory=list)
    internal_links: list[str] = field(default_factory=list)
    external_links: list[str] = field(default_factory=list)
    has_json_ld: bool = False
    json_ld_types: list[str] = field(default_factory=list)
    og_title: str | None = None
    og_description: str | None = None
    og_image: str | None = None
    twitter_title: str | None = None
    twitter_description: str | None = None
    twitter_image: str | None = None

    # Shopify-specific
    is_homepage: bool = False
    product_title: str | None = None
    product_price: str | None = None
    product_description: str | None = None
    product_images: list[str] = field(default_factory=list)
    collection_products: list[str] = field(default_factory=list)

    # Raw data
    raw_metadata: dict[str, Any] | None = None

    def __post_init__(self) -> None:
        """Post-initialization processing."""
        if self.normalized_url is None:
            from utils.validators import URLValidator
            self.normalized_url = URLValidator.normalize_url(self.url)
        if self.page_type is None:
            from core.crawler import PageType
            self.page_type = PageType.UNKNOWN

    @classmethod
    def from_crawled_page(cls, crawled_page, store_id: str | None = None) -> NormalizedPage:
        """Create NormalizedPage from a CrawledPage dataclass.

        Args:
            crawled_page: CrawledPage from the crawler.
            store_id: Optional store ID.

        Returns:
            NormalizedPage instance.
        """
        from bs4 import BeautifulSoup

        page = cls(
            url=crawled_page.url,
            normalized_url=crawled_page.normalized_url,
            page_type=crawled_page.page_type,
            store_id=store_id,
            title=crawled_page.title,
            meta_description=crawled_page.meta_description,
            canonical_url=crawled_page.canonical_url,
            html=crawled_page.html,
            text_content=crawled_page.text_content,
            markdown=crawled_page.markdown,
            word_count=crawled_page.word_count,
            status_code=crawled_page.status_code,
            content_type=crawled_page.content_type,
            is_redirect=crawled_page.is_redirect,
            redirect_url=crawled_page.redirect_url,
            h1_tags=crawled_page.h1_tags or [],
            h2_tags=crawled_page.h2_tags or [],
            h3_tags=crawled_page.h3_tags or [],
            images=crawled_page.images or [],
            internal_links=crawled_page.internal_links or [],
            external_links=crawled_page.external_links or [],
            has_json_ld=crawled_page.has_json_ld,
            json_ld_types=crawled_page.json_ld_types or [],
            og_title=crawled_page.og_title,
            og_description=crawled_page.og_description,
            og_image=crawled_page.og_image,
            twitter_title=crawled_page.twitter_title,
            twitter_description=crawled_page.twitter_description,
            twitter_image=crawled_page.twitter_image,
            is_homepage=crawled_page.is_homepage,
            raw_metadata=crawled_page.raw_metadata,
        )

        # Parse HTML for additional data if available
        if crawled_page.html:
            soup = BeautifulSoup(crawled_page.html, "lxml")
            page._parse_shopify_data(soup)

        return page

    @classmethod
    def from_db_page(cls, db_page, store_id: str | None = None) -> NormalizedPage:
        """Create NormalizedPage from a database Page model.

        Args:
            db_page: Page SQLAlchemy model.
            store_id: Optional store ID.

        Returns:
            NormalizedPage instance.
        """
        from bs4 import BeautifulSoup
        from core.crawler import PageType

        page = cls(
            url=db_page.url,
            normalized_url=db_page.normalized_url,
            page_type=PageType(db_page.page_type),
            store_id=store_id or str(db_page.store_id),
            page_id=str(db_page.id),
            title=db_page.title,
            meta_description=db_page.meta_description,
            canonical_url=db_page.canonical_url,
            html=db_page.html,
            text_content=db_page.text_content,
            markdown=db_page.markdown,
            word_count=db_page.word_count,
            status_code=db_page.status_code,
            content_type=db_page.content_type,
            is_redirect=db_page.is_redirect,
            redirect_url=db_page.redirect_url,
            h1_tags=db_page.h1_tags or [],
            h2_tags=db_page.h2_tags or [],
            h3_tags=db_page.h3_tags or [],
            images=db_page.images or [],
            internal_links=db_page.internal_links or [],
            external_links=db_page.external_links or [],
            has_json_ld=db_page.has_json_ld,
            json_ld_types=db_page.json_ld_types or [],
            og_title=db_page.og_title,
            og_description=db_page.og_description,
            og_image=db_page.og_image,
            twitter_title=db_page.twitter_title,
            twitter_description=db_page.twitter_description,
            twitter_image=db_page.twitter_image,
            is_homepage=db_page.is_homepage,
            raw_metadata=db_page.raw_metadata,
        )

        # Parse HTML for additional data if available
        if db_page.html:
            soup = BeautifulSoup(db_page.html, "lxml")
            page._parse_shopify_data(soup)

        return page

    def _parse_shopify_data(self, soup: BeautifulSoup) -> None:
        """Parse Shopify-specific data from HTML.

        Args:
            soup: BeautifulSoup parsed HTML.
        """
        # Extract product data
        product_title_tag = soup.find("h1", class_="product-single__title")
        if product_title_tag:
            self.product_title = product_title_tag.get_text(strip=True)

        price_tag = soup.find("span", class_="product-single__price")
        if price_tag:
            self.product_price = price_tag.get_text(strip=True)

        # Extract collection products
        product_grid = soup.find("div", class_="grid--uniform")
        if product_grid:
            product_links = product_grid.find_all("a", class_="product-card__link")
            self.collection_products = [
                link.get("href", "") for link in product_links if link.get("href")
            ]

    def get_soup(self) -> BeautifulSoup:
        """Get BeautifulSoup instance for HTML parsing.

        Returns:
            BeautifulSoup instance or None if no HTML.
        """
        if not self.html:
            return None
        from bs4 import BeautifulSoup
        return BeautifulSoup(self.html, "lxml")

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary for serialization.

        Returns:
            Dictionary representation.
        """
        return {
            "url": self.url,
            "normalized_url": self.normalized_url,
            "page_type": self.page_type.value if self.page_type else None,
            "store_id": self.store_id,
            "page_id": self.page_id,
            "title": self.title,
            "meta_description": self.meta_description,
            "canonical_url": self.canonical_url,
            "word_count": self.word_count,
            "status_code": self.status_code,
            "is_redirect": self.is_redirect,
            "h1_count": len(self.h1_tags),
            "h2_count": len(self.h2_tags),
            "image_count": len(self.images),
            "internal_link_count": len(self.internal_links),
            "external_link_count": len(self.external_links),
            "has_json_ld": self.has_json_ld,
            "is_homepage": self.is_homepage,
        }
