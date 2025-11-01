# backend/__init__.py
"""
Backend Module
Data processing and analysis components for Smart Exam Scheduler.
"""

from .data_loader import DataLoader
from .conflict_graph import ConflictGraphBuilder
from .analyzer import PerformanceAnalyzer
from .visualizer import ResultVisualizer

__all__ = [
    'DataLoader',
    'ConflictGraphBuilder',
    'PerformanceAnalyzer',
    'ResultVisualizer'
]

__version__ = '1.0.0'