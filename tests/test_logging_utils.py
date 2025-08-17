"""
Unit tests for logging utilities.
"""

import pytest
import logging
import tempfile
import os
from unittest.mock import patch, MagicMock
from timetable_optimizer.utils.logging_utils import (
    TimetableOptimizerLogger,
    ErrorReporter,
    get_logger,
    setup_logging,
    log_function_call,
    log_performance_metric
)


class TestTimetableOptimizerLogger:
    """Test TimetableOptimizerLogger class."""
    
    def test_logger_initialization(self):
        """Test logger initialization."""
        logger = TimetableOptimizerLogger("test_logger", logging.DEBUG)
        assert logger.logger.name == "test_logger"
        assert logger.logger.level == logging.DEBUG
    
    def test_default_initialization(self):
        """Test default logger initialization."""
        logger = TimetableOptimizerLogger()
        assert logger.logger.name == "timetable_optimizer"
        assert logger.logger.level == logging.INFO
    
    def test_info_logging(self):
        """Test info level logging."""
        logger = TimetableOptimizerLogger("test_info")
        
        with patch.object(logger.logger, 'log') as mock_log:
            logger.info("Test message", param1="value1", param2="value2")
            mock_log.assert_called_once()
            args, kwargs = mock_log.call_args
            assert args[0] == logging.INFO
            assert "Test message" in args[1]
            assert "param1=value1" in args[1]
            assert "param2=value2" in args[1]
    
    def test_debug_logging(self):
        """Test debug level logging."""
        logger = TimetableOptimizerLogger("test_debug", logging.DEBUG)
        
        with patch.object(logger.logger, 'log') as mock_log:
            logger.debug("Debug message")
            mock_log.assert_called_once_with(logging.DEBUG, "Debug message")
    
    def test_warning_logging(self):
        """Test warning level logging."""
        logger = TimetableOptimizerLogger("test_warning")
        
        with patch.object(logger.logger, 'log') as mock_log:
            logger.warning("Warning message")
            mock_log.assert_called_once_with(logging.WARNING, "Warning message")
    
    def test_error_logging(self):
        """Test error level logging."""
        logger = TimetableOptimizerLogger("test_error")
        
        with patch.object(logger.logger, 'log') as mock_log:
            logger.error("Error message")
            mock_log.assert_called_once_with(logging.ERROR, "Error message")
    
    def test_critical_logging(self):
        """Test critical level logging."""
        logger = TimetableOptimizerLogger("test_critical")
        
        with patch.object(logger.logger, 'log') as mock_log:
            logger.critical("Critical message")
            mock_log.assert_called_once_with(logging.CRITICAL, "Critical message")
    
    def test_log_parsing_start(self):
        """Test log_parsing_start method."""
        logger = TimetableOptimizerLogger("test_parsing")
        
        with patch.object(logger, 'info') as mock_info:
            logger.log_parsing_start(1000)
            mock_info.assert_called_once_with("Starting timetable parsing", input_size=1000)
    
    def test_log_parsing_result(self):
        """Test log_parsing_result method."""
        logger = TimetableOptimizerLogger("test_parsing")
        
        with patch.object(logger, 'info') as mock_info:
            logger.log_parsing_result(50, 10, 2)
            mock_info.assert_called_once_with(
                "Parsing completed",
                total_classes=50,
                subjects_found=10,
                errors=2
            )
    
    def test_log_combination_generation(self):
        """Test log_combination_generation method."""
        logger = TimetableOptimizerLogger("test_combo")
        
        with patch.object(logger, 'info') as mock_info:
            subjects = ["CS101", "MATH201"]
            logger.log_combination_generation(subjects, 24)
            mock_info.assert_called_once_with(
                "Generated timetable combinations",
                subjects=subjects,
                total_combinations=24
            )
    
    def test_log_constraint_solving(self):
        """Test log_constraint_solving method."""
        logger = TimetableOptimizerLogger("test_constraint")
        
        with patch.object(logger, 'info') as mock_info:
            logger.log_constraint_solving(100, 75)
            mock_info.assert_called_once_with(
                "Constraint solving completed",
                total_combinations=100,
                valid_combinations=75,
                invalid_combinations=25
            )
    
    def test_log_scoring_results(self):
        """Test log_scoring_results method."""
        logger = TimetableOptimizerLogger("test_scoring")
        
        with patch.object(logger, 'info') as mock_info:
            logger.log_scoring_results(50, 95)
            mock_info.assert_called_once_with(
                "Scoring completed",
                scored_timetables=50,
                top_score=95
            )
    
    def test_log_optimization_summary(self):
        """Test log_optimization_summary method."""
        logger = TimetableOptimizerLogger("test_summary")
        
        with patch.object(logger, 'info') as mock_info:
            subjects = ["CS101", "MATH201"]
            logger.log_optimization_summary(subjects, 100, 75, 2.5)
            mock_info.assert_called_once_with(
                "Optimization completed",
                subjects=subjects,
                total_combinations=100,
                valid_combinations=75,
                execution_time_seconds=2.5
            )


