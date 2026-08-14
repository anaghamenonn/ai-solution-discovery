from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import DateTime, ForeignKey, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.core.ids import new_id


class Analysis(Base):
    """Stored AI business-discovery analysis for a project.

    The structured lists (pain points, requirements, etc.) are stored as
    JSON matching the ``BusinessAnalysis`` Pydantic schema. A POC does not
    need a fully normalized relational model for every nested list item;
    JSON keeps writes atomic and the schema is already validated by
    Pydantic before it ever reaches this table.
    """

    __tablename__ = "analyses"

    id: Mapped[str] = mapped_column(String(32), primary_key=True, default=new_id)
    project_id: Mapped[str] = mapped_column(
        String(32), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, unique=True
    )
    business_goal: Mapped[str] = mapped_column(Text, nullable=False)
    data: Mapped[dict] = mapped_column(JSON, nullable=False)
    ai_model: Mapped[str | None] = mapped_column(String(100), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )

    project = relationship("Project", back_populates="analysis")
