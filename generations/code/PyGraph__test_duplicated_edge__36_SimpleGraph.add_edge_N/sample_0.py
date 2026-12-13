import pytest
from unittest.mock import MagicMock, patch

# --- Mocking necessary classes and exceptions for independent testing ---
# In a real project environment, these would be imported from the modules.
# Since we are simulating the test environment, we define minimal versions.

class Graph:
    def __init__(self):
        self.vertices = {}
        self.edges = []

    def add_vertex(self, value):
        # Minimal implementation for testing context
        if value not in self.vertices:
            self.vertices[value] = MagicMock()
            return True
        return False

    def show_edge(self, va, vb):
        return f"Edge added between {va} and {vb}"

class SimpleEdge:
    def __init__(self, name=None, vertex_a=None, vertex_b=None):
        self.name = name
        self.vertex_a = vertex_a
        self.vertex_b = vertex_b

    def __eq__(self, other):
        # Simplified comparison for testing edge duplication
        return hasattr(other, 'vertex_a') and self.vertex_a == other.vertex_a and self.vertex_b == other.vertex_b

class LoopDetectedException(Exception):
    pass

class VertexNotExistsException(Exception):
    pass

class EdgeDuplicatedException(Exception):
    pass

# Assuming the actual file structure allows this import:
from py_graph_t.SimpleGraph import SimpleGraph
# If the above mock structure was used, SimpleGraph would be defined by inheriting Graph.
# For the purpose of making the test runnable and focusing on the logic, we assume the provided SimpleGraph implementation is used.

# --- Fixtures ---

@pytest.fixture
def setup_graph():
    """
    Provides a SimpleGraph instance with some vertices added.
    """
    graph = SimpleGraph()
    # Manually set up vertices for the test to recognize them
    graph.vertices = {
        'A': MagicMock(),
        'B': MagicMock(),
        'C': MagicMock(),
    }
    return graph

# --- Test Cases ---

def test_add_edge_successful_no_name(setup_graph):
    """
    Test adding a standard edge without specifying a name.
    """
    graph = setup_graph
    result = graph.add_edge('A', 'B')

    assert result == "Edge added between A and B"
    
    # Check internal state
    assert len(graph.edges) == 1
    added_edge = graph.edges[0]
    assert added_edge.name is None
    assert added_edge.vertex_a is not None
    assert added_edge.vertex_b is not None

def test_add_edge_successful_with_name(setup_graph):
    """
    Test adding an edge and successfully retrieving the name.
    """
    graph = setup_graph
    edge_name = "A_to_B_edge"
    result = graph.add_edge('A', 'B', name=edge_name)

    assert result == "Edge added between A and B"
    
    # Check internal state
    assert len(graph.edges) == 1
    added_edge = graph.edges[0]
    assert added_edge.name == edge_name

def test_add_edge_detects_self_loop(setup_graph):
    """
    Test that a LoopDetectedException is raised when A and B are the same.
    """
    graph = setup_graph
    with pytest.raises(LoopDetectedException):
        graph.add_edge('A', 'A')
    
    # Ensure no edges were added
    assert len(graph.edges) == 0

def test_add_edge_vertex_a_does_not_exist(setup_graph):
    """
    Test that a VertexNotExistsException is raised if the first vertex does not exist.
    """
    graph = setup_graph
    with pytest.raises(VertexNotExistsException):
        graph.add_edge('Z', 'A')
    
    assert len(graph.edges) == 0

def test_add_edge_vertex_b_does_not_exist(setup_graph):
    """
    Test that a VertexNotExistsException is raised if the second vertex does not exist.
    """
    graph = setup_graph
    with pytest.raises(VertexNotExistsException):
        graph.add_edge('A', 'Z')
    
    assert len(graph.edges) == 0

def test_add_edge_edge_is_duplicated(setup_graph):
    """
    Test that an EdgeDuplicatedException is raised if the exact edge already exists.
    """
    graph = setup_graph
    
    # Add the edge once successfully
    graph.add_edge('A', 'B')
    
    # Attempt to add the same edge again
    with pytest.raises(EdgeDuplicatedException):
        graph.add_edge('A', 'B')
    
    # Ensure the number of edges remains 1
    assert len(graph.edges) == 1

def test_add_edge_two_way_edges_are_distinct(setup_graph):
    """
    Test that (A, B) and (B, A) are considered distinct edges and can both be added.
    (This tests the implicit assumption that the internal check relies on SimpleEdge equality,
    which only checks endpoints, not directionality.)
    """
    graph = setup_graph
    
    # Add A -> B
    graph.add_edge('A', 'B')
    
    # Add B -> A
    result = graph.add_edge('B', 'A')
    
    assert result == "Edge added between B and A"
    assert len(graph.edges) == 2
