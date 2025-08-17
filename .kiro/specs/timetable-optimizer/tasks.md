# Implementation Plan

- [x] 1. Set up project structure and core data models





  - Create directory structure for models, parsers, engines, and utilities
  - Implement ClassSlot dataclass with time conversion methods
  - Implement Timetable dataclass with day grouping utilities
  - Implement ScoringPreferences and OptimizationResult dataclasses
  - Write unit tests for all data model methods
  - _Requirements: 1.2, 2.1, 4.1_

- [x] 2. Implement timetable text parser





  - Create TimetableParser class with regex patterns for text extraction
  - Implement parse_timetable_text method to convert raw text to structured data
  - Implement extract_class_info method to parse individual class lines
  - Add validation logic for parsed class data
  - Write comprehensive unit tests for parsing various text formats
  - _Requirements: 1.1, 1.2, 1.3, 1.4, 1.5_

- [x] 3. Build combination generation engine





  - Create CombinationEngine class for generating timetable combinations
  - Implement generate_combinations method using itertools.product
  - Implement get_subject_sections method to extract available sections
  - Add calculate_total_combinations method for combination counting
  - Write unit tests for combination generation logic
  - _Requirements: 2.1, 2.2, 2.3, 2.4, 2.5_

- [x] 4. Develop constraint solver for clash detection





  - Create ConstraintSolver class for validating timetables
  - Implement detect_time_clash method for comparing class slots
  - Implement validate_timetable method to check entire timetables
  - Add filter_valid_timetables method to process combination lists
  - Write unit tests for various clash scenarios and edge cases
  - _Requirements: 3.1, 3.2, 3.3, 3.4, 3.5_

- [x] 5. Create scoring engine for timetable ranking





  - Create ScoringEngine class with configurable preferences
  - Implement calculate_score method with base scoring logic
  - Implement apply_early_morning_penalty for 8 AM class penalties
  - Implement calculate_day_span_bonus for fewer-day schedule rewards
  - Implement calculate_gap_penalty for same-day class gaps
  - Implement apply_late_evening_penalty for classes ending after 6 PM
  - Write unit tests for all scoring methods with known inputs
  - _Requirements: 4.1, 4.2, 4.3, 4.4, 4.5, 4.6_

- [x] 6. Build main optimizer orchestrator





  - Create TimetableOptimizer class to coordinate all components
  - Implement optimize_timetable method that runs the complete pipeline
  - Add result formatting and top-N selection logic
  - Implement error handling and user feedback mechanisms
  - Write integration tests for the complete optimization flow
  - _Requirements: 5.1, 5.2, 5.3, 5.4, 5.5_

- [x] 7. Add customizable scoring preferences





  - Extend ScoringEngine to accept custom preference weights
  - Implement preference validation and bounds checking
  - Add methods to recalculate scores with updated preferences
  - Create preference management utilities
  - Write tests for custom scoring scenarios
  - _Requirements: 6.1, 6.2, 6.3, 6.4, 6.5_

- [x] 8. Create utility functions and helpers





  - Implement time conversion utilities in time_utils module
  - Add datetime parsing and comparison helper functions
  - Create data validation utilities for input checking
  - Implement logging and error reporting utilities
  - Write unit tests for all utility functions
  - _Requirements: 1.4, 3.4, 4.4_

- [x] 9. Build comprehensive test suite










  - Create sample timetable text files for testing
  - Implement end-to-end integration tests with real data
  - Add performance tests for large dataset scenarios
  - Create test cases for edge cases and error conditions
  - Implement test data generators for various scenarios
  - _Requirements: 1.4, 2.4, 3.5, 5.5_

- [x] 10. Add command-line interface and example usage





  - Create CLI script for running the optimizer from command line
  - Implement argument parsing for input files and preferences
  - Add example usage scripts demonstrating the API
  - Create sample input files and expected output examples
  - Write documentation for CLI usage and API methods
  - _Requirements: 1.1, 2.1, 5.1, 6.1_