#!/usr/bin/env python3
"""
Example demonstrating customizable scoring preferences in the Timetable Optimizer.
"""

from timetable_optimizer.models.class_slot import ClassSlot
from timetable_optimizer.models.timetable import Timetable
from timetable_optimizer.models.preferences import ScoringPreferences
from timetable_optimizer.engines.scoring_engine import ScoringEngine


def create_sample_timetables():
    """Create sample timetables for demonstration."""
    
    # Timetable 1: Early morning classes
    early_classes = [
        ClassSlot("MATH101", "Mathematics", "A1", "Monday", "08:00", "10:00", "Room 101"),
        ClassSlot("PHYS201", "Physics", "B1", "Tuesday", "08:00", "10:00", "Room 201"),
        ClassSlot("CHEM301", "Chemistry", "C1", "Wednesday", "10:00", "12:00", "Room 301")
    ]
    early_timetable = Timetable(classes=early_classes)
    
    # Timetable 2: Late evening classes
    late_classes = [
        ClassSlot("ENG101", "English", "D1", "Monday", "18:00", "20:00", "Room 401"),
        ClassSlot("HIST201", "History", "E1", "Tuesday", "19:00", "21:00", "Room 501"),
        ClassSlot("ART301", "Art", "F1", "Wednesday", "17:00", "19:00", "Room 601")
    ]
    late_timetable = Timetable(classes=late_classes)
    
    # Timetable 3: Compact 3-day schedule
    compact_classes = [
        ClassSlot("CS101", "Computer Science", "G1", "Monday", "10:00", "12:00", "Room 701"),
        ClassSlot("CS102", "Data Structures", "G2", "Monday", "14:00", "16:00", "Room 702"),
        ClassSlot("CS201", "Algorithms", "G3", "Tuesday", "10:00", "12:00", "Room 703"),
        ClassSlot("CS202", "Database", "G4", "Wednesday", "10:00", "12:00", "Room 704")
    ]
    compact_timetable = Timetable(classes=compact_classes)
    
    # Timetable 4: Schedule with gaps
    gap_classes = [
        ClassSlot("BIO101", "Biology", "H1", "Monday", "09:00", "10:00", "Room 801"),
        ClassSlot("BIO102", "Botany", "H2", "Monday", "14:00", "15:00", "Room 802"),  # 4-hour gap
        ClassSlot("BIO201", "Zoology", "H3", "Tuesday", "10:00", "12:00", "Room 803")
    ]
    gap_timetable = Timetable(classes=gap_classes)
    
    return [early_timetable, late_timetable, compact_timetable, gap_timetable]


def demonstrate_default_scoring():
    """Demonstrate scoring with default preferences."""
    print("=== Default Scoring Preferences ===")
    
    timetables = create_sample_timetables()
    engine = ScoringEngine()
    
    print(f"Default preferences: {engine.preferences.to_dict()}")
    print()
    
    scored_timetables = engine.score_timetables(timetables)
    
    for i, timetable in enumerate(scored_timetables, 1):
        breakdown = engine.get_score_breakdown(timetable)
        print(f"Timetable {i}: Score = {timetable.score}")
        print(f"  Days used: {len(timetable.get_days_used())}")
        print(f"  Early classes: {len(timetable.get_early_morning_classes())}")
        print(f"  Late classes: {len(timetable.get_late_evening_classes())}")
        print(f"  Score breakdown: {breakdown}")
        print()


def demonstrate_custom_preferences():
    """Demonstrate scoring with custom preferences."""
    print("=== Custom Scoring Preferences ===")
    
    # Create custom preferences that heavily penalize early classes
    custom_prefs = ScoringPreferences(
        base_score=150,
        early_morning_penalty=50,  # Higher penalty for early classes
        three_day_bonus=100,       # Higher bonus for compact schedules
        four_day_bonus=40,
        gap_penalty_per_hour=10,   # Higher penalty for gaps
        late_evening_penalty=5     # Lower penalty for late classes
    )
    
    timetables = create_sample_timetables()
    engine = ScoringEngine(custom_prefs)
    
    print(f"Custom preferences: {engine.preferences.to_dict()}")
    print()
    
    scored_timetables = engine.score_timetables(timetables)
    
    for i, timetable in enumerate(scored_timetables, 1):
        breakdown = engine.get_score_breakdown(timetable)
        print(f"Timetable {i}: Score = {timetable.score}")
        print(f"  Days used: {len(timetable.get_days_used())}")
        print(f"  Early classes: {len(timetable.get_early_morning_classes())}")
        print(f"  Late classes: {len(timetable.get_late_evening_classes())}")
        print(f"  Score breakdown: {breakdown}")
        print()


