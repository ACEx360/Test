"""
Genetic Algorithm for Graph Coloring
Metaheuristic optimization using evolutionary principles.

Algorithm: Evolve population of solutions through selection, crossover, mutation.
Fitness function: Minimize conflicts and number of colors.

Time Complexity: O(G × P × N) where:
    G = number of generations
    P = population size
    N = number of nodes
Space Complexity: O(P × N) for storing population
"""

import networkx as nx
import random
import numpy as np
from typing import Dict, List, Tuple
from copy import deepcopy


class GeneticAlgorithmScheduler:
    """
    Genetic Algorithm for exam scheduling via graph coloring.
    
    Chromosome: Array where chromosome[i] = color of vertex i
    Fitness: Number of conflicts (lower is better)
    """
    
    def __init__(self, 
                 population_size=100,
                 generations=500,
                 crossover_rate=0.8,
                 mutation_rate=0.1,
                 tournament_size=5,
                 elitism=True):
        """
        Initialize GA scheduler.
        
        Args:
            population_size: Number of solutions in population
            generations: Number of evolutionary iterations
            crossover_rate: Probability of crossover (0-1)
            mutation_rate: Probability of mutation (0-1)
            tournament_size: Size for tournament selection
            elitism: Keep best solution across generations
        """
        self.population_size = population_size
        self.generations = generations
        self.crossover_rate = crossover_rate
        self.mutation_rate = mutation_rate
        self.tournament_size = tournament_size
        self.elitism = elitism
        
        self.graph = None
        self.vertices = []
        self.num_colors = 0
        self.best_solution = None
        self.best_fitness = float('inf')
        self.fitness_history = []
    
    def schedule(self, graph: nx.Graph) -> Dict[str, int]:
        """
        Find exam schedule using genetic algorithm.
        
        Algorithm:
        1. Initialize random population
        2. For each generation:
           a. Evaluate fitness
           b. Select parents (tournament)
           c. Crossover to create offspring
           d. Mutate offspring
           e. Replace population
        3. Return best solution found
        
        Args:
            graph: Conflict graph
            
        Returns:
            Dictionary mapping course_id -> time_slot
            
        Time Complexity: O(G × P × N × E) where:
            G = generations, P = population, N = nodes, E = edges
        """
        self.graph = graph
        self.vertices = list(graph.nodes())
        
        if not self.vertices:
            return {}
        
        # Estimate number of colors needed
        max_degree = max(graph.degree(v) for v in self.vertices)
        self.num_colors = max_degree + 1
        
        # Initialize population - O(P × N)
        population = self._initialize_population()
        
        # Evolution loop - O(G × P × N × E)
        for generation in range(self.generations):
            # Evaluate fitness - O(P × E)
            fitness_scores = [
                self._fitness(individual) 
                for individual in population
            ]
            
            # Track best solution
            min_fitness_idx = np.argmin(fitness_scores)
            if fitness_scores[min_fitness_idx] < self.best_fitness:
                self.best_fitness = fitness_scores[min_fitness_idx]
                self.best_solution = population[min_fitness_idx].copy()
            
            self.fitness_history.append(self.best_fitness)
            
            # Early stopping if perfect solution found
            if self.best_fitness == 0:
                print(f"  Perfect solution found at generation {generation}")
                break
            
            # Progress update
            if generation % 100 == 0:
                print(f"  Generation {generation}: Best fitness = {self.best_fitness:.2f}")
            
            # Create next generation - O(P × N)
            new_population = []
            
            # Elitism: keep best solution
            if self.elitism:
                new_population.append(self.best_solution.copy())
            
            # Generate offspring
            while len(new_population) < self.population_size:
                # Selection - O(T × E) where T = tournament size
                parent1 = self._tournament_selection(population, fitness_scores)
                parent2 = self._tournament_selection(population, fitness_scores)
                
                # Crossover - O(N)
                if random.random() < self.crossover_rate:
                    child1, child2 = self._crossover(parent1, parent2)
                else:
                    child1, child2 = parent1.copy(), parent2.copy()
                
                # Mutation - O(N)
                child1 = self._mutate(child1)
                child2 = self._mutate(child2)
                
                new_population.extend([child1, child2])
            
            # Trim to population size
            population = new_population[:self.population_size]
        
        # Convert best solution to schedule dictionary
        return self._chromosome_to_schedule(self.best_solution)
    
    def _initialize_population(self) -> List[np.ndarray]:
        """
        Create initial random population.
        
        Returns:
            List of chromosomes (numpy arrays)
            
        Time Complexity: O(P × N)
        """
        population = []
        
        for _ in range(self.population_size):
            # Random coloring
            chromosome = np.random.randint(0, self.num_colors, len(self.vertices))
            population.append(chromosome)
        
        return population
    
    def _fitness(self, chromosome: np.ndarray) -> float:
        """
        Calculate fitness of chromosome.
        
        Fitness components:
        1. Number of conflicts (primary - minimize)
        2. Number of colors used (secondary - minimize)
        
        Args:
            chromosome: Color assignment array
            
        Returns:
            Fitness score (lower is better)
            
        Time Complexity: O(E) to check all edges
        """
        conflicts = 0
        
        # Count edge conflicts - O(E)
        for u, v in self.graph.edges():
            u_idx = self.vertices.index(u)
            v_idx = self.vertices.index(v)
            
            if chromosome[u_idx] == chromosome[v_idx]:
                conflicts += 1
        
        # Secondary objective: minimize colors used
        num_colors_used = len(np.unique(chromosome))
        
        # Weighted fitness: prioritize conflict resolution
        fitness = conflicts * 100 + num_colors_used
        
        return fitness
    
    def _tournament_selection(self, 
                             population: List[np.ndarray],
                             fitness_scores: List[float]) -> np.ndarray:
        """
        Select parent using tournament selection.
        
        Args:
            population: List of chromosomes
            fitness_scores: Fitness of each chromosome
            
        Returns:
            Selected chromosome
            
        Time Complexity: O(T) where T = tournament size
        """
        # Randomly select tournament participants
        tournament_indices = random.sample(
            range(len(population)),
            self.tournament_size
        )
        
        # Find best in tournament (lowest fitness)
        best_idx = min(
            tournament_indices,
            key=lambda i: fitness_scores[i]
        )
        
        return population[best_idx].copy()
    
    def _crossover(self, 
                   parent1: np.ndarray,
                   parent2: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """
        Perform uniform crossover.
        
        Each gene inherited from parent1 or parent2 with 50% probability.
        
        Args:
            parent1: First parent chromosome
            parent2: Second parent chromosome
            
        Returns:
            Two offspring chromosomes
            
        Time Complexity: O(N)
        """
        child1 = parent1.copy()
        child2 = parent2.copy()
        
        # Uniform crossover mask
        mask = np.random.random(len(parent1)) < 0.5
        
        child1[mask] = parent2[mask]
        child2[mask] = parent1[mask]
        
        return child1, child2
    
    def _mutate(self, chromosome: np.ndarray) -> np.ndarray:
        """
        Mutate chromosome by randomly changing colors.
        
        Args:
            chromosome: Chromosome to mutate
            
        Returns:
            Mutated chromosome
            
        Time Complexity: O(N)
        """
        mutated = chromosome.copy()
        
        for i in range(len(mutated)):
            if random.random() < self.mutation_rate:
                # Assign random color
                mutated[i] = random.randint(0, self.num_colors - 1)
        
        return mutated
    
    def _chromosome_to_schedule(self, chromosome: np.ndarray) -> Dict[str, int]:
        """
        Convert chromosome array to schedule dictionary.
        
        Args:
            chromosome: Color assignment array
            
        Returns:
            Dictionary mapping course_id -> time_slot
            
        Time Complexity: O(N)
        """
        schedule = {}
        for i, vertex in enumerate(self.vertices):
            schedule[vertex] = int(chromosome[i])
        
        return schedule
    
    def get_convergence_plot(self, output_path='results/ga_convergence.png'):
        """
        Plot fitness convergence over generations.
        
        Args:
            output_path: Path to save plot
        """
        import matplotlib.pyplot as plt
        
        plt.figure(figsize=(10, 6))
        plt.plot(self.fitness_history, linewidth=2)
        plt.xlabel('Generation', fontsize=12)
        plt.ylabel('Best Fitness', fontsize=12)
        plt.title('Genetic Algorithm Convergence', fontsize=14, fontweight='bold')
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()
        
        print(f"✓ Convergence plot saved to {output_path}")


class HybridGeneticAlgorithm(GeneticAlgorithmScheduler):
    """
    Hybrid GA with local search improvement.
    
    Combines genetic operators with hill climbing for better solutions.
    """
    
    def __init__(self, local_search_prob=0.3, **kwargs):
        """
        Args:
            local_search_prob: Probability of applying local search
            **kwargs: Other GA parameters
        """
        super().__init__(**kwargs)
        self.local_search_prob = local_search_prob
    
    def schedule(self, graph: nx.Graph) -> Dict[str, int]:
        """
        GA with local search optimization.
        
        After generating offspring, apply local search with some probability.
        """
        self.graph = graph
        self.vertices = list(graph.nodes())
        
        if not self.vertices:
            return {}
        
        max_degree = max(graph.degree(v) for v in self.vertices)
        self.num_colors = max_degree + 1
        
        population = self._initialize_population()
        
        for generation in range(self.generations):
            fitness_scores = [self._fitness(ind) for ind in population]
            
            min_fitness_idx = np.argmin(fitness_scores)
            if fitness_scores[min_fitness_idx] < self.best_fitness:
                self.best_fitness = fitness_scores[min_fitness_idx]
                self.best_solution = population[min_fitness_idx].copy()
            
            self.fitness_history.append(self.best_fitness)
            
            if self.best_fitness == 0:
                print(f"  Perfect solution found at generation {generation}")
                break
            
            if generation % 100 == 0:
                print(f"  Generation {generation}: Best fitness = {self.best_fitness:.2f}")
            
            new_population = []
            
            if self.elitism:
                new_population.append(self.best_solution.copy())
            
            while len(new_population) < self.population_size:
                parent1 = self._tournament_selection(population, fitness_scores)
                parent2 = self._tournament_selection(population, fitness_scores)
                
                if random.random() < self.crossover_rate:
                    child1, child2 = self._crossover(parent1, parent2)
                else:
                    child1, child2 = parent1.copy(), parent2.copy()
                
                child1 = self._mutate(child1)
                child2 = self._mutate(child2)
                
                # Apply local search
                if random.random() < self.local_search_prob:
                    child1 = self._local_search(child1)
                if random.random() < self.local_search_prob:
                    child2 = self._local_search(child2)
                
                new_population.extend([child1, child2])
            
            population = new_population[:self.population_size]
        
        return self._chromosome_to_schedule(self.best_solution)
    
    def _local_search(self, chromosome: np.ndarray, max_iterations=10) -> np.ndarray:
        """
        Hill climbing local search to improve solution.
        
        Try recoloring conflicting vertices with better colors.
        
        Args:
            chromosome: Starting solution
            max_iterations: Maximum improvement attempts
            
        Returns:
            Improved chromosome
            
        Time Complexity: O(max_iterations × N × degree)
        """
        improved = chromosome.copy()
        current_fitness = self._fitness(improved)
        
        for _ in range(max_iterations):
            # Find vertices involved in conflicts
            conflict_vertices = set()
            for u, v in self.graph.edges():
                u_idx = self.vertices.index(u)
                v_idx = self.vertices.index(v)
                
                if improved[u_idx] == improved[v_idx]:
                    conflict_vertices.add(u_idx)
                    conflict_vertices.add(v_idx)
            
            if not conflict_vertices:
                break
            
            # Try recoloring one conflict vertex
            vertex_idx = random.choice(list(conflict_vertices))
            old_color = improved[vertex_idx]
            
            # Try all other colors
            best_color = old_color
            best_fitness = current_fitness
            
            for color in range(self.num_colors):
                if color != old_color:
                    improved[vertex_idx] = color
                    new_fitness = self._fitness(improved)
                    
                    if new_fitness < best_fitness:
                        best_fitness = new_fitness
                        best_color = color
            
            # Apply best improvement
            improved[vertex_idx] = best_color
            current_fitness = best_fitness
        
        return improved


# Example usage and testing
if __name__ == "__main__":
    # Create test graph
    G = nx.Graph()
    courses = [f'CS{i:03d}' for i in range(101, 111)]
    G.add_nodes_from(courses)
    
    # Generate random conflicts
    import random
    random.seed(42)
    for i in range(len(courses)):
        for j in range(i + 1, len(courses)):
            if random.random() < 0.3:  # 30% edge probability
                G.add_edge(courses[i], courses[j])
    
    print("Testing Genetic Algorithm")
    print("=" * 60)
    print(f"Graph: {G.number_of_nodes()} nodes, {G.number_of_edges()} edges")
    
    # Standard GA
    print("\n--- Standard GA ---")
    ga = GeneticAlgorithmScheduler(
        population_size=50,
        generations=200,
        crossover_rate=0.8,
        mutation_rate=0.1
    )
    
    schedule = ga.schedule(G)
    
    print(f"\nFinal fitness: {ga.best_fitness}")
    print(f"Colors used: {len(set(schedule.values()))}")
    
    # Verify no conflicts
    conflicts = 0
    for u, v in G.edges():
        if schedule[u] == schedule[v]:
            conflicts += 1
    print(f"Conflicts remaining: {conflicts}")
    
    # Hybrid GA
    print("\n\n--- Hybrid GA with Local Search ---")
    hybrid_ga = HybridGeneticAlgorithm(
        population_size=50,
        generations=200,
        local_search_prob=0.3
    )
    
    hybrid_schedule = hybrid_ga.schedule(G)
    
    print(f"\nFinal fitness: {hybrid_ga.best_fitness}")
    print(f"Colors used: {len(set(hybrid_schedule.values()))}")
    
    # Compare convergence
    print("\nGA converged to fitness:", ga.fitness_history[-1])
    print("Hybrid GA converged to fitness:", hybrid_ga.fitness_history[-1])