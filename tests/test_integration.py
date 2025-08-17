"""
End-to-end integration tests for the Timetable Optimizer system.
Tests the complete pipeline from raw text input to ranked results.
"""

import pytest
from timetable_optimizer.optimizer import TimetableOptimizer
from timetable_optimizer.models.preferences import ScoringPreferences
from tests.test_data.sample_timetables import (
    BASIC_TIMETABLE, MULTI_SECTION_TIMETABLE, CONFLICTING_TIMETABLE,
    EARLY_MORNING_TIMETABLE, LATE_EVENING_TIMETABLE, GAPPED_TIMETABLE,
    THREE_DAY_TIMETABLE, FOUR_DAY_TIMETABLE, FIVE_DAY_TIMETABLE,
    UNIVERSITY_SAMPLE, SAME_TIME_DIFFERENT_DAYS, ADJACENT_TIME_SLOTS
)


class TestEndToEndIntegration:
    """End-to-end integration tests using real timetable data."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.optimizer = TimetableOptimizer()
    
    def test_basic_optimization_flow(self):
        """Test complete optimization flow with basic timetable."""
        selected_subjects = ['MATH101', 'PHYS101', 'CHEM101']
        
        result = self.optimizer.optimize_timetable(
            BASIC_TIMETABLE,
            selected_subjects,
            top_n=5
        )
        
        # Verify complete pipeline execution
        assert result.total_combinations == 1
        assert len(result.valid_timetables) == 1
        assert result.invalid_combinations == 0
        assert len(result.top_recommendations) == 1
        
        # Verify timetable structure
        timetable = result.top_recommendations[0]
        assert len(timetable.classes) == 3
        assert timetable.score is not None
        assert timetable.score > 0
        
        # Verify all subjects are included
        subjects = {cls.subject_code for cls in timetable.classes}
        assert subjects == {'MATH101', 'PHYS101', 'CHEM101'}
    
    def test_multi_section_optimization(self):
        """Test optimization with multiple sections per subject."""
        selected_subjects = ['LMPU3192', 'MATH2001', 'CS101']
        
        result = self.optimizer.optimize_timetable(
            MULTI_SECTION_TIMETABLE,
            selected_subjects,
            top_n=10
        )
        
        # Should generate 2×2×2 = 8 combinations
        assert result.total_combinations == 8
        assert len(result.valid_timetables) > 0
        assert len(result.top_recommendations) <= 10
        
        # Verify all recommendations have different section combinations
        section_combinations = set()
        for timetable in result.top_recommendations:
            sections = tuple(sorted(cls.section for cls in timetable.classes))
            section_combinations.add(sections)
        
        # Should have unique section combinations
        assert len(section_combinations) == len(result.top_recommendations)
    
    def test_conflict_detection_integration(self):
        """Test integration of conflict detection in full pipeline."""
        selected_subjects = ['MATH101', 'PHYS101', 'CHEM101']
        
        result = self.optimizer.optimize_timetable(
            CONFLICTING_TIMETABLE,
            selected_subjects,
            top_n=5
        )
        
        # All combinations should be invalid due to conflicts
        assert result.total_combinations == 1
        assert len(result.valid_timetables) == 0
        assert result.invalid_combinations == 1
        assert len(result.top_recommendations) == 0
    
    def test_scoring_integration_early_morning(self):
        """Test scoring integration with early morning penalties."""
        selected_subjects = ['MATH101', 'PHYS101', 'CHEM101']
        
        result = self.optimizer.optimize_timetable(
            EARLY_MORNING_TIMETABLE,
            selected_subjects,
            top_n=1
        )
        
        assert len(result.valid_timetables) == 1
        timetable = result.top_recommendations[0]
        
        # Should have penalty for 8 AM classes
        # Base score (100) - early morning penalty (25×2) = 50
        expected_score = 100 - (25 * 2)  # Two 8 AM classes
        assert timetable.score == expected_score
    
    def test_scoring_integration_late_evening(self):
        """Test scoring integration with late evening penalties."""
        selected_subjects = ['MATH101', 'PHYS101', 'CHEM101']
        
        result = self.optimizer.optimize_timetable(
            LATE_EVENING_TIMETABLE,
            selected_subjects,
            top_n=1
        )
        
        assert len(result.valid_timetables) == 1
        timetable = result.top_recommendations[0]
        
        # Should have penalty for classes ending after 6 PM
        # Base score (100) + 3-day bonus (50) - late evening penalty (10×2) = 130
        expected_score = 100 + 50 - (10 * 2)  # 3-day bonus minus two late evening classes
        assert timetable.score == expected_score
    
    def test_scoring_integration_gaps(self):
        """Test scoring integration with gap penalties."""
        selected_subjects = ['MATH101', 'PHYS101', 'CHEM101', 'ENG101']
        
        result = self.optimizer.optimize_timetable(
            GAPPED_TIMETABLE,
            selected_subjects,
            top_n=1
        )
        
        assert len(result.valid_timetables) == 1
        timetable = result.top_recommendations[0]
        
        # Should have gap penalties for Monday schedule plus early morning and late evening penalties
        # Base score (100) - early morning penalty (25) - gap penalty (30) - late evening penalty (10) = 35
        expected_score = 100 - 25 - 30 - 10  # Based on actual score breakdown
        assert timetable.score == expected_score
    
    def test_day_span_bonus_integration(self):
        """Test integration of day span bonuses."""
        # Test 3-day schedule
        selected_subjects = ['MATH101', 'PHYS101', 'CHEM101']
        
        result = self.optimizer.optimize_timetable(
            THREE_DAY_TIMETABLE,
            selected_subjects,
            top_n=1
        )
        
        assert len(result.valid_timetables) == 1
        timetable = result.top_recommendations[0]
        
        # Should get 3-day bonus but also gap penalty: 100 + 50 - 35 = 115
        expected_score = 100 + 50 - 35  # Base + 3-day bonus - gap penalty
        assert timetable.score == expected_score
        
        # Test 4-day schedule
        selected_subjects = ['MATH101', 'PHYS101', 'CHEM101', 'ENG101']
        
        result = self.optimizer.optimize_timetable(
            FOUR_DAY_TIMETABLE,
            selected_subjects,
            top_n=1
        )
        
        assert len(result.valid_timetables) == 1
        timetable = result.top_recommendations[0]
        
        # Should get 4-day bonus: 100 + 20 = 120
        expected_score = 100 + 20
        assert timetable.score == expected_score
    
    def test_university_sample_integration(self):
        """Test with realistic university timetable data."""
        selected_subjects = ['COMP1001', 'MATH1101', 'PHYS1201', 'ENG1301']
        
        result = self.optimizer.optimize_timetable(
            UNIVERSITY_SAMPLE,
            selected_subjects,
            top_n=5
        )
        
        # Should generate 4×4×3×2 = 96 combinations (LEC+TUT for COMP and MATH)
        assert result.total_combinations == 96
        assert len(result.valid_timetables) > 0
        assert len(result.top_recommendations) <= 5
        
        # Verify all subjects are represented in each timetable
        for timetable in result.top_recommendations:
            subjects = {cls.subject_code for cls in timetable.classes}
            assert subjects == {'COMP1001', 'MATH1101', 'PHYS1201', 'ENG1301'}
    
    def test_custom_preferences_integration(self):
        """Test integration with custom scoring preferences."""
        custom_preferences = ScoringPreferences(
            base_score=200,
            early_morning_penalty=50,
            three_day_bonus=100,
            gap_penalty_per_hour=10
        )
        
        optimizer = TimetableOptimizer(custom_preferences)
        selected_subjects = ['MATH101', 'PHYS101', 'CHEM101']
        
        result = optimizer.optimize_timetable(
            EARLY_MORNING_TIMETABLE,
            selected_subjects,
            top_n=1
        )
        
        assert len(result.valid_timetables) == 1
        timetable = result.top_recommendations[0]
        
        # With custom preferences: 200 - (50×2) = 100
        expected_score = 200 - (50 * 2)
        assert timetable.score == expected_score
    
    def test_adjacent_time_slots_integration(self):
        """Test integration with adjacent time slots (no conflicts)."""
        selected_subjects = ['MATH101', 'PHYS101', 'CHEM101']
        
        result = self.optimizer.optimize_timetable(
            ADJACENT_TIME_SLOTS,
            selected_subjects,
            top_n=1
        )
        
        # Adjacent slots should not conflict
        assert result.total_combinations == 1
        assert len(result.valid_timetables) == 1
        assert result.invalid_combinations == 0
        
        timetable = result.top_recommendations[0]
        # No gaps between adjacent classes, so no gap penalty
        assert timetable.score == 100  # Base score only
    
    def test_same_time_different_days_integration(self):
        """Test integration with same times on different days."""
        selected_subjects = ['MATH101', 'PHYS101', 'CHEM101', 'ENG101', 'HIST101']
        
        result = self.optimizer.optimize_timetable(
            SAME_TIME_DIFFERENT_DAYS,
            selected_subjects,
            top_n=1
        )
        
        # Same times on different days should not conflict
        assert result.total_combinations == 1
        assert len(result.valid_timetables) == 1
        assert result.invalid_combinations == 0
        
        timetable = result.top_recommendations[0]
        # 5-day schedule gets no bonus, base score only
        assert timetable.score == 100
    
    def test_optimization_result_methods_integration(self):
        """Test OptimizationResult methods with real data."""
        selected_subjects = ['LMPU3192', 'MATH2001']
        
        result = self.optimizer.optimize_timetable(
            MULTI_SECTION_TIMETABLE,
            selected_subjects,
            top_n=3
        )
        
        # Test success rate
        success_rate = result.get_success_rate()
        assert 0 <= success_rate <= 100
        expected_rate = (len(result.valid_timetables) / result.total_combinations) * 100
        assert abs(success_rate - expected_rate) < 0.01
        
        # Test score statistics
        if result.valid_timetables:
            best_score = result.get_best_score()
            worst_score = result.get_worst_score()
            avg_score = result.get_average_score()
            
            assert best_score >= worst_score
            assert worst_score <= avg_score <= best_score
            
            # Verify against actual scores
            actual_scores = [t.score for t in result.valid_timetables]
            assert best_score == max(actual_scores)
            assert worst_score == min(actual_scores)
            assert abs(avg_score - (sum(actual_scores) / len(actual_scores))) < 0.01
    
    def test_timetable_details_integration(self):
        """Test timetable details extraction with real data."""
        selected_subjects = ['COMP1001', 'MATH1101']
        
        result = self.optimizer.optimize_timetable(
            UNIVERSITY_SAMPLE,
            selected_subjects,
            top_n=1
        )
        
        assert len(result.top_recommendations) > 0
        timetable = result.top_recommendations[0]
        
        details = self.optimizer.get_timetable_details(timetable)
        
        # Verify all expected fields are present
        expected_fields = [
            'timetable', 'score_breakdown', 'total_classes', 'days_used',
            'subjects', 'total_hours', 'early_morning_classes', 'late_evening_classes'
        ]
        for field in expected_fields:
            assert field in details
        
        # Verify data accuracy
        assert details['total_classes'] == len(timetable.classes)
        assert len(details['subjects']) == 2  # COMP1001 and MATH1101
        assert isinstance(details['total_hours'], float)
        assert details['total_hours'] > 0
    
    def test_parsing_stats_integration(self):
        """Test parsing statistics with real data."""
        stats = self.optimizer.get_parsing_stats(UNIVERSITY_SAMPLE)
        
        assert isinstance(stats, dict)
        assert 'total_lines' in stats
        assert 'parsed_lines' in stats
        assert 'failed_lines' in stats
        
        # Count actual lines in UNIVERSITY_SAMPLE
        lines = [line.strip() for line in UNIVERSITY_SAMPLE.strip().split('\n') if line.strip()]
        expected_total = len(lines)
        
        assert stats['total_lines'] == expected_total
        assert stats['parsed_lines'] > 0
        assert stats['failed_lines'] == 0  # All lines should parse successfully
        assert stats['total_lines'] == stats['parsed_lines'] + stats['failed_lines']
    
    def test_available_subjects_integration(self):
        """Test available subjects extraction with real data."""
        available = self.optimizer.get_available_subjects(UNIVERSITY_SAMPLE)
        
        expected_subjects = {'COMP1001', 'MATH1101', 'PHYS1201', 'ENG1301'}
        assert set(available.keys()) == expected_subjects
        
        # Verify sections (includes both LEC and TUT for COMP and MATH)
        assert set(available['COMP1001']) == {'LEC01', 'LEC02', 'TUT01', 'TUT02'}
        assert set(available['MATH1101']) == {'LEC01', 'LEC02', 'TUT01', 'TUT02'}
        assert set(available['PHYS1201']) == {'LAB01', 'LAB02', 'LAB03'}
        assert set(available['ENG1301']) == {'SEC01', 'SEC02'}
    
    def test_error_recovery_integration(self):
        """Test error recovery in the complete pipeline."""
        # Mix valid and invalid data
        mixed_data = BASIC_TIMETABLE + "\nINVALID LINE FORMAT\n" + "ANOTHER BAD LINE"
        
        selected_subjects = ['MATH101', 'PHYS101', 'CHEM101']
        
        # Should still work with valid data
        result = self.optimizer.optimize_timetable(
            mixed_data,
            selected_subjects,
            top_n=1
        )
        
        assert len(result.valid_timetables) == 1
        assert len(result.top_recommendations) == 1
        
        # Verify parsing stats show some failed lines
        stats = self.optimizer.get_parsing_stats(mixed_data)
        assert stats['failed_lines'] > 0
        assert stats['parsed_lines'] > 0