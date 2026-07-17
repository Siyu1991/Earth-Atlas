from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.api.deps import require_admin
from app.models.relationship import Relationship
from app.models.species import Species
from app.schemas.relationship import RelationshipCreate

router = APIRouter(prefix="/relationships", tags=["Relationships"])


@router.get("")
def list_relationships(db: Session = Depends(get_db)):
    relationships = db.query(Relationship).all()
    result = []
    for r in relationships:
        sa = db.query(Species).filter(Species.id == r.species_a_id).first()
        sb = db.query(Species).filter(Species.id == r.species_b_id).first()
        result.append({
            "id": r.id,
            "species_a_id": r.species_a_id,
            "species_b_id": r.species_b_id,
            "relationship_type": r.relationship_type,
            "description": r.description,
            "evidence_url": r.evidence_url,
            "species_a_name": sa.common_name if sa else None,
            "species_b_name": sb.common_name if sb else None,
            "created_at": r.created_at.isoformat() if r.created_at else None,
        })
    return result


@router.get("/{relationship_id}")
def get_relationship(relationship_id: str, db: Session = Depends(get_db)):
    r = db.query(Relationship).filter(Relationship.id == relationship_id).first()
    if not r:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Relationship not found")
    sa = db.query(Species).filter(Species.id == r.species_a_id).first()
    sb = db.query(Species).filter(Species.id == r.species_b_id).first()
    return {
        "id": r.id,
        "species_a_id": r.species_a_id,
        "species_b_id": r.species_b_id,
        "relationship_type": r.relationship_type,
        "description": r.description,
        "evidence_url": r.evidence_url,
        "species_a_name": sa.common_name if sa else None,
        "species_b_name": sb.common_name if sb else None,
        "created_at": r.created_at.isoformat() if r.created_at else None,
    }


@router.get("/species/{species_id}")
def get_species_relationships(species_id: str, db: Session = Depends(get_db)):
    relationships = db.query(Relationship).filter(
        (Relationship.species_a_id == species_id) | (Relationship.species_b_id == species_id)
    ).all()
    result = []
    for r in relationships:
        other_id = r.species_b_id if r.species_a_id == species_id else r.species_a_id
        other = db.query(Species).filter(Species.id == other_id).first()
        result.append({
            "id": r.id,
            "relationship_type": r.relationship_type,
            "description": r.description,
            "evidence_url": r.evidence_url,
            "other_species_id": other_id,
            "other_species_name": other.common_name if other else None,
            "created_at": r.created_at.isoformat() if r.created_at else None,
        })
    return result


@router.post("", status_code=status.HTTP_201_CREATED)
def create_relationship(data: RelationshipCreate, admin=Depends(require_admin), db: Session = Depends(get_db)):
    sa = db.query(Species).filter(Species.id == data.species_a_id).first()
    sb = db.query(Species).filter(Species.id == data.species_b_id).first()
    if not sa or not sb:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Species not found")

    import uuid
    relationship = Relationship(
        id=str(uuid.uuid4()),
        species_a_id=data.species_a_id,
        species_b_id=data.species_b_id,
        relationship_type=data.relationship_type,
        description=data.description,
        evidence_url=data.evidence_url,
    )
    db.add(relationship)
    db.commit()
    db.refresh(relationship)
    return {
        "id": relationship.id,
        "species_a_id": relationship.species_a_id,
        "species_b_id": relationship.species_b_id,
        "relationship_type": relationship.relationship_type,
        "description": relationship.description,
    }
