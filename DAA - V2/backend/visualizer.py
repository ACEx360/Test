"""
Result Visualizer Module
Creates charts and graphs for analyzing scheduling results.

Visualizations:
1. Algorithm comparison bar charts
2. Schedule Gantt charts
3. Convergence plots
4. Performance heatmaps

Uses Matplotlib for generating publication-quality figures.
"""

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
from typing import Dict, List
from collections import defaultdict
import seaborn as sns


class ResultVisualizer:
    """
    Generates visualizations for exam scheduling results.
    
    Creates professional charts for reports and presentations.
    """
    
    def __init__(self, style='seaborn-v0_8-darkgrid'):
        """
        Initialize visualizer.
        
        Args:
            style: Matplotlib style to use
        """
        try:
            plt.style.use(style)
        except:
            plt.style.use('default')
        
        # Color schemes
        self.colors = {
            'DSatur': '#2E86AB',
            'Backtracking': '#A23B72',
            'Genetic Algorithm': '#F18F01'
        }
        
        self.metric_colors = {
            'execution_time': '#E63946',
            'memory_used': '#457B9D',
            'num_slots': '#2A9D8F',
            'conflicts': '#E9C46A',
            'fairness_score': '#F4A261'
        }
    
    def plot_comparison(self, 
                       results: Dict[str, Dict],
                       output_path='results/algorithm_comparison.png'):
        """
        Create multi-metric comparison bar chart.
        
        Args:
            results: Algorithm results dictionary
            output_path: Path to save figure
            
        Time Complexity: O(A × M) where A=algorithms, M=metrics
        """
        # Filter successful results
        successful = {
            name: res for name, res in results.items()
            if res.get('success', False)
        }
        
        if not successful:
            print("No successful results to visualize")
            return
        
        # Metrics to plot
        metrics = [
            ('execution_time', 'Execution Time (s)', False),
            ('memory_used', 'Memory Usage (MB)', False),
            ('num_slots', 'Time Slots Used', False),
            ('conflicts', 'Conflicts', False),
            ('fairness_score', 'Fairness Score', True)  # True = higher is better
        ]
        
        fig, axes = plt.subplots(2, 3, figsize=(18, 10))
        axes = axes.flatten()
        
        algorithms = list(successful.keys())
        
        for idx, (metric, label, higher_better) in enumerate(metrics):
            ax = axes[idx]
            
            values = [successful[algo].get(metric, 0) for algo in algorithms]
            colors = [self.colors.get(algo, '#95a5a6') for algo in algorithms]
            
            bars = ax.bar(algorithms, values, color=colors, alpha=0.8, edgecolor='black')
            
            # Highlight best
            if higher_better:
                best_idx = np.argmax(values)
            else:
                best_idx = np.argmin(values)
            bars[best_idx].set_edgecolor('gold')
            bars[best_idx].set_linewidth(3)
            
            ax.set_ylabel(label, fontsize=11, fontweight='bold')
            ax.set_title(label, fontsize=12, fontweight='bold')
            ax.tick_params(axis='x', rotation=45)
            ax.grid(axis='y', alpha=0.3)
            
            # Add value labels on bars
            for bar, value in zip(bars, values):
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height,
                       f'{value:.3f}' if isinstance(value, float) else str(value),
                       ha='center', va='bottom', fontsize=9)
        
        # Hide extra subplot
        axes[-1].axis('off')
        
        plt.suptitle('Algorithm Performance Comparison', 
                    fontsize=16, fontweight='bold', y=0.98)
        plt.tight_layout()
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()
        
        print(f"✓ Comparison chart saved to {output_path}")
    
    def plot_schedule(self,
                     schedule: Dict[str, int],
                     title='Exam Schedule',
                     output_path='results/schedule.png'):
        """
        Create Gantt-style schedule visualization.
        
        Args:
            schedule: Course -> time_slot mapping
            title: Chart title
            output_path: Path to save figure
            
        Time Complexity: O(V) where V=number of courses
        """
        if not schedule:
            print("No schedule to visualize")
            return
        
        # Group courses by slot
        slots = defaultdict(list)
        for course, slot in schedule.items():
            slots[slot].append(course)
        
        # Prepare data
        num_slots = len(slots)
        slot_ids = sorted(slots.keys())
        
        fig, ax = plt.subplots(figsize=(14, max(8, num_slots * 0.5)))
        
        # Color palette
        colors = plt.cm.Set3(np.linspace(0, 1, num_slots))
        
        y_pos = 0
        y_labels = []
        y_ticks = []
        
        for idx, slot in enumerate(slot_ids):
            courses = sorted(slots[slot])
            color = colors[idx]
            
            for course in courses:
                # Draw bar
                ax.barh(y_pos, 1, left=slot, height=0.8, 
                       color=color, edgecolor='black', linewidth=1)
                
                # Add course label
                ax.text(slot + 0.5, y_pos, course,
                       ha='center', va='center', fontsize=9, fontweight='bold')
                
                y_labels.append(course)
                y_ticks.append(y_pos)
                y_pos += 1
        
        # Formatting
        ax.set_xlabel('Time Slot', fontsize=12, fontweight='bold')
        ax.set_ylabel('Courses', fontsize=12, fontweight='bold')
        ax.set_title(title, fontsize=14, fontweight='bold', pad=20)
        
        ax.set_yticks(y_ticks)
        ax.set_yticklabels(y_labels, fontsize=8)
        
        ax.set_xticks(slot_ids)
        ax.set_xticklabels([f'Slot {s}' for s in slot_ids])
        
        ax.set_xlim(-0.5, num_slots - 0.5)
        ax.grid(axis='x', alpha=0.3, linestyle='--')
        
        # Add legend
        legend_elements = [mpatches.Patch(facecolor=colors[i], edgecolor='black',
                                         label=f'Slot {slot}')
                          for i, slot in enumerate(slot_ids)]
        ax.legend(handles=legend_elements, loc='upper right', 
                 fontsize=9, title='Time Slots')
        
        plt.tight_layout()
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()
        
        print(f"✓ Schedule visualization saved to {output_path}")
    
    def plot_performance_radar(self,
                              results: Dict[str, Dict],
                              output_path='results/radar_chart.png'):
        """
        Create radar chart comparing algorithms on multiple metrics.
        
        Args:
            results: Algorithm results
            output_path: Output file path
        """
        successful = {
            name: res for name, res in results.items()
            if res.get('success', False)
        }
        
        if not successful:
            return
        
        # Normalize metrics to 0-1 scale
        metrics = ['execution_time', 'memory_used', 'num_slots', 'conflicts', 'fairness_score']
        metric_labels = ['Speed', 'Memory\nEfficiency', 'Compactness', 'Accuracy', 'Fairness']
        
        fig, ax = plt.subplots(figsize=(10, 10), subplot_kw=dict(projection='polar'))
        
        angles = np.linspace(0, 2 * np.pi, len(metrics), endpoint=False).tolist()
        angles += angles[:1]  # Complete the circle
        
        for algo_name, res in successful.items():
            values = []
            
            # Normalize each metric (invert for time/memory/slots/conflicts)
            all_times = [r.get('execution_time', 0) for r in successful.values()]
            all_memory = [r.get('memory_used', 0) for r in successful.values()]
            all_slots = [r.get('num_slots', 0) for r in successful.values()]
            all_conflicts = [r.get('conflicts', 0) for r in successful.values()]
            
            max_time = max(all_times) if max(all_times) > 0 else 1
            max_memory = max(all_memory) if max(all_memory) > 0 else 1
            max_slots = max(all_slots) if max(all_slots) > 0 else 1
            max_conflicts = max(all_conflicts) if max(all_conflicts) > 0 else 1
            
            values.append(1 - res.get('execution_time', 0) / max_time)
            values.append(1 - res.get('memory_used', 0) / max_memory)
            values.append(1 - res.get('num_slots', 0) / max_slots)
            values.append(1 - res.get('conflicts', 0) / max_conflicts if max_conflicts > 0 else 1)
            values.append(res.get('fairness_score', 0))
            
            values += values[:1]  # Complete the circle
            
            color = self.colors.get(algo_name, '#95a5a6')
            ax.plot(angles, values, 'o-', linewidth=2, label=algo_name, color=color)
            ax.fill(angles, values, alpha=0.15, color=color)
        
        ax.set_xticks(angles[:-1])
        ax.set_xticklabels(metric_labels, fontsize=11)
        ax.set_ylim(0, 1)
        ax.set_yticks([0.2, 0.4, 0.6, 0.8, 1.0])
        ax.set_yticklabels(['0.2', '0.4', '0.6', '0.8', '1.0'], fontsize=9)
        ax.grid(True, alpha=0.3)
        
        plt.legend(loc='upper right', bbox_to_anchor=(1.3, 1.1), fontsize=11)
        plt.title('Algorithm Performance Radar Chart', 
                 fontsize=14, fontweight='bold', pad=20)
        
        plt.tight_layout()
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()
        
        print(f"✓ Radar chart saved to {output_path}")
    
    def plot_slot_distribution(self,
                               schedule: Dict[str, int],
                               output_path='results/slot_distribution.png'):
        """
        Visualize distribution of courses across time slots.
        
        Args:
            schedule: Course -> time_slot mapping
            output_path: Output file path
        """
        if not schedule:
            return
        
        # Count courses per slot
        slot_counts = defaultdict(int)
        for _, slot in schedule.items():
            slot_counts[slot] += 1
        
        slots = sorted(slot_counts.keys())
        counts = [slot_counts[s] for s in slots]
        
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
        
        # Bar chart
        bars = ax1.bar(slots, counts, color='#3498db', alpha=0.8, edgecolor='black')
        ax1.set_xlabel('Time Slot', fontsize=12, fontweight='bold')
        ax1.set_ylabel('Number of Courses', fontsize=12, fontweight='bold')
        ax1.set_title('Courses per Time Slot', fontsize=13, fontweight='bold')
        ax1.grid(axis='y', alpha=0.3)
        
        # Add value labels
        for bar, count in zip(bars, counts):
            height = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width()/2., height,
                    f'{count}', ha='center', va='bottom', fontsize=10, fontweight='bold')
        
        # Pie chart
        colors_pie = plt.cm.Set3(np.linspace(0, 1, len(slots)))
        wedges, texts, autotexts = ax2.pie(counts, labels=[f'Slot {s}' for s in slots],
                                           autopct='%1.1f%%', startangle=90,
                                           colors=colors_pie)
        
        for autotext in autotexts:
            autotext.set_color('white')
            autotext.set_fontweight('bold')
            autotext.set_fontsize(10)
        
        ax2.set_title('Distribution Percentage', fontsize=13, fontweight='bold')
        
        plt.suptitle('Time Slot Distribution Analysis', fontsize=15, fontweight='bold')
        plt.tight_layout()
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()
        
        print(f"✓ Slot distribution chart saved to {output_path}")


