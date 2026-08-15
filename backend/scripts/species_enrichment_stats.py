from __future__ import annotations

import json

from sqlalchemy import func, or_

from app.database import SessionLocal
from app.models.species import Species


def main() -> int:
    db = SessionLocal()
    try:
        missing_any = or_(
            Species.wikipedia_summary.is_(None),
            Species.wikipedia_summary_zh.is_(None),
            Species.geographic_range.is_(None),
            Species.diet.is_(None),
            Species.behavior.is_(None),
            Species.lifespan.is_(None),
            Species.latitude.is_(None),
            Species.longitude.is_(None),
        )
        result = {
            "species_total": db.query(func.count(Species.id)).scalar(),
            "missing_wikipedia_summary": db.query(func.count(Species.id))
            .filter(Species.wikipedia_summary.is_(None))
            .scalar(),
            "missing_wikipedia_summary_zh": db.query(func.count(Species.id))
            .filter(Species.wikipedia_summary_zh.is_(None))
            .scalar(),
            "missing_geographic_range": db.query(func.count(Species.id))
            .filter(Species.geographic_range.is_(None))
            .scalar(),
            "missing_diet": db.query(func.count(Species.id))
            .filter(Species.diet.is_(None))
            .scalar(),
            "missing_behavior": db.query(func.count(Species.id))
            .filter(Species.behavior.is_(None))
            .scalar(),
            "missing_lifespan": db.query(func.count(Species.id))
            .filter(Species.lifespan.is_(None))
            .scalar(),
            "missing_coordinates": db.query(func.count(Species.id))
            .filter(or_(Species.latitude.is_(None), Species.longitude.is_(None)))
            .scalar(),
            "missing_any_key_field": db.query(func.count(Species.id))
            .filter(missing_any)
            .scalar(),
        }
        print(json.dumps(result, ensure_ascii=False, sort_keys=True))
        return 0
    finally:
        db.close()


if __name__ == "__main__":
    raise SystemExit(main())
