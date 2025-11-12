from __future__ import annotations

import importlib.util
import inspect
from pathlib import Path
from types import ModuleType
from typing import Callable, Iterable

try:
    from mcp.server.fastmcp import FastMCP
except Exception:  # pragma: no cover
    FastMCP = None

try:
    from mcp.server.lowlevel.server import Server as LowLevelServer
except Exception:  # pragma: no cover
    LowLevelServer = None

SERVER_TYPE_CANDIDATES = tuple(
    cls for cls in (FastMCP, LowLevelServer) if cls is not None
)

SkipCallback = Callable[[str], None]


def _notify(cb: SkipCallback | None, message: str) -> None:
    if cb:
        cb(message)


def _is_skippable(path: Path) -> bool:
    skip_dirs = {".git", "__pycache__", "venv", ".venv", "env", ".env"}
    return any(part in skip_dirs for part in path.parts)


def _iter_python_files(target: Path, on_skip: SkipCallback | None) -> Iterable[Path]:
    if target.is_file():
        if target.suffix == ".py":
            yield target
        else:
            _notify(on_skip, f"Skipping {target}: not a Python file")
        return

    for py_file in target.rglob("*.py"):
        if _is_skippable(py_file):
            continue
        yield py_file


def _load_module_from_path(py_file: Path, on_skip: SkipCallback | None) -> ModuleType | None:
    module_name = f"mcp_links_autoload_{py_file.stem}_{abs(hash(py_file))}"
    spec = importlib.util.spec_from_file_location(module_name, py_file)
    if spec and spec.loader:
        module = importlib.util.module_from_spec(spec)
        try:
            spec.loader.exec_module(module)
            return module
        except Exception as exc:  # pragma: no cover - best effort
            _notify(on_skip, f"Skipping {py_file}: {exc}")
    return None


def _is_server_candidate(obj: object) -> bool:
    if obj is None or inspect.isclass(obj):
        return False
    if SERVER_TYPE_CANDIDATES and isinstance(obj, SERVER_TYPE_CANDIDATES):
        return True
    server_attrs = ("tool_registry", "tools", "_tool_manager")
    return any(hasattr(obj, attr) for attr in server_attrs)


def discover_mcp_objects(target: str | Path, *, on_skip: SkipCallback | None = None):
    """
    Discover MCP server-like objects inside a file or directory.
    Returns a list of (identifier, object) tuples.
    """
    path = Path(target).resolve()
    found: list[tuple[str, object]] = []

    for py_file in _iter_python_files(path, on_skip):
        module = _load_module_from_path(py_file, on_skip)
        if not module:
            continue
        for attr_name in dir(module):
            attr = getattr(module, attr_name, None)
            if _is_server_candidate(attr):
                found.append((f"{module.__name__}:{attr_name}", attr))

    return found


__all__ = ["discover_mcp_objects"]
