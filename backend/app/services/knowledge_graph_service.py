from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models.knowledge_graph import KnowledgeGraphNode, KnowledgeGraphEdge
from app.models.species import Species


def get_full_graph(db: Session) -> Dict[str, Any]:
    nodes = db.query(KnowledgeGraphNode).all()
    edges = db.query(KnowledgeGraphEdge).all()
    return {
        "nodes": [
            {
                "id": n.id,
                "species_id": n.species_id,
                "node_type": n.node_type,
                "label": n.label,
                "properties": n.properties or {},
                "created_at": n.created_at.isoformat() if n.created_at else None,
            }
            for n in nodes
        ],
        "edges": [
            {
                "id": e.id,
                "source_id": e.source_id,
                "target_id": e.target_id,
                "edge_type": e.edge_type,
                "weight": e.weight,
                "properties": e.properties or {},
                "created_at": e.created_at.isoformat() if e.created_at else None,
            }
            for e in edges
        ],
    }


def get_species_subgraph(db: Session, species_id: str) -> Optional[Dict[str, Any]]:
    center_node = db.query(KnowledgeGraphNode).filter(
        KnowledgeGraphNode.species_id == species_id
    ).first()
    if not center_node:
        return None

    connected_edge_ids = set()
    connected_node_ids = {center_node.id}

    source_edges = db.query(KnowledgeGraphEdge).filter(
        KnowledgeGraphEdge.source_id == center_node.id
    ).all()
    target_edges = db.query(KnowledgeGraphEdge).filter(
        KnowledgeGraphEdge.target_id == center_node.id
    ).all()

    for e in source_edges + target_edges:
        connected_edge_ids.add(e.id)
        connected_node_ids.add(e.source_id)
        connected_node_ids.add(e.target_id)

    nodes = db.query(KnowledgeGraphNode).filter(
        KnowledgeGraphNode.id.in_(connected_node_ids)
    ).all()
    edges = db.query(KnowledgeGraphEdge).filter(
        KnowledgeGraphEdge.id.in_(connected_edge_ids)
    ).all()

    species = db.query(Species).filter(Species.id == species_id).first()

    return {
        "center_species": species.common_name if species else "Unknown",
        "nodes": [
            {
                "id": n.id,
                "species_id": n.species_id,
                "node_type": n.node_type,
                "label": n.label,
                "properties": n.properties or {},
                "created_at": n.created_at.isoformat() if n.created_at else None,
            }
            for n in nodes
        ],
        "edges": [
            {
                "id": e.id,
                "source_id": e.source_id,
                "target_id": e.target_id,
                "edge_type": e.edge_type,
                "weight": e.weight,
                "properties": e.properties or {},
                "created_at": e.created_at.isoformat() if e.created_at else None,
            }
            for e in edges
        ],
    }


def get_taxonomy_tree(db: Session) -> List[Dict[str, Any]]:
    species_list = db.query(Species).all()
    tree: Dict[str, Any] = {}
    for sp in species_list:
        kingdom = sp.kingdom or "Unknown"
        phylum = sp.phylum or "Unknown"
        class_name = sp.class_name or "Unknown"
        order_name = sp.order_name or "Unknown"
        family = sp.family or "Unknown"

        if kingdom not in tree:
            tree[kingdom] = {}
        if phylum not in tree[kingdom]:
            tree[kingdom][phylum] = {}
        if class_name not in tree[kingdom][phylum]:
            tree[kingdom][phylum][class_name] = {}
        if order_name not in tree[kingdom][phylum][class_name]:
            tree[kingdom][phylum][class_name][order_name] = {}
        if family not in tree[kingdom][phylum][class_name][order_name]:
            tree[kingdom][phylum][class_name][order_name][family] = []
        tree[kingdom][phylum][class_name][order_name][family].append({
            "id": sp.id,
            "scientific_name": sp.scientific_name,
            "common_name": sp.common_name,
        })

    result = []
    for kingdom, phyla in tree.items():
        kingdom_node = {"name": kingdom, "node_type": "kingdom", "children": []}
        for phylum, classes in phyla.items():
            phylum_node = {"name": phylum, "node_type": "phylum", "children": []}
            for cls, orders in classes.items():
                cls_node = {"name": cls, "node_type": "class", "children": []}
                for order, families in orders.items():
                    order_node = {"name": order, "node_type": "order", "children": []}
                    for family, species_items in families.items():
                        family_node = {
                            "name": family,
                            "node_type": "family",
                            "children": [
                                {"name": s["common_name"], "node_type": "species",
                                 "scientific_name": s["scientific_name"], "id": s["id"],
                                 "children": []}
                                for s in species_items
                            ],
                        }
                        order_node["children"].append(family_node)
                    cls_node["children"].append(order_node)
                phylum_node["children"].append(cls_node)
            kingdom_node["children"].append(phylum_node)
        result.append(kingdom_node)
    return result
