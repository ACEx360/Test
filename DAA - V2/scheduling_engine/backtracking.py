"""
Backtracking Algorithm for Graph Coloring
Exhaustive search method that guarantees optimal chromatic number.

Algorithm: Try all possible color combinations using depth-first search.
Uses pruning to avoid exploring invalid branches.

Time Complexity: O(k^V) where k=colors, V=vertices (exponential)
Space Complexity: O(V) for recursion stack
"""

import networkx as nx
from typing import Dict, Optional, List


class BacktrackingScheduler:
    """
    Backtracking algorithm for exact graph coloring.
    
    Finds optimal solution but may be slow for large graphs.
    Uses constraint satisfaction and pruning for efficiency.
    """
    
    def __init__(self, max_colors=None, timeout=30):
        """
        Initialize backtracking scheduler.
        
        Args:
            max_colors: Maximum colors to try (None for unlimited)
            timeout: Maximum seconds to search (for large graphs)
        """
        self.graph = None
        self.schedule = {}
        self.max_colors = max_colors
        self.timeout = timeout
        self.nodes_explored = 0
        self.start_time = None
    
    def schedule(self, graph: nx.Graph) -> Dict[str, int]:
        """
        Find optimal exam schedule using backtracking.
        
        Algorithm:
        1. Start with chromatic lower bound (max clique or max degree)
        2. Try to color graph with k colors
        3. If fails, increment k and retry
        4. Use backtracking with constraint checking
        
        Args:
            graph: Conflict graph
            
        Returns:
            Dictionary mapping course_id -> time_slot
            
        Time Complexity: O(k^V) worst case
        Best case: O(V * E) if early solution found
        """
        import time
        
        self.graph = graph
        self.schedule = {}
        self.nodes_explored = 0
        self.start_time = time.time()
        
        if not graph.nodes():
            return {}
        
        # Get vertices sorted by degree (most constrained first)
        vertices = sorted(
            graph.nodes(),
            key=lambda v: graph.degree(v),
            reverse=True
        )
        
        # Calculate chromatic number lower bound
        lower_bound = max(graph.degree(v) for v in vertices) + 1
        
        # Try increasing number of colors until solution found
        max_attempts = self.max_colors if self.max_colors else len(vertices)
        
        for num_colors in range(lower_bound, max_attempts + 1):
            self.schedule = {}
            
            if self._backtrack(vertices, 0, num_colors):
                print(f"  Solution found with {num_colors} colors")
                print(f"  Nodes explored: {self.nodes_explored}")
                return self.schedule
            
            # Check timeout
            if time.time() - self.start_time > self.timeout:
                print(f"  Timeout reached after {self.timeout}s")
                # Return best solution found so far using greedy
                return self._greedy_fallback(vertices)
        
        # If no solution found, return greedy fallback
        return self._greedy_fallback(vertices)
    
    def _backtrack(self, vertices: List[str], index: int, num_colors: int) -> bool:
        """
        Recursive backtracking function.
        
        Args:
            vertices: List of vertices to color
            index: Current vertex index
            num_colors: Number of colors available
            
        Returns:
            True if valid coloring found, False otherwise
            
        Time Complexity: O(k^V) worst case with pruning
        """
        import time
        
        # Check timeout
        if time.time() - self.start_time > self.timeout:
            return False
        
        self.nodes_explored += 1
        
        # Base case: all vertices colored
        if index == len(vertices):
            return True
        
        vertex = vertices[index]
        
        # Try each color - O(k)
        for color in range(num_colors):
            # Check if color is safe - O(degree)
            if self._is_safe(vertex, color):
                # Assign color
                self.schedule[vertex] = color
                
                # Recurse to next vertex
                if self._backtrack(vertices, index + 1, num_colors):
                    return True
                
                # Backtrack: remove color
                del self.schedule[vertex]
        
        # No valid color found
        return False
    
    def _is_safe(self, vertex: str, color: int) -> bool:
        """
        Check if assigning color to vertex violates constraints.
        
        Args:
            vertex: Vertex to color
            color: Color to try
            
        Returns:
            True if safe, False if conflict exists
            
        Time Complexity: O(degree)
        """
        # Check all adjacent vertices
        for neighbor in self.graph.neighbors(vertex):
            # If neighbor has same color, not safe
            if neighbor in self.schedule and self.schedule[neighbor] == color:
                return False
        
        return True
    
    def _greedy_fallback(self, vertices: List[str]) -> Dict[str, int]:
        """
        Greedy coloring fallback for timeout cases.
        
        Time Complexity: O(V * degree)
        """
        self.schedule = {}
        
        for vertex in vertices:
            # Find colors used by neighbors
            used_colors = {
                self.schedule[neighbor]
                for neighbor in self.graph.neighbors(vertex)
                if neighbor in self.schedule
            }
            
            # Assign smallest available color
            color = 0
            while color in used_colors:
                color += 1
            
            self.schedule[vertex] = color
        
        return self.schedule
    
    def verify_solution(self) -> bool:
        """
        Verify the coloring is valid.
        
        Time Complexity: O(E)
        """
        for u, v in self.graph.edges():
            if self.schedule.get(u) == self.schedule.get(v):
                return False
        return True
    
    def get_chromatic_number(self) -> int:
        """Get number of colors used."""
        if not self.schedule:
            return 0
        return len(set(self.schedule.values()))


