"""
Quick Demo Script
Demonstrates all features of the Smart Exam Scheduler system.

Run this to see the complete workflow in action.
"""

import os
import sys
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).parent
sys.path.insert(0, str(PROJECT_ROOT))

from backend.data_loader import DataLoader
from backend.conflict_graph import ConflictGraphBuilder
from scheduling_engine.dsatur import DSaturScheduler
from scheduling_engine.backtracking import BacktrackingScheduler
from scheduling_engine.genetic_algorithm import GeneticAlgorithmScheduler
from backend.analyzer import PerformanceAnalyzer
from backend.visualizer import ResultVisualizer
import time


def print_header(text):
    """Print formatted section header."""
    print("\n" + "=" * 70)
    print(f"  {text}")
    print("=" * 70 + "\n")


def demo_data_loading():
    """Demonstrate data loading and statistics."""
    print_header("DEMO 1: Data Loading")
    
    loader = DataLoader()
    
    # Generate sample data
    print("Generating sample enrollment data...")
    data_path = 'data/demo_enrollments.csv'
    loader.generate_sample_data(
        output_path=data_path,
        num_students=30,
        num_courses=8
    )
    
    # Load data
    print("\nLoading data from CSV...")
    students, courses, enrollments = loader.load_csv(data_path)
    
    # Display statistics
    stats = loader.get_statistics()
    print("\n📊 Dataset Statistics:")
    print(f"  • Total students: {stats['num_students']}")
    print(f"  • Total courses: {stats['num_courses']}")
    print(f"  • Total enrollments: {stats['num_enrollments']}")
    print(f"  • Avg courses per student: {stats['avg_courses_per_student']:.2f}")
    print(f"  • Max courses per student: {stats['max_courses_per_student']}")
    
    return students, courses, enrollments


def demo_conflict_graph(courses, enrollments):
    """Demonstrate conflict graph construction."""
    print_header("DEMO 2: Conflict Graph Construction")
    
    builder = ConflictGraphBuilder()
    
    print("Building conflict graph from enrollments...")
    graph = builder.build_graph(courses, enrollments)
    
    # Display graph statistics
    stats = builder.get_graph_statistics()
    print("\n📈 Graph Properties:")
    print(f"  • Nodes (courses): {stats['num_nodes']}")
    print(f"  • Edges (conflicts): {stats['num_edges']}")
    print(f"  • Graph density: {stats['density']:.4f}")
    print(f"  • Average degree: {stats['avg_degree']:.2f}")
    print(f"  • Maximum degree: {stats['max_degree']}")
    print(f"  • Chromatic lower bound: {stats['chromatic_lower_bound']}")
    
    # Show example conflicts
    if courses:
        sample_course = courses[0]
        conflicts = builder.get_course_conflicts(sample_course)
        print(f"\n  Example - {sample_course} conflicts with: {len(conflicts)} courses")
        if conflicts:
            print(f"    {', '.join(list(conflicts)[:5])}" + 
                  (f" ... and {len(conflicts)-5} more" if len(conflicts) > 5 else ""))
    
    return graph


def demo_algorithms(graph):
    """Demonstrate all scheduling algorithms."""
    print_header("DEMO 3: Scheduling Algorithms")
    
    results = {}
    
    # DSatur
    print("🔷 Running DSatur Algorithm...")
    dsatur = DSaturScheduler()
    start = time.time()
    schedule_dsatur = dsatur.schedule(graph)
    time_dsatur = time.time() - start
    
    print(f"  ✓ Time: {time_dsatur:.4f}s")
    print(f"  ✓ Slots used: {dsatur.get_chromatic_number()}")
    print(f"  ✓ Valid: {dsatur.verify_coloring()}")
    
    results['DSatur'] = {
        'schedule': schedule_dsatur,
        'time': time_dsatur,
        'slots': dsatur.get_chromatic_number()
    }
    
    # Backtracking (with timeout for demo)
    print("\n🔶 Running Backtracking Algorithm...")
    backtrack = BacktrackingScheduler(timeout=5)
    start = time.time()
    schedule_backtrack = backtrack.schedule(graph)
    time_backtrack = time.time() - start
    
    print(f"  ✓ Time: {time_backtrack:.4f}s")
    print(f"  ✓ Slots used: {backtrack.get_chromatic_number()}")
    print(f"  ✓ Valid: {backtrack.verify_solution()}")
    
    results['Backtracking'] = {
        'schedule': schedule_backtrack,
        'time': time_backtrack,
        'slots': backtrack.get_chromatic_number()
    }
    
    # Genetic Algorithm
    print("\n🔸 Running Genetic Algorithm...")
    ga = GeneticAlgorithmScheduler(
        population_size=50,
        generations=200,
        crossover_rate=0.8,
        mutation_rate=0.1
    )
    start = time.time()
    schedule_ga = ga.schedule(graph)
    time_ga = time.time() - start
    
    print(f"  ✓ Time: {time_ga:.4f}s")
    print(f"  ✓ Slots used: {len(set(schedule_ga.values()))}")
    print(f"  ✓ Final fitness: {ga.best_fitness}")
    
    results['Genetic Algorithm'] = {
        'schedule': schedule_ga,
        'time': time_ga,
        'slots': len(set(schedule_ga.values()))
    }
    
    return results


