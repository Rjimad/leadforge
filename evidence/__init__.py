"""Evidence Intelligence Engine for LeadForge AI.

This package provides structured evidence collection, validation, matching,
and report building for all analyzers.

Every issue in the system must contain verifiable evidence.
No issue may exist without evidence.
"""

from evidence.collector import EvidenceCollector
from evidence.extractor import EvidenceExtractor
from evidence.matcher import EvidenceMatcher, MergedIssue
from evidence.models import (
    Evidence,
    EvidenceCollection,
    EvidenceStrength,
    EvidenceType,
)
from evidence.report_builder import EvidenceReportBuilder
from evidence.validate import EvidenceValidator, ValidationResult
from evidence.visualizer import EvidenceVisualizer, ScreenshotEvidence

__all__ = [
    "Evidence",
    "EvidenceCollection",
    "EvidenceStrength",
    "EvidenceType",
    "EvidenceCollector",
    "EvidenceExtractor",
    "EvidenceValidator",
    "ValidationResult",
    "EvidenceMatcher",
    "MergedIssue",
    "EvidenceVisualizer",
    "ScreenshotEvidence",
    "EvidenceReportBuilder",
]
