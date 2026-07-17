from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.services import knowledge_graph_service

router = APIRouter(prefix="/knowledge-graph", tags=["Knowledge Graph"])


@router.get("")
def get_full_graph(db: Session = Depends(get_db)):
    return knowledge_graph_service.get_full_graph(db)


@router.get("/species/{species_id}")
def get_species_subgraph(species_id: str, db: Session = Depends(get_db)):
    result = knowledge_graph_service.get_species_subgraph(db, species_id)
    if not result:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No graph data for this species")
    return result


@router.get("/taxonomy")
def get_taxonomy_tree(db: Session = Depends(get_db)):
    return knowledge_graph_service.get_taxonomy_tree(db)
