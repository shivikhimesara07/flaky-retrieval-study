import pytest
from unittest.mock import MagicMock

# --- Mocking the project structure dependencies for isolated testing ---
# In a real project, these would be imported from py_graph_t.*

class Vertex:
    """Minimal mock for a Vertex object."""
    pass

class SimpleEdge:
    """Minimal mock for a SimpleEdge object."""
    def __init__(self, name=None, vertex_a=None, vertex_b=None):
        self.name = name
        self.vertex_a = vertex_a
        self.vertex_b = vertex_b

    # Overloading __eq__ is crucial for the 'if new_edge in self.edges' check
    def __eq__(self, other):
        if isinstance(other, SimpleEdge):
            # Assume edge equality is based on vertex pair (A, B) and name
            return (self.vertex_a == other.vertex_a and
                    self.vertex_b == other.vertex_b and
                    self.name == other.name)
        return False

    def __hash__(self):
        # Needed for robust comparison, though list containment usually relies on __eq__
        return hash((self.vertex_a, self.vertex_b, self.name))

# Custom Exceptions
class LoopDetectedException(Exception): pass
class VertexNotExistsException(Exception): pass
class EdgeDuplicatedException(Exception): pass

class Graph:
    """Mock base class."""
    def __init__(self):
        self.vertices = {}
        self.edges = []

class SimpleGraph(Graph):
    """The function under test."""
    def __init__(self):
        super().__init__()
        pass

    def add_edge(self, value_a, value_b, name=None):
        """
        Método que adiciona uma aresta ao grafo.
        """

        if value_a == value_b:
            raise LoopDetectedException()

        # Note: self.vertices.get(value) returns the vertex object if found, or None
        vertex_a = self.vertices.get(value_a)
        vertex_b = self.vertices.get(value_b)
        new_edge = SimpleEdge(name=name, vertex_a=vertex_a, vertex_b=vertex_b)

        if vertex_a is None or vertex_b is None:
            raise VertexNotExistsException()

        if new_edge in self.edges:
            raise EdgeDuplicatedException()

        self.edges.append(new_edge)
        return self.show_edge(value_a, value_b)

    def show_edge(self, value_a, value_b):
        """Mock method to simulate successful return."""
        return f"Edge added: {value_a} -> {value_b}"

# --- Fixtures ---

@pytest.fixture
def graph():
    """Fixture to provide a clean SimpleGraph instance."""
    g = SimpleGraph()
    # Pre-populate vertices so we can test successful additions
    g.vertices[1] = Vertex()
    g.vertices[2] = Vertex()
    g.vertices[3] = Vertex()
    return g

@pytest.fixture
def setup_graph(graph):
    """Fixture to set up a graph with one pre-existing edge."""
    # Manually add an edge for duplication testing
    v1, v2 = graph.vertices[1], graph.vertices[2]
    existing_edge = SimpleEdge(name="A_to_B", vertex_a=v1, vertex_b=v2)
    graph.edges.append(existing_edge)
    return graph

# --- Test Cases ---

def test_add_edge_success_no_name(graph):
    """Test adding an edge successfully without specifying a name."""
    # Test 1 -> 3 (No name)
    result = graph.add_edge(1, 3)
    
    assert "Edge added: 1 -> 3" in result
    assert len(graph.edges) == 1
    
    # Check the structure of the added edge
    new_edge = graph.edges[-1]
    assert new_edge.name is None
    assert new_edge.vertex_a is not None
    assert new_edge.vertex_b is not None

def test_add_edge_success_with_name(graph):
    """Test adding an edge successfully with a specific name."""
    # Test 2 -> 1 (With name)
    edge_name = "B_to_A"
    result = graph.add_edge(2, 1, name=edge_name)
    
    assert f"Edge added: 2 -> 1" in result
    assert len(graph.edges) == 1
    
    # Check the structure of the added edge
    new_edge = graph.edges[-1]
    assert new_edge.name == edge_name

def test_add_edge_raises_loop_detected_exception(graph):
    """Test that adding an edge from a vertex to itself raises LoopDetectedException."""
    with pytest.raises(LoopDetectedException) as excinfo:
        graph.add_edge(1, 1)
    
    assert "LoopDetectedException" in str(excinfo.value)

def test_add_edge_raises_vertex_not_exists_a(graph):
    """Test that if vertex_a does not exist, VertexNotExistsException is raised."""
    # Vertex 99 does not exist
    with pytest.raises(VertexNotExistsException) as excinfo:
        graph.add_edge(99, 2)
        
    assert "VertexNotExistsException" in str(excinfo.value)

def test_add_edge_raises_vertex_not_exists_b(graph):
    """Test that if vertex_b does not exist, VertexNotExistsException is raised."""
    # Vertex 99 does not exist
    with pytest.raises(VertexNotExistsException) as excinfo:
        graph.add_edge(1, 99)
        
    assert "VertexNotExistsException" in str(excinfo.value)

def test_add_edge_raises_edge_duplicated_exception(setup_graph):
    """
    Test that if the exact same edge (A, B, Name) is added twice, 
    EdgeDuplicatedException is raised.
    """
    # The setup_graph fixture already added edge 1 -> 2 with name "A_to_B"
    
    # Attempt to add the exact same edge again
    with pytest.raises(EdgeDuplicatedException) as excinfo:
        setup_graph.add_edge(1, 2, name="A_to_B")
        
    assert "EdgeDuplicatedException" in str(excinfo.value)
    
def test_add_edge_distinct_edges_are_not_duplicated(graph):
    """
    Test that reverse edges (A -> B vs B -> A) are considered distinct and can be added.
    (This ensures the equality check is specific enough).
    """
    # 1 and 2 exist
    
    # Add 1 -> 2 (Edge 1)
    graph.add_edge(1, 2, name="E1")
    assert len(graph.edges) == 1
    
    # Add 2 -> 1 (Edge 2)
    graph.add_edge(2, 1, name="E2")
    assert len(graph.edges) == 2
