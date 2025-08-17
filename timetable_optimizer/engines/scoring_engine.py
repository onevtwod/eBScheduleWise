"""
Scoring engine for ranking timetables based on convenience preferences.
"""

from typing import List, Dict
from datetime import datetime, timedelta
from ..models.timetable import Timetable
from ..models.class_slot import ClassSlot
from ..models.preferences import ScoringPreferences


class ScoringEngine:
    """Engine for calculating convenience scores for timetables."""
    
    def __init__(self, preferences: ScoringPreferences = None):
        """
        Initialize the scoring engine with preferences.
        
        Args:
            preferences: Scoring preferences configuration. Uses defaults if None.
        """
        self.preferences = preferences or ScoringPreferences()
        self.preferences.validate()
    
    def calculate_score(self, timetable: Timetable) -> int:
        """
        Calculate the total convenience score for a timetable.
        
        Args:
            timetable: The timetable to score
            
        Returns:
            int: Total convenience score
        """
        if not timetable.classes:
            return 0
        
        # Start with base score
        score = self.preferences.base_score
        
        # Apply penalties and bonuses
        score -= self.apply_early_morning_penalty(timetable)
        score += self.calculate_day_span_bonus(timetable)
        score -= self.calculate_gap_penalty(timetable)
        score -= self.apply_late_evening_penalty(timetable)
        
        # Ensure score doesn't go below 0
        return max(0, score)
    
    def apply_early_morning_penalty(self, timetable: Timetable) -> int:
        """
        Calculate penalty for 8 AM classes.
        
        Args:
            timetable: The timetable to analyze
            
        Returns:
            int: Total penalty points for early morning classes
        """
        early_classes = timetable.get_early_morning_classes()
        return len(early_classes) * self.preferences.early_morning_penalty
    
    def calculate_day_span_bonus(self, timetable: Timetable) -> int:
        """
        Calculate bonus for fewer-day schedules.
        
        Args:
            timetable: The timetable to analyze
            
        Returns:
            int: Bonus points for fewer-day schedules
        """
        days_used = timetable.get_days_used()
        num_days = len(days_used)
        
        if num_days == 3:
            return self.preferences.three_day_bonus
        elif num_days == 4:
            return self.preferences.four_day_bonus
        else:
            return 0
    
    def calculate_gap_penalty(self, timetable: Timetable) -> int:
        """
        Calculate penalty for gaps between classes on the same day.
        
        Args:
            timetable: The timetable to analyze
            
        Returns:
            int: Total penalty points for gaps between classes
        """
        total_penalty = 0
        classes_by_day = timetable.get_classes_by_day()
        
        for day, classes in classes_by_day.items():
            if len(classes) < 2:
                continue  # No gaps possible with less than 2 classes
            
            # Classes are already sorted by start time in get_classes_by_day()
            for i in range(len(classes) - 1):
                current_class = classes[i]
                next_class = classes[i + 1]
                
                # Calculate gap between end of current class and start of next class
                current_end = current_class.get_end_datetime()
                next_start = next_class.get_start_datetime()
                
                gap_duration = next_start - current_end
                gap_hours = gap_duration.total_seconds() / 3600
                
                # Only penalize if there's actually a gap (positive duration)
                if gap_hours > 0:
                    total_penalty += int(gap_hours) * self.preferences.gap_penalty_per_hour
        
        return total_penalty
    
    def apply_late_evening_penalty(self, timetable: Timetable) -> int:
        """
        Calculate penalty for classes ending after 6 PM.
        
        Args:
            timetable: The timetable to analyze
            
        Returns:
            int: Total penalty points for late evening classes
        """
        late_classes = timetable.get_late_evening_classes()
        return len(late_classes) * self.preferences.late_evening_penalty
    
    def score_timetables(self, timetables: List[Timetable]) -> List[Timetable]:
        """
        Score a list of timetables and sort them by score in descending order.
        
        Args:
            timetables: List of timetables to score
            
        Returns:
            List[Timetable]: Timetables sorted by score (highest first)
        """
        # Calculate scores for all timetables
        for timetable in timetables:
            timetable.score = self.calculate_score(timetable)
        
        # Sort by score in descending order (highest score first)
        return sorted(timetables, key=lambda t: t.score or 0, reverse=True)
    
    def get_score_breakdown(self, timetable: Timetable) -> dict:
        """
        Get a detailed breakdown of how the score was calculated.
        
        Args:
            timetable: The timetable to analyze
            
        Returns:
            dict: Breakdown of score components
        """
        if not timetable.classes:
            return {
                'base_score': 0,
                'early_morning_penalty': 0,
                'day_span_bonus': 0,
                'gap_penalty': 0,
                'late_evening_penalty': 0,
                'final_score': 0
            }
        
        base_score = self.preferences.base_score
        early_penalty = self.apply_early_morning_penalty(timetable)
        day_bonus = self.calculate_day_span_bonus(timetable)
        gap_penalty = self.calculate_gap_penalty(timetable)
        late_penalty = self.apply_late_evening_penalty(timetable)
        
        final_score = max(0, base_score - early_penalty + day_bonus - gap_penalty - late_penalty)
        
        return {
            'base_score': base_score,
            'early_morning_penalty': early_penalty,
            'day_span_bonus': day_bonus,
            'gap_penalty': gap_penalty,
            'late_evening_penalty': late_penalty,
            'final_score': final_score
        }
    
    def update_preferences(self, new_preferences: ScoringPreferences):
        """
        Update the scoring preferences.
        
        Args:
            new_preferences: New preferences to use for scoring
        """
        new_preferences.validate()
        self.preferences = new_preferences
    
    def update_preferences_from_dict(self, updates: dict):
        """
        Update scoring preferences from a dictionary of changes.
        
        Args:
            updates: Dictionary containing preference updates
            
        Raises:
            ValueError: If any update key or value is invalid
        """
        new_preferences = self.preferences.update_from_dict(updates)
        self.preferences = new_preferences
    
    def recalculate_scores(self, timetables: List[Timetable]) -> List[Timetable]:
        """
        Recalculate scores for a list of timetables using current preferences.
        
        Args:
            timetables: List of timetables to recalculate scores for
            
        Returns:
            List[Timetable]: Timetables with updated scores, sorted by score
        """
        return self.score_timetables(timetables)
    
    def compare_preferences(self, timetable: Timetable, other_preferences: ScoringPreferences) -> dict:
        """
        Compare how a timetable would score with different preferences.
        
        Args:
            timetable: The timetable to score
            other_preferences: Alternative preferences to compare against
            
        Returns:
            dict: Comparison showing scores with both preference sets
        """
        current_score = self.calculate_score(timetable)
        current_breakdown = self.get_score_breakdown(timetable)
        
        # Temporarily use other preferences
        original_preferences = self.preferences
        self.preferences = other_preferences
        other_score = self.calculate_score(timetable)
        other_breakdown = self.get_score_breakdown(timetable)
        
        # Restore original preferences
        self.preferences = original_preferences
        
        return {
            'current_preferences': {
                'score': current_score,
                'breakdown': current_breakdown
            },
            'alternative_preferences': {
                'score': other_score,
                'breakdown': other_breakdown
            },
            'score_difference': other_score - current_score
        }
    
    def get_preference_impact(self, timetables: List[Timetable], preference_changes: dict) -> dict:
        """
        Analyze the impact of preference changes on a set of timetables.
        
        Args:
            timetables: List of timetables to analyze
            preference_changes: Dictionary of preference changes to test
            
        Returns:
            dict: Analysis of how the changes would affect scoring
        """
        if not timetables:
            return {'error': 'No timetables provided for analysis'}
        
        # Calculate current scores
        current_scores = [self.calculate_score(t) for t in timetables]
        
        # Create new preferences with changes
        try:
            new_preferences = self.preferences.update_from_dict(preference_changes)
        except ValueError as e:
            return {'error': f'Invalid preference changes: {str(e)}'}
        
        # Calculate new scores
        original_preferences = self.preferences
        self.preferences = new_preferences
        new_scores = [self.calculate_score(t) for t in timetables]
        self.preferences = original_preferences
        
        # Analyze the impact
        score_changes = [new - old for new, old in zip(new_scores, current_scores)]
        
        return {
            'preference_changes': preference_changes,
            'timetables_analyzed': len(timetables),
            'average_score_change': sum(score_changes) / len(score_changes),
            'max_score_increase': max(score_changes),
            'max_score_decrease': min(score_changes),
            'timetables_improved': sum(1 for change in score_changes if change > 0),
            'timetables_worsened': sum(1 for change in score_changes if change < 0),
            'timetables_unchanged': sum(1 for change in score_changes if change == 0)
        }
    
    def get_optimal_preferences_suggestion(self, timetables: List[Timetable], target_factors: dict = None) -> dict:
        """
        Suggest preference adjustments based on timetable characteristics.
        
        Args:
            timetables: List of timetables to analyze
            target_factors: Dictionary specifying desired characteristics
                          (e.g., {'minimize_early_classes': True, 'prefer_fewer_days': True})
            
        Returns:
            dict: Suggested preference adjustments
        """
        if not timetables:
            return {'error': 'No timetables provided for analysis'}
        
        target_factors = target_factors or {}
        suggestions = {}
        
        # Analyze timetable characteristics
        early_class_count = sum(len(t.get_early_morning_classes()) for t in timetables)
        late_class_count = sum(len(t.get_late_evening_classes()) for t in timetables)
        avg_days_used = sum(len(t.get_days_used()) for t in timetables) / len(timetables)
        
        # Generate suggestions based on characteristics and targets
        if target_factors.get('minimize_early_classes', False) and early_class_count > 0:
            suggestions['early_morning_penalty'] = min(self.preferences.early_morning_penalty + 10, 200)
        
        if target_factors.get('minimize_late_classes', False) and late_class_count > 0:
            suggestions['late_evening_penalty'] = min(self.preferences.late_evening_penalty + 5, 100)
        
        if target_factors.get('prefer_fewer_days', False) and avg_days_used > 3.5:
            suggestions['three_day_bonus'] = min(self.preferences.three_day_bonus + 20, 500)
            suggestions['four_day_bonus'] = min(self.preferences.four_day_bonus + 10, 300)
        
        if target_factors.get('minimize_gaps', False):
            suggestions['gap_penalty_per_hour'] = min(self.preferences.gap_penalty_per_hour + 2, 50)
        
        return {
            'current_preferences': self.preferences.to_dict(),
            'suggested_changes': suggestions,
            'analysis': {
                'total_timetables': len(timetables),
                'early_classes_found': early_class_count,
                'late_classes_found': late_class_count,
                'average_days_used': round(avg_days_used, 1)
            }
        }