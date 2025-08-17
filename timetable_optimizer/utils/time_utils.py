"""
Time conversion and manipulation utilities for the timetable optimizer.
"""

from datetime import datetime, time, timedelta
from typing import Union, Optional, Tuple
import re


def parse_time_string(time_str: str) -> time:
    """
    Parse a time string in HH:MM format to a time object.
    
    Args:
        time_str (str): Time string in "HH:MM" format
        
    Returns:
        time: Parsed time object
        
    Raises:
        ValueError: If time_str format is invalid
    """
    if not isinstance(time_str, str):
        raise ValueError(f"Expected string, got {type(time_str)}")
    
    try:
        return datetime.strptime(time_str, "%H:%M").time()
    except ValueError as e:
        raise ValueError(f"Invalid time format '{time_str}'. Expected HH:MM format.") from e


def time_to_datetime(time_obj: time, base_date: datetime = None) -> datetime:
    """
    Convert a time object to datetime using a base date.
    
    Args:
        time_obj (time): Time object to convert
        base_date (datetime, optional): Base date to use. Defaults to 2024-01-01.
        
    Returns:
        datetime: Combined datetime object
    """
    if base_date is None:
        base_date = datetime(2024, 1, 1)
    
    return datetime.combine(base_date.date(), time_obj)


def parse_time_to_datetime(time_str: str, base_date: datetime = None) -> datetime:
    """
    Parse a time string directly to datetime object.
    
    Args:
        time_str (str): Time string in "HH:MM" format
        base_date (datetime, optional): Base date to use. Defaults to 2024-01-01.
        
    Returns:
        datetime: Parsed datetime object
        
    Raises:
        ValueError: If time_str format is invalid
    """
    time_obj = parse_time_string(time_str)
    return time_to_datetime(time_obj, base_date)


def calculate_time_difference_minutes(start_time: str, end_time: str) -> int:
    """
    Calculate the difference between two time strings in minutes.
    
    Args:
        start_time (str): Start time in "HH:MM" format
        end_time (str): End time in "HH:MM" format
        
    Returns:
        int: Difference in minutes (positive if end_time is after start_time)
        
    Raises:
        ValueError: If either time string format is invalid
    """
    start_dt = parse_time_to_datetime(start_time)
    end_dt = parse_time_to_datetime(end_time)
    
    # Handle case where end time is next day (e.g., 23:00 to 01:00)
    if end_dt < start_dt:
        end_dt += timedelta(days=1)
    
    duration = end_dt - start_dt
    return int(duration.total_seconds() / 60)


def times_overlap(start1: str, end1: str, start2: str, end2: str) -> bool:
    """
    Check if two time intervals overlap.
    
    Args:
        start1 (str): Start time of first interval in "HH:MM" format
        end1 (str): End time of first interval in "HH:MM" format
        start2 (str): Start time of second interval in "HH:MM" format
        end2 (str): End time of second interval in "HH:MM" format
        
    Returns:
        bool: True if intervals overlap, False otherwise
        
    Raises:
        ValueError: If any time string format is invalid
    """
    start1_dt = parse_time_to_datetime(start1)
    end1_dt = parse_time_to_datetime(end1)
    start2_dt = parse_time_to_datetime(start2)
    end2_dt = parse_time_to_datetime(end2)
    
    # Two intervals [a,b] and [c,d] overlap if max(a,c) < min(b,d)
    overlap_start = max(start1_dt, start2_dt)
    overlap_end = min(end1_dt, end2_dt)
    
    return overlap_start < overlap_end


def is_early_morning_time(time_str: str, threshold: str = "08:00") -> bool:
    """
    Check if a time is considered early morning.
    
    Args:
        time_str (str): Time string in "HH:MM" format
        threshold (str): Threshold time for early morning. Defaults to "08:00".
        
    Returns:
        bool: True if time is at or before threshold
        
    Raises:
        ValueError: If time string format is invalid
    """
    time_obj = parse_time_string(time_str)
    threshold_obj = parse_time_string(threshold)
    
    return time_obj <= threshold_obj


def is_late_evening_time(time_str: str, threshold: str = "18:00") -> bool:
    """
    Check if a time is considered late evening.
    
    Args:
        time_str (str): Time string in "HH:MM" format
        threshold (str): Threshold time for late evening. Defaults to "18:00".
        
    Returns:
        bool: True if time is after threshold
        
    Raises:
        ValueError: If time string format is invalid
    """
    time_obj = parse_time_string(time_str)
    threshold_obj = parse_time_string(threshold)
    
    return time_obj > threshold_obj


