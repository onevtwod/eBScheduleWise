"""
Utility functions for the timetable optimizer.
"""

from .time_utils import (
    parse_time_string,
    time_to_datetime,
    parse_time_to_datetime,
    calculate_time_difference_minutes,
    times_overlap,
    is_early_morning_time,
    is_late_evening_time,
    format_time_range,
    calculate_gap_hours,
    validate_time_range,
    normalize_time_string,
    get_time_period,
    sort_times
)

from .validation_utils import (
    validate_subject_code,
    validate_section_code,
    validate_day_name,
    validate_time_format,
    validate_venue,
    validate_class_slot_data,
    validate_timetable_data,
    validate_subject_selection,
    validate_scoring_preferences,
    sanitize_string,
    normalize_day_name,
    validate_input_file_content
)

from .logging_utils import (
    TimetableOptimizerLogger,
    ErrorReporter,
    get_logger,
    setup_logging,
    log_function_call,
    log_performance_metric
)

__all__ = [
    # Time utilities
    'parse_time_string',
    'time_to_datetime',
    'parse_time_to_datetime',
    'calculate_time_difference_minutes',
    'times_overlap',
    'is_early_morning_time',
    'is_late_evening_time',
    'format_time_range',
    'calculate_gap_hours',
    'validate_time_range',
    'normalize_time_string',
    'get_time_period',
    'sort_times',
    
    # Validation utilities
    'validate_subject_code',
    'validate_section_code',
    'validate_day_name',
    'validate_time_format',
    'validate_venue',
    'validate_class_slot_data',
    'validate_timetable_data',
    'validate_subject_selection',
    'validate_scoring_preferences',
    'sanitize_string',
    'normalize_day_name',
    'validate_input_file_content',
    
    # Logging utilities
    'TimetableOptimizerLogger',
    'ErrorReporter',
    'get_logger',
    'setup_logging',
    'log_function_call',
    'log_performance_metric'
]