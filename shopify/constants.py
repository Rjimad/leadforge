"""Shopify-specific constants.

Constants used across Shopify analysis modules.
"""

from __future__ import annotations


# Theme detection
KNOWN_THEMES = [
    "dawn",
    "debut",
    "brooklyn",
    "narrative",
    "venue",
    "simple",
    "boundless",
    "express",
    "pop",
    "supply",
]

OS_2_0_INDICATORS = [
    "theme.css",
    "base.css",
    "@import.*theme.css",
    "section.*index.json",
    "shopify: section",
    "data-section-id",
    "data-section-type",
]

# App detection categories
APP_CATEGORIES = {
    "search": ["Searchspring", "Algolia", "Klevu", "Doofinder"],
    "reviews": ["Judge.me", "Loox", "Yotpo", "Product Reviews", "Trustpilot"],
    "subscription": ["Recharge", "Bold Subscriptions", "Appstle"],
    "wishlist": ["Wishlist Plus", "Wishlist Hero"],
    "analytics": ["Google Analytics", "Facebook Pixel", "Hotjar"],
    "marketing": ["Klaviyo", "Shopify Email"],
    "chat": ["Tidio", "Crisp", "Intercom", "Zendesk Chat"],
    "consent": ["Cookiebot", "OneTrust", "CookieYes"],
    "upsell": ["Bold Upsell", "Honeycomb Upsell"],
}

# Best practices
BEST_PRACTICES = [
    "sticky_add_to_cart",
    "recently_viewed",
    "upsells",
    "product_badges",
    "delivery_info",
    "trust_signals",
    "wishlist",
    "subscription",
    "product_comparison",
    "buying_guides",
    "quick_view",
    "image_zoom",
    "video_support",
    "breadcrumbs",
    "mobile_optimized",
    "accessibility",
    "lazy_loading",
    "infinite_scroll",
    "reviews",
    "social_proof",
]

# SEO thresholds
SEO_THRESHOLDS = {
    "title_min_length": 30,
    "title_max_length": 60,
    "meta_description_min_length": 50,
    "meta_description_max_length": 160,
    "description_min_length": 100,
    "description_max_length": 2000,
}

# Scoring weights
SCORING_WEIGHTS = {
    "seo": 0.25,
    "conversion": 0.25,
    "trust": 0.15,
    "content": 0.10,
    "catalog": 0.10,
    "ux": 0.10,
    "technical": 0.05,
}

# Severity weights for scoring
SEVERITY_WEIGHTS = {
    "critical": {"seo": 20, "conversion": 25, "trust": 30, "content": 15, "catalog": 15, "ux": 20, "technical": 25},
    "high": {"seo": 10, "conversion": 15, "trust": 15, "content": 8, "catalog": 10, "ux": 10, "technical": 12},
    "medium": {"seo": 5, "conversion": 8, "trust": 8, "content": 4, "catalog": 5, "ux": 5, "technical": 6},
    "low": {"seo": 2, "conversion": 3, "trust": 3, "content": 2, "catalog": 2, "ux": 2, "technical": 2},
    "info": {"seo": 1, "conversion": 1, "trust": 1, "content": 1, "catalog": 1, "ux": 1, "technical": 1},
}

# Opportunity types
OPPORTUNITY_TYPES = {
    "bundle": {"priority": "high", "impact": "high", "effort": "medium"},
    "subscription": {"priority": "high", "impact": "high", "effort": "medium"},
    "cross_sell": {"priority": "high", "impact": "high", "effort": "low"},
    "buying_guide": {"priority": "medium", "impact": "medium", "effort": "medium"},
    "faq": {"priority": "medium", "impact": "medium", "effort": "low"},
    "trust": {"priority": "high", "impact": "high", "effort": "low"},
    "collection_optimization": {"priority": "medium", "impact": "medium", "effort": "low"},
    "internal_linking": {"priority": "medium", "impact": "medium", "effort": "medium"},
    "navigation": {"priority": "low", "impact": "low", "effort": "high"},
}
