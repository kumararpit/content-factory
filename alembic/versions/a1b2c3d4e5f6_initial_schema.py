"""initial_schema

Revision ID: a1b2c3d4e5f6
Revises:
Create Date: 2026-03-23 13:03:31.000000

"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = "a1b2c3d4e5f6"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Create the enum once up front, then reuse it in the table definition
    # without emitting a second CREATE TYPE during op.create_table().
    jobstatus_enum = postgresql.ENUM(
        "QUEUED_FOR_GENERATION",
        "GENERATING",
        "PENDING_REVIEW",
        "REJECTED",
        "RE_GENERATING",
        "QUEUED_FOR_PUBLISHING",
        "PUBLISHING",
        "PUBLISHED",
        "FAILED",
        name="jobstatus",
        create_type=False,
    )

    # Create the JobStatus enum type in Postgres if it doesn't already exist
    conn = op.get_bind()
    has_type = conn.execute(
        sa.text("SELECT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'jobstatus')")
    ).scalar()
    
    if not has_type:
        jobstatus_enum.create(conn)

    # --- jobs table ---
    op.create_table(
        "jobs",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            nullable=False,
        ),
        sa.Column(
            "status",
            jobstatus_enum,
            nullable=False,
        ),
        sa.Column(
            "version",
            sa.Integer(),
            server_default="1",
            nullable=False,
        ),
        sa.Column("topic", sa.String(length=512), nullable=True),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_jobs_status"), "jobs", ["status"], unique=False)

    # --- content_versions table ---
    op.create_table(
        "content_versions",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            nullable=False,
        ),
        sa.Column(
            "job_id",
            postgresql.UUID(as_uuid=True),
            nullable=False,
        ),
        sa.Column("version_number", sa.Integer(), nullable=False),
        sa.Column("script_payload", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("reviewer_notes", sa.Text(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["job_id"],
            ["jobs.id"],
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        op.f("ix_content_versions_job_id"),
        "content_versions",
        ["job_id"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index(op.f("ix_content_versions_job_id"), table_name="content_versions")
    op.drop_table("content_versions")
    op.drop_index(op.f("ix_jobs_status"), table_name="jobs")
    op.drop_table("jobs")

    # Drop the enum type
    jobstatus_enum = postgresql.ENUM(name="jobstatus")
    jobstatus_enum.drop(op.get_bind(), checkfirst=True)
