"""
Unit tests for ScoringPreferences and OptimizationResult data models.
"""

import pytest
from timetable_optimizer.models.preferences import ScoringPreferences, OptimizationResult
from timetable_optimizer.models.timetable import Timetable
from timetable_optimizer.models.class_slot import ClassSlot


class TestScoringPreferences:
    """Test cases for ScoringPreferences class."""
    
    def test_default_preferences(self):
        """Test default preference values."""
        prefs = ScoringPreferences()
        
        assert prefs.base_score == 100
        assert prefs.early_morning_penalty == 25
        assert prefs.three_day_bonus == 50
        assert prefs.four_day_bonus == 20
        assert prefs.gap_penalty_per_hour == 5
        assert prefs.late_evening_penalty == 10
    
    def test_custom_preferences(self):
        """Test custom preference values."""
        prefs = ScoringPreferences(
            base_score=150,
            early_morning_penalty=30,
            three_day_bonus=60,
            four_day_bonus=25,
            gap_penalty_per_hour=8,
            late_evening_penalty=15
        )
        
        assert prefs.base_score == 150
        assert prefs.early_morning_penalty == 30
        assert prefs.three_day_bonus == 60
        assert prefs.four_day_bonus == 25
        assert prefs.gap_penalty_per_hour == 8
        assert prefs.late_evening_penalty == 15
    
    def test_validate_valid_preferences(self):
        """Test validation with valid preferences."""
        prefs = ScoringPreferences()
        
        assert prefs.validate() is True
    
    def test_validate_negative_base_score(self):
        """Test validation with negative base score."""
        prefs = ScoringPreferences(base_score=-10)
        
        with pytest.raises(ValueError, match="Base score must be positive"):
            prefs.validate()
    
    def test_validate_zero_base_score(self):
        """Test validation with zero base score."""
        prefs = ScoringPreferences(base_score=0)
        
        with pytest.raises(ValueError, match="Base score must be positive"):
            prefs.validate()
    
    def test_validate_negative_early_morning_penalty(self):
        """Test validation with negative early morning penalty."""
        prefs = ScoringPreferences(early_morning_penalty=-5)
        
        with pytest.raises(ValueError, match="Early morning penalty cannot be negative"):
            prefs.validate()
    
    def test_validate_negative_three_day_bonus(self):
        """Test validation with negative three day bonus."""
        prefs = ScoringPreferences(three_day_bonus=-10)
        
        with pytest.raises(ValueError, match="Three day bonus cannot be negative"):
            prefs.validate()
    
    def test_validate_negative_four_day_bonus(self):
        """Test validation with negative four day bonus."""
        prefs = ScoringPreferences(four_day_bonus=-5)
        
        with pytest.raises(ValueError, match="Four day bonus cannot be negative"):
            prefs.validate()
    
    def test_validate_negative_gap_penalty(self):
        """Test validation with negative gap penalty."""
        prefs = ScoringPreferences(gap_penalty_per_hour=-3)
        
        with pytest.raises(ValueError, match="Gap penalty per hour cannot be negative"):
            prefs.validate()
    
    def test_validate_negative_late_evening_penalty(self):
        """Test validation with negative late evening penalty."""
        prefs = ScoringPreferences(late_evening_penalty=-8)
        
        with pytest.raises(ValueError, match="Late evening penalty cannot be negative"):
            prefs.validate()
    
    def test_get_max_possible_penalty(self):
        """Test calculation of maximum possible penalty."""
        prefs = ScoringPreferences()
        max_penalty = prefs.get_max_possible_penalty(5)
        
        # 5 classes * (25 + 10 + 8*5) = 5 * (25 + 10 + 40) = 5 * 75 = 375
        expected = 5 * (25 + 10 + 8 * 5)
        assert max_penalty == expected
    
    def test_validate_bounds_checking(self):
        """Test validation with values exceeding bounds."""
        # Test base score upper bound
        with pytest.raises(ValueError, match="Base score should not exceed 1000"):
            prefs = ScoringPreferences(base_score=1001)
            prefs.validate()
        
        # Test early morning penalty upper bound
        with pytest.raises(ValueError, match="Early morning penalty should not exceed 200"):
            prefs = ScoringPreferences(early_morning_penalty=201)
            prefs.validate()
        
        # Test three day bonus upper bound
        with pytest.raises(ValueError, match="Three day bonus should not exceed 500"):
            prefs = ScoringPreferences(three_day_bonus=501)
            prefs.validate()
        
        # Test four day bonus upper bound
        with pytest.raises(ValueError, match="Four day bonus should not exceed 300"):
            prefs = ScoringPreferences(four_day_bonus=301)
            prefs.validate()
        
        # Test gap penalty upper bound
        with pytest.raises(ValueError, match="Gap penalty per hour should not exceed 50"):
            prefs = ScoringPreferences(gap_penalty_per_hour=51)
            prefs.validate()
        
        # Test late evening penalty upper bound
        with pytest.raises(ValueError, match="Late evening penalty should not exceed 100"):
            prefs = ScoringPreferences(late_evening_penalty=101)
            prefs.validate()
    
    def test_validate_logical_constraints(self):
        """Test validation of logical constraints."""
        # Test that three day bonus should be >= four day bonus
        with pytest.raises(ValueError, match="Three day bonus should be greater than or equal to four day bonus"):
            prefs = ScoringPreferences(three_day_bonus=10, four_day_bonus=20)
            prefs.validate()
    
    def test_copy(self):
        """Test copying preferences."""
        original = ScoringPreferences(
            base_score=150,
            early_morning_penalty=30,
            three_day_bonus=60
        )
        
        copy = original.copy()
        
        assert copy.base_score == 150
        assert copy.early_morning_penalty == 30
        assert copy.three_day_bonus == 60
        assert copy.four_day_bonus == 20  # Default value
        
        # Ensure it's a separate instance
        copy.base_score = 200
        assert original.base_score == 150
    
    def test_update_from_dict(self):
        """Test updating preferences from dictionary."""
        original = ScoringPreferences()
        updates = {
            'base_score': 150,
            'early_morning_penalty': 30,
            'three_day_bonus': 60
        }
        
        updated = original.update_from_dict(updates)
        
        assert updated.base_score == 150
        assert updated.early_morning_penalty == 30
        assert updated.three_day_bonus == 60
        assert updated.four_day_bonus == 20  # Unchanged
        
        # Original should be unchanged
        assert original.base_score == 100
    
    def test_update_from_dict_invalid_key(self):
        """Test updating with invalid preference key."""
        prefs = ScoringPreferences()
        
        with pytest.raises(ValueError, match="Invalid preference keys"):
            prefs.update_from_dict({'invalid_key': 100})
    
    def test_update_from_dict_invalid_value_type(self):
        """Test updating with invalid value type."""
        prefs = ScoringPreferences()
        
        with pytest.raises(ValueError, match="Preference value for 'base_score' must be a number"):
            prefs.update_from_dict({'base_score': 'invalid'})
    
    def test_update_from_dict_invalid_value_range(self):
        """Test updating with value outside valid range."""
        prefs = ScoringPreferences()
        
        with pytest.raises(ValueError, match="Base score should not exceed 1000"):
            prefs.update_from_dict({'base_score': 1001})
    
    def test_get_preference_ranges(self):
        """Test getting preference ranges."""
        prefs = ScoringPreferences()
        ranges = prefs.get_preference_ranges()
        
        assert 'base_score' in ranges
        assert ranges['base_score']['min'] == 1
        assert ranges['base_score']['max'] == 1000
        assert 'description' in ranges['base_score']
        
        assert 'early_morning_penalty' in ranges
        assert ranges['early_morning_penalty']['min'] == 0
        assert ranges['early_morning_penalty']['max'] == 200
        
        assert 'three_day_bonus' in ranges
        assert ranges['three_day_bonus']['min'] == 0
        assert ranges['three_day_bonus']['max'] == 500
        
        assert 'four_day_bonus' in ranges
        assert ranges['four_day_bonus']['min'] == 0
        assert ranges['four_day_bonus']['max'] == 300
        
        assert 'gap_penalty_per_hour' in ranges
        assert ranges['gap_penalty_per_hour']['min'] == 0
        assert ranges['gap_penalty_per_hour']['max'] == 50
        
        assert 'late_evening_penalty' in ranges
        assert ranges['late_evening_penalty']['min'] == 0
        assert ranges['late_evening_penalty']['max'] == 100
    
    def test_to_dict(self):
        """Test converting preferences to dictionary."""
        prefs = ScoringPreferences(
            base_score=150,
            early_morning_penalty=30,
            three_day_bonus=60
        )
        
        prefs_dict = prefs.to_dict()
        
        expected = {
            'base_score': 150,
            'early_morning_penalty': 30,
            'three_day_bonus': 60,
            'four_day_bonus': 20,
            'gap_penalty_per_hour': 5,
            'late_evening_penalty': 10
        }
        
        assert prefs_dict == expected
    
    def test_from_dict(self):
        """Test creating preferences from dictionary."""
        data = {
            'base_score': 150,
            'early_morning_penalty': 30,
            'three_day_bonus': 60,
            'extra_key': 'ignored'  # Should be filtered out
        }
        
        prefs = ScoringPreferences.from_dict(data)
        
        assert prefs.base_score == 150
        assert prefs.early_morning_penalty == 30
        assert prefs.three_day_bonus == 60
        assert prefs.four_day_bonus == 20  # Default value
    
    def test_from_dict_validation(self):
        """Test that from_dict validates the created preferences."""
        data = {
            'base_score': -10  # Invalid value
        }
        
        with pytest.raises(ValueError, match="Base score must be positive"):
            ScoringPreferences.from_dict(data)


