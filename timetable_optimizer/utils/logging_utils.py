"""
Logging and error reporting utilities for the timetable optimizer.
"""

import logging
import sys
from datetime import datetime
from typing import Any, Dict, List, Optional, Union
from pathlib import Path
import traceback


class TimetableOptimizerLogger:
    """Custom logger for the timetable optimizer with structured logging."""
    
    def __init__(self, name: str = "timetable_optimizer", level: int = logging.INFO):
        """
        Initialize the logger.
        
        Args:
            name (str): Logger name
            level (int): Logging level
        """
        self.logger = logging.getLogger(name)
        self.logger.setLevel(level)
        
        # Prevent duplicate handlers
        if not self.logger.handlers:
            self._setup_handlers()
    
    def _setup_handlers(self):
        """Set up console and file handlers."""
        # Console handler
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.INFO)
        console_formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        console_handler.setFormatter(console_formatter)
        self.logger.addHandler(console_handler)
        
        # File handler (optional, only if logs directory exists)
        try:
            logs_dir = Path("logs")
            if logs_dir.exists() or self._create_logs_directory():
                file_handler = logging.FileHandler(
                    logs_dir / f"timetable_optimizer_{datetime.now().strftime('%Y%m%d')}.log"
                )
                file_handler.setLevel(logging.DEBUG)
                file_formatter = logging.Formatter(
                    '%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s'
                )
                file_handler.setFormatter(file_formatter)
                self.logger.addHandler(file_handler)
        except Exception:
            # If file logging fails, continue with console only
            pass
    
    def _create_logs_directory(self) -> bool:
        """
        Try to create logs directory.
        
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            Path("logs").mkdir(exist_ok=True)
            return True
        except Exception:
            return False
    
    def info(self, message: str, **kwargs):
        """Log info message with optional context."""
        self._log_with_context(logging.INFO, message, **kwargs)
    
    def debug(self, message: str, **kwargs):
        """Log debug message with optional context."""
        self._log_with_context(logging.DEBUG, message, **kwargs)
    
    def warning(self, message: str, **kwargs):
        """Log warning message with optional context."""
        self._log_with_context(logging.WARNING, message, **kwargs)
    
    def error(self, message: str, **kwargs):
        """Log error message with optional context."""
        self._log_with_context(logging.ERROR, message, **kwargs)
    
    def critical(self, message: str, **kwargs):
        """Log critical message with optional context."""
        self._log_with_context(logging.CRITICAL, message, **kwargs)
    
    def _log_with_context(self, level: int, message: str, **kwargs):
        """Log message with additional context."""
        if kwargs:
            context_str = " | ".join([f"{k}={v}" for k, v in kwargs.items()])
            full_message = f"{message} | {context_str}"
        else:
            full_message = message
        
        self.logger.log(level, full_message)
    
    def log_parsing_start(self, input_size: int):
        """Log the start of parsing process."""
        self.info("Starting timetable parsing", input_size=input_size)
    
    def log_parsing_result(self, total_classes: int, subjects_found: int, errors: int):
        """Log parsing results."""
        self.info(
            "Parsing completed",
            total_classes=total_classes,
            subjects_found=subjects_found,
            errors=errors
        )
    
    def log_combination_generation(self, subjects: List[str], total_combinations: int):
        """Log combination generation."""
        self.info(
            "Generated timetable combinations",
            subjects=subjects,
            total_combinations=total_combinations
        )
    
    def log_constraint_solving(self, total_combinations: int, valid_combinations: int):
        """Log constraint solving results."""
        invalid_count = total_combinations - valid_combinations
        self.info(
            "Constraint solving completed",
            total_combinations=total_combinations,
            valid_combinations=valid_combinations,
            invalid_combinations=invalid_count
        )
    
    def log_scoring_results(self, scored_timetables: int, top_score: Optional[int]):
        """Log scoring results."""
        self.info(
            "Scoring completed",
            scored_timetables=scored_timetables,
            top_score=top_score
        )
    
    def log_optimization_summary(self, 
                                subjects: List[str],
                                total_combinations: int,
                                valid_combinations: int,
                                execution_time: float):
        """Log optimization summary."""
        self.info(
            "Optimization completed",
            subjects=subjects,
            total_combinations=total_combinations,
            valid_combinations=valid_combinations,
            execution_time_seconds=round(execution_time, 2)
        )


class ErrorReporter:
    """Error reporting and handling utilities."""
    
    def __init__(self, logger: Optional[TimetableOptimizerLogger] = None):
        """
        Initialize error reporter.
        
        Args:
            logger: Logger instance to use for error reporting
        """
        self.logger = logger or TimetableOptimizerLogger()
        self.errors = []
        self.warnings = []
    
    def add_error(self, error_type: str, message: str, context: Dict[str, Any] = None):
        """
        Add an error to the error list.
        
        Args:
            error_type (str): Type of error (e.g., "PARSING_ERROR", "VALIDATION_ERROR")
            message (str): Error message
            context (dict): Additional context information
        """
        error_entry = {
            'type': error_type,
            'message': message,
            'timestamp': datetime.now().isoformat(),
            'context': context or {}
        }
        self.errors.append(error_entry)
        self.logger.error(f"{error_type}: {message}", **error_entry['context'])
    
    def add_warning(self, warning_type: str, message: str, context: Dict[str, Any] = None):
        """
        Add a warning to the warning list.
        
        Args:
            warning_type (str): Type of warning
            message (str): Warning message
            context (dict): Additional context information
        """
        warning_entry = {
            'type': warning_type,
            'message': message,
            'timestamp': datetime.now().isoformat(),
            'context': context or {}
        }
        self.warnings.append(warning_entry)
        self.logger.warning(f"{warning_type}: {message}", **warning_entry['context'])
    
    def report_parsing_error(self, line_number: int, line_content: str, error_message: str):
        """Report a parsing error."""
        self.add_error(
            "PARSING_ERROR",
            f"Failed to parse line {line_number}: {error_message}",
            {
                'line_number': line_number,
                'line_content': line_content[:100],  # Truncate long lines
                'error_details': error_message
            }
        )
    
    def report_validation_error(self, field: str, value: Any, error_message: str):
        """Report a validation error."""
        self.add_error(
            "VALIDATION_ERROR",
            f"Validation failed for field '{field}': {error_message}",
            {
                'field': field,
                'value': str(value)[:100],  # Truncate long values
                'error_details': error_message
            }
        )
    
    def report_constraint_violation(self, timetable_id: str, clash_details: str):
        """Report a constraint violation."""
        self.add_warning(
            "CONSTRAINT_VIOLATION",
            f"Timetable {timetable_id} has scheduling conflicts: {clash_details}",
            {
                'timetable_id': timetable_id,
                'clash_details': clash_details
            }
        )
    
    def report_optimization_warning(self, message: str, context: Dict[str, Any] = None):
        """Report an optimization warning."""
        self.add_warning("OPTIMIZATION_WARNING", message, context)
    
    def report_exception(self, exception: Exception, context: Dict[str, Any] = None):
        """
        Report an exception with full traceback.
        
        Args:
            exception: The exception that occurred
            context: Additional context information
        """
        error_message = f"{type(exception).__name__}: {str(exception)}"
        traceback_str = traceback.format_exc()
        
        self.add_error(
            "EXCEPTION",
            error_message,
            {
                'exception_type': type(exception).__name__,
                'traceback': traceback_str,
                **(context or {})
            }
        )
    
    def has_errors(self) -> bool:
        """Check if any errors have been reported."""
        return len(self.errors) > 0
    
    def has_warnings(self) -> bool:
        """Check if any warnings have been reported."""
        return len(self.warnings) > 0
    
    def get_error_summary(self) -> Dict[str, Any]:
        """Get a summary of all errors and warnings."""
        error_types = {}
        warning_types = {}
        
        for error in self.errors:
            error_type = error['type']
            error_types[error_type] = error_types.get(error_type, 0) + 1
        
        for warning in self.warnings:
            warning_type = warning['type']
            warning_types[warning_type] = warning_types.get(warning_type, 0) + 1
        
        return {
            'total_errors': len(self.errors),
            'total_warnings': len(self.warnings),
            'error_types': error_types,
            'warning_types': warning_types,
            'has_critical_errors': any(error['type'] == 'EXCEPTION' for error in self.errors)
        }
    
    def get_all_errors(self) -> List[Dict[str, Any]]:
        """Get all error entries."""
        return self.errors.copy()
    
    def get_all_warnings(self) -> List[Dict[str, Any]]:
        """Get all warning entries."""
        return self.warnings.copy()
    
    def clear_errors(self):
        """Clear all errors and warnings."""
        self.errors.clear()
        self.warnings.clear()
    
    def format_error_report(self) -> str:
        """Format a human-readable error report."""
        if not self.has_errors() and not self.has_warnings():
            return "No errors or warnings to report."
        
        lines = []
        
        if self.has_errors():
            lines.append(f"ERRORS ({len(self.errors)}):")
            for i, error in enumerate(self.errors, 1):
                lines.append(f"  {i}. [{error['type']}] {error['message']}")
                if error['context']:
                    for key, value in error['context'].items():
                        if key != 'traceback':  # Skip traceback in summary
                            lines.append(f"     {key}: {value}")
            lines.append("")
        
        if self.has_warnings():
            lines.append(f"WARNINGS ({len(self.warnings)}):")
            for i, warning in enumerate(self.warnings, 1):
                lines.append(f"  {i}. [{warning['type']}] {warning['message']}")
                if warning['context']:
                    for key, value in warning['context'].items():
                        lines.append(f"     {key}: {value}")
        
        return "\n".join(lines)


# Global logger instance
_global_logger = None


def get_logger() -> TimetableOptimizerLogger:
    """Get the global logger instance."""
    global _global_logger
    if _global_logger is None:
        _global_logger = TimetableOptimizerLogger()
    return _global_logger


def setup_logging(level: int = logging.INFO, log_file: Optional[str] = None):
    """
    Set up logging configuration.
    
    Args:
        level: Logging level
        log_file: Optional log file path
    """
    global _global_logger
    _global_logger = TimetableOptimizerLogger(level=level)
    
    if log_file:
        try:
            file_handler = logging.FileHandler(log_file)
            file_handler.setLevel(logging.DEBUG)
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s'
            )
            file_handler.setFormatter(formatter)
            _global_logger.logger.addHandler(file_handler)
        except Exception as e:
            _global_logger.warning(f"Failed to set up file logging: {e}")


def log_function_call(func_name: str, args: Dict[str, Any] = None, result: Any = None):
    """
    Log a function call with its arguments and result.
    
    Args:
        func_name: Name of the function
        args: Function arguments
        result: Function result (optional)
    """
    logger = get_logger()
    
    if args:
        args_str = ", ".join([f"{k}={v}" for k, v in args.items()])
        logger.debug(f"Calling {func_name}({args_str})")
    else:
        logger.debug(f"Calling {func_name}()")
    
    if result is not None:
        logger.debug(f"{func_name} returned: {type(result).__name__}")


def log_performance_metric(operation: str, duration: float, **kwargs):
    """
    Log a performance metric.
    
    Args:
        operation: Name of the operation
        duration: Duration in seconds
        **kwargs: Additional metrics
    """
    logger = get_logger()
    logger.info(
        f"Performance: {operation}",
        duration_seconds=round(duration, 3),
        **kwargs
    )