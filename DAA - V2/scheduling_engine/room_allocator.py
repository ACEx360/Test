"""
Room Allocation Module
Assigns rooms to scheduled exams using greedy algorithms.

Algorithms:
1. First-Fit Decreasing (FFD) - Sort by size, assign to first available room
2. Bin Packing - Minimize number of rooms used

Time Complexity: O(N log N) for sorting + O(N × R) for assignment
Space Complexity: O(N) for storing allocations
"""

import networkx as nx
from typing import Dict, List, Tuple
from collections import defaultdict


class RoomAllocator:
    """
    Allocates rooms to exams using greedy bin packing.
    
    Each time slot may have multiple exams (non-conflicting courses).
    Rooms must accommodate all students enrolled in the course.
    """
    
    def __init__(self):
        """Initialize room allocator."""
        self.allocation = {}
        self.room_usage = {}
    
    def allocate(self, 
                schedule: Dict[str, int],
                graph: nx.Graph,
                rooms: Dict[str, int]) -> Dict[Tuple[str, int], str]:
        """
        Allocate rooms to scheduled exams.
        
        Algorithm (First-Fit Decreasing):
        1. Group courses by time slot
        2. For each time slot:
           a. Sort courses by enrollment (descending)
           b. Assign each course to first room with capacity
        
        Args:
            schedule: Course -> time_slot mapping
            graph: Conflict graph (contains enrollment data)
            rooms: Room_id -> capacity mapping
            
        Returns:
            Dictionary mapping (course, time_slot) -> room_id
            
        Time Complexity: O(N log N + N × R) where:
            N = number of courses
            R = number of rooms
        """
        self.allocation = {}
        self.room_usage = defaultdict(lambda: defaultdict(int))
        
        # Group courses by time slot - O(N)
        slots = defaultdict(list)
        for course, slot in schedule.items():
            # Get enrollment count (degree in conflict graph approximation)
            enrollment = graph.degree(course) * 10  # Mock: degree × average overlap
            slots[slot].append((course, enrollment))
        
        # Process each time slot
        for slot, courses_list in slots.items():
            # Sort by enrollment (descending) - O(k log k) where k = courses in slot
            courses_list.sort(key=lambda x: x[1], reverse=True)
            
            # Assign rooms using First-Fit Decreasing - O(k × R)
            for course, enrollment in courses_list:
                allocated = False
                
                # Try to fit in existing rooms
                for room_id, capacity in sorted(rooms.items(), 
                                               key=lambda x: x[1], 
                                               reverse=True):
                    
                    current_usage = self.room_usage[slot][room_id]
                    
                    if current_usage + enrollment <= capacity:
                        # Assign to this room
                        self.allocation[(course, slot)] = room_id
                        self.room_usage[slot][room_id] += enrollment
                        allocated = True
                        break
                
                # If no room fits, assign to largest room (overflow)
                if not allocated:
                    largest_room = max(rooms.items(), key=lambda x: x[1])[0]
                    self.allocation[(course, slot)] = largest_room
                    self.room_usage[slot][largest_room] += enrollment
                    print(f"  Warning: {course} overflows in {largest_room}")
        
        return self.allocation
    
    def get_allocation_by_slot(self) -> Dict[int, Dict[str, List[str]]]:
        """
        Group allocation by time slot and room.
        
        Returns:
            {slot: {room: [courses]}}
            
        Time Complexity: O(N)
        """
        result = defaultdict(lambda: defaultdict(list))
        
        for (course, slot), room in self.allocation.items():
            result[slot][room].append(course)
        
        return dict(result)
    
    def get_room_utilization(self, rooms: Dict[str, int]) -> Dict[str, float]:
        """
        Calculate utilization percentage for each room.
        
        Args:
            rooms: Room capacities
            
        Returns:
            Dictionary mapping room_id -> utilization (0-1)
            
        Time Complexity: O(S × R) where S = slots, R = rooms
        """
        utilization = defaultdict(list)
        
        for slot in self.room_usage:
            for room_id, capacity in rooms.items():
                used = self.room_usage[slot].get(room_id, 0)
                util = used / capacity if capacity > 0 else 0
                utilization[room_id].append(util)
        
        # Average utilization across slots
        avg_utilization = {
            room: sum(utils) / len(utils) if utils else 0
            for room, utils in utilization.items()
        }
        
        return avg_utilization
    
    def print_allocation(self):
        """Print formatted room allocation."""
        allocation_by_slot = self.get_allocation_by_slot()
        
        print("\nRoom Allocation:")
        print("=" * 70)
        
        for slot in sorted(allocation_by_slot.keys()):
            print(f"\nTime Slot {slot}:")
            print("-" * 70)
            
            for room in sorted(allocation_by_slot[slot].keys()):
                courses = sorted(allocation_by_slot[slot][room])
                usage = self.room_usage[slot][room]
                
                print(f"  {room} (Usage: {usage}):")
                for course in courses:
                    print(f"    - {course}")


