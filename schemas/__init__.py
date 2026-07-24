"""Schemas package for LeadForge AI."""

from schemas.store import StoreCreateSchema, StoreUpdateSchema, StoreResponseSchema
from schemas.page import PageCreateSchema, PageUpdateSchema, PageResponseSchema
from schemas.issue import IssueCreateSchema, IssueUpdateSchema, IssueResponseSchema
from schemas.report import ReportCreateSchema, ReportUpdateSchema, ReportResponseSchema
from schemas.email import EmailCreateSchema, EmailUpdateSchema, EmailResponseSchema

__all__ = [
    "StoreCreateSchema",
    "StoreUpdateSchema",
    "StoreResponseSchema",
    "PageCreateSchema",
    "PageUpdateSchema",
    "PageResponseSchema",
    "IssueCreateSchema",
    "IssueUpdateSchema",
    "IssueResponseSchema",
    "ReportCreateSchema",
    "ReportUpdateSchema",
    "ReportResponseSchema",
    "EmailCreateSchema",
    "EmailUpdateSchema",
    "EmailResponseSchema",
]
