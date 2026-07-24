"""Scoring package for LeadForge AI."""


def __getattr__(name: str):
    """Lazy imports to avoid circular dependencies."""
    if name == "ScoringEngine":
        from scoring.engine import ScoringEngine
        return ScoringEngine
    if name == "ScoredIssue":
        from scoring.models import ScoredIssue
        return ScoredIssue
    raise AttributeError(f"module 'scoring' has no attribute {name}")


__all__ = ["ScoringEngine", "ScoredIssue"]
