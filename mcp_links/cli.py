import typer
import importlib
import json
import os
import tempfile
import webbrowser
from pathlib import Path
from typing import Iterable, Tuple, Optional

from rich import print

from mcp_links.graph.builder import GraphBuilder
from mcp_links.graph.exporters import Exporter
from mcp_links.api import build_graph_from_object, build_graph_from_objects
from mcp_links.discovery import discover_mcp_objects

app = typer.Typer(help="MCP_Links CLI – analyze MCP servers, clients, and specs")


# ------------------------
#  INTROSPECT COMMAND
# ------------------------
@app.command()
def introspect(
    server: str = typer.Option(None, help="Module:object path to MCP server instance"),
    client: str = typer.Option(None, help="Module:object path to MCP client instance"),
    out: Optional[str] = typer.Option(
        None,
        "--out",
        help="Output path for rendered graph (defaults to graph.html for HTML export)",
    ),
    view: bool = typer.Option(False, "--view", help="Open HTML output after exporting"),
    all_path: str = typer.Option(
        None,
        "--all",
        help="Scan a Python file or directory for MCP objects and include all discovered ones.",
    ),
    format: str = typer.Option("html", help="html|json"),
):
    """
    Introspect MCP server or client.
    """
    if not any([server, client, all_path]):
        print("[red]You must provide --server, --client, or --all[/red]")
        raise typer.Exit(1)

    g = None

    if all_path:
        root = Path(all_path).resolve()
        if not root.exists():
            print(f"[red]Path not found: {root}[/red]")
            raise typer.Exit(1)

        discovered = discover_mcp_objects(
            root,
            on_skip=lambda msg: print(f"[yellow]{msg}[/yellow]"),
        )
        if not discovered:
            print(f"[yellow]No MCP servers found under {root}[/yellow]")
            raise typer.Exit(1)

        try:
            g = build_graph_from_objects(discovered)
        except RuntimeError as exc:
            print(f"[yellow]{exc}[/yellow]")
            raise typer.Exit(1)

    else:
        target_path = server or client
        module_name, obj_name = target_path.split(":")
        module = importlib.import_module(module_name)
        obj = getattr(module, obj_name)
        g = build_graph_from_object(obj)

    # Export
    if format == "html":
        if not out:
            if view:
                tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".html")
                out_path = Path(tmp.name)
                tmp.close()
            else:
                out_path = Path(os.path.abspath("graph.html"))
        else:
            out_path = Path(os.path.abspath(out))

        print(f"[yellow]Exporting to: {out_path}[/yellow]")
        Exporter.to_html(g, str(out_path))
        print(f"[green]✅ Graph exported to {out_path}[/green]")

        if view:
            try:
                webbrowser.open(out_path.as_uri())
                print("[green]Opened graph in your default browser[/green]")
            except Exception as exc:
                print(f"[red]Failed to open browser: {exc}[/red]")
    elif format in {"mermaid", "dot"}:
        print("[yellow]Mermaid and DOT exports are temporarily disabled. Use --format html or json.[/yellow]")
        raise typer.Exit(1)
    elif format == "json":
        if view:
            print("[red]--view is only supported for HTML export[/red]")
            raise typer.Exit(1)
        print(Exporter.to_json(g))
    else:
        print("[red]Invalid format[/red]")

# ------------------------
#  LOAD COMMAND
# ------------------------
@app.command()
def load(
    spec: str = typer.Argument(..., help="Path to spec JSON"),
    out: str = typer.Option("graph.html"),
    format: str = typer.Option("html", help="html|json"),
):
    """
    Load a JSON spec and visualize it.
    """
    data = json.load(open(spec))
    g = GraphBuilder.from_spec(data).graph

    if format == "html":
        Exporter.to_html(g, out)
        print(f"[green]✅ Graph exported to {out}[/green]")
    elif format in {"mermaid", "dot"}:
        print("[yellow]Mermaid and DOT exports are temporarily disabled. Use --format html or json.[/yellow]")
        raise typer.Exit(1)
    elif format == "json":
        print(Exporter.to_json(g))

# ------------------------
#  ENTRYPOINT
# ------------------------
def main():
    app()

if __name__ == "__main__":
    main()