def format_time_range(start_time: str, end_time: str) -> str:
    """
    Format a time range for display.
    
    Args:
        start_time (str): Start time in "HH:MM" format
        end_time (str): End time in "HH:MM" format
        
    Returns:
        str: Formatted time range (e.g., "09:00-10:30")
        
    Raises:
        ValueError: If either time string format is invalid
    """
    # Validate both times by parsing them
    parse_time_string(start_time)
    parse_time_string(end_time)
    
    return f"{start_time}-{end_time}"


def calculate_gap_hours(end_time1: str, start_time2: str) -> float:
    """
    Calculate the gap in hours between the end of one class and start of another.
    
    Args:
        end_time1 (str): End time of first class in "HH:MM" format
        start_time2 (str): Start time of second class in "HH:MM" format
        
    Returns:
        float: Gap in hours (0 if no gap or negative if overlap)
        
    Raises:
        ValueError: If either time string format is invalid
    """
    end_dt = parse_time_to_datetime(end_time1)
    start_dt = parse_time_to_datetime(start_time2)
    
    # Handle case where start_time2 is next day
    if start_dt < end_dt:
        start_dt += timedelta(days=1)
    
    gap_duration = start_dt - end_dt
    return gap_duration.total_seconds() / 3600


def validate_time_range(start_time: str, end_time: str) -> bool:
    """
    Validate that a time range is logical (start before end).
    
    Args:
        start_time (str): Start time in "HH:MM" format
        end_time (str): End time in "HH:MM" format
        
    Returns:
        bool: True if range is valid, False otherwise
        
    Raises:
        ValueError: If either time string format is invalid
    """
    start_dt = parse_time_to_datetime(start_time)
    end_dt = parse_time_to_datetime(end_time)
    
    # Allow for classes that span midnight
    if end_dt < start_dt:
        end_dt += timedelta(days=1)
    
    return start_dt < end_dt


def normalize_time_string(time_str: str) -> str:
    """
    Normalize a time string to HH:MM format.
    
    Handles various input formats like "9:00", "09:00", "9:0", etc.
    
    Args:
        time_str (str): Time string to normalize
        
    Returns:
        str: Normalized time string in "HH:MM" format
        
    Raises:
        ValueError: If time string cannot be parsed
    """
    # Remove whitespace
    time_str = time_str.strip()
    
    # Try to match various time formats
    patterns = [
        r'^(\d{1,2}):(\d{1,2})$',  # H:M or HH:MM
        r'^(\d{1,2})(\d{2})$',     # HMM or HHMM
        r'^(\d{1,2})$'             # H or HH (assume :00)
    ]
    
    for pattern in patterns:
        match = re.match(pattern, time_str)
        if match:
            if len(match.groups()) == 2:
                hours, minutes = match.groups()
            else:
                hours = match.group(1)
                minutes = "00"
            
            # Convert to integers for validation
            try:
                h = int(hours)
                m = int(minutes)
                
                if 0 <= h <= 23 and 0 <= m <= 59:
                    return f"{h:02d}:{m:02d}"
                else:
                    raise ValueError(f"Invalid time values: {h}:{m}")
            except ValueError:
                continue
    
    raise ValueError(f"Cannot parse time string: '{time_str}'")


def get_time_period(time_str: str) -> str:
    """
    Get the period of day for a given time.
    
    Args:
        time_str (str): Time string in "HH:MM" format
        
    Returns:
        str: Period name ("Early Morning", "Morning", "Afternoon", "Evening", "Night")
        
    Raises:
        ValueError: If time string format is invalid
    """
    time_obj = parse_time_string(time_str)
    hour = time_obj.hour
    
    if 6 <= hour < 9:
        return "Early Morning"
    elif 9 <= hour < 12:
        return "Morning"
    elif 12 <= hour < 17:
        return "Afternoon"
    elif 17 <= hour < 21:
        return "Evening"
    else:
        return "Night"


def sort_times(time_strings: list) -> list:
    """
    Sort a list of time strings chronologically.
    
    Args:
        time_strings (list): List of time strings in "HH:MM" format
        
    Returns:
        list: Sorted list of time strings
        
    Raises:
        ValueError: If any time string format is invalid
    """
    # Validate all time strings first
    time_objects = [(time_str, parse_time_string(time_str)) for time_str in time_strings]
    
    # Sort by time object
    sorted_times = sorted(time_objects, key=lambda x: x[1])
    
    return [time_str for time_str, _ in sorted_times]