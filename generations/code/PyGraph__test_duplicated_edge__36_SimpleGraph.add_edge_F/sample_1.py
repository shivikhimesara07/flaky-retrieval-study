import pytest
from py_graph_t.SimpleGraph import SimpleGraph
# Assuming SimpleEdge, VertexNotExistsException, and EdgeDuplicatedException are available
# We must import all exceptions used in the function under test.
from py_graph_t.exceptions.SimpleGraphException import (
    EdgeDuplicatedException,
    LoopDetectedException,
    VertexNotExistsException
)
# We also need to mock or import SimpleEdge if it's not exposed, but we assume it is accessible
# for the duplication check to work correctly.
from py_graph_t.SimpleEdge import SimpleEdge


@pytest.fixture
def setup_graph():
    """Fixture to create a simple graph with existing vertices."""
    graph = SimpleGraph()
    # Manually add vertices to simulate a populated graph state
    # Note: We assume SimpleGraph has an internal method or mechanism to add vertices
    # For robustness, we'll assume 'add_vertex' exists or that the base class handles it.
    # Since we only have the constructor context, we simulate the necessary state:
    graph.vertices = {"A": object(), "B": object(), "C": object()}
    return graph


class TestSimpleGraphAddEdge:

    def test_successful_edge_addition(self, setup_graph):
        """Tests that a valid edge is added correctly and returned."""
        graph = setup_graph
        
        # Before adding, the graph should not have the edge
        assert len(graph.edges) == 0
        
        # Add the edge
        result = graph.add_edge("A", "B")
        
        # Check internal state change
        assert len(graph.edges) == 1
        
        # Check the return value (which calls show_edge)
        assert result is not None

    def test_successful_named_edge_addition(self, setup_graph):
        """Tests adding an edge with a specific name."""
        graph = setup_graph
        
        # Add the edge with a name
        result = graph.add_edge("A", "C", name="connect_ac")
        
        # Check internal state change
        assert len(graph.edges) == 1
        
        # Note: We cannot easily assert the name of the internal edge object without
        # exposing more methods, but we verify the process completes successfully.
        assert result is not None

    def test_loop_detection_raises_exception(self, setup_graph):
        """Tests that adding an edge from a vertex to itself raises LoopDetectedException."""
        graph = setup_graph
        
        with pytest.raises(LoopDetectedException):
            graph.add_edge("A", "A")

    def test_vertex_a_not_exist_raises_exception(self, setup_graph):
        """Tests that adding an edge where vertex A is missing raises VertexNotExistsException."""
        graph = setup_graph
        
        # "Z" is not in graph.vertices
        with pytest.raises(VertexNotExistsException):
            graph.add_edge("Z", "B")

    def test_vertex_b_not_exist_raises_exception(self, setup_graph):
        """Tests that adding an edge where vertex B is missing raises VertexNotExistsException."""
        graph = setup_graph
        
        # "Z" is not in graph.vertices
        with pytest.raises(VertexNotExistsException):
            graph.add_edge("A", "Z")

    def test_edge_duplication_raises_exception(self, setup_graph):
        """Tests that adding a duplicate edge raises EdgeDuplicatedException."""
        graph = setup_graph
        
        # 1. Add the initial edge
        graph.add_edge("A", "B")
        
        # 2. Attempt to add the exact same edge
        with pytest.raises(EdgeDuplicatedException):
            graph.add_edge("A", "B")
