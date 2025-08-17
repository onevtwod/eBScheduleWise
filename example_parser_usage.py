#!/usr/bin/env python3
"""
Example usage of the TimetableParser class.
"""

from timetable_optimizer.parsers import TimetableParser

def main():
    """Demonstrate TimetableParser functionality."""
    
    # Create parser instance
    parser = TimetableParser()
    
    # Sample timetable text data
    sample_text = """LMPU3192 Database Systems FCI1 Monday 08:00-10:00 Room 101
LMPU3192 Database Systems FCI2 Tuesday 14:00-16:00 Room 102
CS101 Computer Science A01 Wednesday 10:30-12:00 Lab A
MATH2001 Advanced Mathematics SEC1 Thursday 09:00-11:00 Building B-201
PHYS1001 Physics L01 Friday 13:00-15:00 Lab 301
CHEM2001 Chemistry T01 Monday 2:00PM-4:00PM Lab 205
Invalid line that should be skipped
ASTRO1001 Astronomy A01 Tuesday 12:00AM-2:00AM Observatory"""
    
    print("=== TimetableParser Example ===\n")
    print("Sample timetable text:")
    print(sample_text)
    print("\n" + "="*50 + "\n")
    
    # Parse the text
    parsed_data = parser.parse_timetable_text(sample_text)
    
    print("Parsed Results:")
    print(f"Found {len(parsed_data)} subjects with class slots\n")
    
    # Display parsed data
    for subject_code, class_slots in parsed_data.items():
        print(f"Subject: {subject_code}")
        for slot in class_slots:
            print(f"  - {slot}")
        print()
    
    # Get parsing statistics
    stats = parser.get_parsing_stats(sample_text)
    print("Parsing Statistics:")
    print(f"  Total lines: {stats['total_lines']}")
    print(f"  Successfully parsed: {stats['parsed_lines']}")
    print(f"  Failed to parse: {stats['failed_lines']}")
    print(f"  Success rate: {stats['parsed_lines']/stats['total_lines']*100:.1f}%")
    
    print("\n" + "="*50 + "\n")
    
    # Test individual line parsing
    print("Individual Line Parsing Examples:")
    test_lines = [
        "LMPU3192 Database Systems FCI1 Monday 08:00-10:00 Room 101",
        "CS101 A01 Tuesday 2:30PM-4:00PM Lab A",
        "INVALID LINE FORMAT",
        "MATH2001 Mathematics SEC1 Wed 10:00-12:00 Building B-201"
    ]
    
    for line in test_lines:
        result = parser.extract_class_info(line)
        if result:
            print(f"✓ '{line}' -> {result}")
        else:
            print(f"✗ '{line}' -> Failed to parse")

if __name__ == "__main__":
    main()