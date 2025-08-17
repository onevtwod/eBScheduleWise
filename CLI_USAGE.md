# Timetable Optimizer CLI Usage Guide

This guide provides comprehensive documentation for using the Timetable Optimizer command-line interface (CLI) and API.

## Table of Contents

1. [Installation](#installation)
2. [CLI Usage](#cli-usage)
3. [API Usage](#api-usage)
4. [Input File Formats](#input-file-formats)
5. [Preferences Configuration](#preferences-configuration)
6. [Examples](#examples)
7. [Troubleshooting](#troubleshooting)

## Installation

Ensure you have Python 3.7+ installed and the timetable_optimizer package is available in your Python path.

```bash
# Make the CLI script executable (Unix/Linux/macOS)
chmod +x cli.py

# Or run with Python directly
python cli.py --help
```

## CLI Usage

### Basic Syntax

```bash
python cli.py -f <timetable_file> [OPTIONS]
```

### Required Arguments

- `-f, --file`: Path to the timetable text file containing class information

### Optional Arguments

- `-s, --subjects`: Comma-separated list of subject codes to optimize (e.g., "MATH101,PHYS101,CHEM101")
- `-p, --preferences`: Path to JSON file containing custom scoring preferences
- `-n, --top-n`: Number of top recommendations to show (default: 5)
- `-o, --output`: Output file path to save results
- `--format`: Output format for saved results (json or txt, default: json)
- `--list-subjects`: List available subjects and sections, then exit
- `--no-details`: Hide detailed schedule information in output
- `-v, --verbose`: Enable verbose logging for debugging

### CLI Examples

#### 1. List Available Subjects

```bash
python cli.py -f sample_data/sample_timetable.txt --list-subjects
```

Output:
```
Available subjects and sections:
----------------------------------------
CS101: SEC1, SEC2
ENGL101: A01, B01
HIST101: E01, E02
LMPU3192: FCI1, FCI2
MATH2001: A01, A02
```

#### 2. Basic Optimization

```bash
python cli.py -f sample_data/sample_timetable.txt -s "LMPU3192,MATH2001,CS101"
```

#### 3. Custom Preferences

```bash
python cli.py -f sample_data/sample_timetable.txt -s "MATH2001,CS101,ENGL101" -p sample_data/early_bird_preferences.json -n 3
```

#### 4. Save Results to File

```bash
# Save as JSON
python cli.py -f sample_data/sample_timetable.txt -s "MATH2001,CS101" -o results.json --format json

# Save as text
python cli.py -f sample_data/sample_timetable.txt -s "MATH2001,CS101" -o results.txt --format txt
```

#### 5. Verbose Output for Debugging

```bash
python cli.py -f sample_data/sample_timetable.txt -s "MATH2001,HIST101" -v
```

## API Usage

### Basic API Example

```python
from timetable_optimizer.optimizer import TimetableOptimizer
from timetable_optimizer.models.preferences import ScoringPreferences

# Initialize optimizer
optimizer = TimetableOptimizer()

# Load timetable text
with open('sample_data/sample_timetable.txt', 'r') as f:
    timetable_text = f.read()

# Run optimization
result = optimizer.optimize_timetable(
    timetable_text,
    selected_subjects=['MATH2001', 'CS101', 'ENGL101'],
    top_n=5
)

# Access results
print(f"Found {len(result.valid_timetables)} valid timetables")
for i, timetable in enumerate(result.top_recommendations):
    print(f"Recommendation {i+1}: Score {timetable.score}")
```

### Advanced API Features

#### Custom Preferences

```python
# Create custom preferences
custom_prefs = ScoringPreferences(
    base_score=150,
    early_morning_penalty=50,
    three_day_bonus=100,
    gap_penalty_per_hour=10
)

# Initialize optimizer with custom preferences
optimizer = TimetableOptimizer(custom_prefs)
```

#### Dynamic Preference Updates

```python
# Update preferences after initialization
new_prefs = ScoringPreferences(early_morning_penalty=100)
optimizer.update_preferences(new_prefs)
```

#### Detailed Timetable Analysis

```python
# Get detailed information about a timetable
best_timetable = result.top_recommendations[0]
details = optimizer.get_timetable_details(best_timetable)

print(f"Total classes: {details['total_classes']}")
print(f"Days used: {details['days_used']}")
print(f"Score breakdown: {details['score_breakdown']}")
```

### Key API Methods

#### TimetableOptimizer Class

- `optimize_timetable(timetable_text, selected_subjects, top_n=5)`: Main optimization method
- `get_available_subjects(timetable_text)`: Get available subjects and sections
- `update_preferences(new_preferences)`: Update scoring preferences
- `get_timetable_details(timetable)`: Get detailed timetable analysis
- `get_parsing_stats(timetable_text)`: Get parsing statistics

#### OptimizationResult Class

- `get_success_rate()`: Calculate percentage of valid timetables
- `get_best_score()`: Get highest score among valid timetables
- `get_average_score()`: Get average score of valid timetables
- `to_dict()`: Convert result to dictionary for JSON serialization

## Input File Formats

### Timetable Text Format

The timetable text file should contain one class per line with the following format:

```
SUBJECT_CODE Subject_Name SECTION DAY START_TIME-END_TIME VENUE
```

Example:
```
MATH2001 Calculus A01 Monday 10:00-12:00 Room101
MATH2001 Calculus A01 Wednesday 10:00-12:00 Room101
PHYS101 Physics B01 Tuesday 14:00-16:00 Lab201
```

### Format Requirements

- **Subject Code**: Alphanumeric identifier (e.g., MATH2001, CS101)
- **Subject Name**: Descriptive name (can contain spaces)
- **Section**: Section identifier (e.g., A01, SEC1, LEC01)
- **Day**: Full day name (Monday, Tuesday, Wednesday, Thursday, Friday)
- **Time**: 24-hour format with hyphen separator (e.g., 10:00-12:00, 14:30-16:30)
- **Venue**: Room or location identifier

### Sample Input Files

The package includes several sample input files:

- `sample_data/sample_timetable.txt`: Basic timetable with multiple subjects
- `sample_data/university_timetable.txt`: Realistic university timetable
- Various test files in `tests/test_data/`

## Preferences Configuration

### JSON Preferences Format

```json
{
  "base_score": 100,
  "early_morning_penalty": 25,
  "three_day_bonus": 50,
  "four_day_bonus": 20,
  "gap_penalty_per_hour": 5,
  "late_evening_penalty": 10
}
```

### Preference Parameters

- **base_score**: Starting score for all timetables (default: 100)
- **early_morning_penalty**: Points deducted per 8 AM class (default: 25)
- **three_day_bonus**: Points added for 3-day schedules (default: 50)
- **four_day_bonus**: Points added for 4-day schedules (default: 20)
- **gap_penalty_per_hour**: Points deducted per hour of gap between classes (default: 5)
- **late_evening_penalty**: Points deducted per class ending after 6 PM (default: 10)

### Sample Preference Files

- `sample_data/sample_preferences.json`: Default preferences
- `sample_data/early_bird_preferences.json`: Favors early morning classes
- `sample_data/night_owl_preferences.json`: Penalizes early morning classes

## Examples

### Running Example Scripts

```bash
# Run CLI usage examples
python examples/basic_cli_usage.py

# Run API usage examples
python examples/api_usage_examples.py
```

### Common Use Cases

#### 1. Find Optimal Schedule for Core Subjects

```bash
python cli.py -f university_timetable.txt -s "COMP1001,MATH1101,PHYS1201,ENG1301" -n 3
```

#### 2. Minimize Early Morning Classes

```bash
python cli.py -f sample_timetable.txt -s "MATH2001,CS101" -p night_owl_preferences.json
```

#### 3. Maximize Compact Schedules

```bash
python cli.py -f sample_timetable.txt -s "LMPU3192,ENGL101,HIST101" -p early_bird_preferences.json
```

#### 4. Export Results for Analysis

```bash
python cli.py -f sample_timetable.txt -s "MATH2001,CS101,ENGL101" -o analysis.json --format json
```

## Troubleshooting

### Common Issues

#### 1. "No valid timetables found"

**Cause**: All possible combinations have scheduling conflicts.

**Solutions**:
- Reduce the number of selected subjects
- Check if subjects have multiple section options
- Verify timetable data for conflicts

#### 2. "Subject not available in timetable data"

**Cause**: Selected subject code doesn't exist in the input file.

**Solutions**:
- Use `--list-subjects` to see available subjects
- Check subject code spelling and case sensitivity
- Verify the timetable file contains the required subjects

#### 3. "Error parsing timetable file"

**Cause**: Input file format doesn't match expected structure.

**Solutions**:
- Check file format against the specification
- Use verbose mode (`-v`) to see parsing details
- Validate time format (HH:MM-HH:MM)
- Ensure day names are spelled correctly

#### 4. "Preferences file not found"

**Cause**: Specified preferences file doesn't exist.

**Solutions**:
- Check file path and spelling
- Use sample preferences files as templates
- Verify JSON format is valid

### Debug Mode

Use the `-v` or `--verbose` flag to enable detailed logging:

```bash
python cli.py -f sample_timetable.txt -s "MATH2001,CS101" -v
```

This will show:
- Parsing progress and statistics
- Combination generation details
- Constraint solving information
- Scoring calculations

### Getting Help

```bash
# Show CLI help
python cli.py --help

# Show version information
python cli.py --version
```

### Performance Considerations

- **Large datasets**: The optimizer can handle hundreds of classes, but performance decreases exponentially with the number of subjects
- **Memory usage**: Each combination is stored in memory during processing
- **Optimization**: Consider reducing `top_n` for faster processing of large datasets

### File Permissions

Ensure the CLI script has execute permissions:

```bash
# Unix/Linux/macOS
chmod +x cli.py

# Windows - run with Python directly
python cli.py
```

## Advanced Usage

### Batch Processing

Process multiple timetable files:

```bash
for file in timetables/*.txt; do
    python cli.py -f "$file" -s "MATH101,PHYS101" -o "results/$(basename "$file" .txt)_results.json"
done
```

### Integration with Other Tools

The CLI outputs JSON format that can be easily integrated with other tools:

```bash
# Pipe results to jq for JSON processing
python cli.py -f sample.txt -s "MATH101,PHYS101" -o - --format json | jq '.top_recommendations[0].score'

# Use in shell scripts
BEST_SCORE=$(python cli.py -f sample.txt -s "MATH101" -o - --format json | jq -r '.top_recommendations[0].score')
echo "Best score: $BEST_SCORE"
```

This completes the comprehensive CLI and API usage documentation for the Timetable Optimizer.