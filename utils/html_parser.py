"""HTML parser utilities for LeadForge AI."""

from __future__ import annotations

from typing import Any

from bs4 import BeautifulSoup
from utils.logging_config import get_logger

logger = get_logger(__name__)


class HTMLParser:
    """HTML parsing utilities."""

    @staticmethod
    def parse(html: str) -> BeautifulSoup | None:
        """Parse HTML string.

        Args:
            html: HTML string.

        Returns:
            BeautifulSoup object or None if parsing fails.
        """
        try:
            return BeautifulSoup(html, "lxml")
        except Exception as e:
            logger.warning(f"Failed to parse HTML with lxml: {e}")
            try:
                return BeautifulSoup(html, "html.parser")
            except Exception as e2:
                logger.error(f"Failed to parse HTML: {e2}")
                return None

    @staticmethod
    def extract_text(html: str) -> str:
        """Extract text from HTML.

        Args:
            html: HTML string.

        Returns:
            Extracted text.
        """
        soup = HTMLParser.parse(html)
        if soup:
            return soup.get_text(separator=" ", strip=True)
        return ""

    @staticmethod
    def extract_links(html: str, base_url: str) -> list[str]:
        """Extract all links from HTML.

        Args:
            html: HTML string.
            base_url: Base URL for resolving relative links.

        Returns:
            List of URLs.
        """
        from urllib.parse import urljoin

        soup = HTMLParser.parse(html)
        if not soup:
            return []

        links = []
        for a in soup.find_all("a", href=True):
            href = a["href"]
            absolute_url = urljoin(base_url, href)
            links.append(absolute_url)

        return links

    @staticmethod
    def extract_images(html: str, base_url: str) -> list[dict[str, Any]]:
        """Extract all images from HTML.

        Args:
            html: HTML string.
            base_url: Base URL for resolving relative URLs.

        Returns:
            List of image dictionaries.
        """
        from urllib.parse import urljoin

        soup = HTMLParser.parse(html)
        if not soup:
            return []

        images = []
        for img in soup.find_all("img"):
            src = img.get("src", "")
            images.append({
                "src": urljoin(base_url, src) if src else "",
                "alt": img.get("alt", ""),
                "title": img.get("title", ""),
                "width": img.get("width"),
                "height": img.get("height"),
            })

        return images

    @staticmethod
    def extract_meta_tags(html: str) -> dict[str, str]:
        """Extract meta tags from HTML.

        Args:
            html: HTML string.

        Returns:
            Dictionary of meta tag names to content.
        """
        soup = HTMLParser.parse(html)
        if not soup:
            return {}

        meta_tags = {}
        for meta in soup.find_all("meta"):
            name = meta.get("name", meta.get("property", ""))
            content = meta.get("content", "")
            if name and content:
                meta_tags[name] = content

        return meta_tags
