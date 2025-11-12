import json
import tempfile
import textwrap
from pathlib import Path
import unittest

from mcp_links import (
    build_graph_from_object,
    build_graph_from_objects,
    discover_mcp_objects,
    discover_graph,
)
from mcp_links.graph.exporters import Exporter


class DummyServer:
    def __init__(self):
        self.name = "dummy"
        self.tools = {"echo": object()}


class ApiTests(unittest.TestCase):
    def test_build_graph_from_object(self):
        graph = build_graph_from_object(DummyServer())
        data = json.loads(Exporter.to_json(graph))
        node_ids = {n["id"] for n in data["nodes"]}
        self.assertIn("server.dummy", node_ids)
        self.assertIn("tool.echo", node_ids)

    def test_build_graph_from_objects(self):
        objects = [("module:dummy", DummyServer())]
        graph = build_graph_from_objects(objects)
        data = json.loads(Exporter.to_json(graph))
        self.assertEqual(len(data["nodes"]), 2)

    def test_discover_mcp_objects_from_file(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            file_path = Path(tmpdir) / "fake_server.py"
            file_path.write_text(
                textwrap.dedent(
                    """
                    class Fake:
                        def __init__(self):
                            self.tools = {"foo": object()}

                    fake_server = Fake()
                    """
                )
            )
            discovered = discover_mcp_objects(file_path)
            self.assertEqual(len(discovered), 1)
            identifier, obj = discovered[0]
            self.assertTrue(identifier.endswith("fake_server"))
            graph = build_graph_from_object(obj)
            data = json.loads(Exporter.to_json(graph))
            self.assertEqual(len(data["nodes"]), 2)

    def test_discover_graph_combines_results(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            file_path = Path(tmpdir) / "fake_server.py"
            file_path.write_text(
                textwrap.dedent(
                    """
                    class Fake:
                        def __init__(self):
                            self.tools = {"foo": object()}

                    fake_server = Fake()
                    """
                )
            )
            graph = discover_graph(file_path)
            data = json.loads(Exporter.to_json(graph))
            self.assertEqual(len(data["nodes"]), 2)


if __name__ == "__main__":
    unittest.main()
