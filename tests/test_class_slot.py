"""
Unit tests for ClassSlot data model.
"""

import pytest
from datetime import datetime, time
from timetable_optimizer.models.class_slot import ClassSlot


class TestClassSlot:
    """Test cases for ClassSlot class."""
    
    def test_class_slot_creation(self):
        """Test basic ClassSlot creation."""
        slot = ClassSlot(
            subject_code="LMPU3192",
            subject_name="Software Engineering",
            section="FCI1",
            day="Monday",
            start_time="09:00",
            end_time="11:00",
            venue="LT1"
        )
        
        assert slot.subject_code == "LMPU3192"
        assert slot.subject_name == "Software Engineering"
        assert slot.section == "FCI1"
        assert slot.day == "Monday"
        assert slot.start_time == "09:00"
        assert slot.end_time == "11:00"
        assert slot.venue == "LT1"
    
    def test_get_start_datetime(self):
        """Test start time conversion to datetime."""
        slot = ClassSlot("CS101", "Intro CS", "A1", "Monday", "14:30", "16:00", "Room1")
        start_dt = slot.get_start_datetime()
        
        expected = datetime(2024, 1, 1, 14, 30)
        assert start_dt == expected
    
    def test_get_end_datetime(self):
        """Test end time conversion to datetime."""
        slot = ClassSlot("CS101", "Intro CS", "A1", "Monday", "14:30", "16:00", "Room1")
        end_dt = slot.get_end_datetime()
        
        expected = datetime(2024, 1, 1, 16, 0)
        assert end_dt == expected
    
    def test_invalid_start_time_format(self):
        """Test error handling for invalid start time format."""
        slot = ClassSlot("CS101", "Intro CS", "A1", "Monday", "invalid", "16:00", "Room1")
        
        with pytest.raises(ValueError, match="Invalid start_time format"):
            slot.get_start_datetime()
    
    def test_invalid_end_time_format(self):
        """Test error handling for invalid end time format."""
        slot = ClassSlot("CS101", "Intro CS", "A1", "Monday", "14:30", "invalid", "Room1")
        
        with pytest.raises(ValueError, match="Invalid end_time format"):
            slot.get_end_datetime()
    
    def test_get_duration_minutes(self):
        """Test duration calculation in minutes."""
        slot = ClassSlot("CS101", "Intro CS", "A1", "Monday", "14:30", "16:00", "Room1")
        duration = slot.get_duration_minutes()
        
        assert duration == 90  # 1.5 hours = 90 minutes
    
    def test_get_duration_minutes_short_class(self):
        """Test duration calculation for short class."""
        slot = ClassSlot("CS101", "Intro CS", "A1", "Monday", "14:00", "14:50", "Room1")
        duration = slot.get_duration_minutes()
        
        assert duration == 50
    
    def test_is_early_morning_true(self):
        """Test early morning detection for 8 AM class."""
        slot = ClassSlot("CS101", "Intro CS", "A1", "Monday", "08:00", "10:00", "Room1")
        
        assert slot.is_early_morning() is True
    
    def test_is_early_morning_false(self):
        """Test early morning detection for non-8 AM class."""
        slot = ClassSlot("CS101", "Intro CS", "A1", "Monday", "09:00", "11:00", "Room1")
        
        assert slot.is_early_morning() is False
    
    def test_is_late_evening_true(self):
        """Test late evening detection for class ending after 6 PM."""
        slot = ClassSlot("CS101", "Intro CS", "A1", "Monday", "17:00", "19:00", "Room1")
        
        assert slot.is_late_evening() is True
    
    def test_is_late_evening_false(self):
        """Test late evening detection for class ending before 6 PM."""
        slot = ClassSlot("CS101", "Intro CS", "A1", "Monday", "14:00", "16:00", "Room1")
        
        assert slot.is_late_evening() is False
    
    def test_is_late_evening_exactly_6pm(self):
        """Test late evening detection for class ending exactly at 6 PM."""
        slot = ClassSlot("CS101", "Intro CS", "A1", "Monday", "16:00", "18:00", "Room1")
        
        assert slot.is_late_evening() is False
    
    def test_str_representation(self):
        """Test string representation of ClassSlot."""
        slot = ClassSlot("LMPU3192", "Software Engineering", "FCI1", "Monday", "09:00", "11:00", "LT1")
        expected = "LMPU3192 FCI1 - Monday 09:00-11:00 @ LT1"
        
        assert str(slot) == expected