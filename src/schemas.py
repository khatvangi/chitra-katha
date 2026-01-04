"""Pydantic schemas for diagram specifications."""

from typing import Optional
from pydantic import BaseModel


class Node(BaseModel):
    """A node in a diagram."""
    id: str
    label: str
    kind: Optional[str] = None  # start, end, process, data, decision, etc.


class Edge(BaseModel):
    """An edge connecting nodes."""
    source: str
    target: str
    label: Optional[str] = None


class DiagramSpec(BaseModel):
    """Specification for a single diagram."""
    diagram_type: str
    title: str
    description: str
    nodes: list[Node] = []
    edges: list[Edge] = []
    # For pie charts
    segments: Optional[list[dict]] = None
    # For timelines
    events: Optional[list[dict]] = None
    # For mindmaps - hierarchical structure
    root: Optional[dict] = None
    # Raw mermaid if LLM generates it directly
    raw_mermaid: Optional[str] = None


class ArticleVisuals(BaseModel):
    """Collection of visuals for an entire article."""
    title: str
    summary: str
    diagrams: list[DiagramSpec]
