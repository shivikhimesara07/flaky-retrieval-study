import pytest
from py_graph_t.Graph import Graph
# Assuming SimpleVertex is accessible in the testing environment,
# as it is required by the method under test.
from py_graph_t.SimpleGraph import SimpleVertex 


class TestGraphCheckRegularGraph:

    def setup_method(self):
        """Standard setup for tests."""
        self.graph = Graph()

    # --- Regular Graphs (Should return True) ---

    def test_empty_graph_is_regular(self):
        """Test case: An empty graph (no vertices, no edges) is vacuously regular."""
        # Graph is initialized empty
        assert self.graph.check_regular_graph() is True

    def test_single_vertex_is_regular(self):
        """Test case: A graph with only one vertex and no edges is regular (degree 0)."""
        self.graph.vertices['A'] = None
        assert self.graph.check_regular_graph() is True

    def test_isolated_vertices_are_regular(self):
        """Test case: A graph consisting only of isolated vertices (all degree 0) is regular."""
        self.graph.vertices['A'] = None
        self.graph.vertices['B'] = None
        self.graph.vertices['C'] = None
        assert self.graph.check_regular_graph() is True

    def test_complete_graph_k3_is_regular(self):
        """Test case: K3 (triangle) is a 2-regular graph."""
        # Vertices A, B, C
        self.graph.vertices['A'] = None
        self.graph.vertices['B'] = None
        self.graph.vertices['C'] = None

        # Edges: A-B, B-C, C-A
        self.graph.edges.append(SimpleVertex('A', 'B'))
        self.graph.edges.append(SimpleVertex('B', 'C'))
        self.graph.edges.append(SimpleVertex('C', 'A'))

        # Expected degree for all is 2
        assert self.graph.check_regular_graph() is True

    def test_complete_graph_k4_is_regular(self):
        """Test case: K4 is a 3-regular graph."""
        # Vertices A, B, C, D
        self.graph.vertices['A'] = None
        self.graph.vertices['B'] = None
        self.graph.vertices['C'] = None
        self.graph.vertices['D'] = None

        # Edges (6 edges total)
        self.graph.edges.append(SimpleVertex('A', 'B'))
        self.graph.edges.append(SimpleVertex('A', 'C'))
        self.graph.edges.append(SimpleVertex('A', 'D'))
        self.graph.edges.append(SimpleVertex('B', 'C'))
        self.graph.edges.append(SimpleVertex('B', 'D'))
        self.graph.edges.append(SimpleVertex('C', 'D'))

        # Expected degree for all is 3
        assert self.graph.check_regular_graph() is True

    def test_regular_two_disconnected_components(self):
        """Test case: Two separate K2 components (two pairs) results in a 1-regular graph."""
        # Component 1: A-B
        self.graph.vertices['A'] = None
        self.graph.vertices['B'] = None
        self.graph.edges.append(SimpleVertex('A', 'B'))

        # Component 2: C-D
        self.graph.vertices['C'] = None
        self.graph.vertices['D'] = None
        self.graph.edges.append(SimpleVertex('C', 'D'))

        # All degrees are 1
        assert self.graph.check_regular_graph() is True


    # --- Non-Regular Graphs (Should return False) ---

    def test_path_graph_p4_is_not_regular(self):
        """Test case: A path graph P4 (A-B-C-D) is not regular."""
        # Vertices A, B, C, D
        self.graph.vertices['A'] = None
        self.graph.vertices['B'] = None
        self.graph.vertices['C'] = None
        self.graph.vertices['D'] = None

        # Edges: A-B, B-C, C-D
        self.graph.edges.append(SimpleVertex('A', 'B'))
        self.graph.edges.append(SimpleVertex('B', 'C'))
        self.graph.edges.append(SimpleVertex('C', 'D'))

        # Degrees: A=1, B=2, C=2, D=1. Not uniform.
        assert self.graph.check_regular_graph() is False

    def test_mixed_degrees_is_not_regular(self):
        """Test case: A graph where degrees are 1, 2, and 3."""
        # Vertices A, B, C
        self.graph.vertices['A'] = None
        self.graph.vertices['B'] = None
        self.graph.vertices['C'] = None

        # Edges: A-B (Degree 1 for A, B)
        self.graph.edges.append(SimpleVertex('A', 'B'))

        # Edges: B-C (Degree 2 for B, Degree 1 for C)
        self.graph.edges.append(SimpleVertex('B', 'C'))

        # Add an extra edge involving C to make degree 2 for C
        self.graph.vertices['D'] = None
        self.graph.edges.append(SimpleVertex('C', 'D'))
        self.graph.vertices['D'] = None

        # Degrees: A=1, B=2, C=2, D=1. Still not regular.
        assert self.graph.check_regular_graph() is False


    # --- Edge Cases ---

    def test_graph_with_multiple_vertices_and_zero_edges_is_regular(self):
        """Test case: Multiple isolated vertices (all degree 0)."""
        self.graph.vertices['A'] = None
        self.graph.vertices['B'] = None
        self.graph.vertices['C'] = None
        assert self.graph.check_regular_graph() is True
