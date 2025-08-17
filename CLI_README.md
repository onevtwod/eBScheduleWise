# Timetable Optimizer CLI

A command-line interface for the Timetable Optimizer that helps students find optimal class schedules.

## Quick Start

```bash
# List available subjects
python cli.py -f sample_data/sample_timetable.txt --list-subjects

# Basic optimization
python cli.py -f sample_data/sample_timetable.txt -s "MATH2001,CS101,ENGL101"

# With custom preferences
python cli.py -f sample_data/sample_timetable.txt -s "MATH2001,CS101" -p sample_data/early_bird_preferences.json

# Save results to file
python cli.py -f sample_data/sample_timetable.txt -s "MATH2001,CS101" -o results.json
```

## Features

- **Subject Discovery**: List all available subjects and sections
- **Optimization**: Find optimal timetable combinations based on preferences
- **Custom Preferences**: Use JSON files to customize scoring preferences
- **Multiple Output Formats**: Save results as JSON or readable text
- **Verbose Logging**: Debug mode for troubleshooting
- **Flexible Input**: Support for various timetable text formats

## Installation

1. Ensure Python 3.7+ is installed
2. Make sure the `timetable_optimizer` package is in your Python path
3. Run the CLI script:

```bash
python cli.py --help
```

## Usage Examples

### 1. Discover Available Subjects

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

### 2. Basic Optimization

```bash
python cli.py -f sample_data/sample_timetable.txt -s "LMPU3192,MATH2001,CS101" -n 3
```

### 3. Custom Preferences

```bash
python cli.py -f sample_data/sample_timetable.txt -s "MATH2001,CS101" -p sample_data/night_owl_preferences.json
```

### 4. Save Results

```bash
# JSON format
python cli.py -f sample_data/sample_timetable.txt -s "MATH2001,CS101" -o results.json --format json

# Text format
python cli.py -f sample_data/sample_timetable.txt -s "MATH2001,CS101" -o results.txt --format txt
```

### 5. Verbose Mode

```bash
python cli.py -f sample_data/sample_timetable.txt -s "MATH2001,HIST101" -v
```

## Command Line Options

| Option | Description | Example |
|--------|-------------|---------|
| `-f, --file` | Timetable text file (required) | `-f timetable.txt` |
| `-s, --subjects` | Comma-separated subject codes | `-s "MATH101,PHYS101"` |
| `-p, --preferences` | JSON preferences file | `-p preferences.json` |
| `-n, --top-n` | Number of recommendations (default: 5) | `-n 3` |
| `-o, --output` | Output file path | `-o results.json` |
| `--format` | Output format (json/txt) | `--format txt` |
| `--list-subjects` | List available subjects | `--list-subjects` |
| `--no-details` | Hide detailed schedules | `--no-details` |
| `-v, --verbose` | Enable verbose logging | `-v` |

## Input File Format

Timetable files should contain one class per line:

```
SUBJECT_CODE Subject_Name SECTION DAY START_TIME-END_TIME VENUE
```

Example:
```
MATH2001 Calculus A01 Monday 10:00-12:00 Room101
MATH2001 Calculus A01 Wednesday 10:00-12:00 Room101
PHYS101 Physics B01 Tuesday 14:00-16:00 Lab201
```

## Preferences Configuration

Create JSON files to customize scoring:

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

## Sample Files

The package includes several sample files:

- `sample_data/sample_timetable.txt` - Basic timetable data
- `sample_data/university_timetable.txt` - Realistic university schedule
- `sample_data/sample_preferences.json` - Default preferences
- `sample_data/early_bird_preferences.json` - Favors early classes
- `sample_data/night_owl_preferences.json` - Penalizes early classes

## Example Scripts

Run the included example scripts:

```bash
# CLI usage examples
python examples/basic_cli_usage.py

# API usage examples  
python examples/api_usage_examples.py

# Quick demo
python demo_cli.py
```

## Output Formats

### Console Output

The CLI displays:
- Optimization summary (combinations, success rate, scores)
- Top N recommendations with detailed schedules
- Days used, total hours, and class details

### JSON Output

Structured data including:
- All optimization statistics
- Complete timetable details
- Score breakdowns
- Class information

### Text Output

Human-readable format suitable for:
- Reports and documentation
- Sharing with others
- Printing

## Troubleshooting

### Common Issues

1. **"No valid timetables found"**
   - Reduce number of subjects
   - Check for scheduling conflicts
   - Verify subject availability

2. **"Subject not available"**
   - Use `--list-subjects` to see available options
   - Check spelling and case sensitivity

3. **"Error parsing timetable file"**
   - Verify file format matches specification
   - Use verbose mode (`-v`) for details
   - Check time format (HH:MM-HH:MM)

### Debug Mode

Use `-v` flag for detailed logging:

```bash
python cli.py -f sample.txt -s "MATH101,PHYS101" -v
```

## Performance

- Handles hundreds of classes efficiently
- Performance decreases exponentially with number of subjects
- Consider reducing `top_n` for large datasets
- Use `--no-details` for faster processing

## Integration

The CLI outputs JSON that can be integrated with other tools:

```bash
# Use with jq
python cli.py -f sample.txt -s "MATH101" -o - --format json | jq '.best_score'

# Shell scripting
SCORE=$(python cli.py -f sample.txt -s "MATH101" -o - --format json | jq -r '.best_score')
```

## Help

```bash
python cli.py --help
```

For detailed documentation, see `CLI_USAGE.md`.