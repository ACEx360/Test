"""
Data Loader Module
Handles loading and validation of enrollment data from CSV/JSON files.

Time Complexity: O(n) where n is number of records
Space Complexity: O(n) for storing data structures
"""

import pandas as pd
import json
from typing import List, Tuple, Set


class DataLoader:
    """
    Loads and validates student enrollment data.
    
    Supports CSV and JSON formats.
    Validates data integrity and extracts unique students and courses.
    """
    
    def __init__(self):
        """Initialize data loader."""
        self.students = set()
        self.courses = set()
        self.enrollments = []
    
    def load_csv(self, filepath: str) -> Tuple[List[str], List[str], List[Tuple[str, str]]]:
        """
        Load enrollment data from CSV file.
        
        Expected CSV format:
        student_id, course_id
        S001, CS101
        S001, CS102
        ...
        
        Args:
            filepath (str): Path to CSV file
            
        Returns:
            Tuple containing:
                - List of unique student IDs
                - List of unique course IDs
                - List of (student_id, course_id) tuples
                
        Time Complexity: O(n) where n is number of rows
        Space Complexity: O(n) for storing enrollments
        """
        try:
            # Read CSV file
            df = pd.read_csv(filepath)
            
            # Validate required columns
            required_cols = {'student_id', 'course_id'}
            if not required_cols.issubset(df.columns):
                raise ValueError(f"CSV must contain columns: {required_cols}")
            
            # Remove duplicates
            df = df.drop_duplicates()
            
            # Extract data
            self.enrollments = list(zip(df['student_id'], df['course_id']))
            self.students = set(df['student_id'].unique())
            self.courses = set(df['course_id'].unique())
            
            # Validate data
            self._validate_data()
            
            return (
                sorted(list(self.students)),
                sorted(list(self.courses)),
                self.enrollments
            )
            
        except FileNotFoundError:
            raise FileNotFoundError(f"Data file not found: {filepath}")
        except Exception as e:
            raise Exception(f"Error loading CSV: {str(e)}")
    
    def load_json(self, filepath: str) -> Tuple[List[str], List[str], List[Tuple[str, str]]]:
        """
        Load enrollment data from JSON file.
        
        Expected JSON format:
        {
            "enrollments": [
                {"student_id": "S001", "course_id": "CS101"},
                {"student_id": "S001", "course_id": "CS102"}
            ]
        }
        
        Args:
            filepath (str): Path to JSON file
            
        Returns:
            Tuple containing students, courses, and enrollments
            
        Time Complexity: O(n)
        Space Complexity: O(n)
        """
        try:
            with open(filepath, 'r') as f:
                data = json.load(f)
            
            if 'enrollments' not in data:
                raise ValueError("JSON must contain 'enrollments' key")
            
            enrollments_data = data['enrollments']
            
            # Extract unique students and courses
            self.students = set()
            self.courses = set()
            self.enrollments = []
            
            for record in enrollments_data:
                student_id = record.get('student_id')
                course_id = record.get('course_id')
                
                if not student_id or not course_id:
                    continue
                
                self.students.add(student_id)
                self.courses.add(course_id)
                self.enrollments.append((student_id, course_id))
            
            # Validate
            self._validate_data()
            
            return (
                sorted(list(self.students)),
                sorted(list(self.courses)),
                self.enrollments
            )
            
        except FileNotFoundError:
            raise FileNotFoundError(f"Data file not found: {filepath}")
        except json.JSONDecodeError:
            raise ValueError("Invalid JSON format")
        except Exception as e:
            raise Exception(f"Error loading JSON: {str(e)}")
    
    def _validate_data(self):
        """
        Validate loaded data for consistency.
        
        Checks:
        - At least one student and one course
        - All enrollments reference valid students/courses
        
        Raises:
            ValueError: If data validation fails
        """
        if len(self.students) == 0:
            raise ValueError("No students found in data")
        
        if len(self.courses) == 0:
            raise ValueError("No courses found in data")
        
        if len(self.enrollments) == 0:
            raise ValueError("No enrollments found in data")
        
        # Check for orphaned enrollments
        for student, course in self.enrollments:
            if student not in self.students:
                raise ValueError(f"Unknown student in enrollment: {student}")
            if course not in self.courses:
                raise ValueError(f"Unknown course in enrollment: {course}")
    
    def generate_sample_data(self, output_path='data/enrollments.csv', 
                           num_students=50, num_courses=10):
        """
        Generate sample enrollment data for testing.
        
        Args:
            output_path (str): Output CSV file path
            num_students (int): Number of students to generate
            num_courses (int): Number of courses to generate
            
        Time Complexity: O(n*m) where n=students, m=courses per student
        """
        import random
        import os
        
        # Create data directory if needed
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        students = [f"S{i:03d}" for i in range(1, num_students + 1)]
        courses = [f"CS{i:03d}" for i in range(101, 101 + num_courses)]
        
        enrollments = []
        
        for student in students:
            # Each student takes 3-6 courses
            num_enrolled = random.randint(3, min(6, num_courses))
            student_courses = random.sample(courses, num_enrolled)
            
            for course in student_courses:
                enrollments.append({'student_id': student, 'course_id': course})
        
        # Create DataFrame and save
        df = pd.DataFrame(enrollments)
        df.to_csv(output_path, index=False)
        
        print(f"✓ Generated {len(enrollments)} enrollments")
        print(f"✓ Saved to {output_path}")
        
        return output_path
    
    def get_statistics(self) -> dict:
        """
        Get statistics about loaded data.
        
        Returns:
            Dictionary with data statistics
        """
        if not self.enrollments:
            return {}
        
        # Count enrollments per student
        student_counts = {}
        for student, _ in self.enrollments:
            student_counts[student] = student_counts.get(student, 0) + 1
        
        # Count enrollments per course
        course_counts = {}
        for _, course in self.enrollments:
            course_counts[course] = course_counts.get(course, 0) + 1
        
        return {
            'num_students': len(self.students),
            'num_courses': len(self.courses),
            'num_enrollments': len(self.enrollments),
            'avg_courses_per_student': sum(student_counts.values()) / len(student_counts),
            'avg_students_per_course': sum(course_counts.values()) / len(course_counts),
            'max_courses_per_student': max(student_counts.values()),
            'min_courses_per_student': min(student_counts.values())
        }


# Example usage and testing
if __name__ == "__main__":
    loader = DataLoader()
    
    # Generate sample data
    print("Generating sample data...")
    loader.generate_sample_data(
        output_path='data/enrollments.csv',
        num_students=50,
        num_courses=10
    )
    
    # Load and display statistics
    print("\nLoading data...")
    students, courses, enrollments = loader.load_csv('data/enrollments.csv')
    
    stats = loader.get_statistics()
    print("\nData Statistics:")
    print(f"  Students: {stats['num_students']}")
    print(f"  Courses: {stats['num_courses']}")
    print(f"  Enrollments: {stats['num_enrollments']}")
    print(f"  Avg courses/student: {stats['avg_courses_per_student']:.2f}")
    print(f"  Avg students/course: {stats['avg_students_per_course']:.2f}")