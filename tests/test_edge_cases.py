"""
Edge case and error condition tests for the Timetable Optimizer system.
Tests boundary conditions, error handling, and unusual scenarios.
"""

import pytest
from timetable_optimizer.optimizer import TimetableOptimizer
from timetable_optimizer.models.preferences import ScoringPreferences

# Define test data locally to avoid import issues
MALFORMED_TIMETABLE = """
This is not a valid timetable format
MATH101 Missing time information
PHYS101 Physics B01 Monday InvalidTime Room201
CHEM101 Chemistry C01 InvalidDay 10:00-12:00 Lab1
"""

EXACT_TIME_OVERLAP = """
MATH101 Mathematics A01 Monday 10:00-12:00 Room101
PHYS101 Physics B01 Monday 10:00-12:00 Room201
"""

PARTIAL_TIME_OVERLAP = """
MATH101 Mathematics A01 Monday 10:00-12:00 Room101
PHYS101 Physics B01 Monday 11:30-13:30 Room201
"""

ADJACENT_TIME_SLOTS = """
MATH101 Mathematics A01 Monday 10:00-12:00 Room101
PHYS101 Physics B01 Monday 12:00-14:00 Room201
CHEM101 Chemistry C01 Monday 14:00-16:00 Lab1
"""

SINGLE_CLASS_TIMETABLE = """
MATH101 Mathematics A01 Monday 10:00-12:00 Room101
PHYS101 Physics B01 Tuesday 14:00-16:00 Room201
CHEM101 Chemistry C01 Wednesday 09:00-11:00 Lab1
"""


class TestEdgeCases:
    """Test edge cases and error conditions."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.optimizer = TimetableOptimizer()
    
    def test_empty_timetable_text(self):
        """Test with empty timetable text."""
        with pytest.raises(ValueError, match="Timetable text cannot be empty"):
            self.optimizer.optimize_timetable("", ['MATH101'])
    
    def test_whitespace_only_timetable(self):
        """Test with whitespace-only timetable text."""
        whitespace_text = "   \n\t\n   \n"
        with pytest.raises(ValueError, match="No valid class data could be parsed"):
            self.optimizer.optimize_timetable(whitespace_text, ['MATH101'])
    
    def test_malformed_timetable_data(self):
        """Test with malformed timetable data."""
        with pytest.raises(ValueError, match="No valid class data could be parsed"):
            self.optimizer.optimize_timetable(MALFORMED_TIMETABLE, ['MATH101'])
    
    def test_empty_subject_list(self):
        """Test with empty selected subjects list."""
        timetable_text = "MATH101 Mathematics A01 Monday 10:00-12:00 Room101"
        with pytest.raises(ValueError, match="At least one subject must be selected"):
            self.optimizer.optimize_timetable(timetable_text, [])
    
    def test_none_subject_list(self):
        """Test with None as selected subjects."""
        timetable_text = "MATH101 Mathematics A01 Monday 10:00-12:00 Room101"
        with pytest.raises(ValueError, match="At least one subject must be selected"):
            self.optimizer.optimize_timetable(timetable_text, None)
    
    def test_nonexistent_subjects(self):
        """Test with subjects that don't exist in timetable."""
        timetable_text = "MATH101 Mathematics A01 Monday 10:00-12:00 Room101"
        with pytest.raises(ValueError, match="Subject .* not found in timetable"):
            self.optimizer.optimize_timetable(timetable_text, ['NONEXISTENT'])
    
    def test_exact_time_overlap(self):
        """Test with classes that have exact same time slots."""
        result = self.optimizer.optimize_timetable(
            EXACT_TIME_OVERLAP,
            ['MATH101', 'PHYS101']
        )
        
        # Should detect conflict and return no valid timetables
        assert result.total_combinations == 1
        assert len(result.valid_timetables) == 0
        assert result.invalid_combinations == 1
    
    def test_partial_time_overlap(self):
        """Test with classes that partially overlap."""
        result = self.optimizer.optimize_timetable(
            PARTIAL_TIME_OVERLAP,
            ['MATH101', 'PHYS101']
        )
        
        # Should detect conflict and return no valid timetables
        assert result.total_combinations == 1
        assert len(result.valid_timetables) == 0
        assert result.invalid_combinations == 1
    
    def test_adjacent_time_slots_no_conflict(self):
        """Test with adjacent time slots (should not conflict)."""
        result = self.optimizer.optimize_timetable(
            ADJACENT_TIME_SLOTS,
            ['MATH101', 'PHYS101', 'CHEM101']
        )
        
        # Adjacent slots should not conflict
        assert result.total_combinations == 1
        assert len(result.valid_timetables) == 1
        assert result.invalid_combinations == 0
    
    def test_single_class_per_subject(self):
        """Test with single class per subject (no combinations)."""
        result = self.optimizer.optimize_timetable(
            SINGLE_CLASS_TIMETABLE,
            ['MATH101', 'PHYS101', 'CHEM101']
        )
        
        # Should have exactly one combination
        assert result.total_combinations == 1
        assert len(result.valid_timetables) == 1
        assert result.invalid_combinations == 0
    
    def test_zero_top_n(self):
        """Test with top_n = 0."""
        timetable_text = "MATH101 Mathematics A01 Monday 10:00-12:00 Room101"
        with pytest.raises(ValueError, match="top_n must be a positive integer"):
            self.optimizer.optimize_timetable(timetable_text, ['MATH101'], top_n=0)
    
    def test_negative_top_n(self):
        """Test with negative top_n."""
        timetable_text = "MATH101 Mathematics A01 Monday 10:00-12:00 Room101"
        with pytest.raises(ValueError, match="top_n must be a positive integer"):
            self.optimizer.optimize_timetable(timetable_text, ['MATH101'], top_n=-1)
    
    def test_very_large_top_n(self):
        """Test with top_n larger than available combinations."""
        timetable_text = "MATH101 Mathematics A01 Monday 10:00-12:00 Room101"
        result = self.optimizer.optimize_timetable(timetable_text, ['MATH101'], top_n=1000)
        
        # Should return all available combinations (just 1 in this case)
        assert len(result.top_recommendations) == 1
    
    def test_boundary_time_values(self):
        """Test with boundary time values (00:00, 23:59)."""
        boundary_timetable = """
        MATH101 Mathematics A01 Monday 00:00-02:00 Room101
        PHYS101 Physics B01 Tuesday 22:00-23:59 Room201
        """
        
        result = self.optimizer.optimize_timetable(
            boundary_timetable,
            ['MATH101', 'PHYS101']
        )
        
        # Should handle boundary times
        assert result.total_combinations == 1
        assert len(result.valid_timetables) == 1