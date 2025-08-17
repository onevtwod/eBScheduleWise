"""
Preferences and result data models for timetable optimization.
"""

from dataclasses import dataclass
from typing import List
from .timetable import Timetable


@dataclass
class ScoringPreferences:
    """Configuration for timetable scoring preferences."""
    
    base_score: int = 100
    early_morning_penalty: int = 25  # Per 8 AM class
    three_day_bonus: int = 50
    four_day_bonus: int = 20
    gap_penalty_per_hour: int = 5
    late_evening_penalty: int = 10   # Per class ending after 6 PM
    
    def validate(self) -> bool:
        """
        Validate that all preference values are reasonable.
        
        Returns:
            bool: True if all values are valid
            
        Raises:
            ValueError: If any preference value is invalid
        """
        # Basic validation
        if self.base_score <= 0:
            raise ValueError("Base score must be positive")
        
        if self.early_morning_penalty < 0:
            raise ValueError("Early morning penalty cannot be negative")
        
        if self.three_day_bonus < 0:
            raise ValueError("Three day bonus cannot be negative")
        
        if self.four_day_bonus < 0:
            raise ValueError("Four day bonus cannot be negative")
        
        if self.gap_penalty_per_hour < 0:
            raise ValueError("Gap penalty per hour cannot be negative")
        
        if self.late_evening_penalty < 0:
            raise ValueError("Late evening penalty cannot be negative")
        
        # Bounds checking for reasonable values
        if self.base_score > 1000:
            raise ValueError("Base score should not exceed 1000")
        
        if self.early_morning_penalty > 200:
            raise ValueError("Early morning penalty should not exceed 200")
        
        if self.three_day_bonus > 500:
            raise ValueError("Three day bonus should not exceed 500")
        
        if self.four_day_bonus > 300:
            raise ValueError("Four day bonus should not exceed 300")
        
        if self.gap_penalty_per_hour > 50:
            raise ValueError("Gap penalty per hour should not exceed 50")
        
        if self.late_evening_penalty > 100:
            raise ValueError("Late evening penalty should not exceed 100")
        
        # Logical validation
        if self.three_day_bonus < self.four_day_bonus:
            raise ValueError("Three day bonus should be greater than or equal to four day bonus")
        
        return True
    
    def get_max_possible_penalty(self, num_classes: int) -> int:
        """
        Calculate the maximum possible penalty for a given number of classes.
        This helps in understanding the scoring range.
        
        Args:
            num_classes: Number of classes in the timetable
            
        Returns:
            int: Maximum possible penalty points
        """
        # Worst case: all classes are 8 AM and end after 6 PM, with maximum gaps
        max_penalty = (num_classes * self.early_morning_penalty + 
                      num_classes * self.late_evening_penalty +
                      num_classes * 8 * self.gap_penalty_per_hour)  # Assume max 8 hours gap
        return max_penalty
    
    def copy(self) -> 'ScoringPreferences':
        """
        Create a copy of the current preferences.
        
        Returns:
            ScoringPreferences: A new instance with the same values
        """
        return ScoringPreferences(
            base_score=self.base_score,
            early_morning_penalty=self.early_morning_penalty,
            three_day_bonus=self.three_day_bonus,
            four_day_bonus=self.four_day_bonus,
            gap_penalty_per_hour=self.gap_penalty_per_hour,
            late_evening_penalty=self.late_evening_penalty
        )
    
    def update_from_dict(self, updates: dict) -> 'ScoringPreferences':
        """
        Create a new preferences instance with updated values from a dictionary.
        
        Args:
            updates: Dictionary containing preference updates
            
        Returns:
            ScoringPreferences: New instance with updated values
            
        Raises:
            ValueError: If any update key is invalid or value is invalid
        """
        valid_keys = {
            'base_score', 'early_morning_penalty', 'three_day_bonus',
            'four_day_bonus', 'gap_penalty_per_hour', 'late_evening_penalty'
        }
        
        # Check for invalid keys
        invalid_keys = set(updates.keys()) - valid_keys
        if invalid_keys:
            raise ValueError(f"Invalid preference keys: {invalid_keys}")
        
        # Create new preferences with updates
        new_prefs = self.copy()
        for key, value in updates.items():
            if not isinstance(value, (int, float)):
                raise ValueError(f"Preference value for '{key}' must be a number")
            setattr(new_prefs, key, int(value))
        
        # Validate the new preferences
        new_prefs.validate()
        return new_prefs
    
    def get_preference_ranges(self) -> dict:
        """
        Get the valid ranges for each preference value.
        
        Returns:
            dict: Dictionary mapping preference names to their valid ranges
        """
        return {
            'base_score': {'min': 1, 'max': 1000, 'description': 'Starting score for all timetables'},
            'early_morning_penalty': {'min': 0, 'max': 200, 'description': 'Penalty per 8 AM class'},
            'three_day_bonus': {'min': 0, 'max': 500, 'description': 'Bonus for 3-day schedules'},
            'four_day_bonus': {'min': 0, 'max': 300, 'description': 'Bonus for 4-day schedules'},
            'gap_penalty_per_hour': {'min': 0, 'max': 50, 'description': 'Penalty per hour of gap between classes'},
            'late_evening_penalty': {'min': 0, 'max': 100, 'description': 'Penalty per class ending after 6 PM'}
        }
    
    def to_dict(self) -> dict:
        """
        Convert preferences to a dictionary.
        
        Returns:
            dict: Dictionary representation of preferences
        """
        return {
            'base_score': self.base_score,
            'early_morning_penalty': self.early_morning_penalty,
            'three_day_bonus': self.three_day_bonus,
            'four_day_bonus': self.four_day_bonus,
            'gap_penalty_per_hour': self.gap_penalty_per_hour,
            'late_evening_penalty': self.late_evening_penalty
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'ScoringPreferences':
        """
        Create preferences from a dictionary.
        
        Args:
            data: Dictionary containing preference values
            
        Returns:
            ScoringPreferences: New instance created from dictionary
        """
        # Filter to only include valid keys
        valid_keys = {
            'base_score', 'early_morning_penalty', 'three_day_bonus',
            'four_day_bonus', 'gap_penalty_per_hour', 'late_evening_penalty'
        }
        filtered_data = {k: v for k, v in data.items() if k in valid_keys}
        
        prefs = cls(**filtered_data)
        prefs.validate()
        return prefs


@dataclass
class OptimizationResult:
    """Results from timetable optimization process."""
    
    valid_timetables: List[Timetable]
    total_combinations: int
    invalid_combinations: int
    top_recommendations: List[Timetable]
    
    def get_success_rate(self) -> float:
        """
        Calculate the percentage of valid timetables.
        
        Returns:
            float: Success rate as a percentage (0-100)
        """
        if self.total_combinations == 0:
            return 0.0
        return (len(self.valid_timetables) / self.total_combinations) * 100
    
    def get_best_score(self) -> int:
        """
        Get the highest score among valid timetables.
        
        Returns:
            int: Best score, or 0 if no valid timetables
        """
        if not self.valid_timetables:
            return 0
        
        scores = [t.score for t in self.valid_timetables if t.score is not None]
        return max(scores) if scores else 0
    
    def get_worst_score(self) -> int:
        """
        Get the lowest score among valid timetables.
        
        Returns:
            int: Worst score, or 0 if no valid timetables
        """
        if not self.valid_timetables:
            return 0
        
        scores = [t.score for t in self.valid_timetables if t.score is not None]
        return min(scores) if scores else 0
    
    def get_average_score(self) -> float:
        """
        Calculate the average score of valid timetables.
        
        Returns:
            float: Average score, or 0.0 if no valid timetables
        """
        if not self.valid_timetables:
            return 0.0
        
        scores = [t.score for t in self.valid_timetables if t.score is not None]
        return sum(scores) / len(scores) if scores else 0.0
    
    def to_dict(self) -> dict:
        """
        Convert optimization result to a dictionary for JSON serialization.
        
        Returns:
            dict: Dictionary representation of the optimization result
        """
        return {
            'total_combinations': self.total_combinations,
            'invalid_combinations': self.invalid_combinations,
            'valid_timetables_count': len(self.valid_timetables),
            'success_rate': self.get_success_rate(),
            'best_score': self.get_best_score(),
            'worst_score': self.get_worst_score(),
            'average_score': self.get_average_score(),
            'top_recommendations_count': len(self.top_recommendations),
            'top_recommendations': [
                {
                    'score': timetable.score,
                    'days_used': list(timetable.get_days_used()),
                    'total_hours': timetable.calculate_total_hours(),
                    'subjects': list(timetable.get_subjects()),
                    'total_classes': timetable.get_total_classes(),
                    'early_morning_classes': len(timetable.get_early_morning_classes()),
                    'late_evening_classes': len(timetable.get_late_evening_classes()),
                    'classes': [
                        {
                            'subject_code': cls.subject_code,
                            'subject_name': cls.subject_name,
                            'section': cls.section,
                            'day': cls.day,
                            'start_time': cls.start_time,
                            'end_time': cls.end_time,
                            'venue': cls.venue
                        }
                        for cls in timetable.classes
                    ]
                }
                for timetable in self.top_recommendations
            ]
        }
    
    def __str__(self) -> str:
        """String representation of optimization results."""
        lines = [
            f"Optimization Results:",
            f"  Total combinations generated: {self.total_combinations}",
            f"  Valid timetables: {len(self.valid_timetables)}",
            f"  Invalid combinations: {self.invalid_combinations}",
            f"  Success rate: {self.get_success_rate():.1f}%",
            f"  Top recommendations: {len(self.top_recommendations)}"
        ]
        
        if self.valid_timetables:
            lines.extend([
                f"  Best score: {self.get_best_score()}",
                f"  Worst score: {self.get_worst_score()}",
                f"  Average score: {self.get_average_score():.1f}"
            ])
        
        return "\n".join(lines)