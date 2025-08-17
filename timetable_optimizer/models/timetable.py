"""
Timetable data model for representing a complete class schedule.
"""

from dataclasses import dataclass, field
from typing import List, Set, Dict, Optional
from .class_slot import ClassSlot


@dataclass
class Timetable:
    """Represents a complete timetable containing multiple class slots."""
    
    classes: List[ClassSlot]
    score: Optional[int] = None
    
    def get_days_used(self) -> Set[str]:
        """
        Return set of days with classes.
        
        Returns:
            Set[str]: Set of day names that have classes scheduled
        """
        return {class_slot.day for class_slot in self.classes}
    
    def get_classes_by_day(self) -> Dict[str, List[ClassSlot]]:
        """
        Group classes by day for gap calculation and display.
        
        Returns:
            Dict[str, List[ClassSlot]]: Dictionary mapping day names to lists of classes
        """
        classes_by_day = {}
        for class_slot in self.classes:
            if class_slot.day not in classes_by_day:
                classes_by_day[class_slot.day] = []
            classes_by_day[class_slot.day].append(class_slot)
        
        # Sort classes within each day by start time
        for day in classes_by_day:
            classes_by_day[day].sort(key=lambda x: x.get_start_datetime())
        
        return classes_by_day
    
    def get_total_classes(self) -> int:
        """
        Get the total number of classes in this timetable.
        
        Returns:
            int: Total number of class slots
        """
        return len(self.classes)
    
    def get_early_morning_classes(self) -> List[ClassSlot]:
        """
        Get all classes that start at 8 AM.
        
        Returns:
            List[ClassSlot]: List of early morning classes
        """
        return [class_slot for class_slot in self.classes if class_slot.is_early_morning()]
    
    def get_late_evening_classes(self) -> List[ClassSlot]:
        """
        Get all classes that end after 6 PM.
        
        Returns:
            List[ClassSlot]: List of late evening classes
        """
        return [class_slot for class_slot in self.classes if class_slot.is_late_evening()]
    
    def get_subjects(self) -> Set[str]:
        """
        Get all unique subject codes in this timetable.
        
        Returns:
            Set[str]: Set of subject codes
        """
        return {class_slot.subject_code for class_slot in self.classes}
    
    def calculate_total_hours(self) -> float:
        """
        Calculate total class hours per week.
        
        Returns:
            float: Total hours of classes
        """
        total_minutes = sum(class_slot.get_duration_minutes() for class_slot in self.classes)
        return total_minutes / 60.0
    
    def __str__(self) -> str:
        """String representation of the timetable."""
        if not self.classes:
            return "Empty Timetable"
        
        lines = [f"Timetable (Score: {self.score if self.score is not None else 'Not scored'})"]
        classes_by_day = self.get_classes_by_day()
        
        for day in sorted(classes_by_day.keys()):
            lines.append(f"  {day}:")
            for class_slot in classes_by_day[day]:
                lines.append(f"    {class_slot}")
        
        return "\n".join(lines)