def demo_analysis(results, graph):
    """Demonstrate performance analysis."""
    print_header("DEMO 4: Performance Analysis")
    
    analyzer = PerformanceAnalyzer()
    
    # Analyze each algorithm
    analysis_results = {}
    
    for algo_name, res in results.items():
        schedule = res['schedule']
        
        conflicts = analyzer.count_conflicts(schedule, graph)
        fairness = analyzer.calculate_fairness(schedule)
        optimality = analyzer.calculate_optimality(schedule, graph)
        
        analysis_results[algo_name] = {
            'schedule': schedule,
            'execution_time': res['time'],
            'memory_used': 10.0,  # Mock value
            'num_slots': res['slots'],
            'conflicts': conflicts,
            'fairness_score': fairness,
            'optimality': optimality,
            'success': True
        }
    
    # Display comparison
    print("📊 Comparative Analysis:")
    print(f"\n{'Metric':<25} {'DSatur':<15} {'Backtracking':<15} {'GA':<15}")
    print("-" * 70)
    
    metrics = [
        ('Execution Time (s)', 'execution_time', '{:.4f}'),
        ('Time Slots', 'num_slots', '{}'),
        ('Conflicts', 'conflicts', '{}'),
        ('Fairness Score', 'fairness_score', '{:.4f}'),
        ('Optimality', 'optimality', '{:.4f}')
    ]
    
    for metric_name, metric_key, fmt in metrics:
        row = f"{metric_name:<25}"
        for algo in ['DSatur', 'Backtracking', 'Genetic Algorithm']:
            value = analysis_results[algo].get(metric_key, 0)
            row += fmt.format(value).ljust(15)
        print(row)
    
    # Get complexity info
    print("\n\n🎯 Algorithm Complexity:")
    complexity = analyzer.get_complexity_analysis()
    
    for algo_name, info in complexity.items():
        print(f"\n  {algo_name}:")
        print(f"    Time Complexity:  {info['time_complexity']}")
        print(f"    Space Complexity: {info['space_complexity']}")
        print(f"    Characteristics: {', '.join(info['characteristics'][:2])}")
    
    return analysis_results


def demo_visualization(results):
    """Demonstrate visualization capabilities."""
    print_header("DEMO 5: Visualization")
    
    # Create results directory
    os.makedirs('results', exist_ok=True)
    
    visualizer = ResultVisualizer()
    
    print("Generating visualizations...")
    
    # Algorithm comparison
    print("  📊 Creating comparison charts...")
    visualizer.plot_comparison(results, 'results/demo_comparison.png')
    
    # Schedule visualization
    print("  📅 Creating schedule Gantt chart...")
    best_schedule = results['DSatur']['schedule']
    visualizer.plot_schedule(best_schedule, 
                            title='Demo Exam Schedule - DSatur',
                            output_path='results/demo_schedule.png')
    
    # Performance radar
    print("  🎯 Creating performance radar chart...")
    visualizer.plot_performance_radar(results, 'results/demo_radar.png')
    
    # Slot distribution
    print("  📈 Creating slot distribution chart...")
    visualizer.plot_slot_distribution(best_schedule, 'results/demo_distribution.png')
    
    print("\n✅ All visualizations saved to 'results/' directory")


def demo_schedule_display(schedule):
    """Display formatted schedule."""
    print_header("DEMO 6: Final Schedule")
    
    # Group by time slot
    slots = {}
    for course, slot in schedule.items():
        if slot not in slots:
            slots[slot] = []
        slots[slot].append(course)
    
    print("📅 Exam Timetable:")
    print()
    
    for slot in sorted(slots.keys()):
        courses = sorted(slots[slot])
        print(f"  🕐 Time Slot {slot}:")
        for course in courses:
            print(f"      • {course}")
        print()
    
    print(f"  Total time slots needed: {len(slots)}")
    print(f"  Total exams scheduled: {len(schedule)}")


def main():
    """Run complete demo."""
    print("\n" + "=" * 70)
    print("  SMART EXAM SCHEDULER - COMPLETE DEMONSTRATION")
    print("  Design and Analysis of Algorithms Project")
    print("=" * 70)
    
    try:
        # Demo 1: Data Loading
        students, courses, enrollments = demo_data_loading()
        
        # Demo 2: Conflict Graph
        graph = demo_conflict_graph(courses, enrollments)
        
        # Demo 3: Algorithms
        results = demo_algorithms(graph)
        
        # Demo 4: Analysis
        analysis_results = demo_analysis(results, graph)
        
        # Demo 5: Visualization
        demo_visualization(analysis_results)
        
        # Demo 6: Display Schedule
        demo_schedule_display(results['DSatur']['schedule'])
        
        # Success message
        print_header("DEMO COMPLETED SUCCESSFULLY! ✅")
        print("📁 Check the 'results/' directory for generated files:")
        print("  • demo_comparison.png - Algorithm comparison charts")
        print("  • demo_schedule.png - Exam schedule Gantt chart")
        print("  • demo_radar.png - Performance radar chart")
        print("  • demo_distribution.png - Slot distribution analysis")
        print("\n🎉 All features demonstrated successfully!")
        
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()