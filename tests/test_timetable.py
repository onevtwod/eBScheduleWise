"""
Unit tests for Timetable data model.
"""

import pytest
from timetable_optimizer.models.class_slot import ClassSlot
from timetable_optimizer.models.timetable import Timetable


class TestTimetable:
    """Test cases for Timetable class."""
    
    def create_sample_classes(self):
        """Create sample class slots for testing."""
        return [
            ClassSlot("CS101", "Intro CS", "A1", "Monday", "09:00", "11:00", "Room1"),
            ClassSlot("CS102", "Data Structures", "B1", "Monday", "14:00", "16:00", "Room2"),
            ClassSlot("CS103", "Algorithms", "C1", "Tuesday", "10:00", "12:00", "Room3"),
            ClassSlot("CS104", "Database", "D1", "Wednesday", "08:00", "10:00", "Room4"),
            ClassSlot("CS105", "Networks", "E1", "Wednesday", "18:00", "20:00", "Room5")
        ]
    
    def test_timetable_creation(self):
        """Test basic Timetable creation."""
        classes = self.create_sample_classes()
        timetable = Timetable(classes=classes)
        
        assert len(timetable.classes) == 5
        assert timetable.score is None
    
    def test_timetable_with_score(self):
        """Test Timetable creation with score."""
        classes = self.create_sample_classes()
        timetable = Timetable(classes=classes, score=85)
        
        assert timetable.score == 85
    
    def test_get_days_used(self):
        """Test getting unique days with classes."""
        classes = self.create_sample_classes()
        timetable = Timetable(classes=classes)
        days = timetable.get_days_used()
        
        expected_days = {"Monday", "Tuesday", "Wednesday"}
        assert days == expected_days
    
    def test_get_days_used_empty(self):
        """Test getting days from empty timetable."""
        timetable = Timetable(classes=[])
        days = timetable.get_days_used()
        
        assert days == set()
    
    def test_get_classes_by_day(self):
        """Test grouping classes by day."""
        classes = self.create_sample_classes()
        timetable = Timetable(classes=classes)
        classes_by_day = timetable.get_classes_by_day()
        
        assert len(classes_by_day) == 3
        assert len(classes_by_day["Monday"]) == 2
        assert len(classes_by_day["Tuesday"]) == 1
        assert len(classes_by_day["Wednesday"]) == 2
        
        # Check that Monday classes are sorted by start time
        monday_classes = classes_by_day["Monday"]
        assert monday_classes[0].start_time == "09:00"
        assert monday_classes[1].start_time == "14:00"
    
    def test_get_classes_by_day_sorting(self):
        """Test that classes within each day are sorted by start time."""
        # Create classes in reverse time order
        classes = [
            ClassSlot("CS102", "Data Structures", "B1", "Monday", "16:00", "18:00", "Room2"),
            ClassSlot("CS101", "Intro CS", "A1", "Monday", "09:00", "11:00", "Room1"),
            ClassSlot("CS103", "Algorithms", "C1", "Monday", "12:00", "14:00", "Room3")
        ]
        
        timetable = Timetable(classes=classes)
        classes_by_day = timetable.get_classes_by_day()
        
        monday_classes = classes_by_day["Monday"]
        assert monday_classes[0].start_time == "09:00"
        assert monday_classes[1].start_time == "12:00"
        assert monday_classes[2].start_time == "16:00"
    
    def test_get_total_classes(self):
        """Test getting total number of classes."""
        classes = self.create_sample_classes()
        timetable = Timetable(classes=classes)
        
        assert timetable.get_total_classes() == 5
    
    def test_get_total_classes_empty(self):
        """Test getting total classes from empty timetable."""
        timetable = Timetable(classes=[])
        
        assert timetable.get_total_classes() == 0
    
    def test_get_early_morning_classes(self):
        """Test getting early morning classes."""
        classes = self.create_sample_classes()
        timetable = Timetable(classes=classes)
        early_classes = timetable.get_early_morning_classes()
        
        assert len(early_classes) == 1
        assert early_classes[0].subject_code == "CS104"
        assert early_classes[0].start_time == "08:00"
    
    def test_get_late_evening_classes(self):
        """Test getting late evening classes."""
        classes = self.create_sample_classes()
        timetable = Timetable(classes=classes)
        late_classes = timetable.get_late_evening_classes()
        
        assert len(late_classes) == 1
        assert late_classes[0].subject_code == "CS105"
        assert late_classes[0].end_time == "20:00"
    
    def test_get_subjects(self):
        """Test getting unique subject codes."""
        classes = self.create_sample_classes()
        timetable = Timetable(classes=classes)
        subjects = timetable.get_subjects()
        
        expected_subjects = {"CS101", "CS102", "CS103", "CS104", "CS105"}
        assert subjects == expected_subjects
    
    def test_get_subjects_with_duplicates(self):
        """Test getting subjects when same subject appears multiple times."""
        classes = [
            ClassSlot("CS101", "Intro CS", "A1", "Monday", "09:00", "11:00", "Room1"),
            ClassSlot("CS101", "Intro CS", "A1", "Wednesday", "09:00", "11:00", "Room1"),
            ClassSlot("CS102", "Data Structures", "B1", "Tuesday", "14:00", "16:00", "Room2")
        ]
        
        timetable = Timetable(classes=classes)
        subjects = timetable.get_subjects()
        
        expected_subjects = {"CS101", "CS102"}
        assert subjects == expected_subjects
    
    def test_calculate_total_hours(self):
        """Test calculating total class hours."""
        classes = [
            ClassSlot("CS101", "Intro CS", "A1", "Monday", "09:00", "11:00", "Room1"),    # 2 hours
            ClassSlot("CS102", "Data Structures", "B1", "Tuesday", "14:00", "15:30", "Room2")  # 1.5 hours
        ]
        
        timetable = Timetable(classes=classes)
        total_hours = timetable.calculate_total_hours()
        
        assert total_hours == 3.5
    
    def test_calculate_total_hours_empty(self):
        """Test calculating total hours for empty timetable."""
        timetable = Timetable(classes=[])
        total_hours = timetable.calculate_total_hours()
        
        assert total_hours == 0.0
    
    def test_str_representation_empty(self):
        """Test string representation of empty timetable."""
        timetable = Timetable(classes=[])
        
        assert str(timetable) == "Empty Timetable"
    
    def test_str_representation_with_classes(self):
        """Test string representation with classes."""
        classes = [
            ClassSlot("CS101", "Intro CS", "A1", "Monday", "09:00", "11:00", "Room1"),
            ClassSlot("CS102", "Data Structures", "B1", "Tuesday", "14:00", "16:00", "Room2")
        ]
        
        timetable = Timetable(classes=classes, score=85)
        result = str(timetable)
        
        assert "Timetable (Score: 85)" in result
        assert "Monday:" in result
        assert "Tuesday:" in result
        assert "CS101 A1 - Monday 09:00-11:00 @ Room1" in result
        assert "CS102 B1 - Tuesday 14:00-16:00 @ Room2" in result
    
    def test_str_representation_no_score(self):
        """Test string representation without score."""
        classes = [ClassSlot("CS101", "Intro CS", "A1", "Monday", "09:00", "11:00", "Room1")]
        timetable = Timetable(classes=classes)
        result = str(timetable)
        
        assert "Timetable (Score: Not scored)" in result