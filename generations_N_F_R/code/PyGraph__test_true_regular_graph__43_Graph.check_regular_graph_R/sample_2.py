import pytest
from py_graph_t.Graph import Graph
from py_graph_t.edges.SimpleEdge import SimpleEdge
from py_graph_t.vertex.SimpleVertex import SimpleVertex

# Helper function to simulate graph creation (since internal methods like add_edge are not provided)
def setup_graph(vertices_data, edges_data):
    g = Graph()
    g.vertices = dict(vertices_data)
    g.edges = []
    for e_a, e_b, e_name in edges_data:
        # Assuming SimpleEdge takes (vertex_a, vertex_b, name)
        g.edges.append(SimpleEdge(e_a, e_b, name=e_name))
    return g

class TestGraphCheckRegularGraph:

    @pytest.mark.parametrize("vertices, edges, expected", [
        # Case 1: Empty graph (0 vertices, 0 edges)
        ([], [], True),

        # Case 2: Multiple vertices, zero edges (All degree 0 -> Regular)
        ({"a": True, "b": True}, [], True),

        # Case 3: Simple Cycle (C4: a-b, b-c, c-d, d-a). All degree 2 -> Regular
        ({"a": True, "b": True, "c": True, "d": True}, 
         [("a", "b", "e1"), ("b", "c", "e2"), ("c", "d", "e3"), ("d", "a", "e4")], 
         True),

        # Case 4: Complete graph K4 (a, b, c, d). Each has degree 3 -> Regular
        ({"a": True, "b": True, "c": True, "d": True}, 
         [("a", "b", "e1"), ("a", "c", "e2"), ("a", "d", "e3"),
          ("b", "c", "e4"), ("b", "d", "e5"),
          ("c", "d", "e6")], 
         True),
        
        # Case 5: Non-regular graph (Path graph P3: a-b, b-c). Degrees: 1, 2, 1. -> Not Regular
        ({"a": True, "b": True, "c": True}, 
         [("a", "b", "e1"), ("b", "c", "e2")], 
         False),

        # Case 6: Graph with self-loops (a-a, a-b). Degrees: 2 (a), 1 (b). -> Not Regular
        ({"a": True, "b": True}, 
         [("a", "a", "e1"), ("a", "b", "e2")], 
         False),

        # Case 7: Disconnected but regular components (Two K2 graphs: a-b, c-d). Degrees: 1, 1, 1, 1. -> Regular
        ({"a": True, "b": True, "c": True, "d": True}, 
         [("a", "b", "e1"), ("c", "d", "e2")], 
         True),

        # Case 8: Single vertex, no self-loops. Degree 0. -> Regular
        ({"a": True}, [], True),
        
        # Case 9: Single vertex with a self-loop (a-a). Degree 2. -> Regular
        ({"a": True}, [("a", "a", "e1")], True),
    ])
    def test_various_graph_structures(self, vertices, edges, expected):
        g = setup_graph(vertices, edges)
        result = g.check_regular_graph()
        assert result is expected
