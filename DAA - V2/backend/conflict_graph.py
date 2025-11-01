"""
Conflict Graph Builder Module
Constructs graph representation of course conflicts based on student enrollments.

Time Complexity: O(V + E) where V=courses, E=conflicts
Space Complexity: O(V + E) for adjacency list representation
"""

import networkx as nx
from collections import defaultdict
from typing import List, Tuple, Set


class ConflictGraphBuilder:
    """
    Builds conflict graph for exam scheduling.
    
    Two courses conflict if they share at least one common student.
    The graph coloring problem: assign time slots (colors) such that
    no two adjacent nodes (conflicting courses) have the same color.
    """
    
    def __init__(self):
        """Initialize graph builder."""
        self.graph = None
        self.student_courses = defaultdict(set)
    
    def build_graph(self, courses: List[str], 
                   enrollments: List[Tuple[str, str]]) -> nx.Graph:
        """
        Build conflict graph from enrollment data.
        
        Algorithm:
        1. Group courses by student (O(n))
        2. For each student, create edges between all their courses (O(k^2))
        3. Add edge weights representing conflict intensity
        
        Args:
            courses: List of course IDs
            enrollments: List of (student_id, course_id) tuples
            
        Returns:
            NetworkX Graph with courses as nodes and conflicts as edges
            
        Time Complexity: O(n + V + E) where:
            n = number of enrollments
            V = number of courses
            E = number of conflicts
        Space Complexity: O(V + E)
        """
        # Initialize graph with all courses as nodes
        self.graph = nx.Graph()
        self.graph.add_nodes_from(courses)
        
        # Group courses by student - O(n)
        self.student_courses.clear()
        for student_id, course_id in enrollments:
            self.student_courses[student_id].add(course_id)
        
        # Build conflict edges - O(k^2 * s) where k=avg courses/student, s=students
        conflict_counts = defaultdict(int)
        
        for student_id, student_course_set in self.student_courses.items():
            courses_list = list(student_course_set)
            
            # Create edges between all pairs of courses this student takes
            for i in range(len(courses_list)):
                for j in range(i + 1, len(courses_list)):
                    course1, course2 = courses_list[i], courses_list[j]
                    
                    # Count number of students causing this conflict
                    conflict_counts[(course1, course2)] += 1
        
        # Add weighted edges to graph
        for (course1, course2), weight in conflict_counts.items():
            self.graph.add_edge(course1, course2, weight=weight)
        
        # Add node attributes for degree (saturation degree for DSatur)
        for node in self.graph.nodes():
            self.graph.nodes[node]['degree'] = self.graph.degree(node)
            self.graph.nodes[node]['saturation_degree'] = 0
        
        return self.graph
    
    def get_conflict_matrix(self) -> dict:
        """
        Generate conflict matrix representation.
        
        Returns:
            Dictionary mapping (course1, course2) -> conflict_count
            
        Time Complexity: O(E)
        Space Complexity: O(E)
        """
        if not self.graph:
            return {}
        
        conflict_matrix = {}
        for u, v, data in self.graph.edges(data=True):
            weight = data.get('weight', 1)
            conflict_matrix[(u, v)] = weight
            conflict_matrix[(v, u)] = weight
        
        return conflict_matrix
    
    def get_course_conflicts(self, course_id: str) -> Set[str]:
        """
        Get all courses that conflict with given course.
        
        Args:
            course_id: Course identifier
            
        Returns:
            Set of conflicting course IDs
            
        Time Complexity: O(degree(course))
        """
        if not self.graph or course_id not in self.graph:
            return set()
        
        return set(self.graph.neighbors(course_id))
    
    def get_conflict_intensity(self, course1: str, course2: str) -> int:
        """
        Get number of students causing conflict between two courses.
        
        Args:
            course1: First course ID
            course2: Second course ID
            
        Returns:
            Number of students enrolled in both courses
            
        Time Complexity: O(1)
        """
        if not self.graph or not self.graph.has_edge(course1, course2):
            return 0
        
        return self.graph[course1][course2].get('weight', 0)
    
    def get_graph_statistics(self) -> dict:
        """
        Calculate graph statistics for analysis.
        
        Returns:
            Dictionary with graph metrics
            
        Time Complexity: O(V + E)
        """
        if not self.graph:
            return {}
        
        num_nodes = self.graph.number_of_nodes()
        num_edges = self.graph.number_of_edges()
        
        # Calculate density
        max_edges = num_nodes * (num_nodes - 1) / 2
        density = num_edges / max_edges if max_edges > 0 else 0
        
        # Degree statistics
        degrees = [d for _, d in self.graph.degree()]
        avg_degree = sum(degrees) / len(degrees) if degrees else 0
        max_degree = max(degrees) if degrees else 0
        
        # Calculate chromatic number lower bound (max clique size)
        try:
            # This is computationally expensive, so we approximate
            max_clique = len(nx.approximation.max_clique(self.graph))
        except:
            max_clique = max_degree + 1
        
        return {
            'num_nodes': num_nodes,
            'num_edges': num_edges,
            'density': density,
            'avg_degree': avg_degree,
            'max_degree': max_degree,
            'chromatic_lower_bound': max_clique,
            'is_connected': nx.is_connected(self.graph)
        }
    
    def visualize_graph(self, output_path='results/conflict_graph.png'):
        """
        Create visual representation of conflict graph.
        
        Args:
            output_path: Path to save visualization
            
        Note: Only suitable for small graphs (< 50 nodes)
        """
        if not self.graph:
            return
        
        import matplotlib.pyplot as plt
        
        plt.figure(figsize=(12, 8))
        
        # Use spring layout for better visualization
        pos = nx.spring_layout(self.graph, k=2, iterations=50)
        
        # Draw nodes
        nx.draw_networkx_nodes(
            self.graph, pos,
            node_color='lightblue',
            node_size=500,
            alpha=0.9
        )
        
        # Draw edges with varying thickness based on conflict intensity
        edges = self.graph.edges()
        weights = [self.graph[u][v].get('weight', 1) for u, v in edges]
        max_weight = max(weights) if weights else 1
        
        nx.draw_networkx_edges(
            self.graph, pos,
            width=[w / max_weight * 3 for w in weights],
            alpha=0.5
        )
        
        # Draw labels
        nx.draw_networkx_labels(
            self.graph, pos,
            font_size=8,
            font_weight='bold'
        )
        
        plt.title("Course Conflict Graph", fontsize=16, fontweight='bold')
        plt.axis('off')
        plt.tight_layout()
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()
        
        print(f"✓ Graph visualization saved to {output_path}")


