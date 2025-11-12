## MCP Links

MCP Links is a small utility for inspecting [Model Context Protocol](https://modelcontextprotocol.io/) (MCP) servers/clients and visualizing their topology. It can import live FastMCP servers, crawl a directory for multiple MCP objects, and export the graph as HTML (with optional JSON output for tooling).

Use it as a CLI _or_ as a library inside your projects—the same discovery, graph-building, and export logic backs both entry points.

### Installation

```bash
# Clone the repo
git clone https://github.com/jacemElwaar1/mcp_links.git
cd mcp_links
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt  # installs the same deps declared in pyproject

# (Optional) install editable with CLI entry point + HTML extras
pip install -e ".[viz]"
```

### Usage

```bash
# Introspect a single server object (module:attribute)
mcp-links introspect --server my_package.weather:mcp --out graph.html

# Bulk-discover every MCP object (FastMCP, low-level servers, etc.) under a directory or single file
mcp-links introspect --all ./servers --out overview.html
mcp-links introspect --all ./servers/weather.py --out weather_only.html

# Render to alternate formats
mcp-links introspect --server my_package.weather:mcp --format json   > graph.json
```

Use `--view` with HTML exports to open the result in your default browser without choosing a filename:

```bash
mcp-links introspect --server my_package.weather:mcp --view
```

### Functionality Checklist (run locally)

Each command below verifies a core feature. Run them from your project root after activating your virtual environment.

1. **Single-object introspection**  
   ```
   PYTHONPATH=/path/to/project \
     mcp-links introspect --server my_pkg.weather:mcp --out graph.html
   ```
   Open `graph.html` to ensure the server and tools render.

2. **Bulk discovery across a folder**  
   ```
   PYTHONPATH=/path/to/project \
     mcp-links introspect --all /path/to/project --out overview.html
   ```
   Confirms multiple MCP objects are detected and combined in one graph.

3. **Live preview**  
   ```
   PYTHONPATH=/path/to/project \
     mcp-links introspect --server my_pkg.weather:mcp --view
   ```
   Should export to a temp file and launch your default browser.

4. **JSON export for tooling**  
   ```
   PYTHONPATH=/path/to/project \
     mcp-links introspect --server my_pkg.weather:mcp --format json > graph.json
   ```
   Validate that node/edge metadata appears as expected.

5. **Programmatic API**  
   ```python
   from mcp_links import discover_graph, Exporter

   graph = discover_graph("/path/to/project")
   Exporter.to_html(graph, "graph.html")
   ```
   Use this in notebooks or scripts when you don’t want to shell out.

6. **Bundled sample project**  
   The repo ships with `lib/test_case`, which contains the `weather` + `air_quality` FastMCP servers. Verify everything end-to-end with:
   ```
   cd /path/to/mcp_links
   source .venv/bin/activate
   PYTHONPATH="$PWD/lib/test_case" \
     mcp-links introspect --all lib/test_case --view
   ```

### Programmatic API

```python
from mcp_links import discover_graph, Exporter

graph = discover_graph("./servers")
Exporter.to_html(graph, "graph.html")
```

You can also build a graph from a specific object:

```python
from my_package import weather
from mcp_links import build_graph_from_object

graph = build_graph_from_object(weather.mcp)
```

### Development

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[viz]"
python -m unittest discover
```

### Releasing

1. Bump the version in `pyproject.toml`.
2. Run the tests (`python -m unittest discover`) and walk through the functionality checklist above (single-object, bulk discovery, view, JSON, API, bundled sample).
3. Build the distributions: `python -m build`.
4. Upload to PyPI: `python -m twine upload dist/*`.
