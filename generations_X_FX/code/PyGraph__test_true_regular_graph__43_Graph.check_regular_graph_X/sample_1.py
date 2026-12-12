import pytest
from py_graph_t.Graph import Graph

# Since the original implementation uses SimpleVertex, we must assume its existence
# or define a minimal mock to allow the code to run without dependency errors.
# We assume SimpleVertex is a class that handles vertex identity and equality.
class SimpleVertex:
    def __init__(self, vertex_id):
        self.vertex_id = vertex_id

    def __eq__(self, other):
        if isinstance(other, SimpleVertex):
            return self.vertex_id == other.vertex_id
        return False

    def __hash__(self):
        return hash(self.vertex_id)


class TestGraphRegularity:

    def setup_method(self):
        """Initialize a clean Graph object before each test."""
        self.graph = Graph()

    def test_empty_graph_is_regular(self):
        """Test that an empty graph (no vertices, no edges) is considered regular."""
        # The valency list will be empty, len(set([])) is 0, which is <= 1.
        assert self.graph.check_regular_graph() is True

    def test_single_vertex_graph_is_regular(self):
        """Test that a graph with only one vertex is regular (degree 0)."""
        self.graph.vertices['A'] = 'A' # Simple way to add vertex in context
        assert self.graph.check_regular_graph() is True

    def test_cycle_graph_is_regular(self):
        """Test a cycle graph (C4) which is 2-regular."""
        self.graph.vertices['A'] = 'A'
        self.graph.vertices['B'] = 'B'
        self.graph.vertices['C'] = 'C'
        self.graph.vertices['D'] = 'D'
        
        # A-B, B-C, C-D, D-A
        self.graph.edges.append(type('Edge', (object,), {'vertex_a': SimpleVertex('A'), 'vertex_b': SimpleVertex('B')}))
        self.graph.edges.append(type('Edge', (object,), {'vertex_a': SimpleVertex('B'), 'vertex_b': SimpleVertex('C')}))
        self.graph.edges.append(type('Edge', (object,), {'vertex_a': SimpleVertex('C'), 'vertex_b': SimpleVertex('D')}))
        self.graph.edges.append(type('Edge', (object,), {'vertex_a': SimpleVertex('D'), 'vertex_b': SimpleVertex('A')}))
        
        # All vertices have degree 2
        assert self.graph.check_regular_graph() is True

    def test_complete_graph_k3_is_regular(self):
        """Test a complete graph K3 (triangle), which is 2-regular."""
        self.graph.vertices['A'] = 'A'
        self.graph.vertices['B'] = 'B'
        self.graph.vertices['C'] = 'C'
        
        # A-B, B-C, C-A
        self.graph.edges.append(type('Edge', (object,), {'vertex_a': SimpleVertex('A'), 'vertex_b': SimpleVertex('B')}))
        self.graph.edges.append(type('Edge', (object,), {'vertex_a': SimpleVertex('B'), 'vertex_b': SimpleVertex('C')}))
        self.graph.edges.append(type('Edge', (object,), {'vertex_a': SimpleVertex('C'), 'vertex_b': SimpleVertex('A')}))
        
        # All vertices have degree 2
        assert self.graph.check_regular_graph() is True

    def test_path_graph_p3_is_not_regular(self):
        """Test a path graph P3 (A-B-C), degrees are 1, 2, 1."""
        self.graph.vertices['A'] = 'A'
        self.graph.vertices['B'] = 'B'
        self.graph.vertices['C'] = 'C'
        
        # A-B
        self.graph.edges.append(type('Edge', (object,), {'vertex_a': SimpleVertex('A'), 'vertex_b': SimpleVertex('B')}))
        # B-C
        self.graph.edges.append(type('Edge', (object,), {'vertex_a': SimpleVertex('B'), 'vertex_b': SimpleVertex('C')}))
        
        # Degrees: A=1, B=2, C=1. Not regular.
        assert self.graph.check_regular_graph() is False

    def test_mixed_degree_graph_is_not_regular(self):
        """Test a graph where degrees clearly differ."""
        self.graph.vertices['V1'] = 'V1'
        self.graph.vertices['V2'] = 'V2'
        self.graph.vertices['V3'] = 'V3'
        self.graph.vertices['V4'] = 'V4'
        
        # V1 connected to V2, V3 (Degree 2)
        self.graph.edges.append(type('Edge', (object,), {'vertex_a': SimpleVertex('V1'), 'vertex_b': SimpleVertex('V2')}))
        self.graph.edges.append(type('Edge', (object,), {'vertex_a': SimpleVertex('V1'), 'vertex_b': SimpleVertex('V3')}))
        
        # V4 connected only to V2 (Degree 1)
        self.graph.edges.append(type('Edge', (object,), {'vertex_a': SimpleVertex('V4'), 'vertex_b': SimpleVertex('V2')}))

        # Degrees: V1=2, V2=2, V3=1, V4=1. Wait, this is not a clear mismatch.
        # Let's adjust to make V1 degree 3, V2 degree 1.
        
        # Reset graph and use a simpler mismatch
        self.graph = Graph()
        self.graph.vertices['A'] = 'A'
        self.graph.vertices['B'] = 'B'
        self.graph.vertices['C'] = 'C'
        
        # A is connected to B and C (Degree 2)
        self.graph.edges.append(type('Edge', (object,), {'vertex_a': SimpleVertex('A'), 'vertex_b': SimpleVertex('B')}))
        self.graph.edges.append(type('Edge', (object,), {'vertex_a': SimpleVertex('A'), 'vertex_b': SimpleVertex('C')}))
        
        # B is connected only to A (Degree 1)
        # Wait, B already has degree 1 from the first edge.
        # C has degree 1 from the second edge.
        # Degrees: A=2, B=1, C=1. This is a clear mismatch.
        
        # Degrees: A=2, B=1, C=1. Not regular.
        assert self.graph.check_regular_graph() is False
