"""
Unit tests for TimetableParser class.
"""

import pytest
from timetable_optimizer.parsers.timetable_parser import TimetableParser
from timetable_optimizer.models.class_slot import ClassSlot


class TestTimetableParser:
    """Test cases for TimetableParser functionality."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.parser = TimetableParser()
    
    def test_init(self):
        """Test parser initialization."""
        assert self.parser is not None
        assert hasattr(self.parser, 'subject_code_pattern')
        assert hasattr(self.parser, 'section_pattern')
        assert hasattr(self.parser, 'day_pattern')
        assert hasattr(self.parser, 'time_pattern')
    
    def test_extract_class_info_basic_format(self):
        """Test extracting class info from basic format."""
        line = "LMPU3192 Database Systems FCI1 Monday 08:00-10:00 Room 101"
        result = self.parser.extract_class_info(line)
        
        assert result is not None
        assert result.subject_code == "LMPU3192"
        assert result.subject_name == "Database Systems"
        assert result.section == "FCI1"
        assert result.day == "Monday"
        assert result.start_time == "08:00"
        assert result.end_time == "10:00"
        assert result.venue == "Room 101"
    
    def test_extract_class_info_with_am_pm(self):
        """Test extracting class info with AM/PM format."""
        line = "CS101 Computer Science A01 Tuesday 2:30PM-4:00PM Lab A"
        result = self.parser.extract_class_info(line)
        
        assert result is not None
        assert result.subject_code == "CS101"
        assert result.section == "A01"
        assert result.day == "Tuesday"
        assert result.start_time == "14:30"
        assert result.end_time == "16:00"
        assert result.venue == "Lab A"
    
    def test_extract_class_info_abbreviated_day(self):
        """Test extracting class info with abbreviated day names."""
        line = "MATH2001 Mathematics SEC1 Wed 10:00-12:00 Building B-201"
        result = self.parser.extract_class_info(line)
        
        assert result is not None
        assert result.subject_code == "MATH2001"
        assert result.section == "SEC1"
        assert result.day == "Wednesday"
        assert result.start_time == "10:00"
        assert result.end_time == "12:00"
        assert result.venue == "Building B-201"
    
    def test_extract_class_info_12_hour_format(self):
        """Test extracting class info with 12-hour time format."""
        line = "PHYS1001 Physics L01 Thursday 8:00AM-10:00AM Room 205"
        result = self.parser.extract_class_info(line)
        
        assert result is not None
        assert result.subject_code == "PHYS1001"
        assert result.section == "L01"
        assert result.day == "Thursday"
        assert result.start_time == "08:00"
        assert result.end_time == "10:00"
        assert result.venue == "Room 205"
    
    def test_extract_class_info_pm_times(self):
        """Test extracting class info with PM times."""
        line = "CHEM2001 Chemistry T01 Friday 1:00PM-3:00PM Lab 301"
        result = self.parser.extract_class_info(line)
        
        assert result is not None
        assert result.subject_code == "CHEM2001"
        assert result.section == "T01"
        assert result.day == "Friday"
        assert result.start_time == "13:00"
        assert result.end_time == "15:00"
        assert result.venue == "Lab 301"
    
    def test_extract_class_info_noon_midnight(self):
        """Test extracting class info with 12 PM and 12 AM."""
        line1 = "BIOL1001 Biology B01 Monday 12:00PM-2:00PM Room 150"
        result1 = self.parser.extract_class_info(line1)
        
        assert result1 is not None
        assert result1.start_time == "12:00"
        assert result1.end_time == "14:00"
        
        line2 = "ASTRO1001 Astronomy A01 Tuesday 12:00AM-2:00AM Observatory"
        result2 = self.parser.extract_class_info(line2)
        
        assert result2 is not None
        assert result2.start_time == "00:00"
        assert result2.end_time == "02:00"
    
    def test_extract_class_info_no_subject_name(self):
        """Test extracting class info when subject name is missing."""
        line = "ENG101 A01 Monday 09:00-11:00 Room 102"
        result = self.parser.extract_class_info(line)
        
        assert result is not None
        assert result.subject_code == "ENG101"
        assert result.subject_name == "ENG101"  # Should default to subject code
        assert result.section == "A01"
    
    def test_extract_class_info_no_venue(self):
        """Test extracting class info when venue is missing."""
        line = "HIST2001 History H01 Wednesday 14:00-16:00"
        result = self.parser.extract_class_info(line)
        
        assert result is not None
        assert result.subject_code == "HIST2001"
        assert result.section == "H01"
        assert result.venue == "TBA"  # Should default to TBA
    
    def test_extract_class_info_invalid_formats(self):
        """Test extracting class info from invalid formats."""
        invalid_lines = [
            "",  # Empty line
            "   ",  # Whitespace only
            "Invalid line without proper format",
            "LMPU3192 Monday 08:00-10:00",  # Missing section
            "Database Systems FCI1 Monday 08:00-10:00",  # Missing subject code
            "LMPU3192 FCI1 08:00-10:00 Room 101",  # Missing day
            "LMPU3192 FCI1 Monday Room 101",  # Missing time
        ]
        
        for line in invalid_lines:
            result = self.parser.extract_class_info(line)
            assert result is None, f"Expected None for line: '{line}'"
    
    def test_convert_to_24hour(self):
        """Test time conversion to 24-hour format."""
        # Test AM times
        assert self.parser._convert_to_24hour("8", "00", "AM") == "08:00"
        assert self.parser._convert_to_24hour("12", "00", "AM") == "00:00"
        
        # Test PM times
        assert self.parser._convert_to_24hour("1", "30", "PM") == "13:30"
        assert self.parser._convert_to_24hour("12", "00", "PM") == "12:00"
        
        # Test 24-hour format (no period)
        assert self.parser._convert_to_24hour("14", "30", None) == "14:30"
        assert self.parser._convert_to_24hour("09", "15", None) == "09:15"
        
        # Test invalid times
        assert self.parser._convert_to_24hour("25", "00", None) is None
        assert self.parser._convert_to_24hour("12", "60", "PM") is None
        assert self.parser._convert_to_24hour("abc", "30", "AM") is None
    
    def test_validate_class_data(self):
        """Test class data validation."""
        # Valid class slot
        valid_slot = ClassSlot(
            subject_code="LMPU3192",
            subject_name="Database Systems",
            section="FCI1",
            day="Monday",
            start_time="08:00",
            end_time="10:00",
            venue="Room 101"
        )
        assert self.parser.validate_class_data(valid_slot) is True
        
        # Invalid class slot - None
        assert self.parser.validate_class_data(None) is False
        
        # Invalid class slot - empty subject code
        invalid_slot1 = ClassSlot("", "Database Systems", "FCI1", "Monday", "08:00", "10:00", "Room 101")
        assert self.parser.validate_class_data(invalid_slot1) is False
        
        # Invalid class slot - invalid day
        invalid_slot2 = ClassSlot("LMPU3192", "Database Systems", "FCI1", "InvalidDay", "08:00", "10:00", "Room 101")
        assert self.parser.validate_class_data(invalid_slot2) is False
        
        # Invalid class slot - end time before start time
        invalid_slot3 = ClassSlot("LMPU3192", "Database Systems", "FCI1", "Monday", "10:00", "08:00", "Room 101")
        assert self.parser.validate_class_data(invalid_slot3) is False
        
        # Invalid class slot - invalid time format
        invalid_slot4 = ClassSlot("LMPU3192", "Database Systems", "FCI1", "Monday", "25:00", "10:00", "Room 101")
        assert self.parser.validate_class_data(invalid_slot4) is False
    
    def test_parse_timetable_text_single_class(self):
        """Test parsing timetable text with single class."""
        text = "LMPU3192 Database Systems FCI1 Monday 08:00-10:00 Room 101"
        result = self.parser.parse_timetable_text(text)
        
        assert len(result) == 1
        assert "LMPU3192" in result
        assert len(result["LMPU3192"]) == 1
        
        class_slot = result["LMPU3192"][0]
        assert class_slot.subject_code == "LMPU3192"
        assert class_slot.subject_name == "Database Systems"
        assert class_slot.section == "FCI1"
    
    def test_parse_timetable_text_multiple_classes(self):
        """Test parsing timetable text with multiple classes."""
        text = """LMPU3192 Database Systems FCI1 Monday 08:00-10:00 Room 101
