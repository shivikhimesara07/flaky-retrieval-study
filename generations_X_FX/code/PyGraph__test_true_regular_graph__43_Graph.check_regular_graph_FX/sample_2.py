import pytest
from py_graph_t.Graph import Graph

# Minimal stub for SimpleVertex, required because check_regular_graph relies on it.
# In a real project environment, this class would be imported from py_graph_t.SimpleVertex
class SimpleVertex:
    def __init__(self, vertex_id):
        self.vertex_id = vertex_id
    
    # Assume comparison is based on the ID for testing purposes
    def __eq__(self, other):
        if isinstance(other, SimpleVertex):
            return self.vertex_id == other.vertex_id
        return False

    # Simple representation for debugging/comparison
    def __repr__(self):
        return f"SimpleVertex({self.vertex_id})"


def setup_graph(vertices_list, edges_list):
    """Helper function to set up a Graph instance for testing."""
    graph = Graph()
    
    # Initialize vertices
    for v_id in vertices_list:
        graph.vertices[v_id] = SimpleVertex(v_id)

    # Initialize edges (edges are SimpleVertex objects)
    for a_id, b_id in edges_list:
        # Create the edge structure expected by the original method
        # We need to ensure the SimpleVertex objects match the keys used in self.vertices
        v_a = SimpleVertex(a_id)
        v_b = SimpleVertex(b_id)
        graph.edges.append(type('Edge', (object,), {'vertex_a': v_a, 'vertex_b': v_b})())
    
    return graph

@pytest.mark.parametrize("vertices, edges, expected", [
    # Case 1: k=0 regular graph (Isolated vertices)
    (["A", "B", "C"], [], True),
    
    # Case 2: k=1 regular graph (Simple connection)
    (["A", "B"], [("A", "B")], True),
    
    # Case 3: k=2 regular graph (Triangle)
    (["A", "B", "C"], [("A", "B"), ("B", "C"), ("C", "A")], True),
    
    # Case 4: k=3 regular graph (Complete graph K4)
    (["A", "B", "C", "D"], [
        ("A", "B"), ("A", "C"), ("A", "D"),
        ("B", "C"), ("B", "D"),
        ("C", "D")
    ], True),

    # Case 5: Not Regular (Disconnected graph)
    # Degrees: A=1, B=1, C=0
    (["A", "B", "C"], [("A", "B")], False),
    
    # Case 6: Not Regular (Mixed degrees)
    # Degrees: A=2, B=1, C=0
    (["A", "B", "C"], [("A", "B"), ("A", "C")], False),

    # Case 7: Empty Graph (Vacuously regular)
    ([], [], True),

    # Case 8: Single Vertex Graph (Always regular, degree 0)
    (["S"], [], True),
])
def test_check_regular_graph_cases(vertices, edges, expected):
    """
    Tests Graph.check_regular_graph for various graph structures (regular, irregular, empty).
    """
    graph = setup_graph(vertices, edges)
    result = graph.check_regular_graph()
    assert result == expected
