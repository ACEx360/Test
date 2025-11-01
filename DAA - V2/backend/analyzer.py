"""
Performance Analyzer Module
Compares and evaluates scheduling algorithms.

Metrics:
- Execution time
- Memory usage
- Solution quality (conflicts, fairness)
- Scalability

Time Complexity: O(E) for conflict counting, O(V) for fairness
Space Complexity: O(1) for analysis operations
"""

import networkx as nx
import psutil
import os
from typing import Dict, List
from collections import defaultdict
import numpy as np


class PerformanceAnalyzer:
    """
    Analyzes and compares scheduling algorithm performance.
    
    Evaluates algorithms on multiple dimensions:
    1. Time complexity (execution time)
    2. Space complexity (memory usage)
    3. Solution quality (optimality, conflicts)
    4. Fairness (distribution of exams across slots)
    """
    
    def __init__(self):
        """Initialize analyzer."""
        self.process = psutil.Process(os.getpid())
    
    def get_memory_usage(self) -> float:
        """
        Get current memory usage in MB.
        
        Returns:
            Memory usage in megabytes
            
        Time Complexity: O(1)
        """
        mem_info = self.process.memory_info()
        return mem_info.rss / (1024 * 1024)  # Convert bytes to MB
    
    def count_conflicts(self, 
                       schedule: Dict[str, int],
                       graph: nx.Graph) -> int:
        """
        Count number of scheduling conflicts.
        
        A conflict occurs when two adjacent nodes (conflicting courses)
        are assigned the same color (time slot).
        
        Args:
            schedule: Course -> time_slot mapping
            graph: Conflict graph
            
        Returns:
            Number of conflicts
            
        Time Complexity: O(E) where E = number of edges
        """
        conflicts = 0
        
        for u, v in graph.edges():
            if schedule.get(u) == schedule.get(v):
                conflicts += 1
        
        return conflicts
    
    def calculate_fairness(self, schedule: Dict[str, int]) -> float:
        """
        Calculate fairness score using coefficient of variation.
        
        Fairness = how evenly courses are distributed across time slots.
        Lower CV = more fair distribution.
        
        Args:
            schedule: Course -> time_slot mapping
            
        Returns:
            Fairness score (0-1, higher is better)
            
        Time Complexity: O(V) where V = number of courses
        """
        if not schedule:
            return 0.0
        
        # Count courses per slot
        slot_counts = defaultdict(int)
        for course, slot in schedule.items():
            slot_counts[slot] += 1
        
        counts = list(slot_counts.values())
        
        if len(counts) <= 1:
            return 1.0
        
        # Calculate coefficient of variation
        mean = np.mean(counts)
        std = np.std(counts)
        
        if mean == 0:
            return 0.0
        
        cv = std / mean
        
        # Convert to fairness score (0-1, higher is better)
        # CV of 0 = perfect fairness (score = 1)
        # CV of 1 = poor fairness (score ≈ 0.5)
        fairness = 1 / (1 + cv)
        
        return fairness
    
    def calculate_optimality(self,
                           schedule: Dict[str, int],
                           graph: nx.Graph) -> float:
        """
        Calculate optimality relative to chromatic number lower bound.
        
        Lower bound = max(max_degree + 1, max_clique_size)
        Optimality = lower_bound / colors_used
        
        Args:
            schedule: Course -> time_slot mapping
            graph: Conflict graph
            
        Returns:
            Optimality score (0-1, higher is better)
            
        Time Complexity: O(V + E)
        """
        if not schedule:
            return 0.0
        
        colors_used = len(set(schedule.values()))
        
        # Calculate lower bound
        max_degree = max(graph.degree(v) for v in graph.nodes()) if graph.nodes() else 0
        lower_bound = max_degree + 1
        
        # Optimality score
        optimality = lower_bound / colors_used if colors_used > 0 else 0
        
        return min(optimality, 1.0)  # Cap at 1.0
    
    def calculate_spread(self, schedule: Dict[str, int]) -> Dict[str, float]:
        """
        Calculate temporal spread statistics.
        
        Returns:
            Dictionary with spread metrics
            
        Time Complexity: O(V)
        """
        if not schedule:
            return {}
        
        slot_counts = defaultdict(int)
        for _, slot in schedule.items():
            slot_counts[slot] += 1
        
        counts = list(slot_counts.values())
        
        return {
            'num_slots': len(slot_counts),
            'avg_courses_per_slot': np.mean(counts),
            'max_courses_per_slot': max(counts),
            'min_courses_per_slot': min(counts),
            'std_courses_per_slot': np.std(counts)
        }
    
    def compare_algorithms(self, results: Dict[str, Dict]) -> Dict[str, Dict]:
        """
        Generate comprehensive comparison of algorithms.
        
        Args:
            results: Dictionary with algorithm results
                {
                    'AlgorithmName': {
                        'schedule': {...},
                        'execution_time': float,
                        'memory_used': float,
                        'num_slots': int,
                        'conflicts': int,
                        'fairness_score': float,
                        'success': bool
                    }
                }
            
        Returns:
            Comparison analysis dictionary
            
        Time Complexity: O(A × (V + E)) where A = number of algorithms
        """
        comparison = {
            'summary': {},
            'rankings': {},
            'best_in_category': {}
        }
        
        # Filter successful results
        successful = {
            name: res for name, res in results.items()
            if res.get('success', False)
        }
        
        if not successful:
            return comparison
        
        # Summary statistics
        comparison['summary'] = {
            name: {
                'execution_time': res.get('execution_time', 0),
                'memory_used': res.get('memory_used', 0),
                'num_slots': res.get('num_slots', 0),
                'conflicts': res.get('conflicts', 0),
                'fairness_score': res.get('fairness_score', 0)
            }
            for name, res in successful.items()
        }
        
        # Rankings (1 = best)
        metrics = ['execution_time', 'memory_used', 'num_slots', 'conflicts']
        
        for metric in metrics:
            # Lower is better for these metrics
            sorted_algos = sorted(
                successful.items(),
                key=lambda x: x[1].get(metric, float('inf'))
            )
            comparison['rankings'][metric] = {
                name: rank + 1
                for rank, (name, _) in enumerate(sorted_algos)
            }
        
        # Fairness ranking (higher is better)
        sorted_fairness = sorted(
            successful.items(),
            key=lambda x: x[1].get('fairness_score', 0),
            reverse=True
        )
        comparison['rankings']['fairness_score'] = {
            name: rank + 1
            for rank, (name, _) in enumerate(sorted_fairness)
        }
        
        # Best in category
        comparison['best_in_category'] = {
            'fastest': min(successful.items(), 
                          key=lambda x: x[1].get('execution_time', float('inf')))[0],
            'most_memory_efficient': min(successful.items(),
                                        key=lambda x: x[1].get('memory_used', float('inf')))[0],
            'fewest_slots': min(successful.items(),
                               key=lambda x: x[1].get('num_slots', float('inf')))[0],
            'fewest_conflicts': min(successful.items(),
                                   key=lambda x: x[1].get('conflicts', float('inf')))[0],
            'most_fair': max(successful.items(),
                           key=lambda x: x[1].get('fairness_score', 0))[0]
        }
        
        # Overall score (weighted average of normalized metrics)
        comparison['overall_scores'] = self._calculate_overall_scores(successful)
        
        return comparison
    
    def _calculate_overall_scores(self, results: Dict[str, Dict]) -> Dict[str, float]:
        """
        Calculate weighted overall score for each algorithm.
        
        Weights:
        - Solution quality (40%): slots, conflicts, fairness
        - Performance (30%): execution time
        - Efficiency (30%): memory usage
        
        Args:
            results: Algorithm results
            
        Returns:
            Dictionary mapping algorithm -> overall_score (0-100)
            
        Time Complexity: O(A) where A = number of algorithms
        """
        if not results:
            return {}
        
        scores = {}
        
        # Normalize metrics (0-1 scale, 1 is best)
        all_times = [r.get('execution_time', float('inf')) for r in results.values()]
        all_memory = [r.get('memory_used', float('inf')) for r in results.values()]
        all_slots = [r.get('num_slots', float('inf')) for r in results.values()]
        all_conflicts = [r.get('conflicts', float('inf')) for r in results.values()]
        all_fairness = [r.get('fairness_score', 0) for r in results.values()]
        
        max_time = max(all_times) if all_times else 1
        max_memory = max(all_memory) if all_memory else 1
        max_slots = max(all_slots) if all_slots else 1
        max_conflicts = max(all_conflicts) if all_conflicts else 1
        
        for name, res in results.items():
            # Normalize (invert for metrics where lower is better)
            time_score = 1 - (res.get('execution_time', max_time) / max_time)
            memory_score = 1 - (res.get('memory_used', max_memory) / max_memory)
            slots_score = 1 - (res.get('num_slots', max_slots) / max_slots)
            conflicts_score = 1 - (res.get('conflicts', max_conflicts) / max_conflicts)
            fairness_score = res.get('fairness_score', 0)
            
            # Weighted overall score
            overall = (
                0.15 * slots_score +       # 15% - number of slots
                0.15 * conflicts_score +   # 15% - conflicts
                0.10 * fairness_score +    # 10% - fairness
                0.30 * time_score +        # 30% - execution time
                0.30 * memory_score        # 30% - memory
            )
            
            scores[name] = overall * 100  # Scale to 0-100
        
        return scores
    
    def generate_report(self, 
                       results: Dict[str, Dict],
                       graph: nx.Graph,
                       output_path='results/analysis_report.txt'):
        """
        Generate detailed text report.
        
        Args:
            results: Algorithm results
            graph: Conflict graph
            output_path: Output file path
            
        Time Complexity: O(A × (V + E))
        """
        comparison = self.compare_algorithms(results)
        
        report_lines = []
        report_lines.append("=" * 80)
        report_lines.append("SMART EXAM SCHEDULER - PERFORMANCE ANALYSIS REPORT")
        report_lines.append("=" * 80)
        report_lines.append("")
        
        # Graph statistics
        report_lines.append("PROBLEM INSTANCE:")
        report_lines.append("-" * 80)
        report_lines.append(f"  Courses (nodes):     {graph.number_of_nodes()}")
        report_lines.append(f"  Conflicts (edges):   {graph.number_of_edges()}")
        max_deg = max(graph.degree(v) for v in graph.nodes()) if graph.nodes() else 0
        report_lines.append(f"  Maximum degree:      {max_deg}")
        report_lines.append(f"  Graph density:       {nx.density(graph):.4f}")
        report_lines.append("")
        
        # Algorithm comparison
        report_lines.append("ALGORITHM PERFORMANCE:")
        report_lines.append("-" * 80)
        
        if comparison['summary']:
            # Header
            header = f"{'Algorithm':<25} {'Time(s)':<12} {'Memory(MB)':<12} {'Slots':<8} {'Conflicts':<10} {'Fairness':<10}"
            report_lines.append(header)
            report_lines.append("-" * 80)
            
            # Data rows
            for name, metrics in comparison['summary'].items():
                row = (f"{name:<25} "
                      f"{metrics['execution_time']:<12.4f} "
                      f"{metrics['memory_used']:<12.2f} "
                      f"{metrics['num_slots']:<8} "
                      f"{metrics['conflicts']:<10} "
                      f"{metrics['fairness_score']:<10.4f}")
                report_lines.append(row)
        
        report_lines.append("")
        
        # Rankings
        report_lines.append("RANKINGS:")
        report_lines.append("-" * 80)
        
        if comparison['rankings']:
            for metric, rankings in comparison['rankings'].items():
                report_lines.append(f"\n{metric.replace('_', ' ').title()}:")
                for rank, (algo, pos) in enumerate(sorted(rankings.items(), 
                                                          key=lambda x: x[1]), 1):
                    medal = "🥇" if pos == 1 else "🥈" if pos == 2 else "🥉" if pos == 3 else "  "
                    report_lines.append(f"  {medal} Rank {pos}: {algo}")
        
        report_lines.append("")
        
        # Best in category
        report_lines.append("BEST IN CATEGORY:")
        report_lines.append("-" * 80)
        
        if comparison['best_in_category']:
            for category, algo in comparison['best_in_category'].items():
                report_lines.append(f"  {category.replace('_', ' ').title():<30}: {algo}")
        
        report_lines.append("")
        
        # Overall scores
        report_lines.append("OVERALL SCORES (0-100):")
        report_lines.append("-" * 80)
        
        if comparison['overall_scores']:
            sorted_scores = sorted(comparison['overall_scores'].items(),
                                  key=lambda x: x[1],
                                  reverse=True)
            
            for rank, (algo, score) in enumerate(sorted_scores, 1):
                stars = "★" * int(score / 20)
                report_lines.append(f"  {rank}. {algo:<25}: {score:>6.2f} {stars}")
        
        report_lines.append("")
        report_lines.append("=" * 80)
        
        # Write to file
        report_text = "\n".join(report_lines)
        
        with open(output_path, 'w') as f:
            f.write(report_text)
        
        print(report_text)
        print(f"\n✓ Report saved to {output_path}")
        
        return report_text
    
    def get_complexity_analysis(self) -> Dict[str, Dict]:
        """
        Return theoretical complexity analysis for all algorithms.
        
        Returns:
            Dictionary with complexity information
        """
        return {
            'DSatur': {
                'time_complexity': 'O(V²)',
                'space_complexity': 'O(V + E)',
                'best_case': 'O(V log V)',
                'worst_case': 'O(V²)',
                'characteristics': [
                    'Greedy heuristic',
                    'Fast for large graphs',
                    'Near-optimal solutions',
                    'Deterministic'
                ]
            },
            'Backtracking': {
                'time_complexity': 'O(k^V)',
                'space_complexity': 'O(V)',
                'best_case': 'O(V × E)',
                'worst_case': 'O(k^V)',
                'characteristics': [
                    'Exact algorithm',
                    'Guarantees optimality',
                    'Exponential time',
                    'Not scalable for large graphs'
                ]
            },
            'Genetic Algorithm': {
                'time_complexity': 'O(G × P × N)',
                'space_complexity': 'O(P × N)',
                'best_case': 'O(G × P × N)',
                'worst_case': 'O(G × P × N × E)',
                'characteristics': [
                    'Metaheuristic',
                    'Good for complex problems',
                    'Tunable parameters',
                    'Non-deterministic'
                ]
            }
        }


