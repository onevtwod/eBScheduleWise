"""
ClassSlot data model for representing individual class sessions.
"""

from dataclasses import dataclass
from datetime import datetime, time
from typing import Optional


@dataclass
class ClassSlot:
    """Represents a single class slot with time and venue information."""
    
    subject_code: str
    subject_name: str
    section: str
    day: str
    start_time: str  # Format: "HH:MM"
    end_time: str    # Format: "HH:MM"
    venue: str
    
    def get_start_datetime(self) -> datetime:
        """
        Convert start_time to datetime for comparison.
        Uses a fixed date (2024-01-01) since we only care about time comparison.
        
        Returns:
            datetime: Datetime object with the start time
            
        Raises:
            ValueError: If start_time format is invalid
        """
        try:
            time_obj = datetime.strptime(self.start_time, "%H:%M").time()
            return datetime.combine(datetime(2024, 1, 1).date(), time_obj)
        except ValueError as e:
            raise ValueError(f"Invalid start_time format '{self.start_time}'. Expected HH:MM format.") from e
    
    def get_end_datetime(self) -> datetime:
        """
        Convert end_time to datetime for comparison.
        Uses a fixed date (2024-01-01) since we only care about time comparison.
        
        Returns:
            datetime: Datetime object with the end time
            
        Raises:
            ValueError: If end_time format is invalid
        """
        try:
            time_obj = datetime.strptime(self.end_time, "%H:%M").time()
            return datetime.combine(datetime(2024, 1, 1).date(), time_obj)
        except ValueError as e:
            raise ValueError(f"Invalid end_time format '{self.end_time}'. Expected HH:MM format.") from e
    
    def get_duration_minutes(self) -> int:
        """
        Calculate the duration of the class in minutes.
        
        Returns:
            int: Duration in minutes
        """
        start_dt = self.get_start_datetime()
        end_dt = self.get_end_datetime()
        duration = end_dt - start_dt
        return int(duration.total_seconds() / 60)
    
    def is_early_morning(self) -> bool:
        """
        Check if this class starts at 8 AM.
        
        Returns:
            bool: True if class starts at 8:00 AM
        """
        return self.start_time == "08:00"
    
    def is_late_evening(self) -> bool:
        """
        Check if this class ends after 6 PM.
        
        Returns:
            bool: True if class ends after 18:00
        """
        end_dt = self.get_end_datetime()
        return end_dt.time() > time(18, 0)
    
    def __str__(self) -> str:
        """String representation of the class slot."""
        return f"{self.subject_code} {self.section} - {self.day} {self.start_time}-{self.end_time} @ {self.venue}"