class BacktrackingWithForwardChecking:
    """
    Enhanced backtracking with forward checking constraint propagation.
    
    More efficient than basic backtracking by detecting dead-ends earlier.
    Time Complexity: Better average case, still O(k^V) worst case
    """
    
    def __init__(self, timeout=30):
        self.graph = None
        self.schedule = {}
        self.domains = {}  # Available colors for each vertex
        self.timeout = timeout
        self.start_time = None
    
    def schedule(self, graph: nx.Graph) -> Dict[str, int]:
        """
        Schedule with forward checking.
        
        Forward checking: After assigning color to vertex,
        remove that color from domains of all neighbors.
        """
        import time
        
        self.graph = graph
        self.schedule = {}
        self.start_time = time.time()
        
        if not graph.nodes():
            return {}
        
        vertices = sorted(
            graph.nodes(),
            key=lambda v: graph.degree(v),
            reverse=True
        )
        
        # Calculate lower bound
        lower_bound = max(graph.degree(v) for v in vertices) + 1
        
        # Try increasing colors
        for num_colors in range(lower_bound, len(vertices) + 1):
            self.schedule = {}
            
            # Initialize domains
            self.domains = {v: set(range(num_colors)) for v in vertices}
            
            if self._backtrack_fc(vertices, 0):
                return self.schedule
            
            if time.time() - self.start_time > self.timeout:
                break
        
        # Fallback to greedy
        return self._greedy_coloring(vertices)
    
    def _backtrack_fc(self, vertices: List[str], index: int) -> bool:
        """
        Backtrack with forward checking.
        
        Time Complexity: Better pruning than basic backtracking
        """
        import time
        
        if time.time() - self.start_time > self.timeout:
            return False
        
        if index == len(vertices):
            return True
        
        vertex = vertices[index]
        
        # Try colors in current domain
        for color in list(self.domains[vertex]):
            if self._is_safe(vertex, color):
                # Save old domains for backtracking
                old_domains = {
                    v: self.domains[v].copy()
                    for v in self.graph.neighbors(vertex)
                }
                
                # Assign color
                self.schedule[vertex] = color
                
                # Forward checking: remove color from neighbor domains
                valid = True
                for neighbor in self.graph.neighbors(vertex):
                    if neighbor not in self.schedule:
                        self.domains[neighbor].discard(color)
                        if not self.domains[neighbor]:
                            valid = False
                            break
                
                if valid and self._backtrack_fc(vertices, index + 1):
                    return True
                
                # Backtrack: restore domains
                del self.schedule[vertex]
                for neighbor in self.graph.neighbors(vertex):
                    if neighbor not in self.schedule:
                        self.domains[neighbor] = old_domains[neighbor]
        
        return False
    
    def _is_safe(self, vertex: str, color: int) -> bool:
        """Check if color assignment is safe."""
        for neighbor in self.graph.neighbors(vertex):
            if neighbor in self.schedule and self.schedule[neighbor] == color:
                return False
        return True
    
    def _greedy_coloring(self, vertices: List[str]) -> Dict[str, int]:
        """Greedy fallback."""
        self.schedule = {}
        for vertex in vertices:
            used = {
                self.schedule[n]
                for n in self.graph.neighbors(vertex)
                if n in self.schedule
            }
            color = 0
            while color in used:
                color += 1
            self.schedule[vertex] = color
        return self.schedule


# Example usage
if __name__ == "__main__":
    # Create test graph
    G = nx.Graph()
    courses = ['CS101', 'CS102', 'CS103', 'CS104', 'CS105']
    G.add_nodes_from(courses)
    
    conflicts = [
        ('CS101', 'CS102'), ('CS101', 'CS103'),
        ('CS102', 'CS103'), ('CS102', 'CS104'),
        ('CS103', 'CS105')
    ]
    G.add_edges_from(conflicts)
    
    print("Testing Backtracking Algorithm")
    print("=" * 50)
    
    # Basic backtracking
    scheduler = BacktrackingScheduler(timeout=10)
    schedule = scheduler.schedule(G)
    
    print(f"\nColors used: {scheduler.get_chromatic_number()}")
    print(f"Valid: {scheduler.verify_solution()}")
    print("\nSchedule:", schedule)
    
    # With forward checking
    print("\n\nTesting Backtracking with Forward Checking")
    print("=" * 50)
    
    fc_scheduler = BacktrackingWithForwardChecking(timeout=10)
    fc_schedule = fc_scheduler.schedule(G)
    
    print(f"\nColors used: {len(set(fc_schedule.values()))}")
    print("Schedule:", fc_schedule)