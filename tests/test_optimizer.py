"""
Integration tests for the TimetableOptimizer orchestrator.
"""

import pytest
from timetable_optimizer.optimizer import TimetableOptimizer
from timetable_optimizer.models.preferences import ScoringPreferences


class TestTimetableOptimizer:
    """Test suite for the main TimetableOptimizer orchestrator."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.optimizer = TimetableOptimizer()
        
        # Sample timetable text with multiple subjects and sections
        self.sample_timetable_text = """
LMPU3192 Physics Lab FCI1 Monday 08:00-10:00 Lab A
LMPU3192 Physics Lab FCI1 Wednesday 14:00-16:00 Lab A
LMPU3192 Physics Lab FCI2 Tuesday 10:00-12:00 Lab B
LMPU3192 Physics Lab FCI2 Thursday 16:00-18:00 Lab B
MATH2001 Calculus A01 Monday 10:00-12:00 Room 101
MATH2001 Calculus A01 Wednesday 10:00-12:00 Room 101
MATH2001 Calculus A02 Tuesday 14:00-16:00 Room 102
MATH2001 Calculus A02 Thursday 14:00-16:00 Room 102
CS101 Programming SEC1 Monday 14:00-16:00 Lab C
CS101 Programming SEC1 Friday 10:00-12:00 Lab C
CS101 Programming SEC2 Tuesday 08:00-10:00 Lab D
CS101 Programming SEC2 Thursday 10:00-12:00 Lab D
        """.strip()
        
        # Simple timetable with no conflicts
        self.simple_timetable_text = """
MATH101 Mathematics A01 Monday 10:00-12:00 Room 1
PHYS101 Physics B01 Tuesday 14:00-16:00 Room 2
        """.strip()
        
        # Timetable with conflicts
        self.conflicting_timetable_text = """
MATH101 Mathematics A01 Monday 10:00-12:00 Room 1
PHYS101 Physics B01 Monday 11:00-13:00 Room 2
        """.strip()
    
    def test_optimize_timetable_success(self):
        """Test successful optimization with valid input."""
        selected_subjects = ['LMPU3192', 'MATH2001']
        
        result = self.optimizer.optimize_timetable(
            self.sample_timetable_text,
            selected_subjects,
            top_n=3
        )
        
        # Verify result structure
        assert result is not None
        assert result.total_combinations == 4  # 2 sections × 2 sections
        assert len(result.valid_timetables) > 0
        assert len(result.top_recommendations) <= 3
        assert result.invalid_combinations >= 0
        
        # Verify all recommendations have scores
        for timetable in result.top_recommendations:
            assert timetable.score is not None
            assert timetable.score >= 0
        
        # Verify recommendations are sorted by score (descending)
        scores = [t.score for t in result.top_recommendations]
        assert scores == sorted(scores, reverse=True)
    
    def test_optimize_timetable_no_conflicts(self):
        """Test optimization with timetable that has no conflicts."""
        selected_subjects = ['MATH101', 'PHYS101']
        
        result = self.optimizer.optimize_timetable(
            self.simple_timetable_text,
            selected_subjects,
            top_n=5
        )
        
        assert result.total_combinations == 1
        assert len(result.valid_timetables) == 1
        assert result.invalid_combinations == 0
        assert len(result.top_recommendations) == 1
    
    def test_optimize_timetable_all_conflicts(self):
        """Test optimization where all combinations have conflicts."""
        selected_subjects = ['MATH101', 'PHYS101']
        
        result = self.optimizer.optimize_timetable(
            self.conflicting_timetable_text,
            selected_subjects,
            top_n=5
        )
        
        assert result.total_combinations == 1
        assert len(result.valid_timetables) == 0
        assert result.invalid_combinations == 1
        assert len(result.top_recommendations) == 0
    
    def test_optimize_timetable_empty_text(self):
        """Test optimization with empty timetable text."""
        with pytest.raises(ValueError, match="Timetable text cannot be empty"):
            self.optimizer.optimize_timetable("", ['MATH101'])
    
    def test_optimize_timetable_no_subjects(self):
        """Test optimization with no selected subjects."""
        with pytest.raises(ValueError, match="At least one subject must be selected"):
            self.optimizer.optimize_timetable(self.sample_timetable_text, [])
    
    def test_optimize_timetable_invalid_top_n(self):
        """Test optimization with invalid top_n parameter."""
        with pytest.raises(ValueError, match="top_n must be a positive integer"):
            self.optimizer.optimize_timetable(
                self.sample_timetable_text,
                ['MATH101'],
                top_n=0
            )
    
    def test_optimize_timetable_duplicate_subjects(self):
        """Test optimization with duplicate subjects in selection."""
        with pytest.raises(ValueError, match="Selected subjects list contains duplicates"):
            self.optimizer.optimize_timetable(
                self.sample_timetable_text,
                ['MATH2001', 'MATH2001']
            )
    
    def test_optimize_timetable_unavailable_subject(self):
        """Test optimization with subject not in timetable data."""
        with pytest.raises(ValueError, match="not available in the timetable data"):
            self.optimizer.optimize_timetable(
                self.sample_timetable_text,
                ['NONEXISTENT']
            )
    
    def test_get_available_subjects(self):
        """Test getting available subjects from timetable text."""
        available = self.optimizer.get_available_subjects(self.sample_timetable_text)
        
        assert isinstance(available, dict)
        assert 'LMPU3192' in available
        assert 'MATH2001' in available
        assert 'CS101' in available
        
        # Check sections
        assert set(available['LMPU3192']) == {'FCI1', 'FCI2'}
        assert set(available['MATH2001']) == {'A01', 'A02'}
        assert set(available['CS101']) == {'SEC1', 'SEC2'}
    
    def test_get_available_subjects_empty_text(self):
        """Test getting available subjects with empty text."""
        with pytest.raises(ValueError, match="No valid class data could be parsed"):
            self.optimizer.get_available_subjects("")
    
    def test_update_preferences(self):
        """Test updating scoring preferences."""
        new_preferences = ScoringPreferences(
            base_score=150,
            early_morning_penalty=30
        )
        
        # Should not raise any exceptions
        self.optimizer.update_preferences(new_preferences)
        
        # Verify preferences were updated
        assert self.optimizer.scoring_engine.preferences.base_score == 150
        assert self.optimizer.scoring_engine.preferences.early_morning_penalty == 30
    
    def test_get_timetable_details(self):
        """Test getting detailed timetable information."""
        selected_subjects = ['MATH101', 'PHYS101']
        
        result = self.optimizer.optimize_timetable(
            self.simple_timetable_text,
            selected_subjects
        )
        
        if result.top_recommendations:
            timetable = result.top_recommendations[0]
            details = self.optimizer.get_timetable_details(timetable)
            
            assert 'timetable' in details
            assert 'score_breakdown' in details
            assert 'total_classes' in details
            assert 'days_used' in details
            assert 'subjects' in details
            assert 'total_hours' in details
            assert 'early_morning_classes' in details
            assert 'late_evening_classes' in details
            
            # Verify data types
            assert isinstance(details['total_classes'], int)
            assert isinstance(details['days_used'], list)
            assert isinstance(details['subjects'], list)
            assert isinstance(details['total_hours'], float)
            assert isinstance(details['early_morning_classes'], int)
            assert isinstance(details['late_evening_classes'], int)
    
    def test_get_parsing_stats(self):
        """Test getting parsing statistics."""
        stats = self.optimizer.get_parsing_stats(self.sample_timetable_text)
        
        assert isinstance(stats, dict)
        assert 'total_lines' in stats
        assert 'parsed_lines' in stats
        assert 'failed_lines' in stats
        
        assert stats['total_lines'] > 0
        assert stats['parsed_lines'] > 0
        assert stats['failed_lines'] >= 0
        assert stats['total_lines'] == stats['parsed_lines'] + stats['failed_lines']
    
    def test_custom_preferences_integration(self):
        """Test optimization with custom preferences."""
        custom_preferences = ScoringPreferences(
            base_score=200,
            early_morning_penalty=50,
            three_day_bonus=100
        )
        
        optimizer = TimetableOptimizer(custom_preferences)
        
        result = optimizer.optimize_timetable(
            self.sample_timetable_text,
            ['LMPU3192', 'MATH2001']
        )
        
        # Verify custom preferences are being used
        assert len(result.valid_timetables) > 0
        
        # Check that scores reflect custom preferences
        for timetable in result.valid_timetables:
            assert timetable.score is not None
            # With higher base score, scores should generally be higher
            assert timetable.score >= 0
    
    def test_large_combination_handling(self):
        """Test handling of scenarios with many combinations."""
        # Create timetable with multiple subjects and sections
        large_timetable_text = """
