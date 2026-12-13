import pytest
from py_graph_t.Graph import Graph
# Assuming SimpleVertex is necessary for the degree calculation logic,
# as shown in the original function body, even if it's not explicitly used in the test setup.
# We assume it's available in the environment where Graph is defined.
# If SimpleVertex is internal and not importable, we rely on the test environment setup
# to handle it, but for completeness, we note its dependency. 

# If SimpleVertex needs to be mocked or imported, it would go here.
# For this implementation, we assume the environment provides the necessary classes.


class TestGraphCheckRegularGraph:
    """
    Tests for Graph.check_regular_graph method.
    """

    @pytest.fixture
    def graph_instance(self):
        """Fixture to provide a fresh Graph instance for each test."""
        return Graph()

    # --- Case 1: Regular Graphs ---

    def test_empty_graph_is_regular(self, graph_instance):
        """Test that an empty graph is considered regular."""
        # Since valency list will be empty, len(set([])) is 0, which is <= 1.
        assert graph_instance.check_regular_graph() is True

    def test_single_vertex_graph_is_regular(self, graph_instance):
        """Test a graph with one vertex and no edges (degree 0)."""
        graph_instance.vertices["A"] = object()
        assert graph_instance.check_regular_graph() is True

    def test_isolated_vertices_are_regular(self, graph_instance):
        """Test a graph with multiple isolated vertices (all degree 0)."""
        graph_instance.vertices["A"] = object()
        graph_instance.vertices["B"] = object()
        assert graph_instance.check_regular_graph() is True

    def test_cycle_graph_is_regular(self, graph_instance):
        """Test a simple cycle graph (C4: degree 2 for all)."""
        graph_instance.vertices["A"] = object()
        graph_instance.vertices["B"] = object()
        graph_instance.vertices["C"] = object()
        graph_instance.vertices["D"] = object()

        # Edges: A-B, B-C, C-D, D-A
        # Note: We assume the edge structure requires vertex comparison logic provided by SimpleVertex
        # For testing, we simulate the structure needed for the function to run.
        
        # We must mimic the structure of an edge object (j) that SimpleVertex can compare against.
        # Since we don't have SimpleVertex here, we assume the graph implementation handles this properly
        # if we pass standard data structures (e.g., tuples or mock objects) that simulate j.vertex_a/b
        
        # Mocking the edges based on the expected structure:
        class MockEdge:
            def __init__(self, a, b):
                self.vertex_a = a
                self.vertex_b = b
        
        graph_instance.edges.append(MockEdge("A", "B"))
        graph_instance.edges.append(MockEdge("B", "C"))
        graph_instance.edges.append(MockEdge("C", "D"))
        graph_instance.edges.append(MockEdge("D", "A"))

        # All vertices A, B, C, D should have degree 2
        assert graph_instance.check_regular_graph() is True

    def test_complete_graph_is_regular(self, graph_instance):
        """Test a complete graph K4 (degree 3 for all)."""
        graph_instance.vertices["A"] = object()
        graph_instance.vertices["B"] = object()
        graph_instance.vertices["C"] = object()
        graph_instance.vertices["D"] = object()

        class MockEdge:
            def __init__(self, a, b):
                self.vertex_a = a
                self.vertex_b = b

        # All 6 edges
        graph_instance.edges.append(MockEdge("A", "B"))
        graph_instance.edges.append(MockEdge("A", "C"))
        graph_instance.edges.append(MockEdge("A", "D"))
        graph_instance.edges.append(MockEdge("B", "C"))
        graph_instance.edges.append(MockEdge("B", "D"))
        graph_instance.edges.append(MockEdge("C", "D"))

        assert graph_instance.check_regular_graph() is True

    # --- Case 2: Non-Regular Graphs ---

    def test_non_regular_graph_path_graph(self, graph_instance):
        """Test a path graph P4 (degrees 1, 2, 2, 1)."""
        graph_instance.vertices["A"] = object()
        graph_instance.vertices["B"] = object()
        graph_instance.vertices["C"] = object()
        graph_instance.vertices["D"] = object()

        class MockEdge:
            def __init__(self, a, b):
                self.vertex_a = a
                self.vertex_b = b
        
        # A-B, B-C, C-D
        graph_instance.edges.append(MockEdge("A", "B")) # A=1, B=1
        graph_instance.edges.append(MockEdge("B", "C")) # B=2, C=1
        graph_instance.edges.append(MockEdge("C", "D")) # C=2, D=1

        # Degrees: A=1, B=2, C=2, D=1. Not all the same.
        assert graph_instance.check_regular_graph() is False

    def test_non_regular_graph_star_graph(self, graph_instance):
        """Test a star graph (one center node degree N, others degree 1)."""
        graph_instance.vertices["Center"] = object()
        graph_instance.vertices["L1"] = object()
        graph_instance.vertices["L2"] = object()
        graph_instance.vertices["L3"] = object()

        class MockEdge:
            def __init__(self, a, b):
                self.vertex_a = a
                self.vertex_b = b
        
        # Edges: Center-L1, Center-L2, Center-L3
        graph_instance.edges.append(MockEdge("Center", "L1"))
        graph_instance.edges.append(MockEdge("Center", "L2"))
        graph_instance.edges.append(MockEdge("Center", "L3"))

        # Degrees: Center=3, L1=1, L2=1, L3=1. Not all the same.
        assert graph_instance.check_regular_graph() is False
        
    def test_non_regular_graph_mixed_degrees(self, graph_instance):
        """Test a graph where degrees are clearly disparate (0, 1, 2)."""
        graph_instance.vertices["A"] = object() # Isolated (Degree 0)
        graph_instance.vertices["B"] = object() # Connected once (Degree 1)
        graph_instance.vertices["C"] = object() # Connected twice (Degree 2)
        
        class MockEdge:
            def __init__(self, a, b):
                self.vertex_a = a
                self.vertex_b = b
        
        # Edge B-C
        graph_instance.edges.append(MockEdge("B", "C"))
        # Edge C-C (Loop - assuming the graph implementation handles this, 
        # but since the provided code iterates over self.edges, a loop would likely count twice,
        # but let's stick to simple edges to verify the core logic)
        
        # Let's manually adjust C's degree by adding another edge without creating a loop.
        # Create a fourth node D, and connect B-D.
        graph_instance.vertices["D"] = object()
        graph_instance.edges.append(MockEdge("B", "D"))
        
        # Degrees: A=0, B=2 (C, D), C=1 (B), D=1 (B). Not regular.
        assert graph_instance.check_regular_graph() is False
