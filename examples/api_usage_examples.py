#!/usr/bin/env python3
"""
Example demonstrating programmatic API usage of the Timetable Optimizer.

This script shows how to use the TimetableOptimizer class directly in Python
code for various optimization scenarios and advanced features.
"""

import sys
from pathlib import Path

# Add parent directory to path to import timetable_optimizer
sys.path.insert(0, str(Path(__file__).parent.parent))

from timetable_optimizer.optimizer import TimetableOptimizer
from timetable_optimizer.models.preferences import ScoringPreferences


def load_sample_data():
    """Load sample timetable data."""
    sample_file = Path("sample_data/sample_timetable.txt")
    if sample_file.exists():
        return sample_file.read_text().strip()
    
    # Fallback sample data if file doesn't exist
    return """
LMPU3192 Physics Lab FCI1 Monday 08:00-10:00 LabA
LMPU3192 Physics Lab FCI1 Wednesday 14:00-16:00 LabA
LMPU3192 Physics Lab FCI2 Tuesday 10:00-12:00 LabB
LMPU3192 Physics Lab FCI2 Thursday 16:00-18:00 LabB
MATH2001 Calculus A01 Monday 10:00-12:00 Room101
MATH2001 Calculus A01 Wednesday 10:00-12:00 Room101
MATH2001 Calculus A02 Tuesday 14:00-16:00 Room102
MATH2001 Calculus A02 Thursday 14:00-16:00 Room102
CS101 Programming SEC1 Monday 14:00-16:00 LabC
CS101 Programming SEC1 Friday 10:00-12:00 LabC
CS101 Programming SEC2 Tuesday 08:00-10:00 LabD
CS101 Programming SEC2 Thursday 10:00-12:00 LabD
ENGL101 English A01 Monday 16:00-18:00 Room201
ENGL101 English A01 Wednesday 16:00-18:00 Room201
ENGL101 English B01 Tuesday 12:00-14:00 Room202
ENGL101 English B01 Thursday 12:00-14:00 Room202
    """.strip()


def example_basic_optimization():
    """Example 1: Basic optimization with default preferences."""
    print("=== EXAMPLE 1: Basic Optimization ===")
    
    # Initialize optimizer with default preferences
    optimizer = TimetableOptimizer()
    
    # Load timetable data
    timetable_text = load_sample_data()
    
    # Select subjects to optimize
    selected_subjects = ['LMPU3192', 'MATH2001', 'CS101']
    
    # Run optimization
    result = optimizer.optimize_timetable(
        timetable_text,
        selected_subjects,
        top_n=3
    )
    
    # Display results
    print(f"Total combinations: {result.total_combinations}")
    print(f"Valid timetables: {len(result.valid_timetables)}")
    print(f"Success rate: {result.get_success_rate():.1f}%")
    
    if result.top_recommendations:
        best = result.top_recommendations[0]
        print(f"Best score: {best.score}")
        print(f"Best schedule uses {len(best.get_days_used())} days")
    
    print()


def example_custom_preferences():
    """Example 2: Optimization with custom preferences."""
    print("=== EXAMPLE 2: Custom Preferences ===")
    
    # Create custom preferences that heavily favor fewer days
    custom_prefs = ScoringPreferences(
        base_score=150,
        early_morning_penalty=10,  # Lower penalty for early classes
        three_day_bonus=100,       # High bonus for 3-day schedules
        four_day_bonus=50,         # Medium bonus for 4-day schedules
        gap_penalty_per_hour=15,   # Higher penalty for gaps
        late_evening_penalty=5     # Lower penalty for late classes
    )
    
    # Initialize optimizer with custom preferences
    optimizer = TimetableOptimizer(custom_prefs)
    
    # Load data and run optimization
    timetable_text = load_sample_data()
    selected_subjects = ['LMPU3192', 'MATH2001', 'CS101', 'ENGL101']
    
    result = optimizer.optimize_timetable(
        timetable_text,
        selected_subjects,
        top_n=2
    )
    
    print(f"With custom preferences:")
    print(f"Best score: {result.get_best_score()}")
    print(f"Average score: {result.get_average_score():.1f}")
    
    # Show detailed analysis of best timetable
    if result.top_recommendations:
        best_timetable = result.top_recommendations[0]
        details = optimizer.get_timetable_details(best_timetable)
        
        print(f"\nBest timetable analysis:")
        print(f"  Total classes: {details['total_classes']}")
        print(f"  Days used: {details['days_used']}")
        print(f"  Total hours: {details['total_hours']:.1f}")
        print(f"  Early morning classes: {details['early_morning_classes']}")
        print(f"  Late evening classes: {details['late_evening_classes']}")
        
        # Show score breakdown
        breakdown = details['score_breakdown']
        print(f"  Score breakdown:")
        print(f"    Base: +{breakdown['base_score']}")
        print(f"    Early penalty: -{breakdown['early_morning_penalty']}")
        print(f"    Day bonus: +{breakdown['day_span_bonus']}")
        print(f"    Gap penalty: -{breakdown['gap_penalty']}")
        print(f"    Late penalty: -{breakdown['late_evening_penalty']}")
        print(f"    Final: {breakdown['final_score']}")
    
    print()


