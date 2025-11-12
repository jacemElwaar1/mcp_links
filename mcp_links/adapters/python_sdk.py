# These functions expect your project to pass in its server/client objects.
# You can expand these once you wire the Python MCP SDK specifics.

from ..models import GraphSpec, Node, Edge
from ..graph.builder import GraphBuilder
import networkx as nx


def _description_from(obj):
    """Extract a human description/instructions if present."""
    for attr in ("description", "instructions", "__doc__"):
        value = getattr(obj, attr, None)
        if isinstance(value, str) and value.strip():
            return value.strip()
    return None


def _server_name(mcp):
    name = getattr(mcp, "name", None)
    if name:
        return name
    cls = getattr(mcp, "__class__", None)
    if cls:
        return getattr(cls, "__name__", "server")
    return "server"


def from_mcp_server(mcp):
    g = nx.DiGraph()

    # CREATE SERVER NODE
    server_name = _server_name(mcp)
    server_id = f"server.{server_name.replace(' ', '_')}"
    server_meta = {}
    server_desc = _description_from(mcp)
    if server_desc:
        server_meta["description"] = server_desc

    g.add_node(
        server_id,
        label=server_name,
        type="server",
        color="#97c2fc",
        shape="dot",
        meta=server_meta,
    )

    # Helper so we only add each tool once regardless of registry style
    added_tools: set[str] = set()

    def _add_tool(
        name: str | None,
        *,
        label: str | None = None,
        meta: dict | None = None,
        description: str | None = None,
    ):
        if not name:
            return
        tool_id = f"tool.{name}"
        if tool_id in added_tools:
            return
        meta_payload = dict(meta or {})
        tool_desc = description or meta_payload.get("description")
        if tool_desc:
            meta_payload["description"] = tool_desc

        added_tools.add(tool_id)
        g.add_node(
            tool_id,
            label=label or name,
            type="tool",
            shape="box",
            color="#f9a825",
            meta=meta_payload,
        )
        g.add_edge(server_id, tool_id, kind="exposes")

    # ✅ DECORATOR-BASED TOOLS (@mcp.tool)
    if hasattr(mcp, "tool_registry"):
        for tool in getattr(mcp.tool_registry, "tools", []):
            tool_name = getattr(tool, "name", None)
            tool_title = getattr(tool, "title", None)
            tool_meta = getattr(tool, "meta", None)
            tool_desc = getattr(tool, "description", None)
            _add_tool(tool_name, label=tool_title or tool_name, meta=tool_meta, description=tool_desc)

    # ✅ DICT-BASED TOOLS (mcp.tools)
    if hasattr(mcp, "tools"):
        for tool_name in mcp.tools.keys():
            _add_tool(tool_name)

    # ✅ FastMCP ToolManager (e.g., FastMCP server instances)
    tool_manager = getattr(mcp, "_tool_manager", None)
    if tool_manager and hasattr(tool_manager, "list_tools"):
        try:
            tools = tool_manager.list_tools()
        except Exception:
            tools = []
        for tool in tools:
            tool_name = getattr(tool, "name", None)
            tool_label = getattr(tool, "title", None)
            tool_meta = getattr(tool, "meta", None)
            tool_desc = getattr(tool, "description", None)
            _add_tool(tool_name, label=tool_label or tool_name, meta=tool_meta, description=tool_desc)

    return g   # ✅ IMPORTANT: Return a NETWORKX graph, not a dict