# Example usage
if __name__ == "__main__":
    # Mock data
    mock_results = {
        'DSatur': {
            'execution_time': 0.0023,
            'memory_used': 12.5,
            'num_slots': 3,
            'conflicts': 0,
            'fairness_score': 0.85,
            'success': True,
            'schedule': {'CS101': 0, 'CS102': 1, 'CS103': 2, 'CS104': 0, 'CS105': 1}
        },
        'Backtracking': {
            'execution_time': 0.1542,
            'memory_used': 15.2,
            'num_slots': 3,
            'conflicts': 0,
            'fairness_score': 0.85,
            'success': True,
            'schedule': {}
        },
        'Genetic Algorithm': {
            'execution_time': 0.0856,
            'memory_used': 18.7,
            'num_slots': 4,
            'conflicts': 0,
            'fairness_score': 0.92,
            'success': True,
            'schedule': {}
        }
    }
    
    visualizer = ResultVisualizer()
    
    # Generate visualizations
    visualizer.plot_comparison(mock_results)
    visualizer.plot_schedule(mock_results['DSatur']['schedule'])
    visualizer.plot_performance_radar(mock_results)
    visualizer.plot_slot_distribution(mock_results['DSatur']['schedule'])
    
    print("\n✓ All visualizations generated successfully!")