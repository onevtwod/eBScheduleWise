"""
TimetableParser for converting unstructured timetable text into structured data.
"""

import re
import logging
from typing import Dict, List, Optional, Set
from ..models.class_slot import ClassSlot


class TimetableParser:
    """
    Parser for converting raw timetable text into structured ClassSlot objects.
    
    Handles various text formats and extracts class information using regex patterns.
    """
    
    def __init__(self):
        """Initialize the parser with regex patterns for text extraction."""
        # Pattern for subject codes (e.g., LMPU3192, CS101, MATH2001, ASTRO1001)
        self.subject_code_pattern = r'\b[A-Z]{2,6}\d{3,4}\b'
        
        # Pattern for section identifiers (e.g., FCI1, A01, SEC1, L01, LAB1)
        self.section_pattern = r'\b(?:[A-Z]{1,3}\d{1,2}|LAB\d+)\b'
        
        # Pattern for days (Monday, Tuesday, etc. or Mon, Tue, etc.)
        self.day_pattern = r'\b(Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday|Mon|Tue|Wed|Thu|Fri|Sat|Sun)\b'
        
        # Pattern for time ranges (e.g., 08:00-10:00, 2:30PM-4:00PM, 14:30-16:00)
        self.time_pattern = r'(\d{1,2}):(\d{2})(?:\s*(AM|PM))?\s*-\s*(\d{1,2}):(\d{2})(?:\s*(AM|PM))?'
        
        # Pattern for venue/location (e.g., Room 101, Lab A, Building B-201, Observatory)
        self.venue_pattern = r'(?:Room\s+\d+|Lab\s+[A-Z0-9]+|Building\s+[A-Z0-9\-]+|\b[A-Z]\d+\b|Observatory|[A-Z][a-z]+)'
        
        # Common day abbreviations mapping
        self.day_mapping = {
            'Mon': 'Monday',
            'Tue': 'Tuesday', 
            'Wed': 'Wednesday',
            'Thu': 'Thursday',
            'Fri': 'Friday',
            'Sat': 'Saturday',
            'Sun': 'Sunday'
        }
        
        # Set up logging
        self.logger = logging.getLogger(__name__)
    
    def parse_timetable_text(self, text: str) -> Dict[str, List[ClassSlot]]:
        """
        Parse unstructured timetable text and convert to structured data.
        
        Args:
            text (str): Raw timetable text containing class information
            
        Returns:
            Dict[str, List[ClassSlot]]: Dictionary with subject codes as keys
                                      and lists of ClassSlot objects as values
        """
        if not text or not text.strip():
            self.logger.warning("Empty or whitespace-only text provided for parsing")
            return {}
        
        lines = text.strip().split('\n')
        parsed_data = {}
        
        for line_num, line in enumerate(lines, 1):
            line = line.strip()
            if not line:
                continue
                
            try:
                class_slot = self.extract_class_info(line)
                if class_slot and self.validate_class_data(class_slot):
                    subject_code = class_slot.subject_code
                    if subject_code not in parsed_data:
                        parsed_data[subject_code] = []
                    parsed_data[subject_code].append(class_slot)
                elif line:  # Only log if line is not empty
                    self.logger.warning(f"Failed to parse line {line_num}: '{line}'")
            except Exception as e:
                self.logger.error(f"Error parsing line {line_num}: '{line}' - {str(e)}")
                continue
        
        self.logger.info(f"Successfully parsed {sum(len(slots) for slots in parsed_data.values())} class slots from {len(parsed_data)} subjects")
        return parsed_data
    
    def extract_class_info(self, line: str) -> Optional[ClassSlot]:
        """
        Extract class information from a single line of text.
        
        Args:
            line (str): Single line containing class information
            
        Returns:
            Optional[ClassSlot]: ClassSlot object if parsing successful, None otherwise
        """
        if not line or not line.strip():
            return None
        
        line = line.strip()
        
        # Extract subject code
        subject_code_match = re.search(self.subject_code_pattern, line)
        if not subject_code_match:
            return None
        subject_code = subject_code_match.group()
        
        # Extract day
        day_match = re.search(self.day_pattern, line, re.IGNORECASE)
        if not day_match:
            return None
        day = day_match.group()
        # Normalize day name
        day = self.day_mapping.get(day, day)
        if day not in ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']:
            day = day.capitalize()
        
        # Extract time range
        time_match = re.search(self.time_pattern, line, re.IGNORECASE)
        if not time_match:
            return None
        
        start_hour, start_min, start_period, end_hour, end_min, end_period = time_match.groups()
        
        # Convert to 24-hour format
        start_time = self._convert_to_24hour(start_hour, start_min, start_period)
        end_time = self._convert_to_24hour(end_hour, end_min, end_period)
        
        if not start_time or not end_time:
            return None
        
        # Extract section - look for section pattern that comes after subject code but before day
        # Create a substring from after subject code to before day
        subject_end = subject_code_match.end()
        day_start = day_match.start()
        
        if day_start <= subject_end:
            return None
            
        middle_part = line[subject_end:day_start].strip()
        
        # Look for section in the middle part
        section_match = re.search(self.section_pattern, middle_part)
        if not section_match:
            return None
        section = section_match.group()
        
        # Extract venue (look after time pattern)
        time_end = time_match.end()
        venue_part = line[time_end:].strip()
        venue_match = re.search(self.venue_pattern, venue_part, re.IGNORECASE)
        venue = venue_match.group().strip() if venue_match else "TBA"
        
        # Extract subject name (everything between subject code and section)
        subject_name_part = middle_part[:section_match.start()].strip()
        subject_name = subject_name_part if subject_name_part else subject_code
        
        return ClassSlot(
            subject_code=subject_code,
            subject_name=subject_name,
            section=section,
            day=day,
            start_time=start_time,
            end_time=end_time,
            venue=venue
        )
    
    def _convert_to_24hour(self, hour: str, minute: str, period: Optional[str]) -> Optional[str]:
        """
        Convert time to 24-hour format.
        
        Args:
            hour (str): Hour component
            minute (str): Minute component  
            period (Optional[str]): AM/PM indicator
            
        Returns:
            Optional[str]: Time in HH:MM format, None if invalid
        """
        try:
            hour_int = int(hour)
            minute_int = int(minute)
            
            # Validate minute
            if minute_int < 0 or minute_int > 59:
                return None
            
            # Handle AM/PM conversion
            if period:
                period = period.upper()
                if period == 'PM' and hour_int != 12:
                    hour_int += 12
                elif period == 'AM' and hour_int == 12:
                    hour_int = 0
            
            # Validate hour
            if hour_int < 0 or hour_int > 23:
                return None
            
            return f"{hour_int:02d}:{minute_int:02d}"
        except ValueError:
            return None
    
    def validate_class_data(self, class_slot: ClassSlot) -> bool:
        """
        Validate parsed class data for completeness and correctness.
        
        Args:
            class_slot (ClassSlot): ClassSlot object to validate
            
        Returns:
            bool: True if data is valid, False otherwise
        """
        if not class_slot:
            return False
        
        # Check required fields are not empty
        required_fields = [
            class_slot.subject_code,
            class_slot.subject_name, 
            class_slot.section,
            class_slot.day,
            class_slot.start_time,
            class_slot.end_time,
            class_slot.venue
        ]
        
        if not all(field and field.strip() for field in required_fields):
            return False
        
        # Validate day
        valid_days = {'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'}
        if class_slot.day not in valid_days:
            return False
        
        # Validate time format and logical order
        try:
            start_dt = class_slot.get_start_datetime()
            end_dt = class_slot.get_end_datetime()
            
            # Check that end time is after start time
            if end_dt <= start_dt:
                return False
                
        except ValueError:
            return False
        
        return True
    
    def get_parsing_stats(self, text: str) -> Dict[str, int]:
        """
        Get statistics about parsing results.
        
        Args:
            text (str): Raw timetable text
            
        Returns:
            Dict[str, int]: Statistics including total lines, parsed lines, etc.
        """
        if not text or not text.strip():
            return {'total_lines': 0, 'parsed_lines': 0, 'failed_lines': 0}
        
        lines = [line.strip() for line in text.strip().split('\n') if line.strip()]
        total_lines = len(lines)
        parsed_lines = 0
        
        for line in lines:
            class_slot = self.extract_class_info(line)
            if class_slot and self.validate_class_data(class_slot):
                parsed_lines += 1
        
        return {
            'total_lines': total_lines,
            'parsed_lines': parsed_lines,
            'failed_lines': total_lines - parsed_lines
        }