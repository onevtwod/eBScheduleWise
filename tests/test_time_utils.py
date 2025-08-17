"""
Unit tests for time utilities.
"""

import pytest
from datetime import datetime, time, timedelta
from timetable_optimizer.utils.time_utils import (
    parse_time_string,
    time_to_datetime,
    parse_time_to_datetime,
    calculate_time_difference_minutes,
    times_overlap,
    is_early_morning_time,
    is_late_evening_time,
    format_time_range,
    calculate_gap_hours,
    validate_time_range,
    normalize_time_string,
    get_time_period,
    sort_times
)


class TestParseTimeString:
    """Test parse_time_string function."""
    
    def test_valid_time_formats(self):
        """Test parsing valid time formats."""
        assert parse_time_string("09:30") == time(9, 30)
        assert parse_time_string("00:00") == time(0, 0)
        assert parse_time_string("23:59") == time(23, 59)
        assert parse_time_string("12:00") == time(12, 0)
    
    def test_invalid_time_formats(self):
        """Test parsing invalid time formats."""
        with pytest.raises(ValueError):
            parse_time_string("25:00")  # Invalid hour
        
        with pytest.raises(ValueError):
            parse_time_string("12:60")  # Invalid minute
        
        with pytest.raises(ValueError):
            parse_time_string("abc")    # Non-numeric
        
        with pytest.raises(ValueError):
            parse_time_string("12")     # Missing minutes
    
    def test_invalid_input_types(self):
        """Test with invalid input types."""
        with pytest.raises(ValueError):
            parse_time_string(123)
        
        with pytest.raises(ValueError):
            parse_time_string(None)


class TestTimeToDatetime:
    """Test time_to_datetime function."""
    
    def test_default_base_date(self):
        """Test with default base date."""
        time_obj = time(14, 30)
        result = time_to_datetime(time_obj)
        expected = datetime(2024, 1, 1, 14, 30)
        assert result == expected
    
    def test_custom_base_date(self):
        """Test with custom base date."""
        time_obj = time(9, 15)
        base_date = datetime(2023, 6, 15)
        result = time_to_datetime(time_obj, base_date)
        expected = datetime(2023, 6, 15, 9, 15)
        assert result == expected


class TestParseTimeToDatetime:
    """Test parse_time_to_datetime function."""
    
    def test_valid_parsing(self):
        """Test valid time string parsing to datetime."""
        result = parse_time_to_datetime("15:45")
        expected = datetime(2024, 1, 1, 15, 45)
        assert result == expected
    
    def test_with_custom_base_date(self):
        """Test with custom base date."""
        base_date = datetime(2023, 12, 25)
        result = parse_time_to_datetime("08:00", base_date)
        expected = datetime(2023, 12, 25, 8, 0)
        assert result == expected
    
    def test_invalid_time_string(self):
        """Test with invalid time string."""
        with pytest.raises(ValueError):
            parse_time_to_datetime("invalid")


class TestCalculateTimeDifferenceMinutes:
    """Test calculate_time_difference_minutes function."""
    
    def test_same_day_difference(self):
        """Test time difference within same day."""
        assert calculate_time_difference_minutes("09:00", "10:30") == 90
        assert calculate_time_difference_minutes("14:15", "14:45") == 30
        assert calculate_time_difference_minutes("08:00", "08:00") == 0
    
    def test_overnight_difference(self):
        """Test time difference spanning midnight."""
        # 23:00 to 01:00 next day = 2 hours = 120 minutes
        assert calculate_time_difference_minutes("23:00", "01:00") == 120
    
    def test_negative_difference(self):
        """Test when end time is before start time (same day)."""
        # This should be treated as next day
        result = calculate_time_difference_minutes("15:00", "09:00")
        assert result == 18 * 60  # 18 hours


class TestTimesOverlap:
    """Test times_overlap function."""
    
    def test_overlapping_times(self):
        """Test overlapping time intervals."""
        assert times_overlap("09:00", "10:00", "09:30", "10:30") == True
        assert times_overlap("08:00", "12:00", "10:00", "14:00") == True
        assert times_overlap("14:00", "15:00", "14:00", "15:00") == True  # Exact match
    
    def test_non_overlapping_times(self):
        """Test non-overlapping time intervals."""
        assert times_overlap("09:00", "10:00", "10:00", "11:00") == False  # Adjacent
        assert times_overlap("08:00", "09:00", "10:00", "11:00") == False  # Separate
        assert times_overlap("14:00", "15:00", "13:00", "14:00") == False  # Adjacent reverse
    
    def test_contained_intervals(self):
        """Test when one interval contains another."""
        assert times_overlap("08:00", "12:00", "09:00", "10:00") == True
        assert times_overlap("09:00", "10:00", "08:00", "12:00") == True


class TestIsEarlyMorningTime:
    """Test is_early_morning_time function."""
    
    def test_early_morning_times(self):
        """Test times that are early morning."""
        assert is_early_morning_time("08:00") == True
        assert is_early_morning_time("07:30") == True
        assert is_early_morning_time("06:00") == True
    
    def test_non_early_morning_times(self):
        """Test times that are not early morning."""
        assert is_early_morning_time("08:01") == False
        assert is_early_morning_time("09:00") == False
        assert is_early_morning_time("12:00") == False
    
    def test_custom_threshold(self):
        """Test with custom threshold."""
        assert is_early_morning_time("07:30", "07:00") == False
        assert is_early_morning_time("06:30", "07:00") == True