CS101 Computer Science A01 Tuesday 14:30-16:00 Lab A
MATH2001 Mathematics SEC1 Wednesday 10:00-12:00 Building B-201"""
        
        result = self.parser.parse_timetable_text(text)
        
        assert len(result) == 3
        assert "LMPU3192" in result
        assert "CS101" in result
        assert "MATH2001" in result
        
        assert len(result["LMPU3192"]) == 1
        assert len(result["CS101"]) == 1
        assert len(result["MATH2001"]) == 1
    
    def test_parse_timetable_text_same_subject_multiple_sections(self):
        """Test parsing timetable text with same subject, multiple sections."""
        text = """LMPU3192 Database Systems FCI1 Monday 08:00-10:00 Room 101
LMPU3192 Database Systems FCI2 Tuesday 14:00-16:00 Room 102
LMPU3192 Database Systems LAB1 Wednesday 10:00-12:00 Lab 201"""
        
        result = self.parser.parse_timetable_text(text)
        
        assert len(result) == 1
        assert "LMPU3192" in result
        assert len(result["LMPU3192"]) == 3
        
        sections = [slot.section for slot in result["LMPU3192"]]
        assert "FCI1" in sections
        assert "FCI2" in sections
        assert "LAB1" in sections
    
    def test_parse_timetable_text_with_invalid_lines(self):
        """Test parsing timetable text with some invalid lines."""
        text = """LMPU3192 Database Systems FCI1 Monday 08:00-10:00 Room 101