class TestErrorReporter:
    """Test ErrorReporter class."""
    
    def test_initialization_with_logger(self):
        """Test initialization with custom logger."""
        custom_logger = TimetableOptimizerLogger("custom")
        reporter = ErrorReporter(custom_logger)
        assert reporter.logger == custom_logger
    
    def test_initialization_without_logger(self):
        """Test initialization without logger."""
        reporter = ErrorReporter()
        assert isinstance(reporter.logger, TimetableOptimizerLogger)
    
    def test_add_error(self):
        """Test adding an error."""
        reporter = ErrorReporter()
        
        with patch.object(reporter.logger, 'error') as mock_error:
            reporter.add_error("TEST_ERROR", "Test error message", {"key": "value"})
            
            assert len(reporter.errors) == 1
            error = reporter.errors[0]
            assert error['type'] == "TEST_ERROR"
            assert error['message'] == "Test error message"
            assert error['context'] == {"key": "value"}
            assert 'timestamp' in error
            
            mock_error.assert_called_once()
    
    def test_add_warning(self):
        """Test adding a warning."""
        reporter = ErrorReporter()
        
        with patch.object(reporter.logger, 'warning') as mock_warning:
            reporter.add_warning("TEST_WARNING", "Test warning message")
            
            assert len(reporter.warnings) == 1
            warning = reporter.warnings[0]
            assert warning['type'] == "TEST_WARNING"
            assert warning['message'] == "Test warning message"
            assert warning['context'] == {}
            
            mock_warning.assert_called_once()
    
    def test_report_parsing_error(self):
        """Test reporting parsing error."""
        reporter = ErrorReporter()
        
        with patch.object(reporter, 'add_error') as mock_add_error:
            reporter.report_parsing_error(10, "Invalid line content", "Parse failed")
            
            mock_add_error.assert_called_once()
            args, kwargs = mock_add_error.call_args
            assert args[0] == "PARSING_ERROR"
            assert "line 10" in args[1]
            assert args[2]['line_number'] == 10
    
    def test_report_validation_error(self):
        """Test reporting validation error."""
        reporter = ErrorReporter()
        
        with patch.object(reporter, 'add_error') as mock_add_error:
            reporter.report_validation_error("subject_code", "INVALID", "Bad format")
            
            mock_add_error.assert_called_once()
            args, kwargs = mock_add_error.call_args
            assert args[0] == "VALIDATION_ERROR"
            assert "subject_code" in args[1]
            assert args[2]['field'] == "subject_code"
    
    def test_report_constraint_violation(self):
        """Test reporting constraint violation."""
        reporter = ErrorReporter()
        
        with patch.object(reporter, 'add_warning') as mock_add_warning:
            reporter.report_constraint_violation("TT001", "Time clash detected")
            
            mock_add_warning.assert_called_once()
            args, kwargs = mock_add_warning.call_args
            assert args[0] == "CONSTRAINT_VIOLATION"
            assert "TT001" in args[1]
    
    def test_report_optimization_warning(self):
        """Test reporting optimization warning."""
        reporter = ErrorReporter()
        
        with patch.object(reporter, 'add_warning') as mock_add_warning:
            reporter.report_optimization_warning("Low score detected", {"score": 10})
            
            mock_add_warning.assert_called_once()
            args, kwargs = mock_add_warning.call_args
            assert args[0] == "OPTIMIZATION_WARNING"
            assert args[1] == "Low score detected"
            assert args[2] == {"score": 10}
    
    def test_report_exception(self):
        """Test reporting exception."""
        reporter = ErrorReporter()
        
        try:
            raise ValueError("Test exception")
        except ValueError as e:
            with patch.object(reporter, 'add_error') as mock_add_error:
                reporter.report_exception(e, {"context": "test"})
                
                mock_add_error.assert_called_once()
                args, kwargs = mock_add_error.call_args
                assert args[0] == "EXCEPTION"
                assert "ValueError" in args[1]
                assert args[2]['exception_type'] == "ValueError"
                assert 'traceback' in args[2]
    
    def test_has_errors(self):
        """Test has_errors method."""
        reporter = ErrorReporter()
        assert reporter.has_errors() == False
        
        reporter.add_error("TEST", "Test error")
        assert reporter.has_errors() == True
    
    def test_has_warnings(self):
        """Test has_warnings method."""
        reporter = ErrorReporter()
        assert reporter.has_warnings() == False
        
        reporter.add_warning("TEST", "Test warning")
        assert reporter.has_warnings() == True
    
    def test_get_error_summary(self):
        """Test get_error_summary method."""
        reporter = ErrorReporter()
        
        reporter.add_error("TYPE1", "Error 1")
        reporter.add_error("TYPE1", "Error 2")
        reporter.add_error("TYPE2", "Error 3")
        reporter.add_warning("WARN1", "Warning 1")
        
        summary = reporter.get_error_summary()
        assert summary['total_errors'] == 3
        assert summary['total_warnings'] == 1
        assert summary['error_types']['TYPE1'] == 2
        assert summary['error_types']['TYPE2'] == 1
        assert summary['warning_types']['WARN1'] == 1
        assert summary['has_critical_errors'] == False
    
    def test_get_all_errors(self):
        """Test get_all_errors method."""
        reporter = ErrorReporter()
        
        reporter.add_error("TEST", "Test error")
        errors = reporter.get_all_errors()
        
        assert len(errors) == 1
        assert errors[0]['type'] == "TEST"
        
        # Ensure it returns a copy
        errors.clear()
        assert len(reporter.errors) == 1
    
    def test_get_all_warnings(self):
        """Test get_all_warnings method."""
        reporter = ErrorReporter()
        
        reporter.add_warning("TEST", "Test warning")
        warnings = reporter.get_all_warnings()
        
        assert len(warnings) == 1
        assert warnings[0]['type'] == "TEST"
        
        # Ensure it returns a copy
        warnings.clear()
        assert len(reporter.warnings) == 1
    
    def test_clear_errors(self):
        """Test clear_errors method."""
        reporter = ErrorReporter()
        
        reporter.add_error("TEST", "Test error")
        reporter.add_warning("TEST", "Test warning")
        
        assert len(reporter.errors) == 1
        assert len(reporter.warnings) == 1
        
        reporter.clear_errors()
        
        assert len(reporter.errors) == 0
        assert len(reporter.warnings) == 0
    
    def test_format_error_report_empty(self):
        """Test format_error_report with no errors or warnings."""
        reporter = ErrorReporter()
        report = reporter.format_error_report()
        assert "No errors or warnings" in report
    
    def test_format_error_report_with_errors(self):
        """Test format_error_report with errors and warnings."""
        reporter = ErrorReporter()
        
        reporter.add_error("ERROR1", "First error", {"key": "value"})
        reporter.add_warning("WARN1", "First warning")
        
        report = reporter.format_error_report()
        
        assert "ERRORS (1):" in report
        assert "WARNINGS (1):" in report
        assert "ERROR1" in report
        assert "First error" in report
        assert "WARN1" in report
        assert "First warning" in report


