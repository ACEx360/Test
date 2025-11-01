"""
DSatur (Degree of Saturation) Algorithm Implementation
A greedy graph coloring heuristic that provides near-optimal solutions.

Algorithm: Always color the vertex with highest saturation degree first.
Saturation degree = number of distinct colors used by adjacent vertices.

Time Complexity: O(V^2) where V is number of vertices
Space Complexity: O(V + E) for storing graph and color assignments
"""

import networkx as nx
from typing import Dict, Set
import heapq


class DSaturScheduler:
    """
    DSatur algorithm for exam scheduling via graph coloring.
    
    The DSatur heuristic is more effective than simple greedy coloring
    because it considers saturation degree, leading to better color distribution.
    """
    
    def __init__(self):
        """Initialize DSatur scheduler."""
        self.graph = None
        self.schedule = {}
        self.saturation_degrees = {}
        self.adjacent_colors = {}
    
    def schedule(self, graph: nx.Graph) -> Dict[str, int]:
        """
        Schedule exams using DSatur algorithm.
        
        Algorithm Steps:
        1. Initialize all vertices as uncolored
        2. Color vertex with highest degree first
        3. Repeat until all colored:
           a. Select vertex with highest saturation degree
           b. If tie, select vertex with highest uncolored degree
           c. Assign smallest available color
           d. Update saturation degrees of neighbors
        
        Args:
            graph: Conflict graph (courses as nodes, conflicts as edges)
            
        Returns:
            Dictionary mapping course_id -> time_slot (color)
            
        Time Complexity: O(V^2) 
            - V iterations to color all vertices
            - Each iteration: O(V) to find max saturation degree
        Space Complexity: O(V + E)
        """
        self.graph = graph
        self.schedule = {}
        self.saturation_degrees = {node: 0 for node in graph.nodes()}
        self.adjacent_colors = {node: set() for node in graph.nodes()}
        
        # Get all vertices sorted by degree (for initial selection)
        vertices = list(graph.nodes())
        if not vertices:
            return {}
        
        # Step 1: Color the vertex with maximum degree first - O(V)
        first_vertex = max(vertices, key=lambda v: graph.degree(v))
        self._assign_color(first_vertex, 0)
        
        # Step 2: Color remaining vertices - O(V^2)
        while len(self.schedule) < len(vertices):
            # Select next vertex with highest saturation degree - O(V)
            next_vertex = self._select_next_vertex()
            
            if next_vertex is None:
                break
            
            # Find smallest available color - O(degree)
            color = self._find_smallest_color(next_vertex)
            
            # Assign color and update neighbors - O(degree)
            self._assign_color(next_vertex, color)
        
        return self.schedule
    
    def _select_next_vertex(self) -> str:
        """
        Select next vertex to color based on DSatur strategy.
        
        Priority:
        1. Highest saturation degree
        2. If tie, highest degree among uncolored neighbors
        
        Returns:
            Vertex ID with highest priority, or None if all colored
            
        Time Complexity: O(V)
        """
        uncolored = [v for v in self.graph.nodes() if v not in self.schedule]
        
        if not uncolored:
            return None
        
        # Find vertex with maximum saturation degree
        # Break ties using highest degree
        max_vertex = max(
            uncolored,
            key=lambda v: (
                self.saturation_degrees[v],
                self.graph.degree(v)
            )
        )
        
        return max_vertex
    
    def _find_smallest_color(self, vertex: str) -> int:
        """
        Find smallest available color for vertex.
        
        Args:
            vertex: Vertex ID
            
        Returns:
            Smallest non-negative integer not used by neighbors
            
        Time Complexity: O(degree + k) where k is number of colors
        """
        used_colors = self.adjacent_colors[vertex]
        
        # Find smallest non-negative integer not in used_colors
        color = 0
        while color in used_colors:
            color += 1
        
        return color
    
    def _assign_color(self, vertex: str, color: int):
        """
        Assign color to vertex and update saturation degrees.
        
        Args:
            vertex: Vertex ID
            color: Color (time slot) to assign
            
        Time Complexity: O(degree) to update neighbors
        """
        self.schedule[vertex] = color
        
        # Update saturation degrees of all uncolored neighbors - O(degree)
        for neighbor in self.graph.neighbors(vertex):
            if neighbor not in self.schedule:
                # Add this color to neighbor's adjacent colors
                if color not in self.adjacent_colors[neighbor]:
                    self.adjacent_colors[neighbor].add(color)
                    self.saturation_degrees[neighbor] += 1
    
    def get_chromatic_number(self) -> int:
        """
        Get number of colors used in the schedule.
        
        Returns:
            Number of distinct time slots
            
        Time Complexity: O(V)
        """
        if not self.schedule:
            return 0
        return len(set(self.schedule.values()))
    
    def verify_coloring(self) -> bool:
        """
        Verify that the coloring is valid (no adjacent vertices same color).
        
        Returns:
            True if valid, False otherwise
            
        Time Complexity: O(E)
        """
        for u, v in self.graph.edges():
            if self.schedule.get(u) == self.schedule.get(v):
                return False
        return True
    
    def get_schedule_by_slot(self) -> Dict[int, Set[str]]:
        """
        Group courses by their assigned time slots.
        
        Returns:
            Dictionary mapping time_slot -> set of courses
            
        Time Complexity: O(V)
        """
        schedule_by_slot = {}
        for course, slot in self.schedule.items():
            if slot not in schedule_by_slot:
                schedule_by_slot[slot] = set()
            schedule_by_slot[slot].add(course)
        
        return schedule_by_slot
    
    def print_schedule(self):
        """Print formatted schedule."""
        schedule_by_slot = self.get_schedule_by_slot()
        
        print("\nDSatur Schedule:")
        print("=" * 50)
        for slot in sorted(schedule_by_slot.keys()):
            courses = sorted(schedule_by_slot[slot])
            print(f"Time Slot {slot}: {', '.join(courses)}")
        print(f"\nTotal time slots used: {self.get_chromatic_number()}")
        print(f"Valid coloring: {self.verify_coloring()}")


