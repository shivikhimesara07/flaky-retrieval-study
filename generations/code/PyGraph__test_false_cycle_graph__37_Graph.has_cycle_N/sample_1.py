import pytest
from py_graph_t.Graph import Graph

# Helper function to simulate adding vertices and edges for testing purposes.
# Since the full graph implementation is not provided, we assume that 
# the state (self.vertices and the implicit adjacency structure used by cycle()) 
# can be manipulated or that the Graph class internally manages connectivity 
# based on the edges list. 
# We will rely on the provided structure (Graph() -> self.vertices/self.edges).

def setup_graph(graph: Graph, vertices: list, edges: list):
    """Initializes the graph state."""
    graph.vertices.clear()
    graph.edges.clear()
    
    # Manually set vertices (keys)
    for v in vertices:
        graph.vertices[v] = True # Using a dictionary where value doesn't matter much for iteration
    
    # Manually set edges (assuming edges are tuples (u, v))
    graph.edges.extend(edges)
    
    # NOTE: A real implementation would need to ensure the underlying 
    # structure (like adjacency lists) is built from these edges.
    # We proceed assuming the necessary traversal logic (via self.cycle) 
    # works based on the input state.


@pytest.fixture
def empty_graph():
    """Fixture for an empty graph."""
    return Graph()

def test_empty_graph_no_cycle(empty_graph: Graph):
    """Test case: An empty graph has no cycles."""
    assert empty_graph.has_cycle() is False

def test_single_node_no_cycle(graph: Graph):
    """Test case: A graph with only one node has no cycles (unless it's a self-loop)."""
    graph.vertices = {1: True}
    # No edges added
    assert graph.has_cycle() is False

def test_simple_path_acyclic(graph: Graph):
    """Test case: A linear path (A -> B -> C) is acyclic."""
    # Nodes: A, B, C
    # Edges: (A, B), (B, C)
    graph.vertices = {'A': True, 'B': True, 'C': True}
    graph.edges = [('A', 'B'), ('B', 'C')]
    assert graph.has_cycle() is False

def test_simple_cycle_detection(graph: Graph):
    """Test case: A simple cycle (A -> B -> C -> A) is detected."""
    # Nodes: A, B, C
    # Edges: (A, B), (B, C), (C, A)
    graph.vertices = {'A': True, 'B': True, 'C': True}
    graph.edges = [('A', 'B'), ('B', 'C'), ('C', 'A')]
    assert graph.has_cycle() is True

def test_disconnected_components_no_cycle(graph: Graph):
    """Test case: Two separate paths (A-B) and (C-D) are acyclic."""
    # Nodes: A, B, C, D
    # Edges: (A, B), (C, D)
    graph.vertices = {'A': True, 'B': True, 'C': True, 'D': True}
    graph.edges = [('A', 'B'), ('C', 'D')]
    assert graph.has_cycle() is False

def test_one_cyclic_component_in_disconnected_graph(graph: Graph):
    """Test case: A graph with one cyclic component and other acyclic components."""
    # Components: (A-B-A) and (C-D)
    graph.vertices = {'A': True, 'B': True, 'C': True, 'D': True}
    graph.edges = [
        ('A', 'B'), 
        ('B', 'A'),  # Cycle here
        ('C', 'D')
    ]
    assert graph.has_cycle() is True

def test_self_loop_detection(graph: Graph):
    """Test case: A self-loop (A -> A) is detected as a cycle."""
    # Nodes: A
    # Edges: (A, A)
    graph.vertices = {'A': True}
    graph.edges = [('A', 'A')]
    assert graph.has_cycle() is True

def test_complex_cyclic_graph(graph: Graph):
    """Test case: A larger graph structure containing a cycle."""
    # Cycle: 1 -> 2 -> 3 -> 1
    # Path: 4 -> 3
    graph.vertices = {1: True, 2: True, 3: True, 4: True}
    graph.edges = [
        (1, 2),
        (2, 3),
        (3, 1),  # Cycle
        (4, 3)   # Attachment
    ]
    assert graph.has_cycle() is True

def test_large_acyclic_graph_tree_structure(graph: Graph):
    """Test case: A complex, large graph structure that is a tree (no cycles)."""
    # A -> B, A -> C, C -> D, C -> E
    graph.vertices = {'A': True, 'B': True, 'C': True, 'D': True, 'E': True}
    graph.edges = [
        ('A', 'B'),
        ('A', 'C'),
        ('C', 'D'),
        ('C', 'E')
    ]
    assert graph.has_cycle() is False
