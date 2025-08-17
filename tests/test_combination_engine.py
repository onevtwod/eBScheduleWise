"""
Unit tests for the CombinationEngine class.
"""

import pytest
from timetable_optimizer.engines.combination_engine import CombinationEngine
from timetable_optimizer.models.class_slot import ClassSlot
from timetable_optimizer.models.timetable import Timetable


class TestCombinationEngine:
    """Test cases for the CombinationEngine class."""
    
    def setup_method(self):
        """Set up test fixtures before each test method."""
        self.engine = CombinationEngine()
        
        # Create sample class slots for testing
        self.sample_data = {
            'MATH101': [
                ClassSlot('MATH101', 'Calculus I', 'A1', 'Monday', '09:00', '10:30', 'Room 101'),
                ClassSlot('MATH101', 'Calculus I', 'A1', 'Wednesday', '09:00', '10:30', 'Room 101'),
                ClassSlot('MATH101', 'Calculus I', 'B1', 'Tuesday', '14:00', '15:30', 'Room 102'),
                ClassSlot('MATH101', 'Calculus I', 'B1', 'Thursday', '14:00', '15:30', 'Room 102'),
            ],
            'PHYS201': [
                ClassSlot('PHYS201', 'Physics II', 'X1', 'Monday', '11:00', '12:30', 'Lab 201'),
                ClassSlot('PHYS201', 'Physics II', 'X1', 'Friday', '11:00', '12:30', 'Lab 201'),
                ClassSlot('PHYS201', 'Physics II', 'Y1', 'Tuesday', '16:00', '17:30', 'Lab 202'),
                ClassSlot('PHYS201', 'Physics II', 'Y1', 'Thursday', '16:00', '17:30', 'Lab 202'),
            ],
            'CHEM301': [
                ClassSlot('CHEM301', 'Organic Chemistry', 'P1', 'Wednesday', '13:00', '14:30', 'Lab 301'),
            ]
        }
    
    def test_get_subject_sections_valid_subject(self):
        """Test getting sections for a valid subject."""
        sections = self.engine.get_subject_sections('MATH101', self.sample_data)
        assert sections == ['A1', 'B1']
        
        sections = self.engine.get_subject_sections('PHYS201', self.sample_data)
        assert sections == ['X1', 'Y1']
        
        sections = self.engine.get_subject_sections('CHEM301', self.sample_data)
        assert sections == ['P1']
    
    def test_get_subject_sections_invalid_subject(self):
        """Test getting sections for an invalid subject raises ValueError."""
        with pytest.raises(ValueError, match="Subject code 'INVALID' not found"):
            self.engine.get_subject_sections('INVALID', self.sample_data)
    
    def test_get_subject_sections_empty_data(self):
        """Test getting sections with empty data."""
        with pytest.raises(ValueError):
            self.engine.get_subject_sections('MATH101', {})
    
    def test_calculate_total_combinations_single_subject(self):
        """Test calculating combinations for a single subject."""
        total = self.engine.calculate_total_combinations(['MATH101'], self.sample_data)
        assert total == 2  # A1, B1
        
        total = self.engine.calculate_total_combinations(['CHEM301'], self.sample_data)
        assert total == 1  # P1 only
    
    def test_calculate_total_combinations_multiple_subjects(self):
        """Test calculating combinations for multiple subjects."""
        total = self.engine.calculate_total_combinations(['MATH101', 'PHYS201'], self.sample_data)
        assert total == 4  # 2 * 2 = 4 combinations
        
        total = self.engine.calculate_total_combinations(['MATH101', 'PHYS201', 'CHEM301'], self.sample_data)
        assert total == 4  # 2 * 2 * 1 = 4 combinations
    
    def test_calculate_total_combinations_empty_subjects(self):
        """Test calculating combinations with empty subject list."""
        total = self.engine.calculate_total_combinations([], self.sample_data)
        assert total == 0
    
    def test_calculate_total_combinations_invalid_subject(self):
        """Test calculating combinations with invalid subject raises ValueError."""
        with pytest.raises(ValueError):
            self.engine.calculate_total_combinations(['INVALID'], self.sample_data)
    
    def test_generate_combinations_single_subject(self):
        """Test generating combinations for a single subject."""
        combinations = self.engine.generate_combinations(['CHEM301'], self.sample_data)
        
        assert len(combinations) == 1
        assert len(combinations[0].classes) == 1
        assert combinations[0].classes[0].subject_code == 'CHEM301'
        assert combinations[0].classes[0].section == 'P1'
    
    def test_generate_combinations_multiple_subjects(self):
        """Test generating combinations for multiple subjects."""
        combinations = self.engine.generate_combinations(['MATH101', 'PHYS201'], self.sample_data)
        
        assert len(combinations) == 4  # 2 * 2 = 4 combinations
        
        # Each combination should have classes from both subjects
        for combination in combinations:
            subjects = combination.get_subjects()
            assert 'MATH101' in subjects
            assert 'PHYS201' in subjects
            assert len(combination.classes) == 4  # 2 MATH + 2 PHYS classes
    
    def test_generate_combinations_verify_all_combinations(self):
        """Test that all expected combinations are generated."""
        combinations = self.engine.generate_combinations(['MATH101', 'PHYS201'], self.sample_data)
        
        # Expected combinations: (A1,X1), (A1,Y1), (B1,X1), (B1,Y1)
        section_pairs = set()
        for combination in combinations:
            math_sections = {cls.section for cls in combination.classes if cls.subject_code == 'MATH101'}
            phys_sections = {cls.section for cls in combination.classes if cls.subject_code == 'PHYS201'}
            
            # Each combination should have exactly one section per subject
            assert len(math_sections) == 1
            assert len(phys_sections) == 1
            
            section_pairs.add((list(math_sections)[0], list(phys_sections)[0]))
        
        expected_pairs = {('A1', 'X1'), ('A1', 'Y1'), ('B1', 'X1'), ('B1', 'Y1')}
        assert section_pairs == expected_pairs
    
    def test_generate_combinations_empty_subjects(self):
        """Test generating combinations with empty subject list."""
        combinations = self.engine.generate_combinations([], self.sample_data)
        assert combinations == []
    
    def test_generate_combinations_invalid_subject(self):
        """Test generating combinations with invalid subject raises ValueError."""
        with pytest.raises(ValueError):
            self.engine.generate_combinations(['INVALID'], self.sample_data)
    
    def test_generate_combinations_subject_with_no_sections(self):
        """Test generating combinations when a subject has no sections."""
        empty_data = {'EMPTY': []}
        
        with pytest.raises(ValueError, match="No sections found for subject 'EMPTY'"):
            self.engine.generate_combinations(['EMPTY'], empty_data)
    
    def test_generate_combinations_class_slot_integrity(self):
        """Test that generated combinations maintain class slot integrity."""
        combinations = self.engine.generate_combinations(['MATH101'], self.sample_data)
        
        # Should have 2 combinations (A1 and B1)
        assert len(combinations) == 2
        
        # Find the A1 combination
        a1_combination = None
        for combo in combinations:
            if combo.classes[0].section == 'A1':
                a1_combination = combo
                break
        
        assert a1_combination is not None
        assert len(a1_combination.classes) == 2  # Monday and Wednesday classes
        
        # Verify the classes are correct
        days = {cls.day for cls in a1_combination.classes}
        assert days == {'Monday', 'Wednesday'}
        
        for cls in a1_combination.classes:
            assert cls.subject_code == 'MATH101'
            assert cls.section == 'A1'
            assert cls.start_time == '09:00'
            assert cls.end_time == '10:30'
    
    def test_group_classes_by_subject_and_section(self):
        """Test the helper method for grouping classes."""
        # Create a flat list of class slots
        all_classes = []
        for subject_classes in self.sample_data.values():
            all_classes.extend(subject_classes)
        
        grouped = self.engine._group_classes_by_subject_and_section(all_classes)
        
        # Verify structure
        assert 'MATH101' in grouped
        assert 'PHYS201' in grouped
        assert 'CHEM301' in grouped
        
        assert 'A1' in grouped['MATH101']
        assert 'B1' in grouped['MATH101']
        assert len(grouped['MATH101']['A1']) == 2  # Monday and Wednesday
        assert len(grouped['MATH101']['B1']) == 2  # Tuesday and Thursday
        
        assert 'X1' in grouped['PHYS201']
        assert 'Y1' in grouped['PHYS201']
        assert len(grouped['PHYS201']['X1']) == 2  # Monday and Friday
        assert len(grouped['PHYS201']['Y1']) == 2  # Tuesday and Thursday
        
        assert 'P1' in grouped['CHEM301']
        assert len(grouped['CHEM301']['P1']) == 1  # Wednesday only
    
    def test_combination_engine_with_complex_schedule(self):
        """Test combination engine with a more complex schedule scenario."""
        complex_data = {
            'SUBJ1': [
                ClassSlot('SUBJ1', 'Subject 1', 'SEC1', 'Monday', '08:00', '09:30', 'Room A'),
                ClassSlot('SUBJ1', 'Subject 1', 'SEC2', 'Tuesday', '10:00', '11:30', 'Room B'),
                ClassSlot('SUBJ1', 'Subject 1', 'SEC3', 'Wednesday', '14:00', '15:30', 'Room C'),
            ],
            'SUBJ2': [
                ClassSlot('SUBJ2', 'Subject 2', 'SECA', 'Thursday', '09:00', '10:30', 'Lab 1'),
                ClassSlot('SUBJ2', 'Subject 2', 'SECB', 'Friday', '11:00', '12:30', 'Lab 2'),
            ]
        }
        
        combinations = self.engine.generate_combinations(['SUBJ1', 'SUBJ2'], complex_data)
        
        # Should have 3 * 2 = 6 combinations
        assert len(combinations) == 6
        
        # Each combination should have exactly 2 classes (one from each subject)
        for combination in combinations:
            assert len(combination.classes) == 2
            subjects = combination.get_subjects()
            assert subjects == {'SUBJ1', 'SUBJ2'}
    
    def test_combination_engine_performance_with_many_subjects(self):
        """Test that the engine can handle a reasonable number of subjects efficiently."""
        # Create data with multiple subjects and sections
        many_subjects_data = {}
        for i in range(5):  # 5 subjects
            subject_code = f'SUBJ{i:03d}'
            many_subjects_data[subject_code] = []
            
            for j in range(3):  # 3 sections each
                section = f'SEC{j}'
                many_subjects_data[subject_code].append(
                    ClassSlot(subject_code, f'Subject {i}', section, 'Monday', '09:00', '10:30', f'Room {i}{j}')
                )
        
        selected_subjects = list(many_subjects_data.keys())
        
        # Calculate expected combinations: 3^5 = 243
        expected_total = self.engine.calculate_total_combinations(selected_subjects, many_subjects_data)
        assert expected_total == 243
        
        # Generate combinations (this tests performance)
        combinations = self.engine.generate_combinations(selected_subjects, many_subjects_data)
        assert len(combinations) == 243
        
        # Verify each combination has the right number of classes
        for combination in combinations:
            assert len(combination.classes) == 5  # One class per subject
            assert len(combination.get_subjects()) == 5  # All subjects represented