def demonstrate_preference_updates():
    """Demonstrate updating preferences dynamically."""
    print("=== Dynamic Preference Updates ===")
    
    timetables = create_sample_timetables()
    engine = ScoringEngine()
    
    print("Original scores:")
    original_scores = [engine.calculate_score(t) for t in timetables]
    for i, score in enumerate(original_scores, 1):
        print(f"  Timetable {i}: {score}")
    
    # Update preferences to favor fewer days
    print("\nUpdating preferences to favor fewer days...")
    engine.update_preferences_from_dict({
        'three_day_bonus': 100,
        'four_day_bonus': 50
    })
    
    new_scores = [engine.calculate_score(t) for t in timetables]
    print("New scores:")
    for i, (old, new) in enumerate(zip(original_scores, new_scores), 1):
        change = new - old
        print(f"  Timetable {i}: {new} (change: {change:+d})")


def demonstrate_preference_comparison():
    """Demonstrate comparing different preference sets."""
    print("=== Preference Comparison ===")
    
    timetables = create_sample_timetables()
    engine = ScoringEngine()
    
    # Compare default vs. early-bird-friendly preferences
    early_bird_prefs = ScoringPreferences(
        early_morning_penalty=5,   # Much lower penalty for early classes
        late_evening_penalty=30    # Higher penalty for late classes
    )
    
    print("Comparing default vs. early-bird-friendly preferences:")
    print()
    
    for i, timetable in enumerate(timetables, 1):
        comparison = engine.compare_preferences(timetable, early_bird_prefs)
        print(f"Timetable {i}:")
        print(f"  Default score: {comparison['current_preferences']['score']}")
        print(f"  Early-bird score: {comparison['alternative_preferences']['score']}")
        print(f"  Difference: {comparison['score_difference']:+d}")
        print()


def demonstrate_preference_impact_analysis():
    """Demonstrate analyzing the impact of preference changes."""
    print("=== Preference Impact Analysis ===")
    
    timetables = create_sample_timetables()
    engine = ScoringEngine()
    
    # Analyze impact of increasing early morning penalty
    impact = engine.get_preference_impact(timetables, {'early_morning_penalty': 50})
    
    print("Impact of increasing early morning penalty to 50:")
    print(f"  Timetables analyzed: {impact['timetables_analyzed']}")
    print(f"  Average score change: {impact['average_score_change']:.1f}")
    print(f"  Timetables improved: {impact['timetables_improved']}")
    print(f"  Timetables worsened: {impact['timetables_worsened']}")
    print(f"  Timetables unchanged: {impact['timetables_unchanged']}")
    print()


def demonstrate_optimal_preferences_suggestion():
    """Demonstrate getting optimal preference suggestions."""
    print("=== Optimal Preferences Suggestion ===")
    
    timetables = create_sample_timetables()
    engine = ScoringEngine()
    
    # Get suggestions for minimizing early classes
    suggestion = engine.get_optimal_preferences_suggestion(
        timetables,
        {'minimize_early_classes': True, 'prefer_fewer_days': True}
    )
    
    print("Suggestions for minimizing early classes and preferring fewer days:")
    print(f"Current preferences: {suggestion['current_preferences']}")
    print(f"Suggested changes: {suggestion['suggested_changes']}")
    print(f"Analysis: {suggestion['analysis']}")
    print()


def main():
    """Run all demonstrations."""
    print("Timetable Optimizer - Customizable Scoring Preferences Demo")
    print("=" * 60)
    print()
    
    demonstrate_default_scoring()
    demonstrate_custom_preferences()
    demonstrate_preference_updates()
    demonstrate_preference_comparison()
    demonstrate_preference_impact_analysis()
    demonstrate_optimal_preferences_suggestion()


if __name__ == "__main__":
    main()