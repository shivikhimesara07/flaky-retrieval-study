import pytest
from unittest.mock import MagicMock

# --- Mocking Dependencies ---
# Since the provided context does not include SimpleVertex or the structure of the Edge objects,
# we must define minimal mock classes so the Graph methods can execute.

class SimpleVertex:
    """Mock class representing a vertex in the graph structure."""
    def __init__(self, vertex_id):
        self.vertex_id = vertex_id

    def __eq__(self, other):
        if isinstance(other, SimpleVertex):
            return self.vertex_id == other.vertex_id
        # Allow comparison against the raw ID if the graph implementation relies on that
        return False

    def __hash__(self):
        return hash(self.vertex_id)

class Edge:
    """Mock class representing an edge."""
    def __init__(self, u_id, v_id):
        # Edges typically store the vertex IDs, not SimpleVertex objects,
        # but the implementation uses comparisons against SimpleVertex objects.
        self.vertex_a = SimpleVertex(u_id)
        self.vertex_b = SimpleVertex(v_id)

# --- Import the System Under Test (SUT) ---
# We must redefine Graph here to make the test file self-contained,
# simulating the structure from py_graph_t.Graph
class Graph:
    def __init__(self):
        self.vertices = dict()  # Maps vertex ID (int) to SimpleVertex object
        self.edges = []         # List of Edge objects

    def add_vertex(self, vertex_id):
        if vertex_id not in self.vertices:
            self.vertices[vertex_id] = SimpleVertex(vertex_id)

    def add_edge(self, u_id, v_id):
        # Assuming vertices exist before adding edges
        self.edges.append(Edge(u_id, v_id))

    # The method under test
    def check_regular_graph(self):
        valency = []

        for i in self.vertices:
            v = 0
            # Note: The original code creates SimpleVertex(i) which assumes i is the ID.
            aux = SimpleVertex(i)
            for j in self.edges:
                if aux == j.vertex_a or aux == j.vertex_b:
                    v += 1
            valency.append(v)
        
        # Check if all degrees are the same (or if the graph is empty)
        return len(set(valency)) <= 1


@pytest.fixture
def empty_graph():
    """Fixture for a graph with no vertices or edges."""
    g = Graph()
    return g

@pytest.fixture
def single_vertex_graph():
    """Fixture for a graph with one isolated vertex."""
    g = Graph()
    g.add_vertex(1)
    return g

def test_check_regular_graph_empty_graph(empty_graph):
    """Test Case 1: An empty graph is considered regular."""
    assert empty_graph.check_regular_graph() is True

def test_check_regular_graph_single_vertex(single_vertex_graph):
    """Test Case 2: A graph with one vertex and no edges is regular (degree 0)."""
    assert single_vertex_graph.check_regular_graph() is True

def test_check_regular_graph_regular_graph_k3(setup_k3_graph):
    """Test Case 3: A complete graph K3 (3 vertices, all degree 2) is regular."""
    graph = setup_k3_graph
    assert graph.check_regular_graph() is True

def test_check_regular_graph_regular_graph_c4(setup_c4_graph):
    """Test Case 4: A cycle graph C4 (4 vertices, all degree 2) is regular."""
    graph = setup_c4_graph
    assert graph.check_regular_graph() is True

def test_check_regular_graph_non_regular_graph(setup_non_regular_graph):
    """Test Case 5: A graph where vertices have different degrees is not regular."""
    graph = setup_non_regular_graph
    assert graph.check_regular_graph() is False

def test_check_regular_graph_multigraph_regular(setup_multi_edge_graph):
    """Test Case 6: A multigraph where all vertices have the same degree is regular."""
    graph = setup_multi_edge_graph
    # All vertices are connected 3 times -> degree 3
    assert graph.check_regular_graph() is True

def test_check_regular_graph_disconnected_but_regular(setup_disconnected_regular_graph):
    """Test Case 7: A graph consisting of multiple isolated components, all maintaining the same degree."""
    graph = setup_disconnected_regular_graph
    # All vertices here have degree 1 (e.g., V1-V2, V3-V4)
    assert graph.check_regular_graph() is True

# --- Setup Functions (Fixtures) ---

def setup_k3_graph():
    """Sets up a complete graph K3 (triangle)."""
    g = Graph()
    g.add_vertex(1)
    g.add_vertex(2)
    g.add_vertex(3)
    # Edges (1, 2), (2, 3), (3, 1)
    g.add_edge(1, 2)
    g.add_edge(2, 3)
    g.add_edge(3, 1)
    return g

def setup_c4_graph():
    """Sets up a cycle graph C4."""
    g = Graph()
    g.add_vertex(1)
    g.add_vertex(2)
    g.add_vertex(3)
    g.add_vertex(4)
    # Edges (1, 2), (2, 3), (3, 4), (4, 1)
    g.add_edge(1, 2)
    g.add_edge(2, 3)
    g.add_edge(3, 4)
    g.add_edge(4, 1)
    return g

def setup_non_regular_graph():
    """Sets up a path graph P3 (1-2-3). Degrees are 1, 2, 1."""
    g = Graph()
    g.add_vertex(1)
    g.add_vertex(2)
    g.add_vertex(3)
    # Edges (1, 2), (2, 3)
    g.add_edge(1, 2)
    g.add_edge(2, 3)
    return g

def setup_multi_edge_graph():
    """Sets up a graph where V1 and V2 are connected by 3 edges."""
    g = Graph()
    g.add_vertex(1)
    g.add_vertex(2)
    g.add_edge(1, 2)
    g.add_edge(1, 2)
    g.add_edge(1, 2)
    return g

def setup_disconnected_regular_graph():
    """Sets up two disconnected components (1-2 and 3-4). All degrees are 1."""
    g = Graph()
    g.add_vertex(1)
    g.add_vertex(2)
    g.add_vertex(3)
    g.add_vertex(4)
    
    # Component 1
    g.add_edge(1, 2)
    # Component 2
    g.add_edge(3, 4)
    
    # V1, V2, V3, V4 all have degree 1
    return g
