"""
Excel parser for timetable data.

This module handles parsing Excel files containing timetable information
and converts them to the format expected by the timetable optimizer.
"""

import pandas as pd
import re
from typing import List, Dict, Optional
from datetime import datetime
from ..models.class_slot import ClassSlot


class ExcelTimetableParser:
    """Parser for Excel timetable files."""
    
    def __init__(self):
        """Initialize the Excel parser."""
        self.logger = None
    
    def parse_excel_file(self, file_path: str) -> str:
        """
        Parse an Excel file and convert it to timetable text format.
        
        Args:
            file_path: Path to the Excel file
            
        Returns:
            str: Timetable text in the format expected by TimetableParser
            
        Raises:
            ValueError: If the file cannot be parsed or has invalid format
        """
        try:
            # Read the Excel file
            df = pd.read_excel(file_path)
            
            # Find the header row (contains 'CODE', 'SUBJECT', etc.)
            header_row = None
            for idx, row in df.iterrows():
                if any('CODE' in str(cell) for cell in row.values if pd.notna(cell)):
                    header_row = idx
                    break
            
            if header_row is None:
                raise ValueError("Could not find header row with 'CODE' column")
            
            # Set the header row as column names
            df.columns = df.iloc[header_row].values
            df = df.iloc[header_row + 1:].reset_index(drop=True)
            
            # Clean up column names
            df.columns = [str(col).strip() if pd.notna(col) else f'col_{i}' 
                         for i, col in enumerate(df.columns)]
            
            # Find relevant columns
            code_col = self._find_column(df, ['CODE', 'COURSE CODE', 'SUBJECT CODE'])
            subject_col = self._find_column(df, ['SUBJECT', 'COURSE NAME', 'SUBJECT NAME'])
            section_col = self._find_column(df, ['SECTION', 'SEC', 'CLASS'])
            day_col = self._find_column(df, ['DAY', 'DAYS'])
            start_col = self._find_column(df, ['CLASS BEGIN', 'START TIME', 'BEGIN', 'START'])
            end_col = self._find_column(df, ['CLASS END', 'END TIME', 'END'])
            venue_col = self._find_column(df, ['VENUE', 'ROOM', 'LOCATION'])
            
            if not all([code_col, subject_col, section_col, day_col, start_col, end_col]):
                raise ValueError("Could not find all required columns in Excel file")
            
            # Parse the data
            timetable_lines = []
            current_code = None
            current_subject = None
            current_section = None
            
            for _, row in df.iterrows():
                # Skip empty rows
                if pd.isna(row[code_col]) and pd.isna(row[section_col]) and pd.isna(row[day_col]):
                    continue
                
                # Update current values if they exist in this row
                if pd.notna(row[code_col]) and str(row[code_col]).strip():
                    current_code = str(row[code_col]).strip()
                
                if pd.notna(row[subject_col]) and str(row[subject_col]).strip():
                    current_subject = str(row[subject_col]).strip()
                
                if pd.notna(row[section_col]) and str(row[section_col]).strip():
                    current_section = str(row[section_col]).strip()
                
                # Skip if we don't have essential information
                if not all([current_code, current_subject, current_section]):
                    continue
                
                # Skip if no day/time information
                if pd.isna(row[day_col]) or pd.isna(row[start_col]) or pd.isna(row[end_col]):
                    continue
                
                # Parse day, start time, and end time
                day = self._parse_day(str(row[day_col]))
                start_time = self._parse_time(str(row[start_col]))
                end_time = self._parse_time(str(row[end_col]))
                
                if not all([day, start_time, end_time]):
                    continue
                
                # Get venue (optional)
                venue = str(row[venue_col]).strip() if pd.notna(row[venue_col]) else "TBA"
                
                # Create timetable line - clean up subject name to remove extra spaces
                clean_subject = ' '.join(current_subject.split())
                line = f"{current_code} {clean_subject} {current_section} {day} {start_time}-{end_time} {venue}"
                timetable_lines.append(line)
            
            if not timetable_lines:
                raise ValueError("No valid timetable data found in Excel file")
            
            return '\n'.join(timetable_lines)
            
        except Exception as e:
            raise ValueError(f"Error parsing Excel file: {str(e)}")
    
    def _find_column(self, df: pd.DataFrame, possible_names: List[str]) -> Optional[str]:
        """Find a column by checking multiple possible names."""
        for col in df.columns:
            col_upper = str(col).upper().strip()
            for name in possible_names:
                if name.upper() in col_upper:
                    return col
        return None
    
    def _parse_day(self, day_str: str) -> Optional[str]:
        """Parse day string and return standardized day name."""
        day_str = day_str.strip().lower()
        
        day_mapping = {
            'monday': 'Monday', 'mon': 'Monday', 'm': 'Monday',
            'tuesday': 'Tuesday', 'tue': 'Tuesday', 'tues': 'Tuesday', 't': 'Tuesday',
            'wednesday': 'Wednesday', 'wed': 'Wednesday', 'w': 'Wednesday',
            'thursday': 'Thursday', 'thu': 'Thursday', 'thur': 'Thursday', 'th': 'Thursday',
            'friday': 'Friday', 'fri': 'Friday', 'f': 'Friday',
            'saturday': 'Saturday', 'sat': 'Saturday', 's': 'Saturday',
            'sunday': 'Sunday', 'sun': 'Sunday'
        }
        
        return day_mapping.get(day_str)
    
    def _parse_time(self, time_str: str) -> Optional[str]:
        """Parse time string and return standardized 24-hour format."""
        time_str = str(time_str).strip().upper()
        
        # Handle various time formats
        patterns = [
            r'(\d{1,2}):(\d{2})\s*(AM|PM)',  # 10:00 AM, 2:30 PM
            r'(\d{1,2})\s*(AM|PM)',          # 10 AM, 2 PM
            r'(\d{1,2}):(\d{2})',            # 14:30, 09:15
            r'(\d{3,4})',                    # 1000, 1430
        ]
        
        for pattern in patterns:
            match = re.search(pattern, time_str)
            if match:
                if len(match.groups()) == 3:  # AM/PM format
                    hour = int(match.group(1))
                    minute = int(match.group(2))
                    period = match.group(3)
                    
                    if period == 'PM' and hour != 12:
                        hour += 12
                    elif period == 'AM' and hour == 12:
                        hour = 0
                        
                elif len(match.groups()) == 2 and match.group(2) in ['AM', 'PM']:  # Hour only with AM/PM
                    hour = int(match.group(1))
                    minute = 0
                    period = match.group(2)
                    
                    if period == 'PM' and hour != 12:
                        hour += 12
                    elif period == 'AM' and hour == 12:
                        hour = 0
                        
                elif len(match.groups()) == 2:  # 24-hour format with colon
                    hour = int(match.group(1))
                    minute = int(match.group(2))
                    
                else:  # 4-digit format like 1430
                    time_num = match.group(1)
                    if len(time_num) == 3:
                        time_num = '0' + time_num
                    hour = int(time_num[:2])
                    minute = int(time_num[2:])
                
                # Validate time
                if 0 <= hour <= 23 and 0 <= minute <= 59:
                    return f"{hour:02d}:{minute:02d}"
        
        return None
    
    def get_available_subjects_from_excel(self, file_path: str) -> Dict[str, List[str]]:
        """
        Extract available subjects and sections from Excel file.
        
        Args:
            file_path: Path to the Excel file
            
        Returns:
            Dict[str, List[str]]: Dictionary mapping subject codes to available sections
        """
        try:
            timetable_text = self.parse_excel_file(file_path)
            
            # Parse the timetable text to extract subjects and sections
            subjects = {}
            for line in timetable_text.split('\n'):
                if line.strip():
                    parts = line.strip().split()
                    if len(parts) >= 4:
                        subject_code = parts[0]
                        # Find the section - it's the part before the day
                        # Look for day names to identify where section ends
                        days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
                        section = None
                        
                        for i, part in enumerate(parts):
                            if part in days:
                                # Section is the part just before the day
                                if i > 0:
                                    section = parts[i-1]
                                break
                        
                        if section and subject_code:
                            if subject_code not in subjects:
                                subjects[subject_code] = []
                            if section not in subjects[subject_code]:
                                subjects[subject_code].append(section)
            
            return subjects
            
        except Exception as e:
            raise ValueError(f"Error extracting subjects from Excel file: {str(e)}")