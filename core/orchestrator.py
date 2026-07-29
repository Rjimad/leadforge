"""Analysis orchestrator for LeadForge AI.

Coordinates the full analysis pipeline: crawl -> classify -> analyze -> score -> report.
"""

from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy.orm import Session

from config import settings
from core.crawler import CrawlResult, CrawlerInterface, CrawledPage, FirecrawlCrawler
from core.classifier import PageClassifier
from database.models.store import Store
from database.models.page import Page
from models.normalized_page import NormalizedPage
from scoring.engine import ScoringEngine
from utils.logging_config import get_logger
from utils.sampling import SmartSampler, SamplingConfig, SamplingStrategy

if TYPE_CHECKING:
    from analyzers.base import BaseAnalyzer

logger = get_logger(__name__)


class AnalysisOrchestrator:
    """Orchestrates the complete analysis pipeline."""

    def __init__(
        self,
        crawler: CrawlerInterface | None = None,
        classifier: PageClassifier | None = None,
        scoring_engine: ScoringEngine | None = None,
        use_sampling: bool = True,
        sampling_strategy: SamplingStrategy = SamplingStrategy.REPRESENTATIVE,
    ) -> None:
        """Initialize orchestrator.

        Args:
            crawler: Crawler implementation.
            classifier: Page classifier.
            scoring_engine: Scoring engine.
            use_sampling: Whether to use smart sampling for large stores.
            sampling_strategy: Sampling strategy to use.
        """
        self.crawler = crawler or FirecrawlCrawler()
        self.classifier = classifier or PageClassifier()
        self.scoring_engine = scoring_engine or ScoringEngine()
        self.use_sampling = use_sampling
        self.sampler = SmartSampler(
            config=SamplingConfig(strategy=sampling_strategy)
        ) if use_sampling else None

    async def analyze_store(self, db: Session, store_url: str) -> Store | None:
        """Run complete analysis on a store.

        Args:
            db: Database session.
            store_url: Store URL to analyze.

        Returns:
            Store model with analysis results.
        """
        from uuid import uuid4

        logger.info(f"Starting analysis for store: {store_url}")

        # Create or get store record
        store = self._get_or_create_store(db, store_url)
        store.crawl_status = "in_progress"
        db.commit()

        try:
            # Step 1: Crawl
            crawl_result = await self.crawler.crawl(store_url, store.id)
            store.crawl_status = crawl_result.status.value
            store.pages_crawled = crawl_result.pages_crawled
            store.total_pages = crawl_result.total_pages
            store.last_crawled_at = datetime.now()

            if crawl_result.status.value != "completed":
                store.crawl_status = "failed"
                db.commit()
                logger.error(f"Crawl failed for {store_url}: {crawl_result.error_message}")
                return store

            # Step 2: Classify and store pages
            self._store_pages(db, store, crawl_result.pages)

            # Step 3: Analyze pages
            store.analysis_status = "in_progress"
            db.commit()

            issues = await self._analyze_pages(db, store)

            # Step 4: Score issues
            self._score_issues(db, issues)

            # Step 5: Calculate store scores
            self._calculate_store_scores(db, store)

            store.analysis_status = "completed"
            store.last_analyzed_at = datetime.now()
            db.commit()

            logger.info(f"Analysis completed for store: {store_url}")

        except Exception as e:
            logger.error(f"Analysis failed for {store_url}: {e}")
            store.crawl_status = "failed"
            store.analysis_status = "failed"
            db.commit()

        return store

    def _get_or_create_store(self, db: Session, store_url: str) -> Store:
        """Get existing store or create new one.

        Args:
            db: Database session.
            store_url: Store URL.

        Returns:
            Store model.
        """
        from urllib.parse import urlparse

        # Check if store exists
        store = db.query(Store).filter(Store.url == store_url).first()

        if not store:
            parsed = urlparse(store_url)
            domain = parsed.netloc or parsed.path

            store = Store(
                url=store_url,
                domain=domain,
                platform="shopify",
            )
            db.add(store)
            db.commit()
            db.refresh(store)

        return store

    def _store_pages(self, db: Session, store: Store, pages: list[CrawledPage]) -> None:
        """Store crawled pages in database.

        Args:
            db: Database session.
            store: Store model.
            pages: List of crawled pages.
        """
        # Apply smart sampling if enabled
        if self.use_sampling and self.sampler and len(pages) > self.sampler.config.max_pages:
            pages = self.sampler.sample_pages(pages)
            stats = self.sampler.get_sampling_stats(len(pages), len(pages))
            logger.info(f"Smart sampling applied: {stats['sampled_pages']}/{stats['total_pages']} pages selected")

        for crawled_page in pages:
            # Classify page
            page_type = self.classifier.classify(crawled_page)

            # Create page record
            page = Page(
                store_id=store.id,
                url=crawled_page.url,
                normalized_url=crawled_page.normalized_url,
                title=crawled_page.title,
                meta_description=crawled_page.meta_description,
                canonical_url=crawled_page.canonical_url,
                html=crawled_page.html,
                markdown=crawled_page.markdown,
                text_content=crawled_page.text_content,
                word_count=crawled_page.word_count,
                page_type=page_type.value,
                is_homepage=crawled_page.is_homepage,
                status_code=crawled_page.status_code,
                content_type=crawled_page.content_type,
                redirect_url=crawled_page.redirect_url,
                is_redirect=crawled_page.is_redirect,
                redirect_chain=crawled_page.redirect_chain,
                images=crawled_page.images,
                image_count=len(crawled_page.images) if crawled_page.images else 0,
                internal_links=crawled_page.internal_links,
                external_links=crawled_page.external_links,
                internal_link_count=len(crawled_page.internal_links) if crawled_page.internal_links else 0,
                external_link_count=len(crawled_page.external_links) if crawled_page.external_links else 0,
                h1_tags=crawled_page.h1_tags,
                h2_tags=crawled_page.h2_tags,
                h3_tags=crawled_page.h3_tags,
                has_json_ld=crawled_page.has_json_ld,
                json_ld_types=crawled_page.json_ld_types,
                og_title=crawled_page.og_title,
                og_description=crawled_page.og_description,
                og_image=crawled_page.og_image,
                twitter_title=crawled_page.twitter_title,
                twitter_description=crawled_page.twitter_description,
                twitter_image=crawled_page.twitter_image,
                raw_metadata=crawled_page.raw_metadata,
            )
            db.add(page)

        db.commit()
        logger.info(f"Stored {len(pages)} pages for store {store.id}")

    async def _analyze_pages(self, db: Session, store: Store) -> list:
        """Analyze all pages for a store.

        Args:
            db: Database session.
            store: Store model.

        Returns:
            List of all issues found.
        """
        from analyzers.registry import AnalyzerRegistry

        pages = db.query(Page).filter(Page.store_id == store.id).all()
        all_issues = []

        for page in pages:
            # Convert to NormalizedPage for analyzer consumption
            normalized_page = NormalizedPage.from_db_page(page, str(store.id))

            # Analyze using NormalizedPage
            page_issues = await AnalyzerRegistry.analyze_normalized_page(db, store, normalized_page)
            all_issues.extend(page_issues)
            page.issues_count = len(page_issues)
            page.analysis_completed = True
            page.analyzed_at = datetime.now()

        db.commit()
        logger.info(f"Found {len(all_issues)} issues for store {store.id}")
        return all_issues

    def _score_issues(self, db: Session, issues: list) -> None:
        """Score all issues.

        Args:
            db: Database session.
            issues: List of issues to score.
        """
        for issue in issues:
            scored_issue = self.scoring_engine.calculate_opportunity_score(issue)
            issue.opportunity_score = scored_issue.opportunity_score
            issue.confidence = scored_issue.confidence
            issue.business_impact = scored_issue.business_impact

        db.commit()

    def _calculate_store_scores(self, db: Session, store: Store) -> None:
        """Calculate aggregate store scores.

        Args:
            db: Database session.
            store: Store model.
        """
        from sqlalchemy import func
        from database.models.issue import Issue

        # Get all issues for the store
        issues = db.query(Issue).filter(Issue.store_id == store.id).all()

        if not issues:
            return

        # Calculate category scores
        seo_issues = [i for i in issues if i.category == "seo"]
        technical_issues = [i for i in issues if i.category == "technical"]
        performance_issues = [i for i in issues if i.category == "performance"]
        accessibility_issues = [i for i in issues if i.category == "accessibility"]

        store.seo_score = self._calculate_category_score(seo_issues)
        store.technical_score = self._calculate_category_score(technical_issues)
        store.performance_score = self._calculate_category_score(performance_issues)
        store.accessibility_score = self._calculate_category_score(accessibility_issues)

        # Calculate overall score
        scores = [
            store.seo_score,
            store.technical_score,
            store.performance_score,
            store.accessibility_score,
        ]
        valid_scores = [s for s in scores if s is not None]
        store.overall_score = sum(valid_scores) / len(valid_scores) if valid_scores else None

    def _calculate_category_score(self, issues: list) -> float | None:
        """Calculate score for a category based on issues.

        Args:
            issues: List of issues in the category.

        Returns:
            Score from 0-100, or None if no issues.
        """
        if not issues:
            return None

        # Higher opportunity score = more problems = lower score
        avg_opportunity = sum(i.opportunity_score for i in issues) / len(issues)
        score = max(0, 100 - avg_opportunity)

        return round(score, 2)
