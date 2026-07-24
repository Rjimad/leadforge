"""Evidence collectors for LeadForge AI.

Provides reusable evidence collection functions that analyzers can use
to gather verifiable evidence from pages.
"""

from __future__ import annotations

from typing import Any
from urllib.parse import urlparse

from bs4 import BeautifulSoup

from evidence.models import (
    Evidence,
    EvidenceCategory,
    EvidenceCollection,
    EvidenceStrength,
    EvidenceType,
)


class EvidenceCollector:
    """Reusable evidence collectors for analyzers.

    All analyzers should use these collectors instead of duplicating
    evidence gathering logic.
    """

    @staticmethod
    def collect_meta(
        soup: BeautifulSoup,
        page_url: str | None = None,
        analyzer_source: str | None = None,
    ) -> EvidenceCollection:
        """Collect meta tag evidence from a page.

        Args:
            soup: BeautifulSoup parsed HTML.
            page_url: Page URL.
            analyzer_source: Name of the analyzer.

        Returns:
            EvidenceCollection with meta tag evidence.
        """
        collection = EvidenceCollection(
            category="meta",
            page_url=page_url,
            analyzer_source=analyzer_source,
        )

        # Title
        title_tag = soup.find("title")
        if title_tag:
            collection.add_meta_evidence(
                description="Page title found",
                meta_name="title",
                value=title_tag.get_text(strip=True),
                strength=EvidenceStrength.DEFINITIVE,
                page_url=page_url,
                analyzer_source=analyzer_source,
            )
        else:
            collection.add_evidence(
                Evidence(
                    evidence_type=EvidenceType.META_TAG,
                    description="No <title> tag found",
                    strength=EvidenceStrength.DEFINITIVE,
                    selector="title",
                    value="",
                    category=EvidenceCategory.META,
                    page_url=page_url,
                    analyzer_source=analyzer_source,
                )
            )

        # Meta description
        meta_desc = soup.find("meta", attrs={"name": "description"})
        if meta_desc:
            collection.add_meta_evidence(
                description="Meta description found",
                meta_name="description",
                value=meta_desc.get("content", ""),
                strength=EvidenceStrength.DEFINITIVE,
                page_url=page_url,
                analyzer_source=analyzer_source,
            )
        else:
            collection.add_evidence(
                Evidence(
                    evidence_type=EvidenceType.META_TAG,
                    description="No meta description found",
                    strength=EvidenceStrength.DEFINITIVE,
                    selector='meta[name="description"]',
                    value="",
                    category=EvidenceCategory.META,
                    page_url=page_url,
                    analyzer_source=analyzer_source,
                )
            )

        # Meta robots
        meta_robots = soup.find("meta", attrs={"name": "robots"})
        if meta_robots:
            collection.add_meta_evidence(
                description="Meta robots found",
                meta_name="robots",
                value=meta_robots.get("content", ""),
                strength=EvidenceStrength.DEFINITIVE,
                page_url=page_url,
                analyzer_source=analyzer_source,
            )

        # Canonical
        canonical = soup.find("link", attrs={"rel": "canonical"})
        if canonical:
            collection.add_evidence(
                Evidence(
                    evidence_type=EvidenceType.LINK,
                    description="Canonical link found",
                    strength=EvidenceStrength.DEFINITIVE,
                    selector='link[rel="canonical"]',
                    value=canonical.get("href", ""),
                    category=EvidenceCategory.META,
                    page_url=page_url,
                    analyzer_source=analyzer_source,
                )
            )

        return collection

    @staticmethod
    def collect_headings(
        soup: BeautifulSoup,
        page_url: str | None = None,
        analyzer_source: str | None = None,
    ) -> EvidenceCollection:
        """Collect heading evidence from a page.

        Args:
            soup: BeautifulSoup parsed HTML.
            page_url: Page URL.
            analyzer_source: Name of the analyzer.

        Returns:
            EvidenceCollection with heading evidence.
        """
        collection = EvidenceCollection(
            category="heading",
            page_url=page_url,
            analyzer_source=analyzer_source,
        )

        for level in range(1, 7):
            tag = f"h{level}"
            headings = soup.find_all(tag)
            for heading in headings:
                text = heading.get_text(strip=True)
                if text:
                    collection.add_heading_evidence(
                        description=f"<{tag}> heading found",
                        heading_tag=tag,
                        text=text,
                        strength=EvidenceStrength.DEFINITIVE,
                        page_url=page_url,
                        analyzer_source=analyzer_source,
                    )

        return collection

    @staticmethod
    def collect_links(
        soup: BeautifulSoup,
        page_url: str | None = None,
        analyzer_source: str | None = None,
    ) -> EvidenceCollection:
        """Collect link evidence from a page.

        Args:
            soup: BeautifulSoup parsed HTML.
            page_url: Page URL.
            analyzer_source: Name of the analyzer.

        Returns:
            EvidenceCollection with link evidence.
        """
        collection = EvidenceCollection(
            category="link",
            page_url=page_url,
            analyzer_source=analyzer_source,
        )

        links = soup.find_all("a", href=True)
        for link in links:
            href = link.get("href", "")
            text = link.get_text(strip=True)
            is_internal = href.startswith("/") or (
                page_url and href.startswith(page_url)
            )
            collection.add_link_evidence(
                description=f"Link found: {text[:50] if text else '(no text)'}",
                href=href,
                link_text=text,
                is_internal=is_internal,
                strength=EvidenceStrength.DEFINITIVE,
                page_url=page_url,
                analyzer_source=analyzer_source,
            )

        return collection

    @staticmethod
    def collect_images(
        soup: BeautifulSoup,
        page_url: str | None = None,
        analyzer_source: str | None = None,
    ) -> EvidenceCollection:
        """Collect image evidence from a page.

        Args:
            soup: BeautifulSoup parsed HTML.
            page_url: Page URL.
            analyzer_source: Name of the analyzer.

        Returns:
            EvidenceCollection with image evidence.
        """
        collection = EvidenceCollection(
            category="image",
            page_url=page_url,
            analyzer_source=analyzer_source,
        )

        images = soup.find_all("img")
        for img in images:
            src = img.get("src", "")
            alt = img.get("alt", "")
            collection.add_image_evidence(
                description=f"Image found: {src[:50] if src else '(no src)'}",
                src=src,
                alt_text=alt if alt else None,
                strength=EvidenceStrength.DEFINITIVE,
                page_url=page_url,
                analyzer_source=analyzer_source,
            )

        return collection

    @staticmethod
    def collect_schema(
        soup: BeautifulSoup,
        page_url: str | None = None,
        analyzer_source: str | None = None,
    ) -> EvidenceCollection:
        """Collect schema/structured data evidence from a page.

        Args:
            soup: BeautifulSoup parsed HTML.
            page_url: Page URL.
            analyzer_source: Name of the analyzer.

        Returns:
            EvidenceCollection with schema evidence.
        """
        collection = EvidenceCollection(
            category="schema",
            page_url=page_url,
            analyzer_source=analyzer_source,
        )

        # JSON-LD
        json_ld_scripts = soup.find_all("script", type="application/ld+json")
        for script in json_ld_scripts:
            try:
                import json
                data = json.loads(script.string or "")
                schema_type = data.get("@type", "Unknown")
                collection.add_schema_evidence(
                    description=f"JSON-LD schema found: {schema_type}",
                    schema_type=schema_type,
                    value=script.string or "",
                    strength=EvidenceStrength.DEFINITIVE,
                    page_url=page_url,
                    analyzer_source=analyzer_source,
                )
            except (json.JSONDecodeError, AttributeError):
                pass

        # Microdata
        items = soup.find_all(attrs={"itemtype": True})
        for item in items:
            itemtype = item.get("itemtype", "")
            if itemtype:
                collection.add_schema_evidence(
                    description=f"Microdata schema found: {itemtype}",
                    schema_type=itemtype,
                    value=itemtype,
                    strength=EvidenceStrength.STRONG,
                    page_url=page_url,
                    analyzer_source=analyzer_source,
                )

        return collection

    @staticmethod
    def collect_navigation(
        soup: BeautifulSoup,
        page_url: str | None = None,
        analyzer_source: str | None = None,
    ) -> EvidenceCollection:
        """Collect navigation evidence from a page.

        Args:
            soup: BeautifulSoup parsed HTML.
            page_url: Page URL.
            analyzer_source: Name of the analyzer.

        Returns:
            EvidenceCollection with navigation evidence.
        """
        collection = EvidenceCollection(
            category="navigation",
            page_url=page_url,
            analyzer_source=analyzer_source,
        )

        nav = soup.find("nav")
        if nav:
            nav_items = [
                a.get_text(strip=True)
                for a in nav.find_all("a")
                if a.get_text(strip=True)
            ]
            collection.add_navigation_evidence(
                description=f"Navigation found with {len(nav_items)} items",
                nav_items=nav_items[:10],  # Limit to first 10
                strength=EvidenceStrength.DEFINITIVE,
                page_url=page_url,
                analyzer_source=analyzer_source,
            )
        else:
            collection.add_evidence(
                Evidence(
                    evidence_type=EvidenceType.HTML_ELEMENT,
                    description="No <nav> element found",
                    strength=EvidenceStrength.DEFINITIVE,
                    selector="nav",
                    value="",
                    category=EvidenceCategory.NAVIGATION,
                    page_url=page_url,
                    analyzer_source=analyzer_source,
                )
            )

        return collection

    @staticmethod
    def collect_buttons(
        soup: BeautifulSoup,
        page_url: str | None = None,
        analyzer_source: str | None = None,
    ) -> EvidenceCollection:
        """Collect button evidence from a page.

        Args:
            soup: BeautifulSoup parsed HTML.
            page_url: Page URL.
            analyzer_source: Name of the analyzer.

        Returns:
            EvidenceCollection with button evidence.
        """
        collection = EvidenceCollection(
            category="button",
            page_url=page_url,
            analyzer_source=analyzer_source,
        )

        buttons = soup.find_all("button")
        for button in buttons:
            text = button.get_text(strip=True)
            button_type = button.get("type", "")
            collection.add_button_evidence(
                description=f"Button found: {text[:50] if text else '(no text)'}",
                button_text=text,
                button_type=button_type if button_type else None,
                strength=EvidenceStrength.DEFINITIVE,
                page_url=page_url,
                analyzer_source=analyzer_source,
            )

        # Also check input[type=submit]
        submit_inputs = soup.find_all("input", attrs={"type": "submit"})
        for inp in submit_inputs:
            value = inp.get("value", "")
            collection.add_button_evidence(
                description=f"Submit button found: {value[:50] if value else '(no value)'}",
                button_text=value,
                button_type="submit",
                strength=EvidenceStrength.DEFINITIVE,
                page_url=page_url,
                analyzer_source=analyzer_source,
            )

        return collection

    @staticmethod
    def collect_forms(
        soup: BeautifulSoup,
        page_url: str | None = None,
        analyzer_source: str | None = None,
    ) -> EvidenceCollection:
        """Collect form evidence from a page.

        Args:
            soup: BeautifulSoup parsed HTML.
            page_url: Page URL.
            analyzer_source: Name of the analyzer.

        Returns:
            EvidenceCollection with form evidence.
        """
        collection = EvidenceCollection(
            category="form",
            page_url=page_url,
            analyzer_source=analyzer_source,
        )

        forms = soup.find_all("form")
        for form in forms:
            action = form.get("action", "")
            method = form.get("method", "GET")
            inputs = form.find_all(["input", "textarea", "select"])
            input_count = len(inputs)

            collection.add_form_evidence(
                description=f"Form found with {input_count} input fields",
                form_action=action if action else None,
                form_method=method.upper(),
                strength=EvidenceStrength.DEFINITIVE,
                page_url=page_url,
                analyzer_source=analyzer_source,
            )

        return collection

    @staticmethod
    def collect_text_content(
        soup: BeautifulSoup,
        page_url: str | None = None,
        analyzer_source: str | None = None,
        max_length: int = 500,
    ) -> EvidenceCollection:
        """Collect text content evidence from a page.

        Args:
            soup: BeautifulSoup parsed HTML.
            page_url: Page URL.
            analyzer_source: Name of the analyzer.
            max_length: Maximum text length to collect.

        Returns:
            EvidenceCollection with text content evidence.
        """
        collection = EvidenceCollection(
            category="text",
            page_url=page_url,
            analyzer_source=analyzer_source,
        )

        # Remove script and style elements
        for script in soup(["script", "style"]):
            script.decompose()

        text = soup.get_text(separator=" ", strip=True)
        text = " ".join(text.split())[:max_length]

        if text:
            collection.add_text_evidence(
                description="Page text content extracted",
                text_content=text,
                strength=EvidenceStrength.MODERATE,
                page_url=page_url,
                analyzer_source=analyzer_source,
            )

        return collection

    @staticmethod
    def collect_policies(
        soup: BeautifulSoup,
        page_url: str | None = None,
        analyzer_source: str | None = None,
    ) -> EvidenceCollection:
        """Collect policy link evidence from a page.

        Args:
            soup: BeautifulSoup parsed HTML.
            page_url: Page URL.
            analyzer_source: Name of the analyzer.

        Returns:
            EvidenceCollection with policy evidence.
        """
        collection = EvidenceCollection(
            category="policy",
            page_url=page_url,
            analyzer_source=analyzer_source,
        )

        policy_keywords = {
            "privacy": ["privacy", "privacy-policy", "privacy_policy"],
            "terms": ["terms", "terms-of-service", "terms_of_service", "tos"],
            "refund": ["refund", "return", "returns", "shipping"],
            "contact": ["contact", "contact-us", "contact_us"],
        }

        links = soup.find_all("a", href=True)
        for link in links:
            href = link.get("href", "").lower()
            text = link.get_text(strip=True).lower()

            for policy_type, keywords in policy_keywords.items():
                if any(kw in href or kw in text for kw in keywords):
                    collection.add_policy_evidence(
                        description=f"{policy_type.title()} policy link found",
                        policy_type=policy_type,
                        policy_url=link.get("href", ""),
                        strength=EvidenceStrength.DEFINITIVE,
                        page_url=page_url,
                        analyzer_source=analyzer_source,
                    )
                    break

        return collection

    @staticmethod
    def collect_all(
        soup: BeautifulSoup,
        page_url: str | None = None,
        analyzer_source: str | None = None,
    ) -> EvidenceCollection:
        """Collect all available evidence from a page.

        Args:
            soup: BeautifulSoup parsed HTML.
            page_url: Page URL.
            analyzer_source: Name of the analyzer.

        Returns:
            Combined EvidenceCollection with all evidence.
        """
        combined = EvidenceCollection(
            page_url=page_url,
            analyzer_source=analyzer_source,
        )

        collectors = [
            EvidenceCollector.collect_meta,
            EvidenceCollector.collect_headings,
            EvidenceCollector.collect_links,
            EvidenceCollector.collect_images,
            EvidenceCollector.collect_schema,
            EvidenceCollector.collect_navigation,
            EvidenceCollector.collect_buttons,
            EvidenceCollector.collect_forms,
            EvidenceCollector.collect_text_content,
            EvidenceCollector.collect_policies,
        ]

        for collector in collectors:
            evidence = collector(soup, page_url, analyzer_source)
            combined.evidences.extend(evidence.evidences)

        return combined
