import json
from typing import Optional
from pathlib import Path
import networkx as nx

def _attr(node_or_edge: dict, key: str, default=None):
    return node_or_edge.get(key, default)


def _to_networkx(graph):
    """
    Normalize accepted graph inputs (GraphBuilder, networkx graph, or dict spec)
    into a networkx.DiGraph instance.
    """
    if isinstance(graph, dict):
        g = nx.DiGraph()
        for node in graph.get("nodes", []):
            g.add_node(node["id"], **{k: v for k, v in node.items() if k != "id"})
        for edge in graph.get("edges", []):
            g.add_edge(
                edge["source"],
                edge["target"],
                **{k: v for k, v in edge.items() if k not in ("source", "target")},
            )
        return g

    if hasattr(graph, "nodes"):
        return graph

    if hasattr(graph, "graph"):
        return graph.graph

    raise TypeError(f"Unsupported graph type: {type(graph)}")

class Exporter:
    @staticmethod
    def to_json(graph) -> str:
        graph = _to_networkx(graph)
        nodes = []
        for nid, data in graph.nodes(data=True):
            d = dict(data); d["id"] = nid; nodes.append(d)
        edges = []
        for s, t, data in graph.edges(data=True):
            d = dict(data); d["source"] = s; d["target"] = t; edges.append(d)
        return json.dumps({"nodes": nodes, "edges": edges}, indent=2)

    @staticmethod
    def to_mermaid(graph) -> str:
        graph = _to_networkx(graph)
        # Directed graph in Mermaid
        # Node label: use label if present, else id
        lines = ["flowchart LR"]
        def fmt(nid, data):
            label = data.get("label") or nid
            t = data.get("type","")
            return f'{nid}["{label}\\n({t})"]'
        for nid, data in graph.nodes(data=True):
            lines.append(f'  {fmt(nid,data)}')
        for s, t, data in graph.edges(data=True):
            kind = data.get("kind","")
            lines.append(f'  {s} -->|{kind}| {t}')
        return "\n".join(lines)

    @staticmethod
    def to_dot(graph) -> str:
        graph = _to_networkx(graph)
        lines = ["digraph MCP {", '  rankdir=LR;']
        for nid, data in graph.nodes(data=True):
            label = data.get("label") or nid
            ntype = data.get("type","node")
            lines.append(f'  "{nid}" [label="{label}\\n({ntype})"];')
        for s, t, data in graph.edges(data=True):
            kind = data.get("kind","")
            lines.append(f'  "{s}" -> "{t}" [label="{kind}"];')
        lines.append("}")
        return "\n".join(lines)

    # mcp_links/graph/exporters.py

    @staticmethod
    def to_html(graph, out_path: str, *, height: str = "800px", width: str = "100%"):
        try:
            from pyvis.network import Network
        except ImportError:
            raise RuntimeError("Install with extras: pip install mcp-links[viz]")

        g = _to_networkx(graph)

        net = Network(height=height, width=width, directed=True)
        default_shapes = {
            "server": "dot",
            "client": "dot",
            "tool": "box",
            "resource": "ellipse",
            "external": "triangle",
            "model": "diamond",
            "prompt": "hexagon",
        }

        def _meta_tooltip(meta: dict | None):
            if not meta:
                return ""
            lines = []
            description = meta.get("description")
            if description:
                lines.append(f"<b>Description</b>: {description}")
            for key, value in meta.items():
                if key == "description":
                    continue
                lines.append(f"<b>{key}</b>: {value}")
            return "<br/>".join(lines)

        # Nodes
        for nid, data in g.nodes(data=True):
            label = data.get("label") or nid
            ntype = data.get("type")
            meta = data.get("meta")
            net.add_node(
                nid,
                label=label,
                title=_meta_tooltip(meta),
                shape=data.get("shape") or default_shapes.get(ntype, "dot"),
                color=data.get("color"),
                group=ntype,
            )

        # Edges
        for sid, tid, data in g.edges(data=True):
            kind = data.get("kind") or ""
            meta = data.get("meta")
            net.add_edge(
                sid,
                tid,
                label=kind,
                title=_meta_tooltip(meta),
                arrows="to",
            )

        out_path = Path(out_path)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        net.write_html(str(out_path))
