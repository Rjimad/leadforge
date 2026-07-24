"""Add leads table for discovery engine.

Revision ID: 001_add_leads_table
Revises:
Create Date: 2024-07-23
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import sqlite

# revision identifiers, used by Alembic.
revision: str = "001_add_leads_table"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Create leads table."""
    op.create_table(
        "leads",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("domain", sa.String(255), nullable=False, unique=True),
        sa.Column("url", sa.String(512), nullable=False),
        sa.Column("shopify_confidence", sa.Float(), nullable=False, default=0.0),
        sa.Column("priority_score", sa.Float(), nullable=False, default=0.0),
        sa.Column("country", sa.String(2), nullable=True),
        sa.Column("language", sa.String(10), nullable=True),
        sa.Column("niche", sa.String(100), nullable=True),
        sa.Column("contact_email", sa.String(255), nullable=True),
        sa.Column("status", sa.String(20), nullable=False, default="new"),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
    )
    op.create_index("ix_leads_domain", "leads", ["domain"], unique=True)
    op.create_index("ix_leads_status", "leads", ["status"])
    op.create_index("ix_leads_priority_score", "leads", ["priority_score"])


def downgrade() -> None:
    """Drop leads table."""
    op.drop_index("ix_leads_priority_score", table_name="leads")
    op.drop_index("ix_leads_status", table_name="leads")
    op.drop_index("ix_leads_domain", table_name="leads")
    op.drop_table("leads")
