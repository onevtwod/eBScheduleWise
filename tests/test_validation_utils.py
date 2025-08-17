"""
Unit tests for validation utilities.
"""

import pytest
from timetable_optimizer.utils.validation_utils import (
    validate_subject_code,
    validate_section_code,
    validate_day_name,
    validate_time_format,
    validate_venue,
    validate_class_slot_data,
    validate_timetable_data,
    validate_subject_selection,
    validate_scoring_preferences,
    sanitize_string,
    normalize_day_name,
    validate_input_file_content
)


class TestValidateSubjectCode:
    """Test validate_subject_code function."""
    
    def test_valid_subject_codes(self):
        """Test valid subject code formats."""
        assert validate_subject_code("LMPU3192") == True
        assert validate_subject_code("CS101") == True
        assert validate_subject_code("MATH2001") == True
        assert validate_subject_code("ENG 1001") == True  # With space
        assert validate_subject_code("PHY-2001") == True  # With hyphen
    
    def test_invalid_subject_codes(self):
        """Test invalid subject code formats."""
        assert validate_subject_code("123") == False  # Numbers only
        assert validate_subject_code("ABC") == False  # Letters only
        assert validate_subject_code("A1") == False   # Too short
        assert validate_subject_code("VERYLONGCODE123456") == False  # Too long
        assert validate_subject_code("") == False     # Empty
    
    def test_invalid_input_types(self):
        """Test with invalid input types."""
        assert validate_subject_code(123) == False
        assert validate_subject_code(None) == False
        assert validate_subject_code([]) == False


class TestValidateSectionCode:
    """Test validate_section_code function."""
    
    def test_valid_section_codes(self):
        """Test valid section code formats."""
        assert validate_section_code("FCI1") == True
        assert validate_section_code("A") == True
        assert validate_section_code("01") == True
        assert validate_section_code("B2") == True
        assert validate_section_code("LAB1") == True
    
    def test_invalid_section_codes(self):
        """Test invalid section code formats."""
        assert validate_section_code("TOOLONG") == False  # Too long
        assert validate_section_code("") == False         # Empty
        assert validate_section_code("VERYLONGCODE") == False  # Way too long
    
    def test_invalid_input_types(self):
        """Test with invalid input types."""
        assert validate_section_code(123) == False
        assert validate_section_code(None) == False


class TestValidateDayName:
    """Test validate_day_name function."""
    
    def test_valid_full_day_names(self):
        """Test valid full day names."""
        assert validate_day_name("Monday") == True
        assert validate_day_name("tuesday") == True  # Case insensitive
        assert validate_day_name("WEDNESDAY") == True
    
    def test_valid_abbreviated_day_names(self):
        """Test valid abbreviated day names."""
        assert validate_day_name("Mon") == True
        assert validate_day_name("tue") == True
        assert validate_day_name("WED") == True
    
    def test_valid_single_letter_day_names(self):
        """Test valid single letter day names."""
        assert validate_day_name("M") == True
        assert validate_day_name("t") == True
        assert validate_day_name("W") == True
        assert validate_day_name("Th") == True
    
    def test_invalid_day_names(self):
        """Test invalid day names."""
        assert validate_day_name("Invalid") == False
        assert validate_day_name("") == False
        assert validate_day_name("123") == False
    
    def test_invalid_input_types(self):
        """Test with invalid input types."""
        assert validate_day_name(123) == False
        assert validate_day_name(None) == False


class TestValidateTimeFormat:
    """Test validate_time_format function."""
    
    def test_valid_time_formats(self):
        """Test valid time formats."""
        assert validate_time_format("09:30") == True
        assert validate_time_format("00:00") == True
        assert validate_time_format("23:59") == True
        assert validate_time_format("12:00") == True
    
    def test_invalid_time_formats(self):
        """Test invalid time formats."""
        assert validate_time_format("25:00") == False  # Invalid hour
        assert validate_time_format("12:60") == False  # Invalid minute
        assert validate_time_format("9:30") == False   # Single digit hour (strict format)
        assert validate_time_format("09:5") == False   # Single digit minute (strict format)
        assert validate_time_format("abc") == False    # Non-numeric
        assert validate_time_format("") == False       # Empty
    
    def test_invalid_input_types(self):
        """Test with invalid input types."""
        assert validate_time_format(123) == False
        assert validate_time_format(None) == False


