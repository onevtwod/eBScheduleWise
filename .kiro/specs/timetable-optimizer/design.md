# Design Document

## Overview

The Timetable Optimizer is designed as a modular Python application that follows a clear separation of concerns. The system consists of four main components: a data parser that converts unstructured text to structured JSON, a combination generator that creates all possible timetables, a constraint solver that eliminates invalid schedules, and a scoring engine that ranks valid options. The architecture emphasizes deterministic algorithms, efficient data structures, and extensible scoring mechanisms.

## Architecture

The system follows a pipeline architecture with the following flow:

```
Raw Text Input → Parser → Structured Data → Combination Generator → 
Constraint Solver → Scoring Engine → Ranked Results
```

### Core Components

1. **TimetableParser**: Handles text parsing and data structuring
2. **CombinationEngine**: Generates all possible timetable combinations
3. **ConstraintSolver**: Validates timetables and detects conflicts
4. **ScoringEngine**: Calculates convenience scores and ranks results
5. **TimetableOptimizer**: Main orchestrator that coordinates all components

## Components and Interfaces

### TimetableParser

**Purpose**: Convert unstructured timetable text into structured JSON format

**Key Methods**:
- `parse_timetable_text(text: str) -> Dict[str, List[ClassSlot]]`
- `extract_class_info(line: str) -> Optional[ClassSlot]`
- `validate_class_data(class_slot: ClassSlot) -> bool`

**Data Structure**:
```python
@dataclass
class ClassSlot:
    subject_code: str
    subject_name: str
    section: str
    day: str
    start_time: str  # Format: "HH:MM"
    end_time: str    # Format: "HH:MM"
    venue: str
```

**Parsing Strategy**:
- Use regular expressions to identify patterns in timetable text
- Extract subject codes (e.g., "LMPU3192"), section identifiers (e.g., "FCI1")
- Parse day names and time ranges
- Handle various text formats and inconsistencies
- Group parsed slots by subject and section

### CombinationEngine

**Purpose**: Generate all possible timetable combinations from selected subjects

**Key Methods**:
- `generate_combinations(selected_subjects: List[str], available_data: Dict) -> List[Timetable]`
- `get_subject_sections(subject_code: str) -> List[str]`
- `calculate_total_combinations(subjects: List[str]) -> int`

**Algorithm**:
- Use itertools.product() for efficient combination generation
- Create cartesian product of all section options for selected subjects
- Generate Timetable objects containing all class slots for each combination

### ConstraintSolver

**Purpose**: Validate timetables and eliminate scheduling conflicts

**Key Methods**:
- `validate_timetable(timetable: Timetable) -> bool`
- `detect_time_clash(slot1: ClassSlot, slot2: ClassSlot) -> bool`
- `filter_valid_timetables(timetables: List[Timetable]) -> List[Timetable]`

**Clash Detection Algorithm**:
- Compare all pairs of classes within each timetable
- Check if classes occur on the same day
- Convert time strings to datetime objects for accurate comparison
- Detect overlaps using interval intersection logic
- Mark timetables with any clash as invalid

### ScoringEngine

**Purpose**: Calculate convenience scores and rank valid timetables

**Key Methods**:
- `calculate_score(timetable: Timetable, preferences: ScoringPreferences) -> int`
- `apply_early_morning_penalty(timetable: Timetable) -> int`
- `calculate_day_span_bonus(timetable: Timetable) -> int`
- `calculate_gap_penalty(timetable: Timetable) -> int`
- `apply_late_evening_penalty(timetable: Timetable) -> int`

**Scoring Algorithm**:
```python
@dataclass
class ScoringPreferences:
    base_score: int = 100
    early_morning_penalty: int = 25  # Per 8 AM class
    three_day_bonus: int = 50
    four_day_bonus: int = 20
    gap_penalty_per_hour: int = 5
    late_evening_penalty: int = 10   # Per class ending after 6 PM
```

**Scoring Process**:
1. Start with base score (100 points)
2. Apply penalties for 8 AM classes
3. Add bonuses for fewer-day schedules
4. Subtract penalties for gaps between classes
5. Apply penalties for late evening classes
6. Return final convenience score

## Data Models

### Core Data Structures

```python
@dataclass
class ClassSlot:
    subject_code: str
    subject_name: str
    section: str
    day: str
    start_time: str
    end_time: str
    venue: str
    
    def get_start_datetime(self) -> datetime:
        """Convert start_time to datetime for comparison"""
        
    def get_end_datetime(self) -> datetime:
        """Convert end_time to datetime for comparison"""

@dataclass
class Timetable:
    classes: List[ClassSlot]
    score: Optional[int] = None
    
    def get_days_used(self) -> Set[str]:
        """Return set of days with classes"""
        
    def get_classes_by_day(self) -> Dict[str, List[ClassSlot]]:
        """Group classes by day for gap calculation"""

@dataclass
class OptimizationResult:
    valid_timetables: List[Timetable]
    total_combinations: int
    invalid_combinations: int
    top_recommendations: List[Timetable]
```

### File Structure

```
timetable_optimizer/
├── __init__.py
├── models/
│   ├── __init__.py
│   ├── class_slot.py
│   ├── timetable.py
│   └── preferences.py
├── parsers/
│   ├── __init__.py
│   └── timetable_parser.py
├── engines/
│   ├── __init__.py
│   ├── combination_engine.py
│   ├── constraint_solver.py
│   └── scoring_engine.py
├── optimizer.py
└── utils/
    ├── __init__.py
    └── time_utils.py
```

## Error Handling

### Parsing Errors
- Log malformed lines but continue processing
- Provide detailed error messages for debugging
- Validate required fields before creating ClassSlot objects
- Handle encoding issues in input text files

### Constraint Violations
- Gracefully handle edge cases in time comparison
- Provide clear feedback when no valid timetables exist
- Suggest alternative subject combinations when conflicts arise

### Input Validation
- Validate subject codes against available data
- Check for minimum/maximum subject selection limits
- Ensure scoring preferences are within reasonable ranges

## Testing Strategy

### Unit Tests
- **TimetableParser**: Test regex patterns, data extraction, edge cases
- **CombinationEngine**: Verify combination generation logic, count accuracy
- **ConstraintSolver**: Test clash detection with various time scenarios
- **ScoringEngine**: Validate scoring calculations with known inputs

### Integration Tests
- **End-to-End Pipeline**: Test complete flow from raw text to ranked results
- **Data Consistency**: Ensure parsed data maintains integrity through pipeline
- **Performance Tests**: Verify reasonable execution time with large datasets

### Test Data
- Create sample timetable text files with various formats
- Include edge cases: overlapping times, same-day classes, unusual schedules
- Test with different subject combinations and preference settings

### Validation Approach
- Compare algorithm results with manually calculated expected outcomes
- Test with real university timetable data
- Verify scoring logic produces intuitive rankings