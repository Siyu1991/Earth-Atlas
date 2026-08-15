from datetime import datetime, timezone

from sqlalchemy import BigInteger, Column, DateTime, Integer, String, Text, UniqueConstraint
from sqlalchemy.dialects.mysql import JSON

from app.database import Base


def utc_now_naive() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


class SpeciesEnrichmentStaging(Base):
    __tablename__ = "species_enrichment_staging"
    __table_args__ = (
        UniqueConstraint(
            "species_id",
            "wikipedia_revision_id",
            name="uq_species_enrichment_species_revision",
        ),
        {
            "comment": "Wikipedia enrichment staging and audit records",
            "mysql_engine": "InnoDB",
        },
    )

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    species_id = Column(String(36), nullable=False, index=True)
    scientific_name = Column(String(191), nullable=False)
    wikipedia_page_id = Column(BigInteger, nullable=False)
    wikipedia_revision_id = Column(BigInteger, nullable=False)
    wikipedia_page_title = Column(String(255), nullable=False)
    wikipedia_url = Column(String(500), nullable=False)
    payload = Column(JSON, nullable=False)
    validation_score = Column(Integer, nullable=False)
    validation_issues = Column(JSON, nullable=True)
    status = Column(String(20), nullable=False, default="pending", index=True)
    error_message = Column(Text, nullable=True)
    fetched_at = Column(DateTime, nullable=False, default=utc_now_naive)
    reviewed_at = Column(DateTime, nullable=True)
    imported_at = Column(DateTime, nullable=True)