class TestValidateVenue:
    """Test validate_venue function."""
    
    def test_valid_venues(self):
        """Test valid venue strings."""
        assert validate_venue("Room 101") == True
        assert validate_venue("Lab A") == True
        assert validate_venue("Online") == True
        assert validate_venue("Building 1, Room 205") == True
    
    def test_invalid_venues(self):
        """Test invalid venue strings."""
        assert validate_venue("") == False  # Empty
        assert validate_venue("   ") == False  # Whitespace only
        assert validate_venue("A" * 101) == False  # Too long
    
    def test_invalid_input_types(self):
        """Test with invalid input types."""
        assert validate_venue(123) == False
        assert validate_venue(None) == False


class TestValidateClassSlotData:
    """Test validate_class_slot_data function."""
    
    def test_valid_class_slot_data(self):
        """Test valid class slot data."""
        data = {
            'subject_code': 'LMPU3192',
            'subject_name': 'Linear Programming',
            'section': 'FCI1',
            'day': 'Monday',
            'start_time': '09:00',
            'end_time': '10:30',
            'venue': 'Room 101'
        }
        result = validate_class_slot_data(data)
        assert result['valid'] == True
        assert result['errors'] == []
    
    def test_missing_required_fields(self):
        """Test with missing required fields."""
        data = {
            'subject_code': 'LMPU3192',
            'section': 'FCI1',
            # Missing other required fields
        }
        result = validate_class_slot_data(data)
        assert result['valid'] == False
        assert len(result['errors']) > 0
        assert any('Missing required field' in error for error in result['errors'])
    
    def test_invalid_field_values(self):
        """Test with invalid field values."""
        data = {
            'subject_code': 'INVALID',  # Invalid format
            'subject_name': 'Linear Programming',
            'section': 'TOOLONGCODE',  # Invalid format
            'day': 'InvalidDay',       # Invalid day
            'start_time': '25:00',     # Invalid time
            'end_time': '10:30',
            'venue': ''                # Empty venue
        }
        result = validate_class_slot_data(data)
        assert result['valid'] == False
        assert len(result['errors']) > 0
    
    def test_invalid_time_range(self):
        """Test with invalid time range."""
        data = {
            'subject_code': 'LMPU3192',
            'subject_name': 'Linear Programming',
            'section': 'FCI1',
            'day': 'Monday',
            'start_time': '10:30',
            'end_time': '10:30',  # Same as start time
            'venue': 'Room 101'
        }
        result = validate_class_slot_data(data)
        assert result['valid'] == False
        assert any('Invalid time range' in error for error in result['errors'])
    
    def test_none_values(self):
        """Test with None values."""
        data = {
            'subject_code': None,
            'subject_name': 'Linear Programming',
            'section': 'FCI1',
            'day': 'Monday',
            'start_time': '09:00',
            'end_time': '10:30',
            'venue': 'Room 101'
        }
        result = validate_class_slot_data(data)
        assert result['valid'] == False
        assert any('cannot be None' in error for error in result['errors'])


