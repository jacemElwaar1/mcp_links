import functools
import time
import networkx as nx

class Trace:
    def __init__(self):
        self._g = nx.DiGraph()

    def _ensure_node(self, nid, **attrs):
        if nid not in self._g:
            self._g.add_node(nid, **attrs)

    def tool(self, tool_id: str, *, external_calls: bool = True):
        """Decorator for a tool handler."""
        def deco(fn):
            @functools.wraps(fn)
            def wrapper(*args, **kwargs):
                # Ensure tool node exists
                self._ensure_node(tool_id, type="tool", label=tool_id.split(".",1)[-1])
                # Optionally link a server if provided via kwarg/meta later.
                t0 = time.time()
                try:
                    return fn(*args, **kwargs)
                finally:
                    dt = time.time() - t0
                    # Annotate last-run duration on node
                    self._g.nodes[tool_id]["meta"] = {"last_duration_s": dt}
            return wrapper
        return deco

    def external_call(self, target_id: str, *, source_id: str | None = None, meta: dict | None = None):
        """Record that a tool called an external service."""
        source_id = source_id or "tool.unknown"
        self._ensure_node(source_id, type="tool", label=source_id.split(".",1)[-1])
        self._ensure_node(target_id, type="external", label=target_id.split(".",1)[-1])
        self._g.add_edge(source_id, target_id, kind="calls", meta=meta or {})

    def connect(self, client_id: str, server_id: str):
        self._ensure_node(client_id, type="client", label=client_id.split(".",1)[-1])
        self._ensure_node(server_id, type="server", label=server_id.split(".",1)[-1])
        self._g.add_edge(client_id, server_id, kind="connect")

    def expose(self, server_id: str, tool_id: str):
        self._ensure_node(server_id, type="server", label=server_id.split(".",1)[-1])
        self._ensure_node(tool_id, type="tool", label=tool_id.split(".",1)[-1])
        self._g.add_edge(server_id, tool_id, kind="exposes")

    def to_graph(self):
        return self._g