class OptimizedRoomAllocator:
    """
    Advanced room allocation using dynamic programming approach.
    
    Minimizes number of rooms needed while respecting capacity constraints.
    """
    
    def __init__(self):
        self.allocation = {}
    
    def allocate(self,
                schedule: Dict[str, int],
                graph: nx.Graph,
                rooms: Dict[str, int]) -> Dict[Tuple[str, int], str]:
        """
        Allocate rooms using bin packing optimization.
        
        Uses Next-Fit Decreasing (NFD) heuristic.
        
        Time Complexity: O(N log N + N × R)
        """
        self.allocation = {}
        
        # Group by time slot
        slots = defaultdict(list)
        for course, slot in schedule.items():
            enrollment = graph.degree(course) * 10
            slots[slot].append((course, enrollment))
        
        # Sort rooms by capacity (descending)
        sorted_rooms = sorted(rooms.items(), key=lambda x: x[1], reverse=True)
        
        for slot, courses_list in slots.items():
            # Sort courses by enrollment (descending)
            courses_list.sort(key=lambda x: x[1], reverse=True)
            
            # Track room usage for this slot
            room_capacities = {room: cap for room, cap in sorted_rooms}
            room_remaining = room_capacities.copy()
            
            # Assign courses
            for course, enrollment in courses_list:
                assigned = False
                
                # Try best-fit: room with minimum remaining capacity that fits
                best_room = None
                min_waste = float('inf')
                
                for room, remaining in room_remaining.items():
                    if remaining >= enrollment:
                        waste = remaining - enrollment
                        if waste < min_waste:
                            min_waste = waste
                            best_room = room
                
                if best_room:
                    self.allocation[(course, slot)] = best_room
                    room_remaining[best_room] -= enrollment
                    assigned = True
                else:
                    # Overflow: assign to largest room
                    largest_room = sorted_rooms[0][0]
                    self.allocation[(course, slot)] = largest_room
        
        return self.allocation


class KnapsackRoomAllocator:
    """
    Room allocation using 0/1 Knapsack approach.
    
    For each room, select optimal set of courses to maximize utilization.
    """
    
    def __init__(self):
        self.allocation = {}
    
    def allocate(self,
                schedule: Dict[str, int],
                graph: nx.Graph,
                rooms: Dict[str, int]) -> Dict[Tuple[str, int], str]:
        """
        Allocate using knapsack optimization per time slot.
        
        Time Complexity: O(S × R × N × C) where:
            S = slots, R = rooms, N = courses, C = capacity
        """
        self.allocation = {}
        
        # Group by time slot
        slots = defaultdict(list)
        for course, slot in schedule.items():
            enrollment = graph.degree(course) * 10
            slots[slot].append((course, enrollment))
        
        for slot, courses_list in slots.items():
            # For this slot, solve knapsack for each room
            available_courses = courses_list.copy()
            
            for room_id, capacity in sorted(rooms.items(), 
                                           key=lambda x: x[1], 
                                           reverse=True):
                
                if not available_courses:
                    break
                
                # Solve knapsack: maximize courses in this room
                selected = self._knapsack(available_courses, capacity)
                
                # Assign selected courses
                for course, enrollment in selected:
                    self.allocation[(course, slot)] = room_id
                    available_courses.remove((course, enrollment))
        
        return self.allocation
    
    def _knapsack(self, 
                  items: List[Tuple[str, int]], 
                  capacity: int) -> List[Tuple[str, int]]:
        """
        0/1 Knapsack to select courses for room.
        
        Args:
            items: List of (course, enrollment) tuples
            capacity: Room capacity
            
        Returns:
            Selected items that fit in capacity
            
        Time Complexity: O(N × C)
        """
        n = len(items)
        if n == 0 or capacity == 0:
            return []
        
        # DP table
        dp = [[0] * (capacity + 1) for _ in range(n + 1)]
        
        # Fill DP table
        for i in range(1, n + 1):
            course, size = items[i - 1]
            for w in range(capacity + 1):
                # Don't include item
                dp[i][w] = dp[i - 1][w]
                
                # Include item if it fits
                if size <= w:
                    dp[i][w] = max(dp[i][w], dp[i - 1][w - size] + 1)
        
        # Backtrack to find selected items
        selected = []
        w = capacity
        for i in range(n, 0, -1):
            if dp[i][w] != dp[i - 1][w]:
                selected.append(items[i - 1])
                w -= items[i - 1][1]
        
        return selected


# Example usage and testing
if __name__ == "__main__":
    # Mock data
    schedule = {
        'CS101': 0, 'CS102': 0, 'CS103': 1,
        'CS104': 1, 'CS105': 2, 'CS106': 2
    }
    
    # Create mock graph
    G = nx.Graph()
    G.add_nodes_from(schedule.keys())
    G.add_edges_from([
        ('CS101', 'CS102'), ('CS103', 'CS104'),
        ('CS105', 'CS106')
    ])
    
    rooms = {
        'Room_A': 100,
        'Room_B': 80,
        'Room_C': 60
    }
    
    print("Testing Room Allocation Algorithms")
    print("=" * 70)
    
    # First-Fit Decreasing
    print("\n--- First-Fit Decreasing ---")
    allocator = RoomAllocator()
    allocation = allocator.allocate(schedule, G, rooms)
    allocator.print_allocation()
    
    utilization = allocator.get_room_utilization(rooms)
    print("\nRoom Utilization:")
    for room, util in sorted(utilization.items()):
        print(f"  {room}: {util*100:.1f}%")