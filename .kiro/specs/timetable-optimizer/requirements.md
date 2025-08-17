# Requirements Document

## Introduction

The Timetable Optimizer is a deterministic solver system that helps students create optimal class schedules based on their subject requirements and personal preferences. Unlike AI-based predictors, this system uses algorithmic constraint satisfaction and optimization techniques to find the best possible timetable combinations from available class slots. The system parses unstructured timetable data, generates all valid combinations, detects scheduling conflicts, and ranks solutions based on user-defined convenience criteria.

## Requirements

### Requirement 1

**User Story:** As a student, I want to input raw timetable text data so that the system can understand and structure all available class information.

#### Acceptance Criteria

1. WHEN a user provides unstructured timetable text THEN the system SHALL parse the text using regular expressions to extract class information
2. WHEN parsing class data THEN the system SHALL convert each class slot into structured JSON format containing subject_code, subject_name, section, day, start_time, end_time, and venue
3. WHEN parsing is complete THEN the system SHALL group class slots by subject_code and section
4. IF parsing encounters malformed data THEN the system SHALL log errors and continue processing valid entries
5. WHEN parsing is successful THEN the system SHALL store the structured data for use by the optimization engine

### Requirement 2

**User Story:** As a student, I want to select the subjects I need to take so that the system can generate all possible timetable combinations.

#### Acceptance Criteria

1. WHEN a user selects required subjects THEN the system SHALL identify all available sections for each chosen subject
2. WHEN generating combinations THEN the system SHALL calculate the total number of possible timetable combinations using combinatorial mathematics
3. WHEN creating combinations THEN the system SHALL generate every possible timetable by selecting one section from each required subject
4. IF a subject has no available sections THEN the system SHALL notify the user and request alternative subject selection
5. WHEN combination generation is complete THEN the system SHALL proceed to clash detection for each generated timetable

### Requirement 3

**User Story:** As a student, I want the system to detect scheduling conflicts so that I only see valid, clash-free timetables.

#### Acceptance Criteria

1. WHEN evaluating a timetable combination THEN the system SHALL check for time overlaps between all class slots
2. WHEN detecting clashes THEN the system SHALL identify conflicts where classes occur on the same day with overlapping time periods
3. WHEN a clash is detected THEN the system SHALL mark the timetable as invalid and exclude it from results
4. WHEN checking time overlaps THEN the system SHALL account for exact start and end times to determine conflicts
5. WHEN clash detection is complete THEN the system SHALL maintain only valid, conflict-free timetables for scoring

### Requirement 4

**User Story:** As a student, I want timetables ranked by convenience so that I can choose the most suitable schedule for my preferences.

#### Acceptance Criteria

1. WHEN scoring valid timetables THEN the system SHALL start with a base convenience score of 100 points
2. WHEN a timetable contains 8 AM classes THEN the system SHALL subtract 25 points for each early morning class
3. WHEN a timetable spans fewer days THEN the system SHALL add 50 points for 3-day schedules and 20 points for 4-day schedules
4. WHEN calculating gaps between classes THEN the system SHALL subtract 5 points for each hour of gap on the same day
5. WHEN classes end after 6 PM THEN the system SHALL subtract 10 points for each late evening class
6. WHEN scoring is complete THEN the system SHALL sort all valid timetables by convenience score in descending order

### Requirement 5

**User Story:** As a student, I want to see the top-ranked timetable options so that I can make an informed decision about my class schedule.

#### Acceptance Criteria

1. WHEN displaying results THEN the system SHALL present the top 3-5 highest-scoring timetables
2. WHEN showing timetable options THEN the system SHALL display the convenience score for each option
3. WHEN presenting schedules THEN the system SHALL show class details including subject, section, day, time, and venue
4. WHEN displaying timetables THEN the system SHALL highlight the scoring factors that contributed to each timetable's rank
5. IF no valid timetables exist THEN the system SHALL inform the user and suggest alternative subject combinations

### Requirement 6

**User Story:** As a student, I want to customize scoring preferences so that the system can optimize timetables according to my personal priorities.

#### Acceptance Criteria

1. WHEN configuring preferences THEN the system SHALL allow users to adjust penalty weights for early morning classes
2. WHEN setting preferences THEN the system SHALL enable users to modify rewards for fewer-day schedules
3. WHEN customizing scoring THEN the system SHALL permit users to change gap penalties and late evening penalties
4. WHEN preferences are updated THEN the system SHALL recalculate scores for all valid timetables using new weights
5. WHEN custom scoring is applied THEN the system SHALL re-rank and display updated results based on personalized preferences