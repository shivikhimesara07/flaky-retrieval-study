import pytest
from py_graph_t.Graph import Graph
from py_graph_t.vertex.SimpleVertex import SimpleVertex
# We assume SimpleEdge exists and is used in the graph structure
from py_graph_t.edges.SimpleEdge import SimpleEdge 

@pytest.fixture
def empty_graph():
    """Fixture for an empty graph (0 vertices, 0 edges)."""
    g = Graph()
    return g

@pytest.fixture
def single_vertex_graph():
    """Fixture for a graph with one vertex, no edges."""
    g = Graph()
    g.vertices = {"A"}
    return g

def create_graph(vertices_list, edges_list):
    """Helper function to manually construct a graph for testing."""
    g = Graph()
    g.vertices = {v: SimpleVertex(v) for v in vertices_list}
    g.edges = edges_list
    return g

def test_regular_graph_k3_complete_graph():
    """Test a complete graph K3 (3 vertices, 3 edges). All degrees should be 2."""
    v = ["A", "B", "C"]
    e = [
        SimpleEdge("A", "B"),
        SimpleEdge("B", "C"),
        SimpleEdge("C", "A")
    ]
    g = create_graph(v, e)
    
    # Check degrees: A=2, B=2, C=2. All are 2.
    assert g.check_regular_graph() is True

def test_regular_graph_c4_cycle_graph():
    """Test a cycle graph C4 (4 vertices, 4 edges). All degrees should be 2."""
    v = ["A", "B", "C", "D"]
    e = [
        SimpleEdge("A", "B"),
        SimpleEdge("B", "C"),
        SimpleEdge("C", "D"),
        SimpleEdge("D", "A")
    ]
    g = create_graph(v, e)
    
    # Check degrees: A=2, B=2, C=2, D=2. All are 2.
    assert g.check_regular_graph() is True

def test_regular_graph_empty_graph(empty_graph):
    """Test an empty graph (vacuously regular)."""
    assert empty_graph.check_regular_graph() is True

def test_regular_graph_single_vertex(single_vertex_graph):
    """Test a graph with one vertex and no edges."""
    assert single_vertex_graph.check_regular_graph() is True

def test_regular_graph_self_loops_k2():
    """
    Test a two-vertex graph where edges are loops (A-A, B-B). 
    If the graph only has vertices A and B, and no edges, it is not regular.
    If we force two edges (A, A) and (B, B), the degrees are 2, 2.
    
    Note: The implementation counts a self-loop (v, v) twice for degree v.
    """
    v = ["A", "B"]
    e = [
        SimpleEdge("A", "A"),
        SimpleEdge("B", "B")
    ]
    g = create_graph(v, e)
    
    # Degrees: A=2, B=2.
    assert g.check_regular_graph() is True

def test_not_regular_path_graph():
    """Test a path graph (A-B-C). Degrees should be 1, 2, 1."""
    v = ["A", "B", "C"]
    e = [
        SimpleEdge("A", "B"),
        SimpleEdge("B", "C")
    ]
    g = create_graph(v, e)
    
    # Degrees: A=1, B=2, C=1.
    assert g.check_regular_graph() is False

def test_not_regular_mixed_degrees():
    """Test a graph with highly varying degrees (star graph structure)."""
    v = ["Center", "L1", "L2", "L3"]
    e = [
        SimpleEdge("Center", "L1"),
        SimpleEdge("Center", "L2"),
        SimpleEdge("Center", "L3")
    ]
    g = create_graph(v, e)

    # Degrees: Center=3, L1=1, L2=1, L3=1.
    assert g.check_regular_graph() is False

def test_not_regular_disconnected_components():
    """
    Test a graph composed of two components with differing degrees.
    Component 1 (A, B) is a P2 (1, 1).
    Component 2 (C) is isolated (0).
    Degrees: A=1, B=1, C=0.
    """
    v = ["A", "B", "C"]
    e = [
        SimpleEdge("A", "B")
    ]
    g = create_graph(v, e)

    # Degrees: A=1, B=1, C=0.
    assert g.check_regular_graph() is False

def test_regular_graph_multi_edges():
    """
    Test a graph where multiple edges exist between the same pair of vertices (multigraph).
    A=B (multi-edge x 2). Degrees should be 2, 2.
    """
    v = ["A", "B"]
    e = [
        SimpleEdge("A", "B"),
        SimpleEdge("A", "B")
    ]
    g = create_graph(v, e)
    
    # Degrees: A=2, B=2.
    assert g.check_regular_graph() is True