Invalid line that should be skipped
CS101 Computer Science A01 Tuesday 14:30-16:00 Lab A
Another invalid line
MATH2001 Mathematics SEC1 Wednesday 10:00-12:00 Building B-201"""
        
        result = self.parser.parse_timetable_text(text)
        
        assert len(result) == 3
        assert "LMPU3192" in result
        assert "CS101" in result
        assert "MATH2001" in result
    
    def test_parse_timetable_text_empty_input(self):
        """Test parsing empty or whitespace-only input."""
        assert self.parser.parse_timetable_text("") == {}
        assert self.parser.parse_timetable_text("   ") == {}
        assert self.parser.parse_timetable_text("\n\n\n") == {}
    
    def test_get_parsing_stats(self):
        """Test getting parsing statistics."""
        text = """LMPU3192 Database Systems FCI1 Monday 08:00-10:00 Room 101
Invalid line that should be skipped
CS101 Computer Science A01 Tuesday 14:30-16:00 Lab A
Another invalid line
MATH2001 Mathematics SEC1 Wednesday 10:00-12:00 Building B-201"""
        
        stats = self.parser.get_parsing_stats(text)
        
        assert stats['total_lines'] == 5
        assert stats['parsed_lines'] == 3
        assert stats['failed_lines'] == 2
    
    def test_get_parsing_stats_empty_input(self):
        """Test getting parsing statistics for empty input."""
        stats = self.parser.get_parsing_stats("")
        
        assert stats['total_lines'] == 0
        assert stats['parsed_lines'] == 0
        assert stats['failed_lines'] == 0
    
    def test_day_mapping(self):
        """Test day abbreviation mapping."""
        test_cases = [
            ("LMPU3192 Database Systems FCI1 Mon 08:00-10:00 Room 101", "Monday"),
            ("LMPU3192 Database Systems FCI1 Tue 08:00-10:00 Room 101", "Tuesday"),
            ("LMPU3192 Database Systems FCI1 Wed 08:00-10:00 Room 101", "Wednesday"),
            ("LMPU3192 Database Systems FCI1 Thu 08:00-10:00 Room 101", "Thursday"),
            ("LMPU3192 Database Systems FCI1 Fri 08:00-10:00 Room 101", "Friday"),
        ]
        
        for line, expected_day in test_cases:
            result = self.parser.extract_class_info(line)
            assert result is not None
            assert result.day == expected_day
    
    def test_various_venue_formats(self):
        """Test parsing various venue formats."""
        test_cases = [
            ("LMPU3192 Database Systems FCI1 Monday 08:00-10:00 Room 101", "Room 101"),
            ("LMPU3192 Database Systems FCI1 Monday 08:00-10:00 Lab A", "Lab A"),
            ("LMPU3192 Database Systems FCI1 Monday 08:00-10:00 Building B-201", "Building B-201"),
            ("LMPU3192 Database Systems FCI1 Monday 08:00-10:00 A101", "A101"),
            ("LMPU3192 Database Systems FCI1 Monday 08:00-10:00", "TBA"),
        ]
        
        for line, expected_venue in test_cases:
            result = self.parser.extract_class_info(line)
            assert result is not None
            assert result.venue == expected_venue
    
    def test_edge_case_times(self):
        """Test parsing edge case times."""
        # Test single digit hours
        line1 = "LMPU3192 Database Systems FCI1 Monday 8:00-10:00 Room 101"
        result1 = self.parser.extract_class_info(line1)
        assert result1 is not None
        assert result1.start_time == "08:00"
        
        # Test late evening times
        line2 = "LMPU3192 Database Systems FCI1 Monday 20:00-22:00 Room 101"
        result2 = self.parser.extract_class_info(line2)
        assert result2 is not None
        assert result2.start_time == "20:00"
        assert result2.end_time == "22:00"
    
    def test_subject_name_extraction_edge_cases(self):
        """Test subject name extraction in various formats."""
        # Subject name with multiple words
        line1 = "LMPU3192 Advanced Database Management Systems FCI1 Monday 08:00-10:00 Room 101"
        result1 = self.parser.extract_class_info(line1)
        assert result1 is not None
        assert "Advanced Database Management Systems" in result1.subject_name or result1.subject_name == "LMPU3192"
        
        # No subject name (should default to subject code)
        line2 = "LMPU3192 FCI1 Monday 08:00-10:00 Room 101"
        result2 = self.parser.extract_class_info(line2)
        assert result2 is not None
        assert result2.subject_name == "LMPU3192"