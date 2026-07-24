"""Tests for smart sampling utility."""

from __future__ import annotations

import pytest

from utils.sampling import SmartSampler, SamplingConfig, SamplingStrategy
from core.crawler import PageType, CrawledPage


@pytest.fixture
def sample_pages() -> list[CrawledPage]:
    """Create sample pages for testing."""
    pages = []
    for i in range(20):
        page_type = PageType.HOMEPAGE if i == 0 else (
            PageType.PRODUCT if i < 10 else PageType.COLLECTION
        )
        pages.append(CrawledPage(
            url=f"https://example.com/page-{i}",
            normalized_url=f"https://example.com/page-{i}",
            page_type=page_type,
            title=f"Page {i}",
            html=f"<html><body>Page {i}</body></html>",
            word_count=100,  # Set word count to avoid filtering
        ))
    return pages


def test_smart_sampler_full_strategy(sample_pages: list[CrawledPage]) -> None:
    """Test SmartSampler with FULL strategy."""
    config = SamplingConfig(strategy=SamplingStrategy.FULL, max_pages=100)
    sampler = SmartSampler(config)

    result = sampler.sample_pages(sample_pages)

    # FULL strategy should return all pages when max_pages >= total
    assert len(result) == len(sample_pages)


def test_smart_sampler_representative_strategy(sample_pages: list[CrawledPage]) -> None:
    """Test SmartSampler with REPRESENTATIVE strategy."""
    config = SamplingConfig(
        strategy=SamplingStrategy.REPRESENTATIVE,
        max_pages=5,
        max_products=3,
        max_collections=2,
    )
    sampler = SmartSampler(config)

    result = sampler.sample_pages(sample_pages)

    # Should limit total pages
    assert len(result) <= 5


def test_smart_sampler_priority_strategy(sample_pages: list[CrawledPage]) -> None:
    """Test SmartSampler with PRIORITY strategy."""
    config = SamplingConfig(
        strategy=SamplingStrategy.PRIORITY,
        max_pages=5,
        max_products=3,
        max_collections=2,
        include_homepage=True,
        min_word_count=0,  # Don't filter out pages
    )
    sampler = SmartSampler(config)

    result = sampler.sample_pages(sample_pages)

    # Should prioritize homepage
    assert any(p.page_type == PageType.HOMEPAGE for p in result)


def test_smart_sampler_minimal_strategy(sample_pages: list[CrawledPage]) -> None:
    """Test SmartSampler with MINIMAL strategy."""
    config = SamplingConfig(
        strategy=SamplingStrategy.MINIMAL,
        max_pages=3,
        max_products=2,
        max_collections=1,
        min_word_count=0,  # Don't filter out pages
    )
    sampler = SmartSampler(config)

    result = sampler.sample_pages(sample_pages)

    # Should return minimal set
    assert len(result) <= 3


def test_smart_sampler_empty_pages() -> None:
    """Test SmartSampler with empty pages list."""
    config = SamplingConfig(strategy=SamplingStrategy.FULL)
    sampler = SmartSampler(config)

    result = sampler.sample_pages([])

    assert len(result) == 0


def test_smart_sampler_get_sampling_stats(sample_pages: list[CrawledPage]) -> None:
    """Test SmartSampler get_sampling_stats method."""
    config = SamplingConfig(
        strategy=SamplingStrategy.REPRESENTATIVE,
        max_pages=5,
    )
    sampler = SmartSampler(config)

    result = sampler.sample_pages(sample_pages)
    stats = sampler.get_sampling_stats(len(sample_pages), len(result))

    assert "total_pages" in stats
    assert "sampled_pages" in stats
    assert "sampling_ratio" in stats
    assert stats["total_pages"] == len(sample_pages)
    assert stats["sampled_pages"] == len(result)


def test_sampling_config_defaults() -> None:
    """Test SamplingConfig default values."""
    config = SamplingConfig()

    assert config.strategy == SamplingStrategy.REPRESENTATIVE
    assert config.max_pages == 50
    assert config.max_products == 10
    assert config.max_collections == 5
    assert config.max_blog_posts == 3
    assert config.include_homepage is True
    assert config.include_policies is True
    assert config.min_word_count == 50


def test_sampling_config_custom() -> None:
    """Test SamplingConfig with custom values."""
    config = SamplingConfig(
        strategy=SamplingStrategy.MINIMAL,
        max_pages=10,
        max_products=5,
        max_collections=3,
        max_blog_posts=2,
        include_homepage=False,
        min_word_count=100,
    )

    assert config.strategy == SamplingStrategy.MINIMAL
    assert config.max_pages == 10
    assert config.max_products == 5
    assert config.max_collections == 3
    assert config.max_blog_posts == 2
    assert config.include_homepage is False
    assert config.min_word_count == 100