SUBJ101 Subject1 A01 Monday 10:00-12:00 Room1
SUBJ101 Subject1 A02 Tuesday 10:00-12:00 Room1
SUBJ101 Subject1 A03 Wednesday 10:00-12:00 Room1
SUBJ201 Subject2 B01 Monday 14:00-16:00 Room2
SUBJ201 Subject2 B02 Tuesday 14:00-16:00 Room2
SUBJ201 Subject2 B03 Wednesday 14:00-16:00 Room2
SUBJ301 Subject3 C01 Thursday 10:00-12:00 Room3
SUBJ301 Subject3 C02 Friday 10:00-12:00 Room3
        """.strip()
        
        selected_subjects = ['SUBJ101', 'SUBJ201', 'SUBJ301']
        
        result = self.optimizer.optimize_timetable(
            large_timetable_text,
            selected_subjects,
            top_n=10
        )
        
        # Should handle 3×3×2 = 18 combinations
        assert result.total_combinations == 18
        assert len(result.valid_timetables) > 0
        assert len(result.top_recommendations) <= 10
    
    def test_error_handling_malformed_input(self):
        """Test error handling with malformed timetable text."""
        malformed_text = "This is not a valid timetable format"
        
        with pytest.raises(ValueError, match="No valid class data could be parsed"):
            self.optimizer.optimize_timetable(malformed_text, ['MATH101'])
    
    def test_optimization_result_methods(self):
        """Test OptimizationResult helper methods."""
        result = self.optimizer.optimize_timetable(
            self.sample_timetable_text,
            ['LMPU3192', 'MATH2001']
        )
        
        # Test success rate calculation
        success_rate = result.get_success_rate()
        assert 0 <= success_rate <= 100
        
        if result.valid_timetables:
            # Test score methods
            best_score = result.get_best_score()
            worst_score = result.get_worst_score()
            avg_score = result.get_average_score()
            
            assert best_score >= worst_score
            assert worst_score <= avg_score <= best_score
        
        # Test string representation
        result_str = str(result)
        assert "Optimization Results:" in result_str
        assert f"Total combinations generated: {result.total_combinations}" in result_str