#!/usr/bin/env python3
"""
Command-line interface for the Timetable Optimizer.

This script provides a command-line interface to run timetable optimization
with various options for input files, preferences, and output formats.
"""

import argparse
import json
import sys
import logging
from pathlib import Path
from typing import List, Dict, Optional

from timetable_optimizer.optimizer import TimetableOptimizer
from timetable_optimizer.models.preferences import ScoringPreferences


def setup_logging(verbose: bool = False):
    """Set up logging configuration."""
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )


def load_timetable_text(file_path: str) -> str:
    """Load timetable text from file."""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read().strip()
    except FileNotFoundError:
        print(f"Error: Timetable file '{file_path}' not found.")
        sys.exit(1)
    except Exception as e:
        print(f"Error reading timetable file: {e}")
        sys.exit(1)


def load_preferences(file_path: str) -> ScoringPreferences:
    """Load scoring preferences from JSON file."""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            prefs_dict = json.load(f)
        return ScoringPreferences.from_dict(prefs_dict)
    except FileNotFoundError:
        print(f"Error: Preferences file '{file_path}' not found.")
        sys.exit(1)
    except json.JSONDecodeError as e:
        print(f"Error parsing preferences JSON: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"Error loading preferences: {e}")
        sys.exit(1)


def parse_subjects(subjects_str: str) -> List[str]:
    """Parse comma-separated subject codes."""
    if not subjects_str:
        return []
    return [s.strip().upper() for s in subjects_str.split(',') if s.strip()]


def save_results(result, output_file: str, format_type: str = 'json'):
    """Save optimization results to file."""
    try:
        with open(output_file, 'w', encoding='utf-8') as f:
            if format_type == 'json':
                json.dump(result.to_dict(), f, indent=2, default=str)
            elif format_type == 'txt':
                f.write(format_results_text(result))
        print(f"Results saved to: {output_file}")
    except Exception as e:
        print(f"Error saving results: {e}")


def format_results_text(result) -> str:
    """Format optimization results as readable text."""
    lines = []
    lines.append("=== TIMETABLE OPTIMIZATION RESULTS ===\n")
    
    lines.append(f"Total combinations evaluated: {result.total_combinations}")
    lines.append(f"Valid timetables found: {len(result.valid_timetables)}")
    lines.append(f"Invalid combinations: {result.invalid_combinations}")
    lines.append(f"Success rate: {result.get_success_rate():.1f}%\n")
    
    if not result.top_recommendations:
        lines.append("No valid timetables found.\n")
        return '\n'.join(lines)
    
    lines.append(f"TOP {len(result.top_recommendations)} RECOMMENDATIONS:\n")
    
    for i, timetable in enumerate(result.top_recommendations, 1):
        lines.append(f"--- Recommendation #{i} (Score: {timetable.score}) ---")
        lines.append(f"Days used: {', '.join(sorted(timetable.get_days_used()))}")
        lines.append(f"Total hours: {timetable.calculate_total_hours():.1f}")
        lines.append(f"Subjects: {', '.join(timetable.get_subjects())}")
        lines.append("")
        
        # Show detailed schedule
        classes_by_day = timetable.get_classes_by_day()
        for day in sorted(classes_by_day.keys()):
            lines.append(f"  {day}:")
            for class_slot in classes_by_day[day]:
                lines.append(f"    {class_slot.start_time}-{class_slot.end_time} "
                           f"{class_slot.subject_code} ({class_slot.section}) - {class_slot.venue}")
        lines.append("")
    
    return '\n'.join(lines)


def print_available_subjects(optimizer: TimetableOptimizer, timetable_text: str):
    """Print available subjects and sections."""
    try:
        available = optimizer.get_available_subjects(timetable_text)
        print("\nAvailable subjects and sections:")
        print("-" * 40)
        for subject, sections in sorted(available.items()):
            print(f"{subject}: {', '.join(sections)}")
        print()
    except Exception as e:
        print(f"Error getting available subjects: {e}")


def print_results_summary(result):
    """Print a summary of optimization results."""
    print("\n=== OPTIMIZATION SUMMARY ===")
    print(f"Total combinations evaluated: {result.total_combinations}")
    print(f"Valid timetables found: {len(result.valid_timetables)}")
    print(f"Invalid combinations: {result.invalid_combinations}")
    print(f"Success rate: {result.get_success_rate():.1f}%")
    
    if result.top_recommendations:
        print(f"Best score: {result.get_best_score()}")
        print(f"Average score: {result.get_average_score():.1f}")
    
    print()


def print_top_recommendations(result, show_details: bool = True):
    """Print top timetable recommendations."""
    if not result.top_recommendations:
        print("No valid timetables found.")
        return
    
    print(f"=== TOP {len(result.top_recommendations)} RECOMMENDATIONS ===")
    
    for i, timetable in enumerate(result.top_recommendations, 1):
        print(f"\n--- Recommendation #{i} (Score: {timetable.score}) ---")
        print(f"Days used: {', '.join(sorted(timetable.get_days_used()))}")
        print(f"Total hours: {timetable.calculate_total_hours():.1f}")
        
        if show_details:
            # Show detailed schedule
            classes_by_day = timetable.get_classes_by_day()
            for day in sorted(classes_by_day.keys()):
                print(f"  {day}:")
                for class_slot in classes_by_day[day]:
                    print(f"    {class_slot.start_time}-{class_slot.end_time} "
                          f"{class_slot.subject_code} ({class_slot.section}) - {class_slot.venue}")


def main():
    """Main CLI function."""
    parser = argparse.ArgumentParser(
        description="Timetable Optimizer - Find optimal class schedules",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s -f timetable.txt -s "MATH101,PHYS101,CHEM101"
  %(prog)s -f timetable.txt -s "MATH101,PHYS101" -p preferences.json -n 3
  %(prog)s -f timetable.txt --list-subjects
  %(prog)s -f timetable.txt -s "MATH101,PHYS101" -o results.json --format json
        """
    )
    
    # Required arguments
    parser.add_argument(
        '-f', '--file',
        required=True,
        help='Path to timetable text file'
    )
    
    # Optional arguments
    parser.add_argument(
        '-s', '--subjects',
        help='Comma-separated list of subject codes (e.g., "MATH101,PHYS101,CHEM101")'
    )
    
    parser.add_argument(
        '-p', '--preferences',
        help='Path to JSON file containing scoring preferences'
    )
    
    parser.add_argument(
        '-n', '--top-n',
        type=int,
        default=5,
        help='Number of top recommendations to show (default: 5)'
    )
    
    parser.add_argument(
        '-o', '--output',
        help='Output file path to save results'
    )
    
    parser.add_argument(
        '--format',
        choices=['json', 'txt'],
        default='json',
        help='Output format for saved results (default: json)'
    )
    
    parser.add_argument(
        '--list-subjects',
        action='store_true',
        help='List available subjects and sections, then exit'
    )
    
    parser.add_argument(
        '--no-details',
        action='store_true',
        help='Hide detailed schedule information in output'
    )
    
    parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='Enable verbose logging'
    )
    
    args = parser.parse_args()
    
    # Set up logging
    setup_logging(args.verbose)
    
    # Load timetable text
    timetable_text = load_timetable_text(args.file)
    
    # Initialize optimizer
    preferences = None
    if args.preferences:
        preferences = load_preferences(args.preferences)
    
    optimizer = TimetableOptimizer(preferences)
    
    # Handle list subjects option
    if args.list_subjects:
        print_available_subjects(optimizer, timetable_text)
        return
    
    # Validate subjects argument
    if not args.subjects:
        print("Error: --subjects argument is required for optimization.")
        print("Use --list-subjects to see available subjects.")
        sys.exit(1)
    
    # Parse subjects
    selected_subjects = parse_subjects(args.subjects)
    if not selected_subjects:
        print("Error: No valid subjects provided.")
        sys.exit(1)
    
    print(f"Selected subjects: {', '.join(selected_subjects)}")
    
    try:
        # Run optimization
        print("Running optimization...")
        result = optimizer.optimize_timetable(
            timetable_text,
            selected_subjects,
            top_n=args.top_n
        )
        
        # Print results
        print_results_summary(result)
        print_top_recommendations(result, show_details=not args.no_details)
        
        # Save results if requested
        if args.output:
            save_results(result, args.output, args.format)
        
    except ValueError as e:
        print(f"Input Error: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"Optimization Error: {e}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()