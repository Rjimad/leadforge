"""Add tenant_id column to all models.

Revision ID: 002_add_tenant_id
Revises: 001_add_leads_table
Create Date: 2026-07-29
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = "002_add_tenant_id"
down_revision: Union[str, None] = "001_add_leads_table"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Add tenant_id column to all models."""
    # Add tenant_id to stores
    op.add_column("stores", sa.Column("tenant_id", sa.String(100), nullable=False, server_default="default"))
    op.create_index("ix_stores_tenant_id", "stores", ["tenant_id"])

    # Add tenant_id to leads
    op.add_column("leads", sa.Column("tenant_id", sa.String(100), nullable=False, server_default="default"))
    op.create_index("ix_leads_tenant_id", "leads", ["tenant_id"])

    # Add tenant_id to issues
    op.add_column("issues", sa.Column("tenant_id", sa.String(100), nullable=False, server_default="default"))
    op.create_index("ix_issues_tenant_id", "issues", ["tenant_id"])

    # Add tenant_id to pages
    op.add_column("pages", sa.Column("tenant_id", sa.String(100), nullable=False, server_default="default"))
    op.create_index("ix_pages_tenant_id", "pages", ["tenant_id"])

    # Add tenant_id to logs
    op.add_column("logs", sa.Column("tenant_id", sa.String(100), nullable=False, server_default="default"))
    op.create_index("ix_logs_tenant_id", "logs", ["tenant_id"])

    # Add tenant_id to reports
    op.add_column("reports", sa.Column("tenant_id", sa.String(100), nullable=False, server_default="default"))
    op.create_index("ix_reports_tenant_id", "reports", ["tenant_id"])

    # Add tenant_id to emails
    op.add_column("emails", sa.Column("tenant_id", sa.String(100), nullable=False, server_default="default"))
    op.create_index("ix_emails_tenant_id", "emails", ["tenant_id"])


def downgrade() -> None:
    """Remove tenant_id column from all models."""
    op.drop_index("ix_emails_tenant_id", table_name="emails")
    op.drop_column("emails", "tenant_id")

    op.drop_index("ix_reports_tenant_id", table_name="reports")
    op.drop_column("reports", "tenant_id")

    op.drop_index("ix_logs_tenant_id", table_name="logs")
    op.drop_column("logs", "tenant_id")

    op.drop_index("ix_pages_tenant_id", table_name="pages")
    op.drop_column("pages", "tenant_id")

    op.drop_index("ix_issues_tenant_id", table_name="issues")
    op.drop_column("issues", "tenant_id")

    op.drop_index("ix_leads_tenant_id", table_name="leads")
    op.drop_column("leads", "tenant_id")

    op.drop_index("ix_stores_tenant_id", table_name="stores")
    op.drop_column("stores", "tenant_id")
