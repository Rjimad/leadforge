"""Lead Discovery Engine for LeadForge AI.

Automatically discovers high-quality Shopify stores worth auditing.
"""

from __future__ import annotations

from discovery.engine import DiscoveryEngine
from discovery.lead_scorer import LeadScorer, PriorityScore
from discovery.shopify_detector import ShopifyDetector, DetectionResult
from discovery.models import Lead, LeadStatus

__all__ = [
    "DiscoveryEngine",
    "LeadScorer",
    "PriorityScore",
    "ShopifyDetector",
    "DetectionResult",
    "Lead",
    "LeadStatus",
]
