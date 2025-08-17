#!/usr/bin/env python3
"""
Example usage of the TimetableOptimizer orchestrator.

This script demonstrates how to use the complete timetable optimization pipeline
from raw text input to ranked timetable recommendations.
"""

from timetable_optimizer.optimizer import TimetableOptimizer
from timetable_optimizer.models.preferences import ScoringPreferences


def main():
    """Demonstrate the TimetableOptimizer with sample data."""
    
    # Sample timetable text data
    sample_timetable_text = """
LMPU3192 Physics Lab FCI1 Monday 08:00-10:00 Lab A
LMPU3192 Physics Lab FCI1 Wednesday 14:00-16:00 Lab A
LMPU3192 Physics Lab FCI2 Tuesday 10:00-12:00 Lab B
LMPU3192 Physics Lab FCI2 Thursday 16:00-18:00 Lab B
MATH2001 Calculus A01 Monday 10:00-12:00 Room 101
MATH2001 Calculus A01 Wednesday 10:00-12:00 Room 101
MATH2001 Calculus A02 Tuesday 14:00-16:00 Room 102
MATH2001 Calculus A02 Thursday 14:00-16:00 Room 102
CS101 Programming SEC1 Monday 14:00-16:00 Lab C
CS101 Programming SEC1 Friday 10:00-12:00 Lab C
CS101 Programming SEC2 Tuesday 08:00-10:00 Lab D
CS101 Programming SEC2 Thursday 10:00-12:00 Lab D
ENGL101 English A01 Monday 16:00-18:00 Room 201
ENGL101 English A01 Wednesday 16:00-18:00 Room 201
ENGL101 English B01 Tuesday 12:00-14:00 Room 202
ENGL101 English B01 Thursday 12:00-14:00 Room 202
    """.strip()
    
    print("=== Timetable Optimizer Demo ===\n")
    
    # Initialize the optimizer
    optimizer = TimetableOptimizer()
    
    # Step 1: Show available subjects
    print("1. Available subjects and sections:")
    available_subjects = optimizer.get_available_subjects(sample_timetable_text)
    for subject, sections in available_subjects.items():
        print(f"   {subject}: {', '.join(sections)}")
    print()
    
    # Step 2: Select subjects for optimization
    selected_subjects = ['LMPU3192', 'MATH2001', 'CS101']
    print(f"2. Selected subjects: {', '.join(selected_subjects)}")
    print()
    
    # Step 3: Run optimization with default preferences
    print("3. Running optimization with default preferences...")
    result = optimizer.optimize_timetable(
        sample_timetable_text,
        selected_subjects,
        top_n=3
    )
    
    print(f"   Total combinations evaluated: {result.total_combinations}")
    print(f"   Valid timetables found: {len(result.valid_timetables)}")
    print(f"   Invalid combinations: {result.invalid_combinations}")
    print(f"   Success rate: {result.get_success_rate():.1f}%")
    print()
    
    # Step 4: Display top recommendations
    print("4. Top recommendations:")
    for i, timetable in enumerate(result.top_recommendations, 1):
        print(f"\n   Recommendation #{i} (Score: {timetable.score})")
        print(f"   Days used: {', '.join(sorted(timetable.get_days_used()))}")
        print(f"   Total hours: {timetable.calculate_total_hours():.1f}")
        
        # Show detailed schedule
        classes_by_day = timetable.get_classes_by_day()
        for day in sorted(classes_by_day.keys()):
            print(f"     {day}:")
            for class_slot in classes_by_day[day]:
                print(f"       {class_slot.start_time}-{class_slot.end_time} "
                      f"{class_slot.subject_code} ({class_slot.section}) - {class_slot.venue}")
    
    print("\n" + "="*50)
    
    # Step 5: Demonstrate custom preferences
    print("\n5. Optimization with custom preferences:")
    custom_preferences = ScoringPreferences(
        base_score=150,
        early_morning_penalty=50,  # Higher penalty for 8 AM classes
        three_day_bonus=100,       # Higher bonus for 3-day schedules
        gap_penalty_per_hour=10    # Higher penalty for gaps
    )
    
    optimizer.update_preferences(custom_preferences)
    
    custom_result = optimizer.optimize_timetable(
        sample_timetable_text,
        selected_subjects,
        top_n=2
    )
    
    print(f"   With custom preferences:")
    print(f"   Best score: {custom_result.get_best_score()}")
    print(f"   Average score: {custom_result.get_average_score():.1f}")
    
    # Show score breakdown for the best timetable
    if custom_result.top_recommendations:
        best_timetable = custom_result.top_recommendations[0]
        details = optimizer.get_timetable_details(best_timetable)
        
        print(f"\n   Score breakdown for best timetable:")
        breakdown = details['score_breakdown']
        print(f"     Base score: +{breakdown['base_score']}")
        print(f"     Early morning penalty: -{breakdown['early_morning_penalty']}")
        print(f"     Day span bonus: +{breakdown['day_span_bonus']}")
        print(f"     Gap penalty: -{breakdown['gap_penalty']}")
        print(f"     Late evening penalty: -{breakdown['late_evening_penalty']}")
        print(f"     Final score: {breakdown['final_score']}")
    
    print("\n" + "="*50)
    
    # Step 6: Show parsing statistics
    print("\n6. Parsing statistics:")
    stats = optimizer.get_parsing_stats(sample_timetable_text)
    print(f"   Total lines: {stats['total_lines']}")
    print(f"   Successfully parsed: {stats['parsed_lines']}")
    print(f"   Failed to parse: {stats['failed_lines']}")
    
    print("\n=== Demo Complete ===")


if __name__ == "__main__":
    main()