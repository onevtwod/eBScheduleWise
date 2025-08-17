"""
Data validation utilities for the timetable optimizer.
"""

import re
from typing import Any, Dict, List, Optional, Union
from datetime import datetime


def validate_subject_code(subject_code: str) -> bool:
    """
    Validate a subject code format.
    
    Expected format: Letters followed by numbers (e.g., "LMPU3192", "CS101")
    
    Args:
        subject_code (str): Subject code to validate
        
    Returns:
        bool: True if valid, False otherwise
    """
    if not isinstance(subject_code, str):
        return False
    
    # Allow letters followed by numbers, with optional spaces/hyphens
    pattern = r'^[A-Z]{2,6}\s*-?\s*\d{3,4}$'
    return bool(re.match(pattern, subject_code.upper().strip()))


def validate_section_code(section: str) -> bool:
    """
    Validate a section code format.
    
    Expected format: Letters and/or numbers (e.g., "FCI1", "A", "01")
    
    Args:
        section (str): Section code to validate
        
    Returns:
        bool: True if valid, False otherwise
    """
    if not isinstance(section, str):
        return False
    
    section = section.strip()
    if not section:
        return False
    
    # Allow alphanumeric characters, typically 1-5 characters
    # Must be uppercase after normalization
    pattern = r'^[A-Z0-9]{1,5}$'
    return bool(re.match(pattern, section.upper())) and len(section) <= 5


def validate_day_name(day: str) -> bool:
    """
    Validate a day name.
    
    Args:
        day (str): Day name to validate
        
    Returns:
        bool: True if valid, False otherwise
    """
    if not isinstance(day, str):
        return False
    
    valid_days = {
        'monday', 'tuesday', 'wednesday', 'thursday', 'friday', 
        'saturday', 'sunday',
        'mon', 'tue', 'wed', 'thu', 'fri', 'sat', 'sun',
        'm', 't', 'w', 'th', 'f', 's', 'su'
    }
    
    return day.lower().strip() in valid_days


def validate_time_format(time_str: str) -> bool:
    """
    Validate time string format.
    
    Args:
        time_str (str): Time string to validate
        
    Returns:
        bool: True if valid HH:MM format, False otherwise
    """
    if not isinstance(time_str, str):
        return False
    
    # Strict HH:MM format (two digits for both hour and minute)
    pattern = r'^([01][0-9]|2[0-3]):([0-5][0-9])$'
    return bool(re.match(pattern, time_str.strip()))


def validate_venue(venue: str) -> bool:
    """
    Validate a venue string.
    
    Args:
        venue (str): Venue string to validate
        
    Returns:
        bool: True if valid, False otherwise
    """
    if not isinstance(venue, str):
        return False
    
    # Venue should be non-empty and reasonable length
    venue = venue.strip()
    return 1 <= len(venue) <= 100


def validate_class_slot_data(data: Dict[str, Any]) -> Dict[str, List[str]]:
    """
    Validate class slot data dictionary.
    
    Args:
        data (dict): Dictionary containing class slot data
        
    Returns:
        dict: Dictionary with 'valid' (bool) and 'errors' (list) keys
    """
    errors = []
    required_fields = ['subject_code', 'subject_name', 'section', 'day', 'start_time', 'end_time', 'venue']
    
    # Check for required fields
    for field in required_fields:
        if field not in data:
            errors.append(f"Missing required field: {field}")
        elif data[field] is None:
            errors.append(f"Field '{field}' cannot be None")
        elif not isinstance(data[field], str):
            errors.append(f"Field '{field}' must be a string")
        elif not data[field].strip():
            errors.append(f"Field '{field}' cannot be empty")
    
    if errors:
        return {'valid': False, 'errors': errors}
    
    # Validate specific field formats
    if not validate_subject_code(data['subject_code']):
        errors.append(f"Invalid subject code format: '{data['subject_code']}'")
    
    if not validate_section_code(data['section']):
        errors.append(f"Invalid section code format: '{data['section']}'")
    
    if not validate_day_name(data['day']):
        errors.append(f"Invalid day name: '{data['day']}'")
    
    if not validate_time_format(data['start_time']):
        errors.append(f"Invalid start time format: '{data['start_time']}'")
    
    if not validate_time_format(data['end_time']):
        errors.append(f"Invalid end time format: '{data['end_time']}'")
    
    if not validate_venue(data['venue']):
        errors.append(f"Invalid venue: '{data['venue']}'")
    
    # Validate time range logic
    if validate_time_format(data['start_time']) and validate_time_format(data['end_time']):
        try:
            from .time_utils import validate_time_range
            if not validate_time_range(data['start_time'], data['end_time']):
                errors.append(f"Invalid time range: {data['start_time']} to {data['end_time']}")
        except Exception as e:
            errors.append(f"Error validating time range: {str(e)}")
    
    return {'valid': len(errors) == 0, 'errors': errors}


