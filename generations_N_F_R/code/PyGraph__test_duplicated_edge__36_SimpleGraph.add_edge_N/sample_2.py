import pytest
from unittest.mock import MagicMock

# --- Mocking Dependencies ---
# Since we don't have the full project structure, we mock the necessary
# components (Graph, SimpleEdge, Exceptions) to make the tests runnable.

class ExceptionMock:
    pass

class LoopDetectedException(ExceptionMock): pass
class VertexNotExistsException(ExceptionMock): pass
class EdgeDuplicatedException(ExceptionMock): pass

# Minimal definition required for SimpleGraph to function during testing
class Graph:
    def __init__(self):
        self.vertices = {}  # {id: vertex_object}
        self.edges = []

    def show_edge(self, value_a, value_b):
        # Mocking the return value of show_edge
        return f"Edge between {value_a} and {value_b}"

class SimpleEdge:
    def __init__(self, name=None, vertex_a=None, vertex_b=None):
        self.name = name
        self.vertex_a = vertex_a
        self.vertex_b = vertex_b

    # Needed for 'if new_edge in self.edges' check
    def __eq__(self, other):
        if isinstance(other, SimpleEdge):
            return self.vertex_a == other.vertex_a and self.vertex_b == other.vertex_b
        return NotImplemented

    def __hash__(self):
        # Simple hash based on vertices (assuming vertices are comparable)
        return hash((self.vertex_a, self.vertex_b))


# Replicating the class under test structure for testing
class SimpleGraph(Graph):
    def add_edge(self, value_a, value_b, name=None):
        if value_a == value_b:
            raise LoopDetectedException()

        vertex_a = self.vertices.get(value_a)
        vertex_b = self.vertices.get(value_b)
        new_edge = SimpleEdge(name=name, vertex_a=vertex_a, vertex_b=vertex_b)

        if vertex_a is None or vertex_b is None:
            raise VertexNotExistsException()

        if new_edge in self.edges:
            raise EdgeDuplicatedException()

        self.edges.append(new_edge)
        return self.show_edge(value_a, value_b)

# --- Fixtures ---

@pytest.fixture
def setup_graph():
    """Sets up a SimpleGraph with pre-existing vertices."""
    graph = SimpleGraph()
    
    # Add mock vertices
    graph.vertices = {
        'A': MagicMock(name='VertexA'),
        'B': MagicMock(name='VertexB'),
        'C': MagicMock(name='VertexC')
    }
    return graph

@pytest.fixture
def edge_A_B_instance(setup_graph):
    """Helper to pre-add a specific edge."""
    graph = setup_graph
    
    # Manually create and add a base edge
    edge = SimpleEdge(name="AB_edge", vertex_a=graph.vertices['A'], vertex_b=graph.vertices['B'])
    graph.edges.append(edge)
    
    return graph

# --- Tests ---

def test_add_edge_success_no_name(setup_graph):
    """Test adding an edge successfully without specifying a name."""
    result = setup_graph.add_edge('A', 'B')
    
    assert len(setup_graph.edges) == 1
    assert result == "Edge between A and B"

def test_add_edge_success_with_name(setup_graph):
    """Test adding an edge successfully while specifying a name."""
    # We check the internal state to verify the name was used correctly
    result = setup_graph.add_edge('A', 'C', name="A_to_C")
    
    assert len(setup_graph.edges) == 1
    # Check the specific edge object created
    edge = setup_graph.edges[0]
    assert edge.name == "A_to_C"
    assert result == "Edge between A and C"

def test_add_edge_failure_loop_detected(setup_graph):
    """Test adding an edge where the start and end vertices are the same."""
    with pytest.raises(LoopDetectedException) as excinfo:
        setup_graph.add_edge('A', 'A')
    
    assert "LoopDetectedException" in str(excinfo.value)
    assert len(setup_graph.edges) == 0

def test_add_edge_failure_vertex_a_not_found(setup_graph):
    """Test failure when the starting vertex (value_a) does not exist."""
    with pytest.raises(VertexNotExistsException) as excinfo:
        setup_graph.add_edge('NonExistentA', 'B')
    
    assert "VertexNotExistsException" in str(excinfo.value)
    assert len(setup_graph.edges) == 0

def test_add_edge_failure_vertex_b_not_found(setup_graph):
    """Test failure when the ending vertex (value_b) does not exist."""
    with pytest.raises(VertexNotExistsException) as excinfo:
        setup_graph.add_edge('A', 'NonExistentB')
    
    assert "VertexNotExistsException" in str(excinfo.value)
    assert len(setup_graph.edges) == 0

def test_add_edge_failure_duplicate_edge(setup_graph, edge_A_B_instance):
    """Test failure when attempting to add an edge that already exists."""
    # The graph already has one edge (A -> B) due to the fixture
    
    with pytest.raises(EdgeDuplicatedException) as excinfo:
        setup_graph.add_edge('A', 'B', name="DuplicateAttempt")
    
    assert "EdgeDuplicatedException" in str(excinfo.value)
    # Ensure the count of edges remains unchanged
    assert len(setup_graph.edges) == 1

def test_add_edge_reverse_order_is_new_edge(setup_graph, edge_A_B_instance):
    """
    Test that adding the reverse edge (B -> A) is successful, even if A -> B exists, 
    as they represent different edges in this implementation.
    """
    # The graph has A -> B. We try B -> A.
    
    # If the graph structure allows (A, B) and (B, A) to be distinct, this should pass.
    # Since SimpleEdge checks are based on the order (vertex_a, vertex_b), this should succeed.
    
    result = setup_graph.add_edge('B', 'A')
    
    assert len(setup_graph.edges) == 2
    assert result == "Edge between B and A"
