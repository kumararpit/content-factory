import enum
import uuid
from datetime import datetime

from sqlalchemy import (
    Column,
    DateTime,
    Enum,
    ForeignKey,
    Integer,
    String,
    Text,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()


class JobStatus(str, enum.Enum):
    QUEUED_FOR_GENERATION = "QUEUED_FOR_GENERATION"
    GENERATING = "GENERATING"
    PENDING_REVIEW = "PENDING_REVIEW"
    REJECTED = "REJECTED"
    RE_GENERATING = "RE_GENERATING"
    QUEUED_FOR_PUBLISHING = "QUEUED_FOR_PUBLISHING"
    PUBLISHING = "PUBLISHING"
    PUBLISHED = "PUBLISHED"
    FAILED = "FAILED"


class Job(Base):
    __tablename__ = "jobs"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        nullable=False,
    )
    status = Column(
        Enum(JobStatus, name="jobstatus"),
        nullable=False,
        default=JobStatus.QUEUED_FOR_GENERATION,
        index=True,
    )
    # Optimistic locking column
    version = Column(Integer, nullable=False, default=1, server_default="1")

    topic = Column(String(512), nullable=True)
    error_message = Column(Text, nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    updated_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )

    content_versions = relationship(
        "ContentVersion", back_populates="job", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<Job id={self.id} status={self.status} version={self.version}>"


class ContentVersion(Base):
    __tablename__ = "content_versions"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        nullable=False,
    )
    job_id = Column(
        UUID(as_uuid=True),
        ForeignKey("jobs.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    # Version number within a single job (1, 2, 3, … for re-generations)
    version_number = Column(Integer, nullable=False, default=1)

    # The full content payload stored as native PostgreSQL JSONB
    script_payload = Column(JSONB, nullable=False)

    reviewer_notes = Column(Text, nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    job = relationship("Job", back_populates="content_versions")

    def __repr__(self) -> str:
        return (
            f"<ContentVersion id={self.id} job_id={self.job_id}"
            f" version_number={self.version_number}>"
        )
