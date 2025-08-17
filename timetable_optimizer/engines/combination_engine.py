"""
Combination engine for generating all possible timetable combinations.
"""

import itertools
from typing import List, Dict, Set
from ..models.class_slot import ClassSlot
from ..models.timetable import Timetable


class CombinationEngine:
    """
    Engine for generating all possible timetable combinations from available class slots.
    
    This class takes structured timetable data and generates every possible combination
    of class sections for selected subjects, creating complete timetables for evaluation.
    """
    
    def __init__(self):
        """Initialize the combination engine."""
        pass
    
    def get_subject_sections(self, subject_code: str, available_data: Dict[str, List[ClassSlot]]) -> List[str]:
        """
        Extract all available sections for a given subject.
        
        Args:
            subject_code (str): The subject code to find sections for
            available_data (Dict[str, List[ClassSlot]]): Dictionary mapping subject codes to class slots
            
        Returns:
            List[str]: List of available section identifiers for the subject
            
        Raises:
            ValueError: If subject_code is not found in available_data
        """
        if subject_code not in available_data:
            raise ValueError(f"Subject code '{subject_code}' not found in available data")
        
        # Extract unique sections for this subject
        sections = set()
        for class_slot in available_data[subject_code]:
            sections.add(class_slot.section)
        
        return sorted(list(sections))
    
    def calculate_total_combinations(self, selected_subjects: List[str], available_data: Dict[str, List[ClassSlot]]) -> int:
        """
        Calculate the total number of possible timetable combinations.
        
        Args:
            selected_subjects (List[str]): List of subject codes to include
            available_data (Dict[str, List[ClassSlot]]): Dictionary mapping subject codes to class slots
            
        Returns:
            int: Total number of possible combinations
            
        Raises:
            ValueError: If any selected subject is not found in available data
        """
        if not selected_subjects:
            return 0
        
        total_combinations = 1
        for subject_code in selected_subjects:
            sections = self.get_subject_sections(subject_code, available_data)
            total_combinations *= len(sections)
        
        return total_combinations
    
    def generate_combinations(self, selected_subjects: List[str], available_data: Dict[str, List[ClassSlot]]) -> List[Timetable]:
        """
        Generate all possible timetable combinations from selected subjects.
        
        This method creates every possible timetable by selecting one section from each
        required subject using itertools.product for efficient combination generation.
        
        Args:
            selected_subjects (List[str]): List of subject codes to include in combinations
            available_data (Dict[str, List[ClassSlot]]): Dictionary mapping subject codes to class slots
            
        Returns:
            List[Timetable]: List of all possible timetable combinations
            
        Raises:
            ValueError: If any selected subject is not found in available data
        """
        if not selected_subjects:
            return []
        
        # Get all sections for each subject
        subject_sections = []
        for subject_code in selected_subjects:
            sections = self.get_subject_sections(subject_code, available_data)
            if not sections:
                raise ValueError(f"No sections found for subject '{subject_code}'")
            subject_sections.append(sections)
        
        # Generate all combinations using itertools.product
        combinations = []
        for section_combination in itertools.product(*subject_sections):
            # Create a timetable for this combination
            timetable_classes = []
            
            for i, subject_code in enumerate(selected_subjects):
                selected_section = section_combination[i]
                
                # Find all class slots for this subject and section
                subject_classes = [
                    class_slot for class_slot in available_data[subject_code]
                    if class_slot.section == selected_section
                ]
                
                timetable_classes.extend(subject_classes)
            
            # Create timetable object
            timetable = Timetable(classes=timetable_classes)
            combinations.append(timetable)
        
        return combinations
    
    def _group_classes_by_subject_and_section(self, class_slots: List[ClassSlot]) -> Dict[str, Dict[str, List[ClassSlot]]]:
        """
        Helper method to group class slots by subject code and section.
        
        Args:
            class_slots (List[ClassSlot]): List of class slots to group
            
        Returns:
            Dict[str, Dict[str, List[ClassSlot]]]: Nested dictionary with structure:
                {subject_code: {section: [class_slots]}}
        """
        grouped = {}
        
        for class_slot in class_slots:
            subject_code = class_slot.subject_code
            section = class_slot.section
            
            if subject_code not in grouped:
                grouped[subject_code] = {}
            
            if section not in grouped[subject_code]:
                grouped[subject_code][section] = []
            
            grouped[subject_code][section].append(class_slot)
        
        return grouped