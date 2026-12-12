import pytest
from py_graph_t.Graph import Graph
# Assuming SimpleVertex is required for the Graph logic to function correctly in tests
# although it might be an internal dependency, we include it for completeness.
# If SimpleVertex is not explicitly importable, we rely on the Graph's implementation
# to handle the objects in self.edges correctly.
# Based on the provided context, we only need Graph for setup and execution.

class TestGraphRegularity:
    """
    Tests for Graph.check_regular_graph
    """
    def setup_method(self):
        self.graph = Graph()

    def test_empty_graph_is_regular(self):
        # An empty graph has 0 vertices and all vertices (zero of them) have degree 0.
        assert self.graph.check_regular_graph() is True

    def test_single_vertex_graph_is_regular(self):
        # A single vertex with no edges has degree 0.
        self.graph.vertices['A'] = True
        assert self.graph.check_regular_graph() is True

    def test_cycle_graph_is_regular(self):
        # C4: A-B-C-D-A (All vertices have degree 2)
        self.graph.vertices['A'] = True
        self.graph.vertices['B'] = True
        self.graph.vertices['C'] = True
        self.graph.vertices['D'] = True

        # Add edges (A, B), (B, C), (C, D), (D, A)
        # Note: The Graph structure uses self.edges, which holds SimpleVertex objects.
        # Assuming the constructor/methods handle the SimpleVertex creation if we manually add edges.
        # For simplicity, we mimic the edge addition process used by the original system.
        # Since we don't have SimpleVertex definition, we simulate its effect on the graph structure
        # by manually setting up the data that the check_regular_graph method relies on.
        
        # Helper structure mimicking SimpleVertex for testing degree calculation
        class MockSimpleVertex:
            def __init__(self, v1, v2):
                self.vertex_a = v1
                self.vertex_b = v2
            def __eq__(self, other):
                return self.vertex_a == other.vertex_a or self.vertex_b == other.vertex_b
        
        self.graph.edges = [
            MockSimpleVertex('A', 'B'),
            MockSimpleVertex('B', 'C'),
            MockSimpleVertex('C', 'D'),
            MockSimpleVertex('D', 'A'),
        ]
        
        # All vertices have degree 2
        assert self.graph.check_regular_graph() is True

    def test_complete_graph_k4_is_regular(self):
        # K4: 4 vertices, degree 3 for all.
        self.graph.vertices['A'] = True
        self.graph.vertices['B'] = True
        self.graph.vertices['C'] = True
        self.graph.vertices['D'] = True

        class MockSimpleVertex:
            def __init__(self, v1, v2):
                self.vertex_a = v1
                self.vertex_b = v2
            def __eq__(self, other):
                return self.vertex_a == other.vertex_a or self.vertex_b == other.vertex_b
        
        # All 6 possible edges
        self.graph.edges = [
            MockSimpleVertex('A', 'B'), MockSimpleVertex('A', 'C'), MockSimpleVertex('A', 'D'),
            MockSimpleVertex('B', 'C'), MockSimpleVertex('B', 'D'),
            MockSimpleVertex('C', 'D'),
        ]

        # All vertices have degree 3
        assert self.graph.check_regular_graph() is True

    def test_path_graph_p3_is_not_regular(self):
        # P3: A -- B -- C. Degrees: A=1, B=2, C=1.
        self.graph.vertices['A'] = True
        self.graph.vertices['B'] = True
        self.graph.vertices['C'] = True

        class MockSimpleVertex:
            def __init__(self, v1, v2):
                self.vertex_a = v1
                self.vertex_b = v2
            def __eq__(self, other):
                return self.vertex_a == other.vertex_a or self.vertex_b == other.vertex_b

        self.graph.edges = [
            MockSimpleVertex('A', 'B'),
            MockSimpleVertex('B', 'C'),
        ]
        
        # Degrees are [1, 2, 1]
        assert self.graph.check_regular_graph() is False

    def test_graph_with_unequal_degrees_is_not_regular(self):
        # Graph: A--B, B--C, A--C. And D isolated.
        self.graph.vertices['A'] = True
        self.graph.vertices['B'] = True
        self.graph.vertices['C'] = True
        self.graph.vertices['D'] = True

        class MockSimpleVertex:
            def __init__(self, v1, v2):
                self.vertex_a = v1
                self.vertex_b = v2
            def __eq__(self, other):
                return self.vertex_a == other.vertex_a or self.vertex_b == other.vertex_b

        self.graph.edges = [
            MockSimpleVertex('A', 'B'), # A=1, B=1, C=0, D=0
            MockSimpleVertex('B', 'C'), # A=1, B=2, C=1, D=0
            MockSimpleVertex('A', 'C'), # A=2, B=2, C=2, D=0
        ]
        
        # Degrees are [2, 2, 2, 0]. Since 2 != 0, it is not regular.
        assert self.graph.check_regular_graph() is False

    def test_large_uneven_graph(self):
        # A large graph where one vertex has a high degree and others have lower degrees.
        self.graph.vertices['V1'] = True # Central hub
        self.graph.vertices['V2'] = True
        self.graph.vertices['V3'] = True
        self.graph.vertices['V4'] = True

        class MockSimpleVertex:
            def __init__(self, v1, v2):
                self.vertex_a = v1
                self.vertex_b = v2
            def __eq__(self, other):
                return self.vertex_a == other.vertex_a or self.vertex_b == other.vertex_b
        
        self.graph.edges = [
            MockSimpleVertex('V1', 'V2'),
            MockSimpleVertex('V1', 'V3'),
            MockSimpleVertex('V1', 'V4'), # V1 degree = 3
            MockSimpleVertex('V2', 'V3'), # V2 degree = 2, V3 degree = 2
        ]
        
        # Degrees: V1=3, V2=2, V3=2, V4=1. Not regular.
        assert self.graph.check_regular_graph() is False