class TestValidateTimetableData:
    """Test validate_timetable_data function."""
    
    def test_valid_timetable_data(self):
        """Test valid timetable data."""
        data = [
            {
                'subject_code': 'LMPU3192',
                'subject_name': 'Linear Programming',
                'section': 'FCI1',
                'day': 'Monday',
                'start_time': '09:00',
                'end_time': '10:30',
                'venue': 'Room 101'
            },
            {
                'subject_code': 'CS101',
                'subject_name': 'Computer Science',
                'section': 'A',
                'day': 'Tuesday',
                'start_time': '14:00',
                'end_time': '15:30',
                'venue': 'Lab 1'
            }
        ]
        result = validate_timetable_data(data)
        assert result['valid'] == True
        assert result['valid_entries'] == 2
        assert result['invalid_entries'] == 0
        assert result['total_entries'] == 2
    
    def test_empty_timetable_data(self):
        """Test empty timetable data."""
        result = validate_timetable_data([])
        assert result['valid'] == False
        assert 'cannot be empty' in result['errors'][0]
    
    def test_invalid_input_type(self):
        """Test with invalid input type."""
        result = validate_timetable_data("not a list")
        assert result['valid'] == False
        assert 'must be a list' in result['errors'][0]
    
    def test_mixed_valid_invalid_entries(self):
        """Test with mix of valid and invalid entries."""
        data = [
            {
                'subject_code': 'LMPU3192',
                'subject_name': 'Linear Programming',
                'section': 'FCI1',
                'day': 'Monday',
                'start_time': '09:00',
                'end_time': '10:30',
                'venue': 'Room 101'
            },
            {
                'subject_code': 'INVALID',  # Invalid entry
                'section': 'FCI1',
                # Missing fields
            }
        ]
        result = validate_timetable_data(data)
        assert result['valid'] == False
        assert result['valid_entries'] == 1
        assert result['invalid_entries'] == 1
        assert result['total_entries'] == 2


class TestValidateSubjectSelection:
    """Test validate_subject_selection function."""
    
    def test_valid_subject_selection(self):
        """Test valid subject selection."""
        selected = ['LMPU3192', 'CS101', 'MATH2001']
        available = ['LMPU3192', 'CS101', 'MATH2001', 'PHY2001']
        result = validate_subject_selection(selected, available)
        assert result['valid'] == True
        assert result['missing_subjects'] == []
        assert result['invalid_subjects'] == []
    
    def test_missing_subjects(self):
        """Test with subjects not in available list."""
        selected = ['LMPU3192', 'MATH2001']  # MATH2001 is valid format but not available
        available = ['LMPU3192', 'CS101']
        result = validate_subject_selection(selected, available)
        assert result['valid'] == False
        assert 'MATH2001' in result['missing_subjects']
    
    def test_invalid_subject_codes(self):
        """Test with invalid subject code formats."""
        selected = ['LMPU3192', 'INVALID']
        available = ['LMPU3192', 'CS101']
        result = validate_subject_selection(selected, available)
        assert result['valid'] == False
        assert 'INVALID' in result['invalid_subjects']
    
    def test_empty_selection(self):
        """Test with empty selection."""
        result = validate_subject_selection([], ['CS101'])
        assert result['valid'] == False
        assert 'Must select at least one subject' in result['errors'][0]
    
    def test_invalid_input_types(self):
        """Test with invalid input types."""
        result = validate_subject_selection("not a list", ['CS101'])
        assert result['valid'] == False
        assert 'must be a list' in result['errors'][0]


class TestValidateScoringPreferences:
    """Test validate_scoring_preferences function."""
    
    def test_valid_preferences(self):
        """Test valid scoring preferences."""
        preferences = {
            'base_score': 100,
            'early_morning_penalty': 25,
            'three_day_bonus': 50,
            'four_day_bonus': 20,
            'gap_penalty_per_hour': 5,
            'late_evening_penalty': 10
        }
        result = validate_scoring_preferences(preferences)
        assert result['valid'] == True
        assert result['errors'] == []
    
    def test_invalid_value_types(self):
        """Test with invalid value types."""
        preferences = {
            'base_score': "100",  # Should be int
            'early_morning_penalty': 25.5  # Should be int
        }
        result = validate_scoring_preferences(preferences)
        assert result['valid'] == False
        assert len(result['errors']) > 0
    
    def test_out_of_range_values(self):
        """Test with out of range values."""
        preferences = {
            'base_score': -10,  # Below minimum
            'early_morning_penalty': 300  # Above maximum
        }
        result = validate_scoring_preferences(preferences)
        assert result['valid'] == False
        assert len(result['errors']) > 0
    
    def test_unknown_fields(self):
        """Test with unknown preference fields."""
        preferences = {
            'base_score': 100,
            'unknown_field': 50
        }
        result = validate_scoring_preferences(preferences)
        assert result['valid'] == False
        assert any('Unknown preference field' in error for error in result['errors'])
    
    def test_invalid_input_type(self):
        """Test with invalid input type."""
        result = validate_scoring_preferences("not a dict")
        assert result['valid'] == False
        assert 'must be a dictionary' in result['errors'][0]