class TestGlobalFunctions:
    """Test global utility functions."""
    
    def test_get_logger(self):
        """Test get_logger function."""
        logger1 = get_logger()
        logger2 = get_logger()
        
        # Should return the same instance
        assert logger1 is logger2
        assert isinstance(logger1, TimetableOptimizerLogger)
    
    def test_setup_logging(self):
        """Test setup_logging function."""
        with patch('timetable_optimizer.utils.logging_utils.TimetableOptimizerLogger') as mock_logger_class:
            mock_logger = MagicMock()
            mock_logger_class.return_value = mock_logger
            
            setup_logging(logging.DEBUG)
            
            mock_logger_class.assert_called_once_with(level=logging.DEBUG)
    
    def test_setup_logging_with_file(self):
        """Test setup_logging with file handler."""
        temp_filename = "test_log_file.log"
        
        try:
            with patch('timetable_optimizer.utils.logging_utils.TimetableOptimizerLogger') as mock_logger_class:
                mock_logger = MagicMock()
                mock_logger.logger = MagicMock()
                mock_logger_class.return_value = mock_logger
                
                setup_logging(logging.INFO, temp_filename)
                
                # Should add file handler
                mock_logger.logger.addHandler.assert_called()
        finally:
            if os.path.exists(temp_filename):
                try:
                    os.unlink(temp_filename)
                except PermissionError:
                    pass  # Ignore permission errors in tests
    
    def test_log_function_call(self):
        """Test log_function_call function."""
        with patch('timetable_optimizer.utils.logging_utils.get_logger') as mock_get_logger:
            mock_logger = MagicMock()
            mock_get_logger.return_value = mock_logger
            
            log_function_call("test_function", {"arg1": "value1"}, "result")
            
            # Should call debug twice (for call and result)
            assert mock_logger.debug.call_count == 2
    
    def test_log_performance_metric(self):
        """Test log_performance_metric function."""
        with patch('timetable_optimizer.utils.logging_utils.get_logger') as mock_get_logger:
            mock_logger = MagicMock()
            mock_get_logger.return_value = mock_logger
            
            log_performance_metric("test_operation", 1.234, extra_metric=100)
            
            mock_logger.info.assert_called_once()
            args, kwargs = mock_logger.info.call_args
            assert "Performance: test_operation" in args[0]
            assert kwargs['duration_seconds'] == 1.234
            assert kwargs['extra_metric'] == 100