class TestOptimizationResult:
    """Test cases for OptimizationResult class."""
    
    def create_sample_timetables(self):
        """Create sample timetables for testing."""
        classes1 = [ClassSlot("CS101", "Intro CS", "A1", "Monday", "09:00", "11:00", "Room1")]
        classes2 = [ClassSlot("CS102", "Data Structures", "B1", "Tuesday", "14:00", "16:00", "Room2")]
        classes3 = [ClassSlot("CS103", "Algorithms", "C1", "Wednesday", "10:00", "12:00", "Room3")]
        
        timetable1 = Timetable(classes=classes1, score=85)
        timetable2 = Timetable(classes=classes2, score=92)
        timetable3 = Timetable(classes=classes3, score=78)
        
        return [timetable1, timetable2, timetable3]
    
    def test_optimization_result_creation(self):
        """Test basic OptimizationResult creation."""
        timetables = self.create_sample_timetables()
        result = OptimizationResult(
            valid_timetables=timetables,
            total_combinations=10,
            invalid_combinations=7,
            top_recommendations=timetables[:2]
        )
        
        assert len(result.valid_timetables) == 3
        assert result.total_combinations == 10
        assert result.invalid_combinations == 7
        assert len(result.top_recommendations) == 2
    
    def test_get_success_rate(self):
        """Test success rate calculation."""
        timetables = self.create_sample_timetables()
        result = OptimizationResult(
            valid_timetables=timetables,
            total_combinations=10,
            invalid_combinations=7,
            top_recommendations=timetables[:2]
        )
        
        success_rate = result.get_success_rate()
        assert success_rate == 30.0  # 3 valid out of 10 total = 30%
    
    def test_get_success_rate_zero_combinations(self):
        """Test success rate with zero total combinations."""
        result = OptimizationResult(
            valid_timetables=[],
            total_combinations=0,
            invalid_combinations=0,
            top_recommendations=[]
        )
        
        success_rate = result.get_success_rate()
        assert success_rate == 0.0
    
    def test_get_best_score(self):
        """Test getting the best score."""
        timetables = self.create_sample_timetables()
        result = OptimizationResult(
            valid_timetables=timetables,
            total_combinations=10,
            invalid_combinations=7,
            top_recommendations=timetables[:2]
        )
        
        best_score = result.get_best_score()
        assert best_score == 92
    
    def test_get_best_score_empty(self):
        """Test getting best score with no valid timetables."""
        result = OptimizationResult(
            valid_timetables=[],
            total_combinations=5,
            invalid_combinations=5,
            top_recommendations=[]
        )
        
        best_score = result.get_best_score()
        assert best_score == 0
    
    def test_get_worst_score(self):
        """Test getting the worst score."""
        timetables = self.create_sample_timetables()
        result = OptimizationResult(
            valid_timetables=timetables,
            total_combinations=10,
            invalid_combinations=7,
            top_recommendations=timetables[:2]
        )
        
        worst_score = result.get_worst_score()
        assert worst_score == 78
    
    def test_get_worst_score_empty(self):
        """Test getting worst score with no valid timetables."""
        result = OptimizationResult(
            valid_timetables=[],
            total_combinations=5,
            invalid_combinations=5,
            top_recommendations=[]
        )
        
        worst_score = result.get_worst_score()
        assert worst_score == 0
    
    def test_get_average_score(self):
        """Test calculating average score."""
        timetables = self.create_sample_timetables()
        result = OptimizationResult(
            valid_timetables=timetables,
            total_combinations=10,
            invalid_combinations=7,
            top_recommendations=timetables[:2]
        )
        
        average_score = result.get_average_score()
        expected_average = (85 + 92 + 78) / 3
        assert average_score == expected_average
    
    def test_get_average_score_empty(self):
        """Test calculating average score with no valid timetables."""
        result = OptimizationResult(
            valid_timetables=[],
            total_combinations=5,
            invalid_combinations=5,
            top_recommendations=[]
        )
        
        average_score = result.get_average_score()
        assert average_score == 0.0
    
    def test_get_average_score_with_none_scores(self):
        """Test calculating average score with some None scores."""
        classes = [ClassSlot("CS101", "Intro CS", "A1", "Monday", "09:00", "11:00", "Room1")]
        timetable_no_score = Timetable(classes=classes)  # score is None
        timetable_with_score = Timetable(classes=classes, score=90)
        
        result = OptimizationResult(
            valid_timetables=[timetable_no_score, timetable_with_score],
            total_combinations=5,
            invalid_combinations=3,
            top_recommendations=[timetable_with_score]
        )
        
        average_score = result.get_average_score()
        assert average_score == 90.0  # Only considers non-None scores
    
    def test_str_representation(self):
        """Test string representation of OptimizationResult."""
        timetables = self.create_sample_timetables()
        result = OptimizationResult(
            valid_timetables=timetables,
            total_combinations=10,
            invalid_combinations=7,
            top_recommendations=timetables[:2]
        )
        
        result_str = str(result)
        
        assert "Optimization Results:" in result_str
        assert "Total combinations generated: 10" in result_str
        assert "Valid timetables: 3" in result_str
        assert "Invalid combinations: 7" in result_str
        assert "Success rate: 30.0%" in result_str
        assert "Top recommendations: 2" in result_str
        assert "Best score: 92" in result_str
        assert "Worst score: 78" in result_str
        assert "Average score:" in result_str
    
    def test_str_representation_empty(self):
        """Test string representation with no valid timetables."""
        result = OptimizationResult(
            valid_timetables=[],
            total_combinations=5,
            invalid_combinations=5,
            top_recommendations=[]
        )
        
        result_str = str(result)
        
        assert "Optimization Results:" in result_str
        assert "Valid timetables: 0" in result_str
        assert "Success rate: 0.0%" in result_str
        # Should not include score statistics for empty results
        assert "Best score:" not in result_str
        assert "Worst score:" not in result_str
        assert "Average score:" not in result_str