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
    """Fixture for a completely fresh, empty graph."""
    g = Graph()
    return g

@pytest.fixture
def populated_graph(simple_graph):
    """Fixture using the existing populated graph for state testing."""
    return simple_graph

class TestGraphNumVertex:
    """Tests specifically focused on the graph's vertex counting mechanism."""

    def test_num_vertex_on_new_graph(self, empty_graph: Graph):
        """
        Test case: A brand new graph should report zero vertices.
        """
        assert empty_graph.num_vertex() == 0

    def test_num_vertex_after_adding_vertices(self, empty_graph: Graph):
        """
        Test case: Check the count increases correctly when vertices are added.
        """
        # Add 1
        empty_graph.add_vertex("a")
        assert empty_graph.num_vertex() == 1

        # Add 2
        empty_graph.add_vertex("b")
        assert empty_graph.num_vertex() == 2

        # Add 3
        empty_graph.add_vertex("c")
        assert empty_graph.num_vertex() == 3

    def test_num_vertex_with_existing_populated_graph(self, populated_graph: Graph):
        """
        Test case: Verify the count of a pre-existing graph.
        """
        # The simple_graph fixture adds "a", "b", and "c"
        assert populated_graph.num_vertex() == 3

    def test_num_vertex_after_deleting_vertices(self, populated_graph: Graph):
        """
        Test case: Check the count decreases correctly when vertices are deleted.
        """
        initial_count = populated_graph.num_vertex() # 3
        
        # Delete one
        populated_graph.delete_vertex("a")
        assert populated_graph.num_vertex() == initial_count - 1 # 2

        # Delete another
        populated_graph.delete_vertex("b")
        assert populated_graph.num_vertex() == 1
        
        # Delete the last one
        populated_graph.delete_vertex("c")
        assert populated_graph.num_vertex() == 0

    def test_num_vertex_consistency_after_mixed_operations(self, empty_graph: Graph):
        """
        Test case: Ensure the vertex count remains consistent after adding,
        adding more, and then deleting.
        """
        # Start: 0
        assert empty_graph.num_vertex() == 0

        # Add 2
        empty_graph.add_vertex("x")
        empty_graph.add_vertex("y")
        assert empty_graph.num_vertex() == 2

        # Add 1 more
        empty_graph.add_vertex("z")
        assert empty_graph.num_vertex() == 3

        # Delete 2
        empty_graph.delete_vertex("x")
        empty_graph.delete_vertex("y")
        assert empty_graph.num_vertex() == 1 # only 'z' remains