def validate_timetable_data(timetable_data: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Validate a list of class slot data dictionaries.
    
    Args:
        timetable_data (list): List of class slot data dictionaries
        
    Returns:
        dict: Validation results with statistics
    """
    if not isinstance(timetable_data, list):
        return {
            'valid': False,
            'errors': ['Timetable data must be a list'],
            'valid_entries': 0,
            'invalid_entries': 0,
            'total_entries': 0
        }
    
    if not timetable_data:
        return {
            'valid': False,
            'errors': ['Timetable data cannot be empty'],
            'valid_entries': 0,
            'invalid_entries': 0,
            'total_entries': 0
        }
    
    valid_entries = 0
    invalid_entries = 0
    all_errors = []
    
    for i, entry in enumerate(timetable_data):
        if not isinstance(entry, dict):
            all_errors.append(f"Entry {i}: Must be a dictionary")
            invalid_entries += 1
            continue
        
        validation_result = validate_class_slot_data(entry)
        if validation_result['valid']:
            valid_entries += 1
        else:
            invalid_entries += 1
            for error in validation_result['errors']:
                all_errors.append(f"Entry {i}: {error}")
    
    return {
        'valid': invalid_entries == 0,
        'errors': all_errors,
        'valid_entries': valid_entries,
        'invalid_entries': invalid_entries,
        'total_entries': len(timetable_data)
    }


def validate_subject_selection(selected_subjects: List[str], available_subjects: List[str]) -> Dict[str, Any]:
    """
    Validate subject selection against available subjects.
    
    Args:
        selected_subjects (list): List of selected subject codes
        available_subjects (list): List of available subject codes
        
    Returns:
        dict: Validation results
    """
    errors = []
    
    if not isinstance(selected_subjects, list):
        return {
            'valid': False,
            'errors': ['Selected subjects must be a list'],
            'missing_subjects': [],
            'invalid_subjects': []
        }
    
    if not selected_subjects:
        return {
            'valid': False,
            'errors': ['Must select at least one subject'],
            'missing_subjects': [],
            'invalid_subjects': []
        }
    
    if not isinstance(available_subjects, list):
        return {
            'valid': False,
            'errors': ['Available subjects must be a list'],
            'missing_subjects': [],
            'invalid_subjects': []
        }
    
    missing_subjects = []
    invalid_subjects = []
    
    for subject in selected_subjects:
        if not isinstance(subject, str):
            invalid_subjects.append(subject)
            errors.append(f"Subject must be a string: {subject}")
        elif not validate_subject_code(subject):
            invalid_subjects.append(subject)
            errors.append(f"Invalid subject code format: {subject}")
        elif subject not in available_subjects:
            missing_subjects.append(subject)
            errors.append(f"Subject not available: {subject}")
    
    return {
        'valid': len(errors) == 0,
        'errors': errors,
        'missing_subjects': missing_subjects,
        'invalid_subjects': invalid_subjects
    }


def validate_scoring_preferences(preferences: Dict[str, Any]) -> Dict[str, Any]:
    """
    Validate scoring preferences dictionary.
    
    Args:
        preferences (dict): Scoring preferences to validate
        
    Returns:
        dict: Validation results
    """
    errors = []
    
    if not isinstance(preferences, dict):
        return {
            'valid': False,
            'errors': ['Preferences must be a dictionary']
        }
    
    # Define expected fields and their constraints
    expected_fields = {
        'base_score': {'type': int, 'min': 0, 'max': 1000},
        'early_morning_penalty': {'type': int, 'min': 0, 'max': 200},
        'three_day_bonus': {'type': int, 'min': 0, 'max': 500},
        'four_day_bonus': {'type': int, 'min': 0, 'max': 300},
        'gap_penalty_per_hour': {'type': int, 'min': 0, 'max': 50},
        'late_evening_penalty': {'type': int, 'min': 0, 'max': 100}
    }
    
    # Check each field
    for field, constraints in expected_fields.items():
        if field in preferences:
            value = preferences[field]
            
            # Check type
            if not isinstance(value, constraints['type']):
                errors.append(f"Field '{field}' must be of type {constraints['type'].__name__}")
                continue
            
            # Check range
            if value < constraints['min'] or value > constraints['max']:
                errors.append(f"Field '{field}' must be between {constraints['min']} and {constraints['max']}")
    
    # Check for unknown fields
    for field in preferences:
        if field not in expected_fields:
            errors.append(f"Unknown preference field: '{field}'")
    
    return {
        'valid': len(errors) == 0,
        'errors': errors
    }


def sanitize_string(input_str: str, max_length: int = 100) -> str:
    """
    Sanitize a string by removing unwanted characters and limiting length.
    
    Args:
        input_str (str): String to sanitize
        max_length (int): Maximum allowed length
        
    Returns:
        str: Sanitized string
    """
    if not isinstance(input_str, str):
        return ""
    
    # Remove leading/trailing whitespace
    sanitized = input_str.strip()
    
    # Remove control characters but keep basic punctuation
    sanitized = re.sub(r'[\x00-\x1f\x7f-\x9f]', '', sanitized)
    
    # Limit length
    if len(sanitized) > max_length:
        sanitized = sanitized[:max_length].strip()
    
    return sanitized


def normalize_day_name(day: str) -> str:
    """
    Normalize day name to standard format.
    
    Args:
        day (str): Day name to normalize
        
    Returns:
        str: Normalized day name (e.g., "Monday")
        
    Raises:
        ValueError: If day name is invalid
    """
    if not validate_day_name(day):
        raise ValueError(f"Invalid day name: '{day}'")
    
    day_mapping = {
        'monday': 'Monday', 'mon': 'Monday', 'm': 'Monday',
        'tuesday': 'Tuesday', 'tue': 'Tuesday', 't': 'Tuesday',
        'wednesday': 'Wednesday', 'wed': 'Wednesday', 'w': 'Wednesday',
        'thursday': 'Thursday', 'thu': 'Thursday', 'th': 'Thursday',
        'friday': 'Friday', 'fri': 'Friday', 'f': 'Friday',
        'saturday': 'Saturday', 'sat': 'Saturday', 's': 'Saturday',
        'sunday': 'Sunday', 'sun': 'Sunday', 'su': 'Sunday'
    }
    
    return day_mapping[day.lower().strip()]


def validate_input_file_content(content: str) -> Dict[str, Any]:
    """
    Validate the content of an input file.
    
    Args:
        content (str): File content to validate
        
    Returns:
        dict: Validation results
    """
    errors = []
    warnings = []
    
    if not isinstance(content, str):
        return {
            'valid': False,
            'errors': ['Content must be a string'],
            'warnings': [],
            'line_count': 0,
            'non_empty_lines': 0
        }
    
    lines = content.split('\n')
    non_empty_lines = [line for line in lines if line.strip()]
    
    # Check for minimum content
    if not content.strip():
        errors.append('Content cannot be empty')
    elif len(non_empty_lines) < 1:
        errors.append('File must contain at least one non-empty line')
    
    # Check for reasonable file size
    if len(content) > 1_000_000:  # 1MB limit
        warnings.append('File is very large and may take time to process')
    
    # Check for common encoding issues
    try:
        content.encode('utf-8')
    except UnicodeEncodeError:
        errors.append('File contains invalid characters')
    
    return {
        'valid': len(errors) == 0,
        'errors': errors,
        'warnings': warnings,
        'line_count': len(lines),
        'non_empty_lines': len(non_empty_lines)
    }