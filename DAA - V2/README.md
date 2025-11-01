# Smart Exam Scheduler
### Optimized Graph Coloring and Metaheuristic Algorithms

**Design and Analysis of Algorithms (DAA) - Final Year Project**

---

## 📋 Table of Contents
- [Overview](#overview)
- [Features](#features)
- [Project Structure](#project-structure)
- [Installation](#installation)
- [Usage](#usage)
- [Algorithms](#algorithms)
- [Performance Analysis](#performance-analysis)
- [API Documentation](#api-documentation)
- [Results](#results)
- [Contributors](#contributors)

---

## 🎯 Overview

The **Smart Exam Scheduler** is an automated system that generates conflict-free exam timetables using advanced graph coloring algorithms and metaheuristic optimization techniques. It addresses the NP-complete exam scheduling problem by implementing multiple algorithmic strategies and providing comprehensive performance analysis.

### Key Objectives
- **Conflict Resolution**: Ensure no student has overlapping exams
- **Optimization**: Minimize total number of time slots required
- **Fairness**: Distribute exams evenly across time slots
- **Efficiency**: Fast computation even for large datasets
- **Scalability**: Handle varying problem sizes effectively

---

## ✨ Features

### Core Functionality
- ✅ Automatic conflict detection from enrollment data
- ✅ Multiple scheduling algorithms (DSatur, Backtracking, Genetic Algorithm)
- ✅ Intelligent room allocation using bin packing
- ✅ Real-time performance metrics collection
- ✅ Comprehensive comparative analysis
- ✅ Professional visualization charts

### Algorithms Implemented

| Algorithm | Type | Optimality | Speed | Best For |
|-----------|------|------------|-------|----------|
| **DSatur** | Greedy Heuristic | Near-Optimal | ⚡ Fast | Large graphs |
| **Backtracking** | Exact Algorithm | Optimal | 🐌 Slow | Small graphs |
| **Genetic Algorithm** | Metaheuristic | High Quality | ⚡ Moderate | Complex constraints |

### Analysis Features
- Time complexity measurement
- Memory usage tracking
- Conflict detection
- Fairness score calculation
- Multi-dimensional comparison
- Convergence visualization

---

## 📁 Project Structure

```
smart_exam_scheduler/
│
├── main.py                          # Main orchestrator
│
├── backend/
│   ├── __init__.py
│   ├── data_loader.py               # CSV/JSON data loading
│   ├── conflict_graph.py            # Graph construction
│   ├── analyzer.py                  # Performance analysis
│   └── visualizer.py                # Chart generation
│
├── scheduling_engine/
│   ├── __init__.py
│   ├── dsatur.py                    # DSatur algorithm
│   ├── backtracking.py              # Backtracking with pruning
│   ├── genetic_algorithm.py         # Genetic Algorithm + Hybrid
│   └── room_allocator.py            # Room assignment
│
├── data/
│   ├── enrollments.csv              # Sample enrollment data
│   └── sample_data/                 # Additional test datasets
│
├── results/
│   ├── algorithm_comparison.png
│   ├── schedule_*.png
│   ├── analysis_report.txt
│   └── report.json
│
├── demo/
│   └── demo_notebook.ipynb          # Jupyter demonstration
│
├── requirements.txt                 # Python dependencies
└── README.md                        # This file
```

---

## 🚀 Installation

### Prerequisites
- Python 3.10 or higher
- pip package manager

### Step 1: Clone Repository
```bash
git clone https://github.com/yourusername/smart-exam-scheduler.git
cd smart-exam-scheduler
```

### Step 2: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 3: Generate Sample Data (Optional)
```bash
python -c "from backend.data_loader import DataLoader; DataLoader().generate_sample_data()"
```

---

## 💻 Usage

### Basic Usage

Run the complete scheduler with default settings:
```bash
python main.py
```

### Custom Data File
```bash
python main.py --data data/my_enrollments.csv
```

### Programmatic Usage

```python
from main import SmartExamScheduler

# Initialize scheduler
scheduler = SmartExamScheduler('data/enrollments.csv')

# Run complete pipeline
scheduler.run()

# Access results
results = scheduler.results
best_schedule = scheduler.results['DSatur']['schedule']
```

### Individual Algorithm Usage

```python
from backend.data_loader import DataLoader
from backend.conflict_graph import ConflictGraphBuilder
from scheduling_engine.dsatur import DSaturScheduler

# Load data
loader = DataLoader()
students, courses, enrollments = loader.load_csv('data/enrollments.csv')

# Build conflict graph
builder = ConflictGraphBuilder()
graph = builder.build_graph(courses, enrollments)

# Run DSatur
scheduler = DSaturScheduler()
schedule = scheduler.schedule(graph)

print(f"Time slots needed: {len(set(schedule.values()))}")
```

---

## 🧮 Algorithms

### 1. DSatur (Degree of Saturation)

**Type**: Greedy Heuristic  
**Time Complexity**: O(V²)  
**Space Complexity**: O(V + E)

**Algorithm**:
```
1. Color vertex with highest degree first
2. Repeat until all vertices colored:
   a. Select vertex with highest saturation degree
   b. Break ties using degree
   c. Assign smallest available color
   d. Update neighbor saturation degrees
```

**Advantages**:
- Fast execution
- Near-optimal solutions
- Works well on dense graphs
- Deterministic results

**Best For**: Large-scale scheduling (100+ courses)

---

### 2. Backtracking with Forward Checking

**Type**: Exact Algorithm  
**Time Complexity**: O(k^V) - Exponential  
**Space Complexity**: O(V)

**Algorithm**:
```
1. Try coloring vertices incrementally
2. For each vertex:
   a. Try each available color
   b. Check if assignment is safe
   c. Forward check: prune invalid future assignments
   d. Recurse to next vertex
   e. Backtrack if no valid coloring
```

**Advantages**:
- Guarantees optimal solution
- Finds minimum chromatic number
- Uses constraint propagation

**Disadvantages**:
- Exponential time complexity
- Not suitable for large graphs (>20 courses)

**Best For**: Small to medium datasets requiring proven optimality

---

### 3. Genetic Algorithm

**Type**: Metaheuristic  
**Time Complexity**: O(G × P × N)  
**Space Complexity**: O(P × N)

Where:
- G = Generations
- P = Population size
- N = Number of nodes

**Algorithm**:
```
1. Initialize random population
2. For G generations:
   a. Evaluate fitness (conflicts + colors)
   b. Tournament selection
   c. Uniform crossover
   d. Random mutation
   e. Elitism: keep best solution
3. Return best solution found
```

**Fitness Function**:
```
fitness = conflicts × 100 + num_colors
```

**Parameters**:
- Population size: 100
- Generations: 500
- Crossover rate: 0.8
- Mutation rate: 0.1
- Tournament size: 5

**Advantages**:
- Handles complex constraints
- Escapes local optima
- Tunable for different problems

**Best For**: Complex scheduling with multiple objectives

---

### 4. Hybrid Genetic Algorithm

Enhanced GA with local search:
- Applies hill climbing with probability 0.3
- Recolors conflicting vertices
- Faster convergence to better solutions

---

## 📊 Performance Analysis

### Metrics Tracked

| Metric | Description | Formula |
|--------|-------------|---------|
| **Execution Time** | Algorithm runtime | end_time - start_time |
| **Memory Usage** | RAM consumption | current_mem - initial_mem |
| **Number of Slots** | Time slots used | len(unique(colors)) |
| **Conflicts** | Coloring violations | count(adjacent same color) |
| **Fairness Score** | Distribution evenness | 1 / (1 + CV) |

### Complexity Summary

```
DSatur:
  Time:  O(V²) - Quadratic
  Space: O(V + E) - Linear
  
Backtracking:
  Time:  O(k^V) - Exponential
  Space: O(V) - Linear recursion stack
  
Genetic Algorithm:
  Time:  O(G × P × N × E) - Polynomial
  Space: O(P × N) - Population storage
```

### Expected Performance

For a typical dataset (50 students, 10 courses):

| Algorithm | Time | Memory | Slots | Quality |
|-----------|------|--------|-------|---------|
| DSatur | <0.01s | ~10MB | 3-4 | Excellent |
| Backtracking | 0.1-1s | ~15MB | 3 | Optimal |
| GA | 0.05-0.2s | ~20MB | 3-5 | Very Good |

---

## 🔌 API Documentation

### DataLoader

```python
class DataLoader:
    def load_csv(filepath: str) -> Tuple[List, List, List]
    def load_json(filepath: str) -> Tuple[List, List, List]
    def generate_sample_data(output_path: str, num_students: int, num_courses: int)
    def get_statistics() -> Dict
```

### ConflictGraphBuilder

```python
class ConflictGraphBuilder:
    def build_graph(courses: List, enrollments: List) -> nx.Graph
    def get_conflict_matrix() -> Dict
    def get_course_conflicts(course_id: str) -> Set
    def get_graph_statistics() -> Dict
```

### Schedulers

```python
class DSaturScheduler:
    def schedule(graph: nx.Graph) -> Dict[str, int]
    def get_chromatic_number() -> int
    def verify_coloring() -> bool

class BacktrackingScheduler:
    def schedule(graph: nx.Graph) -> Dict[str, int]
    
class GeneticAlgorithmScheduler:
    def schedule(graph: nx.Graph) -> Dict[str, int]
    def get_convergence_plot(output_path: str)
```

### RoomAllocator

```python
class RoomAllocator:
    def allocate(schedule: Dict, graph: nx.Graph, rooms: Dict) -> Dict
    def get_room_utilization(rooms: Dict) -> Dict[str, float]
```

### PerformanceAnalyzer

```python
class PerformanceAnalyzer:
    def count_conflicts(schedule: Dict, graph: nx.Graph) -> int
    def calculate_fairness(schedule: Dict) -> float
    def compare_algorithms(results: Dict) -> Dict
    def generate_report(results: Dict, graph: nx.Graph, output_path: str)
```

---

## 📈 Results

### Sample Output

```
==============================================================
STEP 1: Loading Enrollment Data
==============================================================
✓ Loaded 50 students
✓ Loaded 10 courses
✓ Loaded 200 enrollments

==============================================================
STEP 2: Building Conflict Graph
==============================================================
✓ Graph nodes (courses): 10
✓ Graph edges (conflicts): 35
✓ Graph density: 0.7778

==============================================================
STEP 3: Running Scheduling Algorithms
==============================================================

--- Running DSatur ---
✓ Completed in 0.0023 seconds
✓ Time slots used: 3
✓ Conflicts detected: 0
✓ Fairness score: 0.8542

--- Running Backtracking ---
✓ Completed in 0.1542 seconds
✓ Time slots used: 3
✓ Conflicts detected: 0
✓ Fairness score: 0.8542

--- Running Genetic Algorithm ---
Generation 0: Best fitness = 12.00
Generation 100: Best fitness = 0.00
Perfect solution found at generation 145
✓ Completed in 0.0856 seconds
✓ Time slots used: 3
✓ Conflicts detected: 0
✓ Fairness score: 0.9012
```

### Generated Files

- `results/algorithm_comparison.png` - Bar charts comparing all metrics
- `results/schedule_dsatur.png` - Gantt chart of final schedule
- `results/radar_chart.png` - Multi-dimensional performance radar
- `results/ga_convergence.png` - GA fitness over generations
- `results/analysis_report.txt` - Detailed text report
- `results/report.json` - Machine-readable results

---

## 🧪 Testing

Run unit tests:
```bash
python -m pytest tests/
```

Run specific algorithm test:
```bash
python scheduling_engine/dsatur.py
python scheduling_engine/genetic_algorithm.py
```

---

## 🎓 Academic Context

### DAA Concepts Covered

1. **Graph Theory**
   - Graph representation (adjacency list)
   - Graph coloring problem
   - NP-completeness

2. **Algorithm Design Paradigms**
   - Greedy algorithms (DSatur)
   - Backtracking (exhaustive search)
   - Metaheuristics (Genetic Algorithm)

3. **Complexity Analysis**
   - Time complexity (Big-O notation)
   - Space complexity
   - Best/worst case analysis

4. **Optimization Techniques**
   - Heuristics
   - Constraint satisfaction
   - Population-based search

---

## 📚 References

1. Brélaz, D. (1979). "New methods to color the vertices of a graph". Communications of the ACM, 22(4), 251-256.

2. Welsh, D. J., & Powell, M. B. (1967). "An upper bound for the chromatic number of a graph". Computer Journal, 10(1), 85-86.

3. Holland, J. H. (1992). "Genetic Algorithms". Scientific American, 267(1), 66-73.

4. Burke, E. K., & Petrovic, S. (2002). "Recent research directions in automated timetabling". European Journal of Operational Research, 140(2), 266-280.

---

## 👥 Contributors

- **Your Name** - Project Lead & Algorithm Implementation
- **Team Member 2** - Data Processing & Analysis
- **Team Member 3** - Visualization & Testing

---

## 📄 License

This project is licensed under the MIT License - see LICENSE file for details.

---

## 🙏 Acknowledgments

- NetworkX library for graph operations
- Matplotlib/Seaborn for visualizations
- Python community for excellent documentation

---

## 📞 Contact

For questions or suggestions:
- Email: your.email@university.edu
- GitHub Issues: https://github.com/yourusername/smart-exam-scheduler/issues

---

**Made with ❤️ for DAA Final Year Project**