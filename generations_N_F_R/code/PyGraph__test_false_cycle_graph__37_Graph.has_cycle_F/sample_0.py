import pytest
from py_graph_t.Graph import Graph

# Note: We assume that the internal method self.cycle(i, visited, -1) 
# correctly implements DFS-based cycle detection, as required by the method's contract.

@pytest.fixture
def empty_graph():
    """Fixture for an empty graph."""
    g = Graph()
    return g

def test_has_cycle_empty_graph(empty_graph):
    """Test case 1: An empty graph should have no cycles."""
    assert empty_graph.has_cycle() is False

def test_has_cycle_acyclic_path(empty_graph):
    """
    Test case 2: A simple linear graph (A -> B -> C) should have no cycles.
    We simulate the structure manually since add_edge/add_vertex methods are not provided.
    """
    g = empty_graph
    
    # Setup vertices
    g.vertices = {'A': None, 'B': None, 'C': None}
    
    # Setup edges: A -> B, B -> C
    # Assuming edges are represented as tuples (source, target)
    g.edges = [("A", "B"), ("B", "C")]
    
    assert g.has_cycle() is False

def test_has_cycle_disconnected_acyclic(empty_graph):
    """
    Test case 3: A graph consisting of multiple unconnected nodes should have no cycles.
    """
    g = empty_graph
    
    # Setup vertices: A, B, C
    g.vertices = {'A': None, 'B': None, 'C': None}
    
    # Setup edges: A -> B (and C is isolated)
    g.edges = [("A", "B")]
    
    assert g.has_cycle() is False

def test_has_cycle_simple_cycle(empty_graph):
    """
    Test case 4: A simple cycle (A -> B -> C -> A) should be detected.
    """
    g = empty_graph
    
    # Setup vertices
    g.vertices = {'A': None, 'B': None, 'C': None}
    
    # Setup edges: A -> B, B -> C, C -> A
    g.edges = [("A", "B"), ("B", "C"), ("C", "A")]
    
    assert g.has_cycle() is True

def test_has_cycle_self_loop(empty_graph):
    """
    Test case 5: A self-loop (A -> A) should be detected as a cycle.
    (This aligns with the docstring: "Loops também são detectados.")
    """
    g = empty_graph
    
    # Setup vertices
    g.vertices = {'A': None}
    
    # Setup edges: A -> A
    g.edges = [("A", "A")]
    
    assert g.has_cycle() is True

def test_has_cycle_complex_cyclic_graph(empty_graph):
    """
    Test case 6: A more complex graph containing a cycle should be detected.
    (e.g., A -> B, B -> C, C -> B)
    """
    g = empty_graph
    
    # Setup vertices
    g.vertices = {'A': None, 'B': None, 'C': None, 'D': None}
    
    # Edges: A -> B, B -> C, C -> B (Cycle B-C-B), D is isolated
    g.edges = [
        ("A", "B"), 
        ("B", "C"), 
        ("C", "B"),
        ("D", "A") # A -> B is part of the cycle
    ]
    
    assert g.has_cycle() is True

def test_has_cycle_large_acyclic_graph(empty_graph):
    """
    Test case 7: A larger graph that is still a Directed Acyclic Graph (DAG).
    A -> B, A -> C, B -> D, C -> D
    """
    g = empty_graph
    
    # Setup vertices
    g.vertices = {'A': None, 'B': None, 'C': None, 'D': None}
    
    # Edges: A -> B, A -> C, B -> D, C -> D
    g.edges = [("A", "B"), ("A", "C"), ("B", "D"), ("C", "D")]
    
    assert g.has_cycle() is False
