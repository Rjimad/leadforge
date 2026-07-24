"""Media analysis for Shopify stores.

Analyzes images, videos, and other media assets for optimization.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any


@dataclass
class MediaMetrics:
    """Media metrics for a page."""

    image_count: int = 0
    video_count: int = 0
    has_lazy_loading: bool = False
    has_webp: bool = False
    has_avif: bool = False
    has_srcset: bool = False
    has_alt_text: bool = False
    alt_text_coverage: float = 0.0
    avg_image_size_estimate: str = "unknown"
    has_video_embeds: bool = False
    video_platforms: list[str] = field(default_factory=list)


@dataclass
class MediaAnalysis:
    """Media analysis results."""

    total_images: int = 0
    total_videos: int = 0
    lazy_loading_coverage: float = 0.0
    modern_format_coverage: float = 0.0
    alt_text_coverage: float = 0.0
    srcset_usage: float = 0.0
    video_embed_count: int = 0
    issues: list[dict[str, Any]] = field(default_factory=list)
    opportunities: list[dict[str, Any]] = field(default_factory=list)


class MediaAnalyzer:
    """Analyzes Shopify media assets."""

    def analyze(self, html: str, css: str = "", js: str = "") -> MediaAnalysis:
        """Analyze media from page content.

        Args:
            html: Page HTML content.
            css: Page CSS content.
            js: Page JavaScript content.

        Returns:
            Media analysis results.
        """
        analysis = MediaAnalysis()
        combined = f"{html}\n{css}\n{js}"

        # Count images
        img_tags = re.findall(r"<img[^>]*>", html, re.IGNORECASE)
        analysis.total_images = len(img_tags)

        # Count videos
        video_tags = re.findall(r"<video[^>]*>", html, re.IGNORECASE)
        video_embeds = re.findall(r"<iframe[^>]*src=\"[^\"]*(youtube|vimeo)[^\"]*\"", html, re.IGNORECASE)
        analysis.total_videos = len(video_tags) + len(video_embeds)
        analysis.video_embed_count = len(video_embeds)

        # Check lazy loading
        lazy_loading_count = sum(1 for img in img_tags if "loading=\"lazy\"" in img.lower())
        analysis.lazy_loading_coverage = lazy_loading_count / len(img_tags) if img_tags else 0.0

        # Check modern formats
        webp_count = len(re.findall(r"\.webp", combined, re.IGNORECASE))
        avif_count = len(re.findall(r"\.avif", combined, re.IGNORECASE))
        modern_count = webp_count + avif_count
        analysis.modern_format_coverage = min(modern_count / max(len(img_tags), 1), 1.0)

        # Check alt text
        alt_text_count = sum(1 for img in img_tags if re.search(r"alt=\"[^\"]+\"", img, re.IGNORECASE))
        analysis.alt_text_coverage = alt_text_count / len(img_tags) if img_tags else 0.0

        # Check srcset
        srcset_count = sum(1 for img in img_tags if "srcset" in img.lower())
        analysis.srcset_usage = srcset_count / len(img_tags) if img_tags else 0.0

        # Detect video platforms
        platforms = []
        if re.search(r"youtube\.com|youtu\.be", combined, re.IGNORECASE):
            platforms.append("youtube")
        if re.search(r"vimeo\.com", combined, re.IGNORECASE):
            platforms.append("vimeo")
        if re.search(r"<video", combined, re.IGNORECASE):
            platforms.append("html5")
        analysis.video_platforms = platforms

        # Generate issues and opportunities
        analysis.issues = self._identify_issues(analysis)
        analysis.opportunities = self._identify_opportunities(analysis)

        return analysis

    def _identify_issues(self, analysis: MediaAnalysis) -> list[dict[str, Any]]:
        """Identify media issues."""
        issues = []

        if analysis.total_images > 0 and analysis.lazy_loading_coverage < 0.5:
            issues.append({
                "type": "missing_lazy_loading",
                "severity": "medium",
                "description": f"Only {analysis.lazy_loading_coverage:.0%} of images have lazy loading",
                "recommendation": "Add lazy loading to images below the fold",
            })

        if analysis.total_images > 0 and analysis.alt_text_coverage < 0.8:
            issues.append({
                "type": "missing_alt_text",
                "severity": "high",
                "description": f"Only {analysis.alt_text_coverage:.0%} of images have alt text",
                "recommendation": "Add descriptive alt text to all images for accessibility and SEO",
            })

        if analysis.total_images > 0 and analysis.modern_format_coverage < 0.3:
            issues.append({
                "type": "missing_modern_formats",
                "severity": "medium",
                "description": "Limited use of modern image formats (WebP, AVIF)",
                "recommendation": "Convert images to WebP or AVIF for better compression",
            })

        if analysis.total_images > 0 and analysis.srcset_usage < 0.3:
            issues.append({
                "type": "missing_srcset",
                "severity": "medium",
                "description": "Limited use of srcset for responsive images",
                "recommendation": "Use srcset to serve appropriate image sizes for different devices",
            })

        return issues

    def _identify_opportunities(self, analysis: MediaAnalysis) -> list[dict[str, Any]]:
        """Identify media opportunities."""
        opportunities = []

        if analysis.total_videos == 0 and analysis.total_images > 10:
            opportunities.append({
                "type": "video_opportunity",
                "priority": "medium",
                "description": "No videos found on product-heavy pages",
                "recommendation": "Add product videos to increase engagement and conversions",
            })

        if analysis.total_images > 20:
            opportunities.append({
                "type": "image_optimization_opportunity",
                "priority": "high",
                "description": f"Page has {analysis.total_images} images",
                "recommendation": "Implement image optimization and lazy loading",
            })

        return opportunities