# Example usage
if __name__ == "__main__":
    # Create mock results
    mock_results = {
        'DSatur': {
            'schedule': {'CS101': 0, 'CS102': 1, 'CS103': 0},
            'execution_time': 0.0023,
            'memory_used': 12.5,
            'num_slots': 2,
            'conflicts': 0,
            'fairness_score': 0.85,
            'success': True
        },
        'Backtracking': {
            'schedule': {'CS101': 0, 'CS102': 1, 'CS103': 0},
            'execution_time': 0.1542,
            'memory_used': 15.2,
            'num_slots': 2,
            'conflicts': 0,
            'fairness_score': 0.85,
            'success': True
        },
        'Genetic Algorithm': {
            'schedule': {'CS101': 0, 'CS102': 1, 'CS103': 2},
            'execution_time': 0.0856,
            'memory_used': 18.7,
            'num_slots': 3,
            'conflicts': 0,
            'fairness_score': 0.92,
            'success': True
        }
    }
    
    # Create mock graph
    G = nx.Graph()
    G.add_nodes_from(['CS101', 'CS102', 'CS103'])
    G.add_edges_from([('CS101', 'CS102')])
    
    # Run analysis
    analyzer = PerformanceAnalyzer()
    comparison = analyzer.compare_algorithms(mock_results)
    
    print("Comparison Results:")
    print(f"Best in category: {comparison['best_in_category']}")
    print(f"Overall scores: {comparison['overall_scores']}")
    
    # Generate report
    analyzer.generate_report(mock_results, G)