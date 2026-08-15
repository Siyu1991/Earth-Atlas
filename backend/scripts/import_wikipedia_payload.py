from __future__ import annotations

import argparse
import json
from datetime import datetime
from pathlib import Path

from sqlalchemy import select

from app.database import SessionLocal
from app.models.species import Species
from scripts.enrich_species_from_wikipedia import WikipediaPage, enrich_species


def parse_datetime(value: str | None) -> datetime | None:
    if not value:
        return None
    return datetime.fromisoformat(value.replace("Z", "+00:00")).replace(tzinfo=None)


def main() -> int:
    parser = argparse.ArgumentParser(description="Import browser-fetched Wikipedia data")
    parser.add_argument("payload", type=Path)
    parser.add_argument("--overwrite-habitat", action="store_true")
    parser.add_argument("--overwrite-description", action="store_true")
    args = parser.parse_args()

    payload = json.loads(args.payload.read_text(encoding="utf-8"))
    items = payload if isinstance(payload, list) else [payload]
    db = SessionLocal()
    updated = 0
    try:
        for item in items:
            scientific_name = item["scientificName"]
            species = db.scalar(
                select(Species).where(Species.scientific_name == scientific_name)
            )
            if species is None:
                raise ValueError(f"Species not found: {scientific_name}")
            extract_parts = [item.get("summary", "").strip()]
            for section in item.get("sections") or []:
                extract_parts.append(
                    f'== {section["title"]} ==\n{section["text"].strip()}'
                )
            page = WikipediaPage(
                page_id=item.get("pageId"),
                title=item["pageTitle"],
                url=item["url"],
                revision_id=item.get("revisionId"),
                revision_timestamp=parse_datetime(item.get("sourceUpdatedAt")),
                extract="\n\n".join(part for part in extract_parts if part),
                zh_title=None,
            )
            enrich_species(
                species,
                page,
                item.get("zhSummary"),
                args.overwrite_habitat,
                args.overwrite_description,
            )
            updated += 1
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()
    print(f"imported Wikipedia payloads: {updated}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
