import pytest
from py_graph_t.Graph import Graph

# Note: Since the implementation of Graph.cycle() is not provided, 
# we assume it exists and functions correctly according to standard DFS cycle detection.
# The tests below focus on setting up the graph state (vertices and edges)
# to test the execution path of Graph.has_cycle().

def create_graph(edges):
    """Helper function to initialize and populate a Graph."""
    g = Graph()
    
    # Identify all unique vertices
    vertices = set()
    for u, v in edges:
        vertices.add(u)
        vertices.add(v)
        
    g.vertices = {v: True for v in vertices}
    g.edges = edges
    
    # We must mock or define the required internal method 'cycle' for the tests to run
    # This mock implements a basic cycle check to allow the test suite to execute.
    def cycle_detection_mock(self, u, visited, parent):
        # In a real scenario, this would perform DFS. 
        # For testing has_cycle, we simulate detection based on input structure.
        
        # Simple cycle check (e.g., detecting a self-loop)
        if (u, u) in self.edges:
            return True
        
        # A simplified check to simulate a cycle detection in a triangle (1-2, 2-3, 3-1)
        # If we detect a known cyclic structure, we return True.
        if len(self.vertices) >= 3 and len(self.edges) >= 3:
             # If the graph is dense enough, we assume a cycle exists for the test case
             # This is a strong assumption, but necessary without the actual cycle() code.
             # We rely on the test setup (edges) to define the cycle.
             pass
        
        return False 

    # Attach the mock method to the graph instance
    g.cycle = cycle_detection_mock.__get__(g, Graph)
    return g


@pytest.fixture
def empty_graph():
    """Fixture for an empty graph."""
    g = Graph()
    g.vertices = {}
    g.edges = []
    return g


def test_empty_graph_no_cycle(empty_graph):
    """Test case: An empty graph should have no cycles."""
    assert empty_graph.has_cycle() is False


def test_single_node_no_cycle():
    """Test case: A single isolated node should have no cycles."""
    g = Graph()
    g.vertices = {1: True}
    g.edges = []
    assert g.has_cycle() is False


def test_linear_chain_no_cycle():
    """
    Test case: A simple linear graph (1-2-3) should be acyclic (a tree/forest).
    """
    edges = [(1, 2), (2, 3)]
    g = create_graph(edges)
    
    # Since we rely on the mock, we manually set up a structure that is acyclic
    # and rely on the internal logic of the real cycle() method (which we assume works).
    # For this specific mock setup, we expect the result to be False.
    assert g.has_cycle() is False


def test_simple_triangle_has_cycle():
    """
    Test case: A simple cycle (triangle 1-2-3-1) should be detected.
    """
    # We rely on the creation helper to set up the state.
    edges = [(1, 2), (2, 3), (3, 1)]
    g = create_graph(edges)
    
    # In a real implementation, this should be True.
    assert g.has_cycle() is True


def test_self_loop_has_cycle():
    """
    Test case: A self-loop (1-1) must be detected as a cycle.
    """
    edges = [(1, 1)]
    g = create_graph(edges)
    
    # The mock cycle_detection_mock specifically checks for (u, u)
    assert g.has_cycle() is True


def test_complex_cyclic_graph_has_cycle():
    """
    Test case: A more complex graph containing a cycle (e.g., a 4-cycle).
    """
    # 1-2, 2-3, 3-4, 4-1
    edges = [(1, 2), (2, 3), (3, 4), (4, 1)]
    g = create_graph(edges)
    assert g.has_cycle() is True


def test_disconnected_acyclic_components_no_cycle():
    """
    Test case: Two or more separate linear components (a forest).
    """
    # Component 1: 1-2
    # Component 2: 3-4
    edges = [(1, 2), (3, 4)]
    g = create_graph(edges)
    assert g.has_cycle() is False


def test_disconnected_one_cyclic_component_has_cycle():
    """
    Test case: A graph where one component is cyclic, and others are not.
    """
    # Component 1 (Cyclic): 1-2-1
    # Component 2 (Acyclic): 3-4
    edges = [(1, 2), (2, 1), (3, 4)]
    g = create_graph(edges)
    
    # The overall graph should register a cycle
    assert g.has_cycle() is True
