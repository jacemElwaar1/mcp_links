from pydantic import BaseModel, Field 
from typing import Dict, List, Literal, Optional,  Any

NodeType = Literal["client",  "server",  "tool",  "resource",  "external",  "model",  "prompt"]


class Node(BaseModel): 
    id : str 
    type : NodeType
    label : Optional[str] = None
    meta : dict[str,  Any] = Field(default_factory = dict)
    


class Edge(BaseModel):
    source: str
    target: str
    kind: Literal["connect", "exposes",  "calls", "writes"] = "connect" 
    meta: Dict[str, Any] = Field(default_factory= dict)
    

class GraphSpec(BaseModel): 
    nodes : List[Node] = Field(default_factory=dict)
    edges : List[Edge] = Field(default_factory=dict)
    
    