# Example usage and testing
if __name__ == "__main__":
    # Sample data
    courses = ['CS101', 'CS102', 'CS103', 'CS104', 'CS105']
    enrollments = [
        ('S1', 'CS101'), ('S1', 'CS102'), ('S1', 'CS103'),
        ('S2', 'CS101'), ('S2', 'CS104'),
        ('S3', 'CS102'), ('S3', 'CS103'), ('S3', 'CS105'),
        ('S4', 'CS104'), ('S4', 'CS105'),
        ('S5', 'CS101'), ('S5', 'CS105')
    ]
    
    # Build graph
    builder = ConflictGraphBuilder()
    graph = builder.build_graph(courses, enrollments)
    
    # Display statistics
    stats = builder.get_graph_statistics()
    print("Graph Statistics:")
    print(f"  Nodes (courses): {stats['num_nodes']}")
    print(f"  Edges (conflicts): {stats['num_edges']}")
    print(f"  Density: {stats['density']:.4f}")
    print(f"  Average degree: {stats['avg_degree']:.2f}")
    print(f"  Max degree: {stats['max_degree']}")
    print(f"  Chromatic lower bound: {stats['chromatic_lower_bound']}")
    
    # Show conflicts for a specific course
    print(f"\nConflicts for CS101:")
    conflicts = builder.get_course_conflicts('CS101')
    for course in conflicts:
        intensity = builder.get_conflict_intensity('CS101', course)
        print(f"  {course}: {intensity} student(s)")