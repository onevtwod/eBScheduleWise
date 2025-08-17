"""
Constraint solver for detecting scheduling conflicts in timetables.
"""

from typing import List
from ..models.class_slot import ClassSlot
from ..models.timetable import Timetable


class ConstraintSolver:
    """
    Validates timetables and eliminates scheduling conflicts.
    
    This class implements constraint satisfaction logic to ensure that
    generated timetables do not contain time clashes between classes.
    """
    
    def detect_time_clash(self, slot1: ClassSlot, slot2: ClassSlot) -> bool:
        """
        Check if two class slots have a time conflict.
        
        Two classes clash if they occur on the same day and their time
        periods overlap. This method uses interval intersection logic
        to detect overlaps.
        
        Args:
            slot1 (ClassSlot): First class slot to compare
            slot2 (ClassSlot): Second class slot to compare
            
        Returns:
            bool: True if the classes clash, False otherwise
        """
        # Classes on different days cannot clash
        if slot1.day != slot2.day:
            return False
        
        # Get datetime objects for accurate time comparison
        slot1_start = slot1.get_start_datetime()
        slot1_end = slot1.get_end_datetime()
        slot2_start = slot2.get_start_datetime()
        slot2_end = slot2.get_end_datetime()
        
        # Check for time overlap using interval intersection logic
        # Two intervals [a,b] and [c,d] overlap if max(a,c) < min(b,d)
        overlap_start = max(slot1_start, slot2_start)
        overlap_end = min(slot1_end, slot2_end)
        
        return overlap_start < overlap_end
    
    def validate_timetable(self, timetable: Timetable) -> bool:
        """
        Check if a timetable has any scheduling conflicts.
        
        This method compares all pairs of classes within the timetable
        to detect any time clashes. If any clash is found, the timetable
        is considered invalid.
        
        Args:
            timetable (Timetable): The timetable to validate
            
        Returns:
            bool: True if the timetable is valid (no clashes), False otherwise
        """
        classes = timetable.classes
        
        # Check all pairs of classes for conflicts
        for i in range(len(classes)):
            for j in range(i + 1, len(classes)):
                if self.detect_time_clash(classes[i], classes[j]):
                    return False
        
        return True
    
    def filter_valid_timetables(self, timetables: List[Timetable]) -> List[Timetable]:
        """
        Filter a list of timetables to keep only valid ones.
        
        This method processes a list of timetable combinations and
        returns only those that pass validation (no scheduling conflicts).
        
        Args:
            timetables (List[Timetable]): List of timetables to filter
            
        Returns:
            List[Timetable]: List containing only valid timetables
        """
        valid_timetables = []
        
        for timetable in timetables:
            if self.validate_timetable(timetable):
                valid_timetables.append(timetable)
        
        return valid_timetables
    
    def get_clash_details(self, timetable: Timetable) -> List[tuple]:
        """
        Get detailed information about all clashes in a timetable.
        
        This method is useful for debugging and providing feedback
        about why a timetable is invalid.
        
        Args:
            timetable (Timetable): The timetable to analyze
            
        Returns:
            List[tuple]: List of tuples containing clashing class pairs
        """
        clashes = []
        classes = timetable.classes
        
        for i in range(len(classes)):
            for j in range(i + 1, len(classes)):
                if self.detect_time_clash(classes[i], classes[j]):
                    clashes.append((classes[i], classes[j]))
        
        return clashes