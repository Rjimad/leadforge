"""Analyzer registry for LeadForge AI.

Manages registration and execution of analyzers.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy.orm import Session

from analyzers.base import BaseAnalyzer
from analyzers.seo import SEOAnalyzer
from analyzers.technical import TechnicalAnalyzer
from analyzers.product import ProductAnalyzer
from analyzers.collection import CollectionAnalyzer
from analyzers.homepage import HomepageAnalyzer
from analyzers.content import ContentAnalyzer
from analyzers.trust import TrustAnalyzer
from analyzers.accessibility import AccessibilityAnalyzer
from analyzers.performance import PerformanceAnalyzer
from database.models.store import Store
from database.models.page import Page
from models.normalized_page import NormalizedPage
from utils.logging_config import get_logger

if TYPE_CHECKING:
    from analyzers.base import Issue

logger = get_logger(__name__)


class AnalyzerRegistry:
    """Registry for all analyzers."""

    _analyzers: dict[str, type[BaseAnalyzer]] = {}

    @classmethod
    def register(cls, analyzer_class: type[BaseAnalyzer]) -> None:
        """Register an analyzer.

        Args:
            analyzer_class: Analyzer class to register.

        Raises:
            ValueError: If a category is already registered.
        """
        if analyzer_class.category in cls._analyzers:
            raise ValueError(
                f"Analyzer category '{analyzer_class.category}' is already registered"
            )
        cls._analyzers[analyzer_class.category] = analyzer_class
        logger.debug(f"Registered analyzer: {analyzer_class.category}")

    @classmethod
    def get_analyzer(cls, category: str) -> type[BaseAnalyzer] | None:
        """Get analyzer by category.

        Args:
            category: Analyzer category.

        Returns:
            Analyzer class or None.
        """
        return cls._analyzers.get(category)

    @classmethod
    def get_all_analyzers(cls) -> list[type[BaseAnalyzer]]:
        """Get all registered analyzers.

        Returns:
            List of analyzer classes.
        """
        return list(cls._analyzers.values())

    @classmethod
    async def analyze_page(
        cls, db: Session, store: Store, page: Page
    ) -> list[Issue]:
        """Run all applicable analyzers on a page (legacy method).

        Args:
            db: Database session.
            store: Store model.
            page: Page model.

        Returns:
            List of all issues found.
        """
        # Convert to NormalizedPage for consistency
        normalized_page = NormalizedPage.from_db_page(page, str(store.id))
        return await cls.analyze_normalized_page(db, store, normalized_page)

    @classmethod
    async def analyze_normalized_page(
        cls, db: Session, store: Store, page: NormalizedPage
    ) -> list[Issue]:
        """Run all applicable analyzers on a normalized page.

        Args:
            db: Database session.
            store: Store model.
            page: Normalized page model.

        Returns:
            List of all issues found.
        """
        all_issues: list[Issue] = []

        for analyzer_class in cls.get_all_analyzers():
            try:
                analyzer = analyzer_class()
                issues = await analyzer.analyze(db, store, page)
                all_issues.extend(issues)
                logger.debug(
                    f"Analyzer {analyzer_class.category} found {len(issues)} issues "
                    f"for page {page.url}"
                )
            except Exception as e:
                logger.error(
                    f"Analyzer {analyzer_class.category} failed for page {page.url}: {e}"
                )

        return all_issues


# Register all analyzers
AnalyzerRegistry.register(SEOAnalyzer)
AnalyzerRegistry.register(TechnicalAnalyzer)
AnalyzerRegistry.register(ProductAnalyzer)
AnalyzerRegistry.register(CollectionAnalyzer)
AnalyzerRegistry.register(HomepageAnalyzer)
AnalyzerRegistry.register(ContentAnalyzer)
AnalyzerRegistry.register(TrustAnalyzer)
AnalyzerRegistry.register(AccessibilityAnalyzer)
AnalyzerRegistry.register(PerformanceAnalyzer)

# Register Shopify-specific analyzers
from shopify.analyzers.registry import register_shopify_analyzers

register_shopify_analyzers()
