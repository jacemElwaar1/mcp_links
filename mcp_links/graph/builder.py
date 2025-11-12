import networkx as nx
from ..models import GraphSpec, Node, Edge



class GraphBuilder:
    def __init__(self, graph=None):
        self.graph = graph if graph is not None else nx.DiGraph()

    
    @classmethod
    def from_spec(cls, spec: dict | GraphSpec):
        spec = spec if isinstance(spec, GraphSpec) else GraphSpec(**spec)
        
        g = nx.DiGraph()
        for n in spec.nodes:
            g.add_node(n.id,  **n.model_dump())
            
        for e in spec.edges: 
            e.add_edge(e.source,  e.target,  **e.mode_dump())
        
        return cls(g)


    
    @classmethod
    
    def from_graph(cls, nx_graph):
        return cls(nx_graph)
    
    def add_node(self, node:Node):
        self.graph.add_node(node.id, **node.model_dump())
        return self 

    def add_edge(self, edge: Edge):
        self.graph.add_edge(edge.source, edge.target, **edge.model_dump())
        return self




    