def example_available_subjects():
    """Example 3: Discovering available subjects."""
    print("=== EXAMPLE 3: Available Subjects Discovery ===")
    
    optimizer = TimetableOptimizer()
    timetable_text = load_sample_data()
    
    # Get all available subjects and sections
    available = optimizer.get_available_subjects(timetable_text)
    
    print("Available subjects and sections:")
    for subject, sections in sorted(available.items()):
        print(f"  {subject}: {', '.join(sections)}")
    
    # Get parsing statistics
    stats = optimizer.get_parsing_stats(timetable_text)
    print(f"\nParsing statistics:")
    print(f"  Total lines: {stats['total_lines']}")
    print(f"  Successfully parsed: {stats['parsed_lines']}")
    print(f"  Failed to parse: {stats['failed_lines']}")
    
    print()


def example_preference_updates():
    """Example 4: Dynamic preference updates."""
    print("=== EXAMPLE 4: Dynamic Preference Updates ===")
    
    optimizer = TimetableOptimizer()
    timetable_text = load_sample_data()
    selected_subjects = ['MATH2001', 'CS101']
    
    # Run optimization with default preferences
    print("With default preferences:")
    result1 = optimizer.optimize_timetable(timetable_text, selected_subjects, top_n=1)
    if result1.top_recommendations:
        print(f"  Best score: {result1.top_recommendations[0].score}")
    
    # Update preferences to heavily penalize early classes
    new_prefs = ScoringPreferences(
        early_morning_penalty=100,  # Very high penalty
        late_evening_penalty=5      # Low penalty
    )
    optimizer.update_preferences(new_prefs)
    
    print("After updating preferences (high early morning penalty):")
    result2 = optimizer.optimize_timetable(timetable_text, selected_subjects, top_n=1)
    if result2.top_recommendations:
        print(f"  Best score: {result2.top_recommendations[0].score}")
        
        # Compare schedules
        best1 = result1.top_recommendations[0] if result1.top_recommendations else None
        best2 = result2.top_recommendations[0]
        
        if best1:
            early1 = len(best1.get_early_morning_classes())
            early2 = len(best2.get_early_morning_classes())
            print(f"  Early classes changed from {early1} to {early2}")
    
    print()


def example_error_handling():
    """Example 5: Error handling and validation."""
    print("=== EXAMPLE 5: Error Handling ===")
    
    optimizer = TimetableOptimizer()
    timetable_text = load_sample_data()
    
    # Test with invalid subject
    try:
        result = optimizer.optimize_timetable(
            timetable_text,
            ['INVALID_SUBJECT'],
            top_n=1
        )
    except ValueError as e:
        print(f"Caught expected error for invalid subject: {e}")
    
    # Test with empty subjects list
    try:
        result = optimizer.optimize_timetable(
            timetable_text,
            [],
            top_n=1
        )
    except ValueError as e:
        print(f"Caught expected error for empty subjects: {e}")
    
    # Test with invalid top_n
    try:
        result = optimizer.optimize_timetable(
            timetable_text,
            ['MATH2001'],
            top_n=0
        )
    except ValueError as e:
        print(f"Caught expected error for invalid top_n: {e}")
    
    print("Error handling working correctly!")
    print()


def example_result_analysis():
    """Example 6: Advanced result analysis."""
    print("=== EXAMPLE 6: Advanced Result Analysis ===")
    
    optimizer = TimetableOptimizer()
    timetable_text = load_sample_data()
    selected_subjects = ['LMPU3192', 'MATH2001', 'CS101', 'ENGL101']
    
    result = optimizer.optimize_timetable(
        timetable_text,
        selected_subjects,
        top_n=5
    )
    
    print(f"Analysis of {len(result.valid_timetables)} valid timetables:")
    
    # Analyze score distribution
    scores = [t.score for t in result.valid_timetables]
    if scores:
        print(f"  Score range: {min(scores)} - {max(scores)}")
        print(f"  Average score: {sum(scores) / len(scores):.1f}")
    
    # Analyze day usage patterns
    day_counts = {}
    for timetable in result.valid_timetables:
        days = len(timetable.get_days_used())
        day_counts[days] = day_counts.get(days, 0) + 1
    
    print(f"  Day usage distribution:")
    for days, count in sorted(day_counts.items()):
        percentage = (count / len(result.valid_timetables)) * 100
        print(f"    {days} days: {count} timetables ({percentage:.1f}%)")
    
    # Analyze early morning class patterns
    early_counts = {}
    for timetable in result.valid_timetables:
        early = len(timetable.get_early_morning_classes())
        early_counts[early] = early_counts.get(early, 0) + 1
    
    print(f"  Early morning class distribution:")
    for early, count in sorted(early_counts.items()):
        percentage = (count / len(result.valid_timetables)) * 100
        print(f"    {early} early classes: {count} timetables ({percentage:.1f}%)")
    
    print()


def main():
    """Run all API usage examples."""
    print("Timetable Optimizer API Usage Examples")
    print("=" * 60)
    
    try:
        example_basic_optimization()
        example_custom_preferences()
        example_available_subjects()
        example_preference_updates()
        example_error_handling()
        example_result_analysis()
        
        print("=" * 60)
        print("ALL EXAMPLES COMPLETED SUCCESSFULLY")
        print("=" * 60)
        
    except Exception as e:
        print(f"Error running examples: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()