"""Graph schemas for dependency visualization."""
from typing import Literal
from pydantic import BaseModel, Field, ConfigDict
from uuid import UUID
from enum import Enum


class GraphNodeType(str, Enum):
    CLAIM = "claim"
    SOURCE = "source"


class GraphEdgeType(str, Enum):
    SUPPORTS = "supports"
    CONTRADICTS = "contradicts"
    REFERENCES = "references"


class GraphNode(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id: str = Field(..., description="Stable node ID (claim_<uuid> or source_<uuid>)")
    type: GraphNodeType
    label: str
    data: dict = Field(default_factory=dict)


class GraphEdge(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id: str = Field(..., description="Stable edge ID")
    source: str = Field(..., description="Source node ID")
    target: str = Field(..., description="Target node ID")
    type: GraphEdgeType
    data: dict = Field(default_factory=dict)


class GraphResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")
    report_id: UUID
    nodes: list[GraphNode]
    edges: list[GraphEdge]
