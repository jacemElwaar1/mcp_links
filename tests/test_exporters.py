import json
import unittest

from mcp_links.graph.builder import GraphBuilder
from mcp_links.graph.exporters import Exporter
from mcp_links.models import Node, Edge


def _sample_graph():
    builder = GraphBuilder()
    builder.add_node(Node(id="server.demo", type="server", label="Demo Server"))
    builder.add_node(Node(id="tool.echo", type="tool", label="Echo Tool"))
    builder.add_edge(Edge(source="server.demo", target="tool.echo", kind="exposes"))
    return builder.graph


class ExporterTests(unittest.TestCase):
    def test_to_json_from_graph(self):
        graph = _sample_graph()
        data = json.loads(Exporter.to_json(graph))
        self.assertEqual(len(data["nodes"]), 2)
        self.assertEqual(len(data["edges"]), 1)
        self.assertEqual(data["nodes"][0]["id"], "server.demo")

    def test_to_json_accepts_dict_spec(self):
        graph = _sample_graph()
        spec = json.loads(Exporter.to_json(graph))

        # Exporter should accept dict specs and still return valid JSON.
        data = json.loads(Exporter.to_json(spec))
        self.assertEqual(len(data["nodes"]), 2)
        self.assertEqual(len(data["edges"]), 1)


if __name__ == "__main__":
    unittest.main()
