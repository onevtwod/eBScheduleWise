"""
Data models for the timetable optimizer.
"""

from .class_slot import ClassSlot
from .timetable import Timetable
from .preferences import ScoringPreferences, OptimizationResult

__all__ = ['ClassSlot', 'Timetable', 'ScoringPreferences', 'OptimizationResult']