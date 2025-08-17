"""
Unit tests for the ScoringEngine class.
"""

import unittest
from datetime import datetime
from timetable_optimizer.engines.scoring_engine import ScoringEngine
from timetable_optimizer.models.timetable import Timetable
from timetable_optimizer.models.class_slot import ClassSlot
from timetable_optimizer.models.preferences import ScoringPreferences


class TestScoringEngine(unittest.TestCase):
    """Test cases for ScoringEngine functionality."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.default_preferences = ScoringPreferences()
        self.engine = ScoringEngine(self.default_preferences)
        
        # Create sample class slots for testing
        self.early_class = ClassSlot(
            subject_code="MATH101",
            subject_name="Mathematics",
            section="A1",
            day="Monday",
            start_time="08:00",
            end_time="10:00",
            venue="Room 101"
        )
        
        self.normal_class = ClassSlot(
            subject_code="PHYS201",
            subject_name="Physics",
            section="B1",
            day="Tuesday",
            start_time="10:00",
            end_time="12:00",
            venue="Room 201"
        )
        
        self.late_class = ClassSlot(
            subject_code="CHEM301",
            subject_name="Chemistry",
            section="C1",
            day="Wednesday",
            start_time="17:00",
            end_time="19:00",
            venue="Room 301"
        )
        
        self.gap_class1 = ClassSlot(
            subject_code="ENG101",
            subject_name="English",
            section="D1",
            day="Thursday",
            start_time="09:00",
            end_time="10:00",
            venue="Room 401"
        )
        
        self.gap_class2 = ClassSlot(
            subject_code="HIST201",
            subject_name="History",
            section="E1",
            day="Thursday",
            start_time="13:00",
            end_time="14:00",
            venue="Room 501"
        )
    
    def test_init_with_default_preferences(self):
        """Test initialization with default preferences."""
        engine = ScoringEngine()
        self.assertIsNotNone(engine.preferences)
        self.assertEqual(engine.preferences.base_score, 100)
        self.assertEqual(engine.preferences.early_morning_penalty, 25)
    
    def test_init_with_custom_preferences(self):
        """Test initialization with custom preferences."""
        custom_prefs = ScoringPreferences(
            base_score=150,
            early_morning_penalty=30,
            three_day_bonus=60
        )
        engine = ScoringEngine(custom_prefs)
        self.assertEqual(engine.preferences.base_score, 150)
        self.assertEqual(engine.preferences.early_morning_penalty, 30)
        self.assertEqual(engine.preferences.three_day_bonus, 60)
    
    def test_calculate_score_empty_timetable(self):
        """Test scoring an empty timetable."""
        empty_timetable = Timetable(classes=[])
        score = self.engine.calculate_score(empty_timetable)
        self.assertEqual(score, 0)
    
    def test_calculate_score_single_normal_class(self):
        """Test scoring a timetable with one normal class."""
        timetable = Timetable(classes=[self.normal_class])
        score = self.engine.calculate_score(timetable)
        # Base score (100) with no penalties or bonuses
        self.assertEqual(score, 100)
    
    def test_apply_early_morning_penalty(self):
        """Test early morning penalty calculation."""
        # Test with no early classes
        timetable = Timetable(classes=[self.normal_class])
        penalty = self.engine.apply_early_morning_penalty(timetable)
        self.assertEqual(penalty, 0)
        
        # Test with one early class
        timetable = Timetable(classes=[self.early_class])
        penalty = self.engine.apply_early_morning_penalty(timetable)
        self.assertEqual(penalty, 25)  # Default penalty
        
        # Test with multiple early classes
        early_class2 = ClassSlot(
            subject_code="MATH102",
            subject_name="Advanced Math",
            section="A2",
            day="Friday",
            start_time="08:00",
            end_time="10:00",
            venue="Room 102"
        )
        timetable = Timetable(classes=[self.early_class, early_class2])
        penalty = self.engine.apply_early_morning_penalty(timetable)
        self.assertEqual(penalty, 50)  # 2 * 25
    
    def test_calculate_day_span_bonus(self):
        """Test day span bonus calculation."""
        # Test with 5 days (no bonus)
        classes_5_days = [
            ClassSlot("SUBJ1", "Subject 1", "A1", "Monday", "10:00", "11:00", "Room 1"),
            ClassSlot("SUBJ2", "Subject 2", "A1", "Tuesday", "10:00", "11:00", "Room 2"),
            ClassSlot("SUBJ3", "Subject 3", "A1", "Wednesday", "10:00", "11:00", "Room 3"),
            ClassSlot("SUBJ4", "Subject 4", "A1", "Thursday", "10:00", "11:00", "Room 4"),
            ClassSlot("SUBJ5", "Subject 5", "A1", "Friday", "10:00", "11:00", "Room 5")
        ]
        timetable = Timetable(classes=classes_5_days)
        bonus = self.engine.calculate_day_span_bonus(timetable)
        self.assertEqual(bonus, 0)
        
        # Test with 4 days
        classes_4_days = classes_5_days[:4]
        timetable = Timetable(classes=classes_4_days)
        bonus = self.engine.calculate_day_span_bonus(timetable)
        self.assertEqual(bonus, 20)  # Default 4-day bonus
        
        # Test with 3 days
        classes_3_days = classes_5_days[:3]
        timetable = Timetable(classes=classes_3_days)
        bonus = self.engine.calculate_day_span_bonus(timetable)
        self.assertEqual(bonus, 50)  # Default 3-day bonus
        
        # Test with 2 days (no bonus)
        classes_2_days = classes_5_days[:2]
        timetable = Timetable(classes=classes_2_days)
        bonus = self.engine.calculate_day_span_bonus(timetable)
        self.assertEqual(bonus, 0)
    
    def test_calculate_gap_penalty(self):
        """Test gap penalty calculation."""
        # Test with no gaps (classes on different days)
        timetable = Timetable(classes=[self.normal_class, self.late_class])
        penalty = self.engine.calculate_gap_penalty(timetable)
        self.assertEqual(penalty, 0)
        
        # Test with a 3-hour gap on the same day
        timetable = Timetable(classes=[self.gap_class1, self.gap_class2])
        penalty = self.engine.calculate_gap_penalty(timetable)
        # Gap from 10:00 to 13:00 = 3 hours, penalty = 3 * 5 = 15
        self.assertEqual(penalty, 15)
        
        # Test with consecutive classes (no gap)
        consecutive_class1 = ClassSlot(
            "SUBJ1", "Subject 1", "A1", "Monday", "10:00", "11:00", "Room 1"
        )
        consecutive_class2 = ClassSlot(
            "SUBJ2", "Subject 2", "A1", "Monday", "11:00", "12:00", "Room 2"
        )
        timetable = Timetable(classes=[consecutive_class1, consecutive_class2])
        penalty = self.engine.calculate_gap_penalty(timetable)
        self.assertEqual(penalty, 0)
    
    def test_apply_late_evening_penalty(self):
        """Test late evening penalty calculation."""
        # Test with no late classes
        timetable = Timetable(classes=[self.normal_class])
        penalty = self.engine.apply_late_evening_penalty(timetable)
        self.assertEqual(penalty, 0)
        
        # Test with one late class
        timetable = Timetable(classes=[self.late_class])
        penalty = self.engine.apply_late_evening_penalty(timetable)
        self.assertEqual(penalty, 10)  # Default penalty
        
        # Test with multiple late classes
        late_class2 = ClassSlot(
            subject_code="PHYS302",
            subject_name="Advanced Physics",
            section="B2",
            day="Friday",
            start_time="18:00",
            end_time="20:00",
            venue="Room 302"
        )
        timetable = Timetable(classes=[self.late_class, late_class2])
        penalty = self.engine.apply_late_evening_penalty(timetable)
        self.assertEqual(penalty, 20)  # 2 * 10
    
    def test_calculate_score_complex_timetable(self):
        """Test scoring a complex timetable with multiple factors."""
        # Create a timetable with early class, late class, and gap
        complex_timetable = Timetable(classes=[
            self.early_class,    # 8 AM class on Monday (-25 penalty)
            self.gap_class1,     # 9 AM class on Thursday
            self.gap_class2,     # 1 PM class on Thursday (3-hour gap = -15 penalty)
            self.late_class      # 7 PM class on Wednesday (-10 penalty)
        ])
        
        score = self.engine.calculate_score(complex_timetable)
        # Base: 100, Early: -25, Gap: -15, Late: -10, 3-day bonus: +50
        # Total: 100 - 25 - 15 - 10 + 50 = 100
        self.assertEqual(score, 100)
    
    def test_score_timetables_sorting(self):
        """Test scoring and sorting multiple timetables."""
        # Create timetables with different scores
        good_timetable = Timetable(classes=[self.normal_class])  # Score: 100
        bad_timetable = Timetable(classes=[self.early_class, self.late_class])  # Score: 100 - 25 - 10 = 65
        
        timetables = [bad_timetable, good_timetable]  # Intentionally unsorted
        sorted_timetables = self.engine.score_timetables(timetables)
        
        # Should be sorted by score (highest first)
        self.assertEqual(sorted_timetables[0].score, 100)
        self.assertEqual(sorted_timetables[1].score, 65)
        self.assertEqual(sorted_timetables[0], good_timetable)
        self.assertEqual(sorted_timetables[1], bad_timetable)
    
    def test_get_score_breakdown(self):
        """Test detailed score breakdown."""
        timetable = Timetable(classes=[self.early_class, self.late_class])
        breakdown = self.engine.get_score_breakdown(timetable)
        
        expected_breakdown = {
            'base_score': 100,
            'early_morning_penalty': 25,
            'day_span_bonus': 0,  # 2 days, no bonus
            'gap_penalty': 0,     # Different days, no gap
            'late_evening_penalty': 10,
            'final_score': 65     # 100 - 25 - 10 = 65
        }
        
        self.assertEqual(breakdown, expected_breakdown)
    
    def test_get_score_breakdown_empty_timetable(self):
        """Test score breakdown for empty timetable."""
        empty_timetable = Timetable(classes=[])
        breakdown = self.engine.get_score_breakdown(empty_timetable)
        
        expected_breakdown = {
            'base_score': 0,
            'early_morning_penalty': 0,
            'day_span_bonus': 0,
            'gap_penalty': 0,
            'late_evening_penalty': 0,
            'final_score': 0
        }
        
        self.assertEqual(breakdown, expected_breakdown)
    
    def test_update_preferences(self):
        """Test updating scoring preferences."""
        new_preferences = ScoringPreferences(
            base_score=200,
            early_morning_penalty=50
        )
        
        self.engine.update_preferences(new_preferences)
        self.assertEqual(self.engine.preferences.base_score, 200)
        self.assertEqual(self.engine.preferences.early_morning_penalty, 50)
        
        # Test that scoring uses new preferences
        timetable = Timetable(classes=[self.early_class])
        score = self.engine.calculate_score(timetable)
        self.assertEqual(score, 150)  # 200 - 50 = 150
    
    def test_score_never_goes_negative(self):
        """Test that scores never go below 0."""
        # Create preferences with very high penalties
        harsh_preferences = ScoringPreferences(
            base_score=50,
            early_morning_penalty=100,
            late_evening_penalty=100
        )
        engine = ScoringEngine(harsh_preferences)
        
        # Create a timetable that would have negative score
        bad_timetable = Timetable(classes=[self.early_class, self.late_class])
        score = engine.calculate_score(bad_timetable)
        
        # Score should be 0, not negative
        self.assertEqual(score, 0)
    
    def test_custom_preferences_validation(self):
        """Test that invalid preferences raise errors."""
        with self.assertRaises(ValueError):
            invalid_prefs = ScoringPreferences(base_score=-10)
            ScoringEngine(invalid_prefs)
    
    def test_update_preferences_from_dict(self):
        """Test updating preferences from dictionary."""
        updates = {
            'base_score': 150,
            'early_morning_penalty': 30,
            'three_day_bonus': 60
        }
        
        self.engine.update_preferences_from_dict(updates)
        
        self.assertEqual(self.engine.preferences.base_score, 150)
        self.assertEqual(self.engine.preferences.early_morning_penalty, 30)
        self.assertEqual(self.engine.preferences.three_day_bonus, 60)
        # Other preferences should remain unchanged
        self.assertEqual(self.engine.preferences.four_day_bonus, 20)
    
    def test_update_preferences_from_dict_invalid_key(self):
        """Test that invalid preference keys raise errors."""
        with self.assertRaises(ValueError):
            self.engine.update_preferences_from_dict({'invalid_key': 100})
    
    def test_update_preferences_from_dict_invalid_value(self):
        """Test that invalid preference values raise errors."""
        with self.assertRaises(ValueError):
            self.engine.update_preferences_from_dict({'base_score': 'invalid'})
    
    def test_recalculate_scores(self):
        """Test recalculating scores for timetables."""
        timetables = [
            Timetable(classes=[self.normal_class]),
            Timetable(classes=[self.early_class])
        ]
        
        # Initial scoring
        scored_timetables = self.engine.recalculate_scores(timetables)
        initial_scores = [t.score for t in scored_timetables]
        
        # Update preferences and recalculate
        self.engine.update_preferences_from_dict({'early_morning_penalty': 50})
        rescored_timetables = self.engine.recalculate_scores(timetables)
        new_scores = [t.score for t in rescored_timetables]
        
        # Normal class score should be unchanged, early class score should be lower
        self.assertEqual(new_scores[0], 100)  # Normal class unchanged
        self.assertEqual(new_scores[1], 50)   # Early class: 100 - 50 = 50
    
    def test_compare_preferences(self):
        """Test comparing timetable scores with different preferences."""
        timetable = Timetable(classes=[self.early_class])
        
        alternative_prefs = ScoringPreferences(early_morning_penalty=50)
        comparison = self.engine.compare_preferences(timetable, alternative_prefs)
        
        self.assertEqual(comparison['current_preferences']['score'], 75)  # 100 - 25
        self.assertEqual(comparison['alternative_preferences']['score'], 50)  # 100 - 50
        self.assertEqual(comparison['score_difference'], -25)  # 50 - 75
    
    def test_get_preference_impact(self):
        """Test analyzing the impact of preference changes."""
        timetables = [
            Timetable(classes=[self.normal_class]),
            Timetable(classes=[self.early_class]),
            Timetable(classes=[self.late_class])
        ]
        
        # Test impact of increasing early morning penalty
        impact = self.engine.get_preference_impact(timetables, {'early_morning_penalty': 50})
        
        self.assertEqual(impact['timetables_analyzed'], 3)
        self.assertEqual(impact['timetables_improved'], 0)  # No timetables improved
        self.assertEqual(impact['timetables_worsened'], 1)  # Early class timetable worsened
        self.assertEqual(impact['timetables_unchanged'], 2)  # Normal and late class unchanged
        self.assertEqual(impact['average_score_change'], -25/3)  # Only early class affected
    
    def test_get_preference_impact_invalid_changes(self):
        """Test preference impact analysis with invalid changes."""
        timetables = [Timetable(classes=[self.normal_class])]
        
        impact = self.engine.get_preference_impact(timetables, {'invalid_key': 100})
        
        self.assertIn('error', impact)
        self.assertIn('Invalid preference changes', impact['error'])
    
    def test_get_preference_impact_empty_timetables(self):
        """Test preference impact analysis with no timetables."""
        impact = self.engine.get_preference_impact([], {'base_score': 150})
        
        self.assertIn('error', impact)
        self.assertEqual(impact['error'], 'No timetables provided for analysis')
    
    def test_get_optimal_preferences_suggestion(self):
        """Test getting optimal preference suggestions."""
        # Create timetables with various characteristics
        timetables = [
            Timetable(classes=[self.early_class]),  # Has early class
            Timetable(classes=[self.late_class]),   # Has late class
            Timetable(classes=[self.normal_class])  # Normal class
        ]
        
        # Test suggestion for minimizing early classes
        suggestion = self.engine.get_optimal_preferences_suggestion(
            timetables, 
            {'minimize_early_classes': True}
        )
        
        self.assertIn('suggested_changes', suggestion)
        self.assertIn('early_morning_penalty', suggestion['suggested_changes'])
        self.assertEqual(suggestion['suggested_changes']['early_morning_penalty'], 35)  # 25 + 10
        
        # Test suggestion for minimizing late classes
        suggestion = self.engine.get_optimal_preferences_suggestion(
            timetables, 
            {'minimize_late_classes': True}
        )
        
        self.assertIn('late_evening_penalty', suggestion['suggested_changes'])
        self.assertEqual(suggestion['suggested_changes']['late_evening_penalty'], 15)  # 10 + 5
    
    def test_get_optimal_preferences_suggestion_empty_timetables(self):
        """Test preference suggestions with no timetables."""
        suggestion = self.engine.get_optimal_preferences_suggestion([])
        
        self.assertIn('error', suggestion)
        self.assertEqual(suggestion['error'], 'No timetables provided for analysis')
    
    def test_custom_scoring_scenario_high_penalties(self):
        """Test custom scoring with high penalty preferences."""
        high_penalty_prefs = ScoringPreferences(
            base_score=200,
            early_morning_penalty=100,
            late_evening_penalty=50,
            gap_penalty_per_hour=20
        )
        
        engine = ScoringEngine(high_penalty_prefs)
        
        # Test with early and late classes
        timetable = Timetable(classes=[self.early_class, self.late_class])
        score = engine.calculate_score(timetable)
        
        # Score: 200 - 100 (early) - 50 (late) = 50
        self.assertEqual(score, 50)
    
    def test_custom_scoring_scenario_high_bonuses(self):
        """Test custom scoring with high bonus preferences."""
        high_bonus_prefs = ScoringPreferences(
            base_score=100,
            three_day_bonus=100,
            four_day_bonus=50
        )
        
        engine = ScoringEngine(high_bonus_prefs)
        
        # Create 3-day timetable
        three_day_classes = [
            ClassSlot("SUBJ1", "Subject 1", "A1", "Monday", "10:00", "11:00", "Room 1"),
            ClassSlot("SUBJ2", "Subject 2", "A1", "Tuesday", "10:00", "11:00", "Room 2"),
            ClassSlot("SUBJ3", "Subject 3", "A1", "Wednesday", "10:00", "11:00", "Room 3")
        ]
        timetable = Timetable(classes=three_day_classes)
        score = engine.calculate_score(timetable)
        
        # Score: 100 + 100 (3-day bonus) = 200
        self.assertEqual(score, 200)
    
    def test_custom_scoring_scenario_balanced_preferences(self):
        """Test custom scoring with balanced preferences."""
        balanced_prefs = ScoringPreferences(
            base_score=150,
            early_morning_penalty=15,
            three_day_bonus=30,
            four_day_bonus=15,
            gap_penalty_per_hour=3,
            late_evening_penalty=8
        )
        
        engine = ScoringEngine(balanced_prefs)
        
        # Test with complex timetable
        complex_timetable = Timetable(classes=[
            self.early_class,    # Early penalty: -15
            self.gap_class1,     # Part of gap
            self.gap_class2,     # 3-hour gap penalty: -9 (3 * 3)
            self.late_class      # Late penalty: -8
        ])
        
        score = engine.calculate_score(complex_timetable)
        # Base: 150, Early: -15, Gap: -9, Late: -8, 3-day bonus: +30
        # Total: 150 - 15 - 9 - 8 + 30 = 148
        self.assertEqual(score, 148)


if __name__ == '__main__':
    unittest.main()