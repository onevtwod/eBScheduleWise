# Timetable Optimizer

A deterministic solver system that helps students create optimal class schedules based on their subject requirements and personal preferences.

## Project Structure

```
timetable_optimizer/
├── __init__.py
├── models/
│   ├── __init__.py
│   ├── class_slot.py      # ClassSlot data model
│   ├── timetable.py       # Timetable data model
│   └── preferences.py     # ScoringPreferences and OptimizationResult models
├── parsers/
│   └── __init__.py
├── engines/
│   └── __init__.py
├── utils/
│   └── __init__.py
└── optimizer.py          # Main orchestrator (to be implemented)

tests/
├── __init__.py
├── test_class_slot.py     # Tests for ClassSlot
├── test_timetable.py      # Tests for Timetable
└── test_preferences.py    # Tests for preferences models
```

## Installation

```bash
pip install -r requirements.txt
```

## Running Tests

```bash
python -m pytest tests/ -v
```

## Core Data Models

- **ClassSlot**: Represents individual class sessions with time conversion utilities
- **Timetable**: Represents complete schedules with day grouping and analysis methods
- **ScoringPreferences**: Configuration for timetable scoring preferences
- **OptimizationResult**: Results container with statistics and analysis methods