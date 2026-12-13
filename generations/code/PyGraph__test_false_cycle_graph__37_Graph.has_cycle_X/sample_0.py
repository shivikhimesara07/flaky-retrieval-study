import pytest
from py_graph_t.Graph import Graph

# Note: We assume the Graph class supports standard methods like add_vertex and add_edge,
# and that the underlying 'self.cycle' method handles the DFS logic correctly.

class TestGraphHasCycle:
    """
    Tests for Graph.has_cycle() method.
    """

    def test_empty_graph(self):
        """Test that an empty graph does not have a cycle."""
        graph = Graph()
        assert graph.has_cycle() is False

    def test_single_vertex_no_edge(self):
        """Test a graph with only a single vertex."""
        graph = Graph()
        graph.vertices['A'] = True
        assert graph.has_cycle() is False

    def test_simple_path_no_cycle(self):
        """Test a simple linear graph (A -> B -> C)."""
        graph = Graph()
        graph.vertices['A'] = True
        graph.vertices['B'] = True
        graph.vertices['C'] = True
        
        # Assuming add_edge handles setting up the internal edge list structure
        # For simplicity, we mimic the setup based on the provided class structure
        graph.edges.append(('A', 'B'))
        graph.edges.append(('B', 'C'))

        # Note: Since the provided class definition is minimal, we assume standard graph logic.
        # The test relies on the underlying implementation of self.cycle.
        assert graph.has_cycle() is False

    def test_disjoint_components_no_cycle(self):
        """Test a graph with multiple separate components, all acyclic."""
        graph = Graph()
        
        # Component 1: A -> B
        graph.vertices['A'] = True
        graph.vertices['B'] = True
        graph.edges.append(('A', 'B'))

        # Component 2: X -> Y
        graph.vertices['X'] = True
        graph.vertices['Y'] = True
        graph.edges.append(('X', 'Y'))
        
        assert graph.has_cycle() is False

    def test_simple_cycle_detection(self):
        """Test a basic cycle (A -> B -> A)."""
        graph = Graph()
        graph.vertices['A'] = True
        graph.vertices['B'] = True
        
        # A -> B
        graph.edges.append(('A', 'B'))
        # B -> A (closes the loop)
        graph.edges.append(('B', 'A'))
        
        assert graph.has_cycle() is True

    def test_complex_cycle_detection(self):
        """Test a larger cycle (A -> B -> C -> A)."""
        graph = Graph()
        graph.vertices['A'] = True
        graph.vertices['B'] = True
        graph.vertices['C'] = True

        # A -> B
        graph.edges.append(('A', 'B'))
        # B -> C
        graph.edges.append(('B', 'C'))
        # C -> A (closes the loop)
        graph.edges.append(('C', 'A'))
        
        assert graph.has_cycle() is True
        
    def test_graph_with_a_self_loop(self):
        """Test the detection of a self-loop (A -> A)."""
        graph = Graph()
        graph.vertices['A'] = True
        
        # A -> A (self-loop)
        graph.edges.append(('A', 'A'))
        
        # The docstring explicitly mentions: "Loops também são detectados."
        assert graph.has_cycle() is True

    def test_graph_with_cycle_and_other_paths(self):
        """Test a graph where a cycle exists alongside acyclic paths."""
        graph = Graph()
        graph.vertices['A'] = True
        graph.vertices['B'] = True
        graph.vertices['C'] = True
        graph.vertices['D'] = True

        # Acyclic path: D -> A
        graph.edges.append(('D', 'A'))
        
        # Cycle: A -> B -> C -> A
        graph.edges.append(('A', 'B'))
        graph.edges.append(('B', 'C'))
        graph.edges.append(('C', 'A'))
        
        assert graph.has_cycle() is True

    def test_graph_with_no_cycle_despite_many_vertices(self):
        """Test a sparse graph with many vertices but no cycles."""
        graph = Graph()
        
        # Add many vertices
        for i in range(10):
            graph.vertices[str(i)] = True

        # Create a long path: 0 -> 1 -> 2 -> ...
        for i in range(9):
            graph.edges.append((str(i), str(i + 1)))
            
        assert graph.has_cycle() is False
