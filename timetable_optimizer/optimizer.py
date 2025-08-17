"""
Main timetable optimizer orchestrator that coordinates all components.
"""

import logging
from typing import List, Dict, Optional
from .parsers.timetable_parser import TimetableParser
from .engines.combination_engine import CombinationEngine
from .engines.constraint_solver import ConstraintSolver
from .engines.scoring_engine import ScoringEngine
from .models.class_slot import ClassSlot
from .models.timetable import Timetable
from .models.preferences import ScoringPreferences, OptimizationResult


class TimetableOptimizer:
    """
    Main orchestrator class that coordinates all timetable optimization components.
    
    This class runs the complete pipeline from raw text parsing to ranked results,
    providing a unified interface for the entire optimization process.
    """
    
    def __init__(self, preferences: Optional[ScoringPreferences] = None):
        """
        Initialize the optimizer with all required components.
        
        Args:
            preferences: Scoring preferences for ranking timetables. Uses defaults if None.
        """
        self.parser = TimetableParser()
        self.combination_engine = CombinationEngine()
        self.constraint_solver = ConstraintSolver()
        self.scoring_engine = ScoringEngine(preferences)
        
        # Set up logging
        self.logger = logging.getLogger(__name__)
        
    def optimize_timetable(self, 
                          timetable_text: str, 
                          selected_subjects: List[str],
                          top_n: int = 5) -> OptimizationResult:
        """
        Run the complete optimization pipeline from raw text to ranked results.
        
        This method orchestrates the entire process:
        1. Parse raw timetable text into structured data
        2. Generate all possible combinations for selected subjects
        3. Filter out invalid combinations with scheduling conflicts
        4. Score and rank valid timetables
        5. Return top N recommendations
        
        Args:
            timetable_text: Raw timetable text containing class information
            selected_subjects: List of subject codes to include in optimization
            top_n: Number of top recommendations to return (default: 5)
            
        Returns:
            OptimizationResult: Complete optimization results with recommendations
            
        Raises:
            ValueError: If input validation fails
            RuntimeError: If optimization process encounters critical errors
        """
        # Step 1: Validate inputs (let ValueError pass through)
        self._validate_inputs(timetable_text, selected_subjects, top_n)
        
        # Step 2: Parse timetable text
        self.logger.info("Starting timetable text parsing...")
        parsed_data = self.parser.parse_timetable_text(timetable_text)
        
        if not parsed_data:
            raise ValueError("No valid class data could be parsed from the input text")
        
        # Step 3: Validate selected subjects are available (let ValueError pass through)
        self._validate_selected_subjects(selected_subjects, parsed_data)
        
        try:
            
            # Step 4: Generate all possible combinations
            self.logger.info(f"Generating combinations for {len(selected_subjects)} subjects...")
            total_combinations = self.combination_engine.calculate_total_combinations(
                selected_subjects, parsed_data
            )
            self.logger.info(f"Total combinations to evaluate: {total_combinations}")
            
            if total_combinations == 0:
                return OptimizationResult(
                    valid_timetables=[],
                    total_combinations=0,
                    invalid_combinations=0,
                    top_recommendations=[]
                )
            
            all_combinations = self.combination_engine.generate_combinations(
                selected_subjects, parsed_data
            )
            
            # Step 5: Filter valid timetables (no scheduling conflicts)
            self.logger.info("Filtering valid timetables...")
            valid_timetables = self.constraint_solver.filter_valid_timetables(all_combinations)
            invalid_count = len(all_combinations) - len(valid_timetables)
            
            self.logger.info(f"Valid timetables: {len(valid_timetables)}, Invalid: {invalid_count}")
            
            if not valid_timetables:
                self.logger.warning("No valid timetables found - all combinations have scheduling conflicts")
                return OptimizationResult(
                    valid_timetables=[],
                    total_combinations=total_combinations,
                    invalid_combinations=invalid_count,
                    top_recommendations=[]
                )
            
            # Step 6: Score and rank timetables
            self.logger.info("Scoring and ranking timetables...")
            scored_timetables = self.scoring_engine.score_timetables(valid_timetables)
            
            # Step 7: Select top N recommendations
            top_recommendations = scored_timetables[:top_n]
            
            self.logger.info(f"Optimization complete. Returning top {len(top_recommendations)} recommendations")
            
            return OptimizationResult(
                valid_timetables=scored_timetables,
                total_combinations=total_combinations,
                invalid_combinations=invalid_count,
                top_recommendations=top_recommendations
            )
            
        except Exception as e:
            self.logger.error(f"Optimization failed: {str(e)}")
            raise RuntimeError(f"Timetable optimization failed: {str(e)}") from e
    
    def get_available_subjects(self, timetable_text: str) -> Dict[str, List[str]]:
        """
        Parse timetable text and return available subjects with their sections.
        
        This method is useful for users to see what subjects are available
        before running the full optimization.
        
        Args:
            timetable_text: Raw timetable text containing class information
            
        Returns:
            Dict[str, List[str]]: Dictionary mapping subject codes to available sections
            
        Raises:
            ValueError: If parsing fails
        """
        try:
            parsed_data = self.parser.parse_timetable_text(timetable_text)
            
            if not parsed_data:
                raise ValueError("No valid class data could be parsed from the input text")
            
            available_subjects = {}
            for subject_code in parsed_data:
                sections = self.combination_engine.get_subject_sections(subject_code, parsed_data)
                available_subjects[subject_code] = sections
            
            return available_subjects
            
        except Exception as e:
            self.logger.error(f"Failed to get available subjects: {str(e)}")
            raise ValueError(f"Failed to parse available subjects: {str(e)}") from e
    
    def update_preferences(self, new_preferences: ScoringPreferences):
        """
        Update scoring preferences and recalculate scores if needed.
        
        Args:
            new_preferences: New preferences to use for scoring
        """
        self.scoring_engine.update_preferences(new_preferences)
        self.logger.info("Scoring preferences updated")
    
    def get_timetable_details(self, timetable: Timetable) -> Dict:
        """
        Get detailed information about a specific timetable including score breakdown.
        
        Args:
            timetable: The timetable to analyze
            
        Returns:
            Dict: Detailed timetable information including score breakdown
        """
        score_breakdown = self.scoring_engine.get_score_breakdown(timetable)
        
        return {
            'timetable': timetable,
            'score_breakdown': score_breakdown,
            'total_classes': timetable.get_total_classes(),
            'days_used': list(timetable.get_days_used()),
            'subjects': list(timetable.get_subjects()),
            'total_hours': timetable.calculate_total_hours(),
            'early_morning_classes': len(timetable.get_early_morning_classes()),
            'late_evening_classes': len(timetable.get_late_evening_classes())
        }
    
    def _validate_inputs(self, timetable_text: str, selected_subjects: List[str], top_n: int):
        """
        Validate input parameters for optimization.
        
        Args:
            timetable_text: Raw timetable text
            selected_subjects: List of subject codes
            top_n: Number of top results to return
            
        Raises:
            ValueError: If any input is invalid
        """
        if not timetable_text or not timetable_text.strip():
            raise ValueError("Timetable text cannot be empty")
        
        if not selected_subjects:
            raise ValueError("At least one subject must be selected")
        
        if not isinstance(selected_subjects, list):
            raise ValueError("Selected subjects must be a list")
        
        if top_n <= 0:
            raise ValueError("top_n must be a positive integer")
        
        # Check for duplicate subjects
        if len(selected_subjects) != len(set(selected_subjects)):
            raise ValueError("Selected subjects list contains duplicates")
    
    def _validate_selected_subjects(self, selected_subjects: List[str], parsed_data: Dict[str, List[ClassSlot]]):
        """
        Validate that all selected subjects are available in parsed data.
        
        Args:
            selected_subjects: List of subject codes to validate
            parsed_data: Parsed timetable data
            
        Raises:
            ValueError: If any selected subject is not available
        """
        available_subjects = set(parsed_data.keys())
        missing_subjects = []
        
        for subject in selected_subjects:
            if subject not in available_subjects:
                missing_subjects.append(subject)
        
        if missing_subjects:
            available_list = sorted(available_subjects)
            raise ValueError(
                f"The following subjects are not available in the timetable data: {missing_subjects}. "
                f"Available subjects: {available_list}"
            )
    
    def get_parsing_stats(self, timetable_text: str) -> Dict[str, int]:
        """
        Get statistics about parsing results for debugging purposes.
        
        Args:
            timetable_text: Raw timetable text to analyze
            
        Returns:
            Dict[str, int]: Parsing statistics
        """
        return self.parser.get_parsing_stats(timetable_text)