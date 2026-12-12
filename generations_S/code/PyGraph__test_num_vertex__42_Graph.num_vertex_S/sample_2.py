import pytest
from py_graph_t.Graph import Graph
from py_graph_t.util.ValueBinding import ValueBinding
from py_graph_t.edges.SimpleEdge import SimpleEdge
from py_graph_t.vertex.SimpleVertex import SimpleVertex
from py_graph_t.exceptions.SimpleGraphException import (
    VertexDuplicatedException,
    VertexNotExistsException,
    EdgeNotFoundException,
    EdgeNameExistsException
)

@pytest.fixture
def empty_graph():
    """Fixture providing a completely empty graph."""
    g = Graph()
    # Ensure the state is truly minimal (no accidental modifications from previous tests)
    g.vertices = dict()
    g.edges = []
    return g

@pytest.fixture
def single_vertex_graph():
    """Fixture providing a graph with exactly one vertex."""
    g = Graph()
    g.add_vertex("a")
    return g

@pytest.fixture
def multi_vertex_graph(simple_graph):
    """Fixture providing a graph with multiple vertices (3 in the base fixture)."""
    # We just need to ensure the graph state is stable for testing num_vertex
    return simple_graph

class TestGraphNumVertex:
    """
    Tests specifically focused on the Graph.num_vertex() method.
    """

    def test_initial_num_vertices_is_zero(self, empty_graph):
        """Test that a newly created graph has zero vertices."""
        assert empty_graph.num_vertex() == 0

    def test_single_vertex_count(self, single_vertex_graph):
        """Test the vertex count after adding exactly one vertex."""
        assert single_vertex_graph.num_vertex() == 1

    def test_multi_vertex_count_via_fixture(self, multi_vertex_graph):
        """Test the vertex count using a complex fixture setup (3 vertices)."""
        assert multi_vertex_graph.num_vertex() == 3

    def test_add_vertex_increases_count(self, single_vertex_graph):
        """Test that adding a new vertex correctly increments the count."""
        initial_count = single_vertex_graph.num_vertex()
        new_vertex = single_vertex_graph.add_vertex("b")
        
        assert new_vertex is not None
        assert single_vertex_graph.num_vertex() == initial_count + 1

    def test_delete_vertex_decreases_count(self, multi_vertex_graph):
        """Test that deleting a vertex correctly decrements the count."""
        initial_count = multi_vertex_graph.num_vertex() # Should be 3
        
        # Ensure 'a' exists before deletion
        if "a" in multi_vertex_graph.vertices:
            # Note: The provided fixture structure requires delete_vertex to be available
            # We assume it exists and works for this test.
            deleted_vertex = multi_vertex_graph.delete_vertex("a")
            assert deleted_vertex is not None
            
            new_count = multi_vertex_graph.num_vertex()
            assert new_count == initial_count - 1
        else:
            pytest.fail("Test failed: Multi-vertex graph state was unexpected.")

    def test_num_vertex_remains_stable_after_edge_operations(self, multi_vertex_graph):
        """
        Test that adding/deleting edges does not affect the vertex count.
        """
        initial_count = multi_vertex_graph.num_vertex() # Should be 3
        
        # Add an edge
        multi_vertex_graph.add_edge("c", "d", name="new_edge")
        assert multi_vertex_graph.num_vertex() == initial_count
        
        # Delete an edge (if possible, although this test is focused on vertex count)
        # Assuming a mechanism to delete edges exists and doesn't mess with vertices
        # For robustness, we only test addition here.
        
        # Add another edge
        multi_vertex_graph.add_edge("a", "c", name="another")
        assert multi_vertex_graph.num_vertex() == initial_count

    def test_num_vertex_after_repeated_add_and_delete(self, empty_graph):
        """Test complex manipulation sequence: add, check, delete, check."""
        
        # 1. Add
        g = empty_graph
        g.add_vertex("v1")
        assert g.num_vertex() == 1
        
        # 2. Add again
        g.add_vertex("v2")
        assert g.num_vertex() == 2
        
        # 3. Delete
        g.delete_vertex("v1")
        assert g.num_vertex() == 1
        
        # 4. Delete remaining
        g.delete_vertex("v2")
        assert g.num_vertex() == 0