class TestIsLateEveningTime:
    """Test is_late_evening_time function."""
    
    def test_late_evening_times(self):
        """Test times that are late evening."""
        assert is_late_evening_time("18:01") == True
        assert is_late_evening_time("19:00") == True
        assert is_late_evening_time("22:00") == True
    
    def test_non_late_evening_times(self):
        """Test times that are not late evening."""
        assert is_late_evening_time("18:00") == False
        assert is_late_evening_time("17:59") == False
        assert is_late_evening_time("12:00") == False
    
    def test_custom_threshold(self):
        """Test with custom threshold."""
        assert is_late_evening_time("19:00", "20:00") == False
        assert is_late_evening_time("21:00", "20:00") == True


class TestFormatTimeRange:
    """Test format_time_range function."""
    
    def test_valid_time_ranges(self):
        """Test formatting valid time ranges."""
        assert format_time_range("09:00", "10:30") == "09:00-10:30"
        assert format_time_range("14:15", "15:45") == "14:15-15:45"
    
    def test_invalid_time_strings(self):
        """Test with invalid time strings."""
        with pytest.raises(ValueError):
            format_time_range("invalid", "10:00")
        
        with pytest.raises(ValueError):
            format_time_range("09:00", "invalid")


class TestCalculateGapHours:
    """Test calculate_gap_hours function."""
    
    def test_positive_gap(self):
        """Test positive gap between classes."""
        assert calculate_gap_hours("10:00", "12:00") == 2.0
        assert calculate_gap_hours("09:30", "10:00") == 0.5
    
    def test_no_gap(self):
        """Test when there's no gap."""
        assert calculate_gap_hours("10:00", "10:00") == 0.0
    
    def test_overnight_gap(self):
        """Test gap spanning midnight."""
        # 22:00 to 08:00 next day = 10 hours
        assert calculate_gap_hours("22:00", "08:00") == 10.0


class TestValidateTimeRange:
    """Test validate_time_range function."""
    
    def test_valid_ranges(self):
        """Test valid time ranges."""
        assert validate_time_range("09:00", "10:00") == True
        assert validate_time_range("08:30", "12:15") == True
    
    def test_invalid_ranges(self):
        """Test invalid time ranges (end before start)."""
        # This should still be valid as it could span midnight
        assert validate_time_range("10:00", "09:00") == True
    
    def test_same_time(self):
        """Test when start and end times are the same."""
        assert validate_time_range("10:00", "10:00") == False


class TestNormalizeTimeString:
    """Test normalize_time_string function."""
    
    def test_already_normalized(self):
        """Test already normalized time strings."""
        assert normalize_time_string("09:30") == "09:30"
        assert normalize_time_string("23:59") == "23:59"
    
    def test_single_digit_hours(self):
        """Test single digit hours."""
        assert normalize_time_string("9:30") == "09:30"
        assert normalize_time_string("1:00") == "01:00"
    
    def test_single_digit_minutes(self):
        """Test single digit minutes."""
        assert normalize_time_string("09:5") == "09:05"
        assert normalize_time_string("12:0") == "12:00"
    
    def test_no_colon_format(self):
        """Test formats without colon."""
        assert normalize_time_string("0930") == "09:30"
        assert normalize_time_string("1200") == "12:00"
    
    def test_hour_only_format(self):
        """Test hour-only format."""
        assert normalize_time_string("9") == "09:00"
        assert normalize_time_string("14") == "14:00"
    
    def test_with_whitespace(self):
        """Test with whitespace."""
        assert normalize_time_string(" 09:30 ") == "09:30"
        assert normalize_time_string("  12:00  ") == "12:00"
    
    def test_invalid_formats(self):
        """Test invalid formats."""
        with pytest.raises(ValueError):
            normalize_time_string("25:00")  # Invalid hour
        
        with pytest.raises(ValueError):
            normalize_time_string("12:60")  # Invalid minute
        
        with pytest.raises(ValueError):
            normalize_time_string("abc")    # Non-numeric


class TestGetTimePeriod:
    """Test get_time_period function."""
    
    def test_early_morning(self):
        """Test early morning period."""
        assert get_time_period("06:00") == "Early Morning"
        assert get_time_period("08:30") == "Early Morning"
    
    def test_morning(self):
        """Test morning period."""
        assert get_time_period("09:00") == "Morning"
        assert get_time_period("11:30") == "Morning"
    
    def test_afternoon(self):
        """Test afternoon period."""
        assert get_time_period("12:00") == "Afternoon"
        assert get_time_period("16:30") == "Afternoon"
    
    def test_evening(self):
        """Test evening period."""
        assert get_time_period("17:00") == "Evening"
        assert get_time_period("20:30") == "Evening"
    
    def test_night(self):
        """Test night period."""
        assert get_time_period("21:00") == "Night"
        assert get_time_period("02:00") == "Night"


class TestSortTimes:
    """Test sort_times function."""
    
    def test_sort_valid_times(self):
        """Test sorting valid time strings."""
        times = ["14:30", "09:00", "11:15", "08:45"]
        expected = ["08:45", "09:00", "11:15", "14:30"]
        assert sort_times(times) == expected
    
    def test_sort_empty_list(self):
        """Test sorting empty list."""
        assert sort_times([]) == []
    
    def test_sort_single_time(self):
        """Test sorting single time."""
        assert sort_times(["12:00"]) == ["12:00"]
    
    def test_sort_with_duplicates(self):
        """Test sorting with duplicate times."""
        times = ["10:00", "09:00", "10:00", "08:00"]
        expected = ["08:00", "09:00", "10:00", "10:00"]
        assert sort_times(times) == expected
    
    def test_sort_invalid_time(self):
        """Test sorting with invalid time."""
        with pytest.raises(ValueError):
            sort_times(["09:00", "invalid", "10:00"])