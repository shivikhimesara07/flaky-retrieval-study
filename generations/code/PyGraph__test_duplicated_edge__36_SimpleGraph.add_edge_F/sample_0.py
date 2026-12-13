import pytest
from py_graph_t.SimpleGraph import SimpleGraph
from py_graph_t.exceptions.SimpleGraphException import (
    EdgeDuplicatedException,
    LoopDetectedException,
    VertexNotExistsException
)

# Mock necessary base classes/objects that SimpleGraph relies on
# to make the test environment runnable, as they are not provided.
# In a real project, these would be provided by the project structure.
class MockVertex:
    pass

class MockGraph:
    def __init__(self):
        self.vertices = {}
        self.edges = []

    def get(self, id):
        # Simplified lookup matching the usage in SimpleGraph
        return self.vertices.get(id)

    def show_edge(self, a, b):
        return f"Edge {a}->{b}"

# Monkey-patch the SimpleGraph dependency if necessary, 
# or ensure the actual project structure supports SimpleEdge creation.
# Since we cannot define SimpleEdge, we assume its instantiation works
# and that the comparison 'new_edge in self.edges' works correctly.

class TestSimpleGraphAddEdge:
    
    def setup_method(self):
        # Initialize the graph
        self.graph = SimpleGraph()
        
        # Manually inject vertices into the graph's internal structure 
        # to satisfy the 'get' requirement of the tested method.
        self.graph.vertices["A"] = MockVertex()
        self.graph.vertices["B"] = MockVertex()
        self.graph.vertices["C"] = MockVertex()

    def test_successful_edge_addition_no_name(self):
        """Test adding an edge successfully without specifying a name."""
        # Action
        result = self.graph.add_edge("A", "B")
        
        # Assertions
        assert result == "Edge A->B"
        assert len(self.graph.edges) == 1
        # Note: We cannot assert the content of the edge object itself without 
        # the SimpleEdge definition, but we check the count.

    def test_successful_edge_addition_with_name(self):
        """Test adding an edge successfully with a specific name."""
        # Action
        result = self.graph.add_edge("B", "C", name="link_bc")
        
        # Assertions
        assert result == "Edge B->C"
        assert len(self.graph.edges) == 1

    def test_loop_detected_exception(self):
        """Test that a LoopDetectedException is raised when value_a == value_b."""
        # Action & Assertion
        with pytest.raises(LoopDetectedException):
            self.graph.add_edge("A", "A")
        
        # Ensure no edges were added
        assert len(self.graph.edges) == 0

    def test_vertex_not_exists_source(self):
        """Test that VertexNotExistsException is raised if the source vertex does not exist."""
        # Action & Assertion
        with pytest.raises(VertexNotExistsException):
            # "Z" does not exist in the setup
            self.graph.add_edge("Z", "B")
        
        # Ensure no edges were added
        assert len(self.graph.edges) == 0

    def test_vertex_not_exists_target(self):
        """Test that VertexNotExistsException is raised if the target vertex does not exist."""
        # Action & Assertion
        with pytest.raises(VertexNotExistsException):
            # "A" exists, but "Z" does not
            self.graph.add_edge("A", "Z")

        # Ensure no edges were added
        assert len(self.graph.edges) == 0
        
    def test_edge_duplicated_exception(self):
        """Test that an EdgeDuplicatedException is raised when the exact edge already exists."""
        # Setup: Add the edge once
        self.graph.add_edge("A", "B")
        
        # Action & Assertion
        with pytest.raises(EdgeDuplicatedException):
            # Attempt to add the exact same edge again
            self.graph.add_edge("A", "B")
            
        # Ensure the count remains 1 (the duplicated attempt failed)
        assert len(self.graph.edges) == 1

    def test_edge_addition_order_matters(self):
        """Test that A->B is different from B->A."""
        # Action 1: A -> B
        self.graph.add_edge("A", "B")
        
        # Action 2: B -> A
        self.graph.add_edge("B", "A")

        # Assertions
        assert len(self.graph.edges) == 2
