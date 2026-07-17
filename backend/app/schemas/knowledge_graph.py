from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime


class KGNodeResponse(BaseModel):
    id: str
    species_id: Optional[str] = None
    node_type: str
    label: str
    properties: Optional[Dict[str, Any]] = None
    created_at: datetime

    class Config:
        from_attributes = True


class KGEdgeResponse(BaseModel):
    id: str
    source_id: str
    target_id: str
    edge_type: str
    weight: float = 1.0
    properties: Optional[Dict[str, Any]] = None
    created_at: datetime

    class Config:
        from_attributes = True


class KGGraphResponse(BaseModel):
    nodes: List[KGNodeResponse]
    edges: List[KGEdgeResponse]


class KGSubgraphResponse(BaseModel):
    center_species: str
    nodes: List[KGNodeResponse]
    edges: List[KGEdgeResponse]


class TaxonomyNode(BaseModel):
    name: str
    node_type: str
    children: List["TaxonomyNode"] = []


TaxonomyNode.model_rebuild()