class TestSanitizeString:
    """Test sanitize_string function."""
    
    def test_normal_string(self):
        """Test with normal string."""
        assert sanitize_string("Hello World") == "Hello World"
    
    def test_string_with_whitespace(self):
        """Test with leading/trailing whitespace."""
        assert sanitize_string("  Hello World  ") == "Hello World"
    
    def test_string_too_long(self):
        """Test with string exceeding max length."""
        long_string = "A" * 150
        result = sanitize_string(long_string, max_length=100)
        assert len(result) <= 100
    
    def test_string_with_control_characters(self):
        """Test with control characters."""
        input_str = "Hello\x00World\x1f"
        result = sanitize_string(input_str)
        assert result == "HelloWorld"
    
    def test_invalid_input_type(self):
        """Test with invalid input type."""
        assert sanitize_string(123) == ""
        assert sanitize_string(None) == ""


class TestNormalizeDayName:
    """Test normalize_day_name function."""
    
    def test_full_day_names(self):
        """Test normalizing full day names."""
        assert normalize_day_name("monday") == "Monday"
        assert normalize_day_name("TUESDAY") == "Tuesday"
        assert normalize_day_name("Wednesday") == "Wednesday"
    
    def test_abbreviated_day_names(self):
        """Test normalizing abbreviated day names."""
        assert normalize_day_name("mon") == "Monday"
        assert normalize_day_name("TUE") == "Tuesday"
        assert normalize_day_name("Wed") == "Wednesday"
    
    def test_single_letter_day_names(self):
        """Test normalizing single letter day names."""
        assert normalize_day_name("m") == "Monday"
        assert normalize_day_name("T") == "Tuesday"
        assert normalize_day_name("th") == "Thursday"
    
    def test_invalid_day_name(self):
        """Test with invalid day name."""
        with pytest.raises(ValueError):
            normalize_day_name("InvalidDay")
    
    def test_with_whitespace(self):
        """Test with whitespace."""
        assert normalize_day_name("  monday  ") == "Monday"


class TestValidateInputFileContent:
    """Test validate_input_file_content function."""
    
    def test_valid_content(self):
        """Test with valid file content."""
        content = "Line 1\nLine 2\nLine 3"
        result = validate_input_file_content(content)
        assert result['valid'] == True
        assert result['line_count'] == 3
        assert result['non_empty_lines'] == 3
    
    def test_empty_content(self):
        """Test with empty content."""
        result = validate_input_file_content("")
        assert result['valid'] == False
        assert 'cannot be empty' in result['errors'][0]
    
    def test_whitespace_only_content(self):
        """Test with whitespace-only content."""
        result = validate_input_file_content("   \n  \n  ")
        assert result['valid'] == False
        assert 'cannot be empty' in result['errors'][0]
    
    def test_very_large_content(self):
        """Test with very large content."""
        large_content = "A" * 2_000_000  # 2MB
        result = validate_input_file_content(large_content)
        assert result['valid'] == True
        assert len(result['warnings']) > 0
        assert 'very large' in result['warnings'][0]
    
    def test_invalid_input_type(self):
        """Test with invalid input type."""
        result = validate_input_file_content(123)
        assert result['valid'] == False
        assert 'must be a string' in result['errors'][0]