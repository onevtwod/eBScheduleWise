"""
Test data generators for creating various timetable scenarios.
"""

import random
from typing import List, Dict, Tuple


class TimetableDataGenerator:
    """Generator for creating test timetable data."""
    
    def __init__(self, seed: int = 42):
        """Initialize generator with random seed for reproducibility."""
        random.seed(seed)
        
        self.days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday']
        self.time_slots = [
            '08:00-10:00', '10:00-12:00', '12:00-14:00', 
            '14:00-16:00', '16:00-18:00', '18:00-20:00'
        ]
        self.venues = [
            'Room101', 'Room102', 'Room201', 'Room202', 'Lab1', 'Lab2', 
            'LT1', 'LT2', 'Studio1', 'Hall1'
        ]
    
    def generate_basic_timetable(self, num_subjects: int = 3, sections_per_subject: int = 1) -> str:
        """
        Generate a basic timetable with no conflicts.
        
        Args:
            num_subjects: Number of subjects to generate
            sections_per_subject: Number of sections per subject
            
        Returns:
            str: Timetable text
        """
        lines = []
        time_slot_index = 0
        
        for subj_num in range(1, num_subjects + 1):
            subject_code = f'SUBJ{subj_num:03d}'
            subject_name = f'Subject{subj_num}'
            
            for sect_num in range(1, sections_per_subject + 1):
                section = f'SEC{sect_num:02d}'
                
                # Assign unique time slots to avoid conflicts
                day = self.days[time_slot_index % len(self.days)]
                time_slot = self.time_slots[time_slot_index % len(self.time_slots)]
                venue = random.choice(self.venues)
                
                lines.append(f'{subject_code} {subject_name} {section} {day} {time_slot} {venue}')
                time_slot_index += 1
        
        return '\n'.join(lines)
    
    def generate_conflicting_timetable(self, num_subjects: int = 3) -> str:
        """
        Generate a timetable with time conflicts.
        
        Args:
            num_subjects: Number of subjects to generate
            
        Returns:
            str: Timetable text with conflicts
        """
        lines = []
        # All subjects use the same time slot to create conflicts
        conflict_day = 'Monday'
        conflict_time = '10:00-12:00'
        
        for subj_num in range(1, num_subjects + 1):
            subject_code = f'SUBJ{subj_num:03d}'
            subject_name = f'Subject{subj_num}'
            section = 'A01'
            venue = f'Room{subj_num}01'
            
            lines.append(f'{subject_code} {subject_name} {section} {conflict_day} {conflict_time} {venue}')
        
        return '\n'.join(lines)
    
    def generate_multi_section_timetable(self, subjects: List[str], sections_per_subject: int = 3) -> str:
        """
        Generate a timetable with multiple sections per subject.
        
        Args:
            subjects: List of subject codes
            sections_per_subject: Number of sections per subject
            
        Returns:
            str: Timetable text
        """
        lines = []
        time_slot_index = 0
        
        for subject_code in subjects:
            subject_name = subject_code.replace('101', ' Course')
            
            for sect_num in range(1, sections_per_subject + 1):
                section = f'SEC{sect_num:02d}'
                
                # Distribute across different days and times
                day = self.days[time_slot_index % len(self.days)]
                time_slot = self.time_slots[time_slot_index % len(self.time_slots)]
                venue = random.choice(self.venues)
                
                lines.append(f'{subject_code} {subject_name} {section} {day} {time_slot} {venue}')
                time_slot_index += 1
        
        return '\n'.join(lines)
    
    def generate_early_morning_timetable(self, subjects: List[str]) -> str:
        """
        Generate a timetable with early morning classes (8 AM).
        
        Args:
            subjects: List of subject codes
            
        Returns:
            str: Timetable text
        """
        lines = []
        early_time = '08:00-10:00'
        
        for i, subject_code in enumerate(subjects):
            subject_name = subject_code.replace('101', ' Course')
            section = 'A01'
            day = self.days[i % len(self.days)]
            venue = f'Room{i+1}01'
            
            lines.append(f'{subject_code} {subject_name} {section} {day} {early_time} {venue}')
        
        return '\n'.join(lines)
    
    def generate_late_evening_timetable(self, subjects: List[str]) -> str:
        """
        Generate a timetable with late evening classes (after 6 PM).
        
        Args:
            subjects: List of subject codes
            
        Returns:
            str: Timetable text
        """
        lines = []
        late_times = ['18:00-20:00', '19:00-21:00', '20:00-22:00']
        
        for i, subject_code in enumerate(subjects):
            subject_name = subject_code.replace('101', ' Course')
            section = 'A01'
            day = self.days[i % len(self.days)]
            time_slot = late_times[i % len(late_times)]
            venue = f'Room{i+1}01'
            
            lines.append(f'{subject_code} {subject_name} {section} {day} {time_slot} {venue}')
        
        return '\n'.join(lines)
    
    def generate_gapped_timetable(self, subjects: List[str]) -> str:
        """
        Generate a timetable with gaps between classes on the same day.
        
        Args:
            subjects: List of subject codes
            
        Returns:
            str: Timetable text
        """
        lines = []
        # Create gaps by using non-consecutive time slots on the same day
        gap_times = ['08:00-10:00', '14:00-16:00', '18:00-20:00']
        
        for i, subject_code in enumerate(subjects):
            subject_name = subject_code.replace('101', ' Course')
            section = 'A01'
            
            if i < len(gap_times):
                # First few subjects on same day with gaps
                day = 'Monday'
                time_slot = gap_times[i]
            else:
                # Remaining subjects on different days
                day = self.days[(i - len(gap_times) + 1) % len(self.days)]
                time_slot = '10:00-12:00'
            
            venue = f'Room{i+1}01'
            lines.append(f'{subject_code} {subject_name} {section} {day} {time_slot} {venue}')
        
        return '\n'.join(lines)
    
    def generate_day_span_timetable(self, subjects: List[str], target_days: int) -> str:
        """
        Generate a timetable spanning a specific number of days.
        
        Args:
            subjects: List of subject codes
            target_days: Number of days to span
            
        Returns:
            str: Timetable text
        """
        lines = []
        days_to_use = self.days[:target_days]
        
        for i, subject_code in enumerate(subjects):
            subject_name = subject_code.replace('101', ' Course')
            section = 'A01'
            day = days_to_use[i % len(days_to_use)]
            time_slot = self.time_slots[i % len(self.time_slots)]
            venue = f'Room{i+1}01'
            
            lines.append(f'{subject_code} {subject_name} {section} {day} {time_slot} {venue}')
        
        return '\n'.join(lines)
    
    def generate_large_timetable(self, num_subjects: int = 10, sections_per_subject: int = 4) -> str:
        """
        Generate a large timetable for performance testing.
        
        Args:
            num_subjects: Number of subjects
            sections_per_subject: Number of sections per subject
            
        Returns:
            str: Large timetable text
        """
        lines = []
        
        for subj_num in range(1, num_subjects + 1):
            subject_code = f'SUBJ{subj_num:03d}'
            subject_name = f'Subject{subj_num}'
            
            for sect_num in range(1, sections_per_subject + 1):
                section = f'SEC{sect_num:02d}'
                
                # Distribute across all days and time slots
                day_index = (subj_num * sections_per_subject + sect_num) % len(self.days)
                time_index = (subj_num + sect_num) % len(self.time_slots)
                
                day = self.days[day_index]
                time_slot = self.time_slots[time_index]
                venue = f'Room{subj_num}{sect_num}'
                
                lines.append(f'{subject_code} {subject_name} {section} {day} {time_slot} {venue}')
        
        return '\n'.join(lines)
    
    def generate_malformed_timetable(self) -> str:
        """
        Generate malformed timetable data for error testing.
        
        Returns:
            str: Malformed timetable text
        """
        lines = [
            "This is not a valid timetable format",
            "MATH101 Missing time information",
            "PHYS101 Physics B01 Monday InvalidTime Room201",
            "CHEM101 Chemistry C01 InvalidDay 10:00-12:00 Lab1",
            "",  # Empty line
            "   ",  # Whitespace only
            "INCOMPLETE LINE",
            "TOO FEW FIELDS HERE",
        ]
        
        return '\n'.join(lines)
    
    def generate_edge_case_timetable(self) -> str:
        """
        Generate timetable with edge cases (boundary times, unusual formats).
        
        Returns:
            str: Edge case timetable text
        """
        lines = [
            "MATH101 Mathematics A01 Monday 00:00-02:00 Room101",  # Midnight start
            "PHYS101 Physics B01 Tuesday 22:00-23:59 Room201",    # Late end
            "CHEM101 Chemistry C01 Wednesday 12:00-12:15 Lab1",   # Short duration
            "ENG101 English D01 Thursday 08:00-18:00 Room301",    # Long duration
            "HIST101 History E01 Friday 10:00-10:00 Room401",     # Zero duration (edge case)
        ]
        
        return '\n'.join(lines)
    
    def generate_unicode_timetable(self) -> str:
        """
        Generate timetable with unicode characters.
        
        Returns:
            str: Timetable with unicode characters
        """
        lines = [
            "MATH101 Mathématiques A01 Monday 10:00-12:00 Salle101",
            "PHYS101 Física B01 Tuesday 14:00-16:00 Aula201",
            "CHEM101 Química C01 Wednesday 09:00-11:00 Laboratorio1",
            "ENG101 English D01 Thursday 11:00-13:00 Room301",
        ]
        
        return '\n'.join(lines)
    
    def generate_stress_test_data(self, num_subjects: int = 20, sections_per_subject: int = 5) -> str:
        """
        Generate large dataset for stress testing.
        
        Args:
            num_subjects: Number of subjects
            sections_per_subject: Number of sections per subject
            
        Returns:
            str: Large timetable for stress testing
        """
        return self.generate_large_timetable(num_subjects, sections_per_subject)


# Convenience functions for common test scenarios
def create_basic_scenario(subjects: List[str]) -> str:
    """Create basic non-conflicting timetable."""
    generator = TimetableDataGenerator()
    return generator.generate_basic_timetable(len(subjects), 1)


def create_conflict_scenario(subjects: List[str]) -> str:
    """Create timetable with conflicts."""
    generator = TimetableDataGenerator()
    return generator.generate_conflicting_timetable(len(subjects))


def create_multi_section_scenario(subjects: List[str], sections: int = 3) -> str:
    """Create timetable with multiple sections."""
    generator = TimetableDataGenerator()
    return generator.generate_multi_section_timetable(subjects, sections)


def create_performance_scenario(size: str = 'medium') -> str:
    """Create timetable for performance testing."""
    generator = TimetableDataGenerator()
    
    sizes = {
        'small': (5, 2),
        'medium': (10, 3),
        'large': (15, 4),
        'xlarge': (20, 5)
    }
    
    num_subjects, sections = sizes.get(size, sizes['medium'])
    return generator.generate_large_timetable(num_subjects, sections)