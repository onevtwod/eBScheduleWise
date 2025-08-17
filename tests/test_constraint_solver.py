"""
Unit tests for the ConstraintSolver class.
"""

import unittest
from timetable_optimizer.engines.constraint_solver import ConstraintSolver
from timetable_optimizer.models.class_slot import ClassSlot
from timetable_optimizer.models.timetable import Timetable


class TestConstraintSolver(unittest.TestCase):
    """Test cases for the ConstraintSolver class."""
    
    def setUp(self):
        """Set up test fixtures before each test method."""
        self.solver = ConstraintSolver()
        
        # Create sample class slots for testing
        self.slot1 = ClassSlot(
            subject_code="LMPU3192",
            subject_name="Software Engineering",
            section="FCI1",
            day="Monday",
            start_time="09:00",
            end_time="11:00",
            venue="LT1"
        )
        
        self.slot2 = ClassSlot(
            subject_code="LMPU3193",
            subject_name="Database Systems",
            section="FCI1",
            day="Monday",
            start_time="11:00",
            end_time="13:00",
            venue="LT2"
        )
        
        self.slot3 = ClassSlot(
            subject_code="LMPU3194",
            subject_name="Computer Networks",
            section="FCI1",
            day="Tuesday",
            start_time="09:00",
            end_time="11:00",
            venue="LT3"
        )
        
        # Overlapping slot for clash testing
        self.overlapping_slot = ClassSlot(
            subject_code="LMPU3195",
            subject_name="Operating Systems",
            section="FCI1",
            day="Monday",
            start_time="10:00",
            end_time="12:00",
            venue="LT4"
        )
    
    def test_detect_time_clash_no_clash_different_days(self):
        """Test that classes on different days don't clash."""
        result = self.solver.detect_time_clash(self.slot1, self.slot3)
        self.assertFalse(result)
    
    def test_detect_time_clash_no_clash_same_day_adjacent(self):
        """Test that adjacent classes on same day don't clash."""
        result = self.solver.detect_time_clash(self.slot1, self.slot2)
        self.assertFalse(result)
    
    def test_detect_time_clash_with_overlap(self):
        """Test that overlapping classes on same day clash."""
        result = self.solver.detect_time_clash(self.slot1, self.overlapping_slot)
        self.assertTrue(result)
    
    def test_detect_time_clash_exact_same_time(self):
        """Test that classes with identical times clash."""
        identical_slot = ClassSlot(
            subject_code="LMPU3196",
            subject_name="Algorithms",
            section="FCI2",
            day="Monday",
            start_time="09:00",
            end_time="11:00",
            venue="LT5"
        )
        result = self.solver.detect_time_clash(self.slot1, identical_slot)
        self.assertTrue(result)
    
    def test_detect_time_clash_partial_overlap_start(self):
        """Test clash when second class starts before first ends."""
        partial_overlap = ClassSlot(
            subject_code="LMPU3197",
            subject_name="Data Structures",
            section="FCI1",
            day="Monday",
            start_time="10:30",
            end_time="12:30",
            venue="LT6"
        )
        result = self.solver.detect_time_clash(self.slot1, partial_overlap)
        self.assertTrue(result)
    
    def test_detect_time_clash_partial_overlap_end(self):
        """Test clash when first class starts before second ends."""
        partial_overlap = ClassSlot(
            subject_code="LMPU3198",
            subject_name="Machine Learning",
            section="FCI1",
            day="Monday",
            start_time="08:00",
            end_time="09:30",
            venue="LT7"
        )
        result = self.solver.detect_time_clash(self.slot1, partial_overlap)
        self.assertTrue(result)
    
    def test_detect_time_clash_one_inside_other(self):
        """Test clash when one class is completely inside another."""
        inside_slot = ClassSlot(
            subject_code="LMPU3199",
            subject_name="Web Development",
            section="FCI1",
            day="Monday",
            start_time="09:30",
            end_time="10:30",
            venue="LT8"
        )
        result = self.solver.detect_time_clash(self.slot1, inside_slot)
        self.assertTrue(result)
    
    def test_validate_timetable_valid(self):
        """Test validation of a timetable with no clashes."""
        valid_timetable = Timetable([self.slot1, self.slot2, self.slot3])
        result = self.solver.validate_timetable(valid_timetable)
        self.assertTrue(result)
    
    def test_validate_timetable_invalid(self):
        """Test validation of a timetable with clashes."""
        invalid_timetable = Timetable([self.slot1, self.overlapping_slot])
        result = self.solver.validate_timetable(invalid_timetable)
        self.assertFalse(result)
    
    def test_validate_timetable_empty(self):
        """Test validation of an empty timetable."""
        empty_timetable = Timetable([])
        result = self.solver.validate_timetable(empty_timetable)
        self.assertTrue(result)
    
    def test_validate_timetable_single_class(self):
        """Test validation of a timetable with single class."""
        single_class_timetable = Timetable([self.slot1])
        result = self.solver.validate_timetable(single_class_timetable)
        self.assertTrue(result)
    
    def test_filter_valid_timetables(self):
        """Test filtering of timetables to keep only valid ones."""
        valid_timetable1 = Timetable([self.slot1, self.slot2])
        valid_timetable2 = Timetable([self.slot1, self.slot3])
        invalid_timetable = Timetable([self.slot1, self.overlapping_slot])
        
        all_timetables = [valid_timetable1, invalid_timetable, valid_timetable2]
        valid_timetables = self.solver.filter_valid_timetables(all_timetables)
        
        self.assertEqual(len(valid_timetables), 2)
        self.assertIn(valid_timetable1, valid_timetables)
        self.assertIn(valid_timetable2, valid_timetables)
        self.assertNotIn(invalid_timetable, valid_timetables)
    
    def test_filter_valid_timetables_empty_list(self):
        """Test filtering empty list of timetables."""
        result = self.solver.filter_valid_timetables([])
        self.assertEqual(result, [])
    
    def test_filter_valid_timetables_all_invalid(self):
        """Test filtering when all timetables are invalid."""
        invalid_timetable1 = Timetable([self.slot1, self.overlapping_slot])
        invalid_timetable2 = Timetable([self.slot2, self.overlapping_slot])
        
        all_timetables = [invalid_timetable1, invalid_timetable2]
        valid_timetables = self.solver.filter_valid_timetables(all_timetables)
        
        self.assertEqual(len(valid_timetables), 0)
    
    def test_get_clash_details_no_clashes(self):
        """Test getting clash details for valid timetable."""
        valid_timetable = Timetable([self.slot1, self.slot2, self.slot3])
        clashes = self.solver.get_clash_details(valid_timetable)
        self.assertEqual(len(clashes), 0)
    
    def test_get_clash_details_with_clashes(self):
        """Test getting clash details for invalid timetable."""
        invalid_timetable = Timetable([self.slot1, self.overlapping_slot, self.slot3])
        clashes = self.solver.get_clash_details(invalid_timetable)
        
        self.assertEqual(len(clashes), 1)
        clash_pair = clashes[0]
        self.assertIn(self.slot1, clash_pair)
        self.assertIn(self.overlapping_slot, clash_pair)
    
    def test_get_clash_details_multiple_clashes(self):
        """Test getting clash details for timetable with multiple clashes."""
        another_overlapping_slot = ClassSlot(
            subject_code="LMPU3200",
            subject_name="Artificial Intelligence",
            section="FCI1",
            day="Monday",
            start_time="10:30",
            end_time="12:30",
            venue="LT9"
        )
        
        # This timetable has slot1 clashing with both overlapping slots
        invalid_timetable = Timetable([
            self.slot1, 
            self.overlapping_slot, 
            another_overlapping_slot
        ])
        clashes = self.solver.get_clash_details(invalid_timetable)
        
        # Should have 3 clashes: slot1 vs overlapping_slot, 
        # slot1 vs another_overlapping_slot, overlapping_slot vs another_overlapping_slot
        self.assertEqual(len(clashes), 3)
    
    def test_edge_case_midnight_crossing(self):
        """Test edge case with classes that might cross midnight."""
        late_slot = ClassSlot(
            subject_code="LMPU3201",
            subject_name="Night Class",
            section="FCI1",
            day="Monday",
            start_time="23:00",
            end_time="23:59",
            venue="LT10"
        )
        
        early_slot = ClassSlot(
            subject_code="LMPU3202",
            subject_name="Early Class",
            section="FCI1",
            day="Monday",
            start_time="08:00",
            end_time="09:00",
            venue="LT11"
        )
        
        # These shouldn't clash as they're on the same day but different times
        result = self.solver.detect_time_clash(late_slot, early_slot)
        self.assertFalse(result)
    
    def test_exact_boundary_times(self):
        """Test classes that end exactly when another starts."""
        first_class = ClassSlot(
            subject_code="LMPU3203",
            subject_name="First Class",
            section="FCI1",
            day="Wednesday",
            start_time="09:00",
            end_time="10:00",
            venue="LT12"
        )
        
        second_class = ClassSlot(
            subject_code="LMPU3204",
            subject_name="Second Class",
            section="FCI1",
            day="Wednesday",
            start_time="10:00",
            end_time="11:00",
            venue="LT13"
        )
        
        # Classes that end exactly when another starts shouldn't clash
        result = self.solver.detect_time_clash(first_class, second_class)
        self.assertFalse(result)


if __name__ == '__main__':
    unittest.main()