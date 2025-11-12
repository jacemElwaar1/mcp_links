from __future__ import annotations

from pathlib import Path
from typing import Iterable, Tuple

import networkx as nx

from .graph.builder import GraphBuilder
from .adapters.python_sdk import from_mcp_server
from .discovery import discover_mcp_objects

MCPObject = Tuple[str, object]


def build_graph_from_object(obj: object) -> nx.DiGraph:
    """Convert a single MCP object into a networkx graph."""
    return GraphBuilder.from_graph(from_mcp_server(obj)).graph


def build_graph_from_objects(objects: Iterable[MCPObject]) -> nx.DiGraph:
    """Combine multiple MCP objects into a single network graph."""
    graph = nx.DiGraph()
    for identifier, obj in objects:
        try:
            server_graph = build_graph_from_object(obj)
            graph = nx.compose(graph, server_graph)
        except Exception as exc:  # pragma: no cover - best effort
            raise RuntimeError(f"Failed to build graph for {identifier}: {exc}") from exc
    return graph


def discover_graph(target: str | Path, **kwargs) -> nx.DiGraph:
    """
    Discover MCP objects under the given path and return a combined graph.
    kwargs are forwarded to discover_mcp_objects (e.g., on_skip callback).
    """
    objects = discover_mcp_objects(target, **kwargs)
    return build_graph_from_objects(objects)


__all__ = ["build_graph_from_object", "build_graph_from_objects", "discover_graph", "discover_mcp_objects"]