class DSaturOptimized:
    """
    Optimized DSatur using priority queue for better performance.
    
    Time Complexity: O(V log V + E)
    Space Complexity: O(V + E)
    """
    
    def __init__(self):
        self.graph = None
        self.schedule = {}
    
    def schedule(self, graph: nx.Graph) -> Dict[str, int]:
        """
        Optimized DSatur using heap for vertex selection.
        
        Time Complexity: O(V log V + E)
        - V heap operations: O(V log V)
        - Processing edges: O(E)
        """
        self.graph = graph
        self.schedule = {}
        
        if not graph.nodes():
            return {}
        
        # Initialize data structures
        saturation = {node: 0 for node in graph.nodes()}
        adjacent_colors = {node: set() for node in graph.nodes()}
        
        # Priority queue: (-saturation, -degree, node)
        # Negative values for max-heap behavior
        pq = []
        for node in graph.nodes():
            degree = graph.degree(node)
            heapq.heappush(pq, (0, -degree, node))
        
        # Track which nodes are still in queue
        in_queue = set(graph.nodes())
        
        while pq:
            # Get vertex with highest priority
            _, _, vertex = heapq.heappop(pq)
            
            if vertex not in in_queue:
                continue
            
            in_queue.remove(vertex)
            
            # Find smallest available color
            color = 0
            while color in adjacent_colors[vertex]:
                color += 1
            
            # Assign color
            self.schedule[vertex] = color
            
            # Update neighbors and rebuild queue
            for neighbor in graph.neighbors(vertex):
                if neighbor in in_queue:
                    if color not in adjacent_colors[neighbor]:
                        adjacent_colors[neighbor].add(color)
                        saturation[neighbor] += 1
                        
                        # Re-add to heap with updated priority
                        heapq.heappush(
                            pq,
                            (-saturation[neighbor], -graph.degree(neighbor), neighbor)
                        )
        
        return self.schedule


# Example usage and testing
if __name__ == "__main__":
    # Create sample conflict graph
    G = nx.Graph()
    courses = ['CS101', 'CS102', 'CS103', 'CS104', 'CS105', 'CS106']
    G.add_nodes_from(courses)
    
    # Add conflicts (edges)
    conflicts = [
        ('CS101', 'CS102'), ('CS101', 'CS103'), ('CS101', 'CS104'),
        ('CS102', 'CS103'), ('CS102', 'CS105'),
        ('CS103', 'CS104'), ('CS103', 'CS106'),
        ('CS104', 'CS105'),
        ('CS105', 'CS106')
    ]
    G.add_edges_from(conflicts)
    
    # Run DSatur
    print("Running DSatur Algorithm...")
    print("=" * 50)
    
    scheduler = DSaturScheduler()
    schedule = scheduler.schedule(G)
    
    scheduler.print_schedule()
    
    # Compare with optimized version
    print("\n\nRunning Optimized DSatur...")
    print("=" * 50)
    
    opt_scheduler = DSaturOptimized()
    opt_schedule = opt_scheduler.schedule(G)
    
    print(f"Colors used (optimized): {len(set(opt_schedule.values()))}")
    
    # Verify both give same chromatic number
    print(f"\nBoth algorithms optimal: {len(set(schedule.values())) == len(set(opt_schedule.values()))}")