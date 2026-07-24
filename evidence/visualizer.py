"""Evidence visualizer for LeadForge AI.

Provides interfaces for future screenshot and vision-based evidence support.
Currently implements interfaces only - no actual screenshot analysis.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any

from evidence.models import Evidence, EvidenceCollection, EvidenceStrength


@dataclass
class ScreenshotEvidence:
    """Represents screenshot evidence for a finding.

    This is a placeholder for future screenshot support.
    Screenshots can later become evidence without changing report generation.
    """

    url: str
    selector: str | None = None
    viewport: str | None = None
    timestamp: str | None = None
    description: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_evidence(self) -> Evidence:
        """Convert to Evidence object.

        Returns:
            Evidence object representing this screenshot.
        """
        return Evidence(
            evidence_type="screenshot",
            description=self.description or f"Screenshot of {self.url}",
            strength=EvidenceStrength.DEFINITIVE,
            selector=self.selector,
            value=self.url,
            screenshot_path=self.url,
            raw_data={
                "viewport": self.viewport,
                "timestamp": self.timestamp,
                "metadata": self.metadata,
            },
        )


class EvidenceVisualizer(ABC):
    """Abstract base class for evidence visualization.

    Provides interfaces for future screenshot support.
    Implementations can be added later without changing existing analyzers.
    """

    @abstractmethod
    async def capture_element(
        self,
        url: str,
        selector: str,
        viewport: str = "1920x1080",
    ) -> ScreenshotEvidence | None:
        """Capture a screenshot of a specific element.

        Args:
            url: Page URL.
            selector: CSS selector for the element.
            viewport: Viewport size (e.g., "1920x1080").

        Returns:
            ScreenshotEvidence or None if capture failed.
        """
        pass

    @abstractmethod
    async def capture_page(
        self,
        url: str,
        viewport: str = "1920x1080",
    ) -> ScreenshotEvidence | None:
        """Capture a screenshot of an entire page.

        Args:
            url: Page URL.
            viewport: Viewport size (e.g., "1920x1080").

        Returns:
            ScreenshotEvidence or None if capture failed.
        """
        pass

    @abstractmethod
    async def capture_full_page(
        self,
        url: str,
    ) -> ScreenshotEvidence | None:
        """Capture a full-page screenshot (scrolling).

        Args:
            url: Page URL.

        Returns:
            ScreenshotEvidence or None if capture failed.
        """
        pass

    @abstractmethod
    def add_screenshot_to_evidence(
        self,
        evidence_collection: EvidenceCollection,
        screenshot: ScreenshotEvidence,
    ) -> None:
        """Add screenshot evidence to an evidence collection.

        Args:
            evidence_collection: Collection to add screenshot to.
            screenshot: Screenshot evidence to add.
        """
        pass


class NoOpVisualizer(EvidenceVisualizer):
    """No-op visualizer for when screenshots are not available.

    This is the default visualizer that does nothing.
    """

    async def capture_element(
        self,
        url: str,
        selector: str,
        viewport: str = "1920x1080",
    ) -> ScreenshotEvidence | None:
        """No-op implementation."""
        return None

    async def capture_page(
        self,
        url: str,
        viewport: str = "1920x1080",
    ) -> ScreenshotEvidence | None:
        """No-op implementation."""
        return None

    async def capture_full_page(
        self,
        url: str,
    ) -> ScreenshotEvidence | None:
        """No-op implementation."""
        return None

    def add_screenshot_to_evidence(
        self,
        evidence_collection: EvidenceCollection,
        screenshot: ScreenshotEvidence,
    ) -> None:
        """No-op implementation."""
        pass


class MockVisualizer(EvidenceVisualizer):
    """Mock visualizer for testing.

    Returns fake screenshot evidence for testing purposes.
    """

    def __init__(self, base_url: str = "file:///tmp/screenshots/") -> None:
        """Initialize mock visualizer.

        Args:
            base_url: Base URL for mock screenshots.
        """
        self.base_url = base_url
        self.capture_count = 0

    async def capture_element(
        self,
        url: str,
        selector: str,
        viewport: str = "1920x1080",
    ) -> ScreenshotEvidence | None:
        """Return mock screenshot evidence."""
        self.capture_count += 1
        return ScreenshotEvidence(
            url=f"{self.base_url}element_{self.capture_count}.png",
            selector=selector,
            viewport=viewport,
            timestamp="2026-07-23T00:00:00Z",
            description=f"Mock screenshot of {selector} on {url}",
        )

    async def capture_page(
        self,
        url: str,
        viewport: str = "1920x1080",
    ) -> ScreenshotEvidence | None:
        """Return mock screenshot evidence."""
        self.capture_count += 1
        return ScreenshotEvidence(
            url=f"{self.base_url}page_{self.capture_count}.png",
            viewport=viewport,
            timestamp="2026-07-23T00:00:00Z",
            description=f"Mock screenshot of {url}",
        )

    async def capture_full_page(
        self,
        url: str,
    ) -> ScreenshotEvidence | None:
        """Return mock screenshot evidence."""
        self.capture_count += 1
        return ScreenshotEvidence(
            url=f"{self.base_url}full_{self.capture_count}.png",
            timestamp="2026-07-23T00:00:00Z",
            description=f"Mock full-page screenshot of {url}",
        )

    def add_screenshot_to_evidence(
        self,
        evidence_collection: EvidenceCollection,
        screenshot: ScreenshotEvidence,
    ) -> None:
        """Add screenshot evidence to collection."""
        evidence_collection.add_evidence(screenshot.to_evidence())
