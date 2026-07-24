"""Smart sampling for LeadForge AI.

Intelligently samples pages from large Shopify stores for analysis.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any

from core.crawler import CrawledPage, PageType


class SamplingStrategy(str, Enum):
    """Sampling strategies for different store sizes."""

    FULL = "full"  # Analyze all pages
    REPRESENTATIVE = "representative"  # Sample representative pages
    PRIORITY = "priority"  # Sample high-priority pages only
    MINIMAL = "minimal"  # Minimal sampling for very large stores


@dataclass
class SamplingConfig:
    """Configuration for page sampling."""

    strategy: SamplingStrategy = SamplingStrategy.REPRESENTATIVE
    max_pages: int = 50
    max_products: int = 10
    max_collections: int = 5
    max_blog_posts: int = 3
    max_pages_per_type: int = 5
    include_homepage: bool = True
    include_policies: bool = True
    min_word_count: int = 50


class SmartSampler:
    """Intelligently samples pages from large Shopify stores."""

    def __init__(self, config: SamplingConfig | None = None) -> None:
        """Initialize smart sampler.

        Args:
            config: Sampling configuration.
        """
        self.config = config or SamplingConfig()

    def sample_pages(self, pages: list[CrawledPage]) -> list[CrawledPage]:
        """Sample pages from a list of crawled pages.

        Args:
            pages: List of crawled pages.

        Returns:
            Sampled list of pages.
        """
        if not pages:
            return []

        # For small stores, return all pages
        if len(pages) <= self.config.max_pages:
            return pages

        # Group pages by type
        pages_by_type: dict[PageType, list[CrawledPage]] = {}
        for page in pages:
            pages_by_type.setdefault(page.page_type, []).append(page)

        sampled: list[CrawledPage] = []

        # Always include homepage if available
        if self.config.include_homepage:
            homepages = pages_by_type.get(PageType.HOMEPAGE, [])
            if homepages:
                sampled.append(homepages[0])

        # Sample by priority
        if self.config.strategy == SamplingStrategy.FULL:
            return pages

        elif self.config.strategy == SamplingStrategy.REPRESENTATIVE:
            # Sample representative pages from each type
            priority_order = [
                PageType.HOMEPAGE,
                PageType.PRODUCT,
                PageType.COLLECTION,
                PageType.BLOG,
                PageType.FAQ,
                PageType.CONTACT,
                PageType.POLICY,
                PageType.ABOUT,
                PageType.SEARCH,
                PageType.UNKNOWN,
            ]

            for page_type in priority_order:
                type_pages = pages_by_type.get(page_type, [])
                if not type_pages:
                    continue

                # Apply type-specific limits
                if page_type == PageType.PRODUCT:
                    limit = min(self.config.max_products, self.config.max_pages_per_type)
                elif page_type == PageType.COLLECTION:
                    limit = min(self.config.max_collections, self.config.max_pages_per_type)
                elif page_type == PageType.BLOG:
                    limit = min(self.config.max_blog_posts, self.config.max_pages_per_type)
                else:
                    limit = self.config.max_pages_per_type

                # Sort by word count (higher is better) and take top N
                sorted_pages = sorted(
                    type_pages,
                    key=lambda p: p.word_count or 0,
                    reverse=True,
                )
                sampled.extend(sorted_pages[:limit])

        elif self.config.strategy == SamplingStrategy.PRIORITY:
            # Only sample high-priority pages
            priority_types = [PageType.HOMEPAGE, PageType.PRODUCT, PageType.COLLECTION]
            for page_type in priority_types:
                type_pages = pages_by_type.get(page_type, [])
                if type_pages:
                    sorted_pages = sorted(
                        type_pages,
                        key=lambda p: p.word_count or 0,
                        reverse=True,
                    )
                    limit = self.config.max_pages // len(priority_types)
                    sampled.extend(sorted_pages[:limit])

        elif self.config.strategy == SamplingStrategy.MINIMAL:
            # Minimal sampling - just homepage and a few products
            homepages = pages_by_type.get(PageType.HOMEPAGE, [])
            if homepages:
                sampled.append(homepages[0])

            products = pages_by_type.get(PageType.PRODUCT, [])
            if products:
                sampled.extend(products[:3])

        # Filter out low-content pages
        sampled = [
            p for p in sampled
            if (p.word_count or 0) >= self.config.min_word_count
        ]

        # Ensure we don't exceed max_pages
        return sampled[: self.config.max_pages]

    def get_sampling_stats(self, total_pages: int, sampled_pages: int) -> dict[str, Any]:
        """Get sampling statistics.

        Args:
            total_pages: Total number of pages.
            sampled_pages: Number of sampled pages.

        Returns:
            Sampling statistics.
        """
        return {
            "total_pages": total_pages,
            "sampled_pages": sampled_pages,
            "sampling_ratio": round(sampled_pages / total_pages, 2) if total_pages > 0 else 0,
            "strategy": self.config.strategy.value,
            "pages_excluded": total_pages - sampled_pages,
        }
