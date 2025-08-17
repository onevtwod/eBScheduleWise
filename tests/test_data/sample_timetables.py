"""
Sample timetable text data for testing various scenarios.
"""

# Basic timetable with no conflicts
BASIC_TIMETABLE = """
MATH101 Mathematics A01 Monday 10:00-12:00 Room101
PHYS101 Physics B01 Tuesday 14:00-16:00 Room201
CHEM101 Chemistry C01 Wednesday 09:00-11:00 Lab1
"""

# Timetable with multiple sections per subject
MULTI_SECTION_TIMETABLE = """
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
"""

# Timetable with time conflicts
CONFLICTING_TIMETABLE = """
MATH101 Mathematics A01 Monday 10:00-12:00 Room101
PHYS101 Physics B01 Monday 11:00-13:00 Room201
CHEM101 Chemistry C01 Monday 10:30-12:30 Lab1
"""

# Timetable with early morning classes (8 AM)
EARLY_MORNING_TIMETABLE = """
MATH101 Mathematics A01 Monday 08:00-10:00 Room101
MATH101 Mathematics A01 Wednesday 08:00-10:00 Room101
PHYS101 Physics B01 Tuesday 10:00-12:00 Room201
PHYS101 Physics B01 Thursday 10:00-12:00 Room201
CHEM101 Chemistry C01 Friday 14:00-16:00 Lab1
"""

# Timetable with late evening classes (after 6 PM)
LATE_EVENING_TIMETABLE = """
MATH101 Mathematics A01 Monday 18:00-20:00 Room101
PHYS101 Physics B01 Tuesday 19:00-21:00 Room201
CHEM101 Chemistry C01 Wednesday 14:00-16:00 Lab1
"""

# Timetable with gaps between classes
GAPPED_TIMETABLE = """
MATH101 Mathematics A01 Monday 08:00-10:00 Room101
PHYS101 Physics B01 Monday 14:00-16:00 Room201
CHEM101 Chemistry C01 Monday 18:00-20:00 Lab1
ENG101 English D01 Tuesday 10:00-12:00 Room301
"""

# Timetable spanning different numbers of days
THREE_DAY_TIMETABLE = """
MATH101 Mathematics A01 Monday 10:00-12:00 Room101
MATH101 Mathematics A01 Wednesday 10:00-12:00 Room101
PHYS101 Physics B01 Monday 14:00-16:00 Room201
PHYS101 Physics B01 Wednesday 14:00-16:00 Room201
CHEM101 Chemistry C01 Friday 09:00-11:00 Lab1
CHEM101 Chemistry C01 Friday 14:00-16:00 Lab1
"""

FOUR_DAY_TIMETABLE = """
MATH101 Mathematics A01 Monday 10:00-12:00 Room101
PHYS101 Physics B01 Tuesday 14:00-16:00 Room201
CHEM101 Chemistry C01 Wednesday 09:00-11:00 Lab1
ENG101 English D01 Thursday 11:00-13:00 Room301
"""

FIVE_DAY_TIMETABLE = """
MATH101 Mathematics A01 Monday 10:00-12:00 Room101
PHYS101 Physics B01 Tuesday 14:00-16:00 Room201
CHEM101 Chemistry C01 Wednesday 09:00-11:00 Lab1
ENG101 English D01 Thursday 11:00-13:00 Room301
HIST101 History E01 Friday 15:00-17:00 Room401
"""

# Large timetable for performance testing
LARGE_TIMETABLE = """
MATH101 Mathematics A01 Monday 08:00-10:00 Room101
MATH101 Mathematics A01 Wednesday 08:00-10:00 Room101
MATH101 Mathematics A02 Monday 10:00-12:00 Room102
MATH101 Mathematics A02 Wednesday 10:00-12:00 Room102
MATH101 Mathematics A03 Monday 14:00-16:00 Room103
MATH101 Mathematics A03 Wednesday 14:00-16:00 Room103
PHYS101 Physics B01 Tuesday 08:00-10:00 Room201
PHYS101 Physics B01 Thursday 08:00-10:00 Room201
PHYS101 Physics B02 Tuesday 10:00-12:00 Room202
PHYS101 Physics B02 Thursday 10:00-12:00 Room202
PHYS101 Physics B03 Tuesday 14:00-16:00 Room203
PHYS101 Physics B03 Thursday 14:00-16:00 Room203
CHEM101 Chemistry C01 Monday 09:00-11:00 Lab1
CHEM101 Chemistry C01 Friday 09:00-11:00 Lab1
CHEM101 Chemistry C02 Monday 11:00-13:00 Lab2
CHEM101 Chemistry C02 Friday 11:00-13:00 Lab2
CHEM101 Chemistry C03 Monday 15:00-17:00 Lab3
CHEM101 Chemistry C03 Friday 15:00-17:00 Lab3
ENG101 English D01 Tuesday 11:00-13:00 Room301
ENG101 English D01 Thursday 11:00-13:00 Room301
ENG101 English D02 Tuesday 15:00-17:00 Room302
ENG101 English D02 Thursday 15:00-17:00 Room302
ENG101 English D03 Tuesday 17:00-19:00 Room303
ENG101 English D03 Thursday 17:00-19:00 Room303
HIST101 History E01 Wednesday 11:00-13:00 Room401
HIST101 History E01 Friday 11:00-13:00 Room401
HIST101 History E02 Wednesday 15:00-17:00 Room402
HIST101 History E02 Friday 15:00-17:00 Room402
HIST101 History E03 Wednesday 17:00-19:00 Room403
HIST101 History E03 Friday 17:00-19:00 Room403
"""

# Malformed timetable data for error testing
MALFORMED_TIMETABLE = """
This is not a valid timetable format
MATH101 Missing time information
PHYS101 Physics B01 Monday InvalidTime Room201
CHEM101 Chemistry C01 InvalidDay 10:00-12:00 Lab1
"""

# Edge case: Same time different days
SAME_TIME_DIFFERENT_DAYS = """
MATH101 Mathematics A01 Monday 10:00-12:00 Room101
PHYS101 Physics B01 Tuesday 10:00-12:00 Room201
CHEM101 Chemistry C01 Wednesday 10:00-12:00 Lab1
ENG101 English D01 Thursday 10:00-12:00 Room301
HIST101 History E01 Friday 10:00-12:00 Room401
"""

# Edge case: Adjacent time slots (no gap)
ADJACENT_TIME_SLOTS = """
MATH101 Mathematics A01 Monday 10:00-12:00 Room101
PHYS101 Physics B01 Monday 12:00-14:00 Room201
CHEM101 Chemistry C01 Monday 14:00-16:00 Lab1
"""

# Edge case: Exact time overlap
EXACT_TIME_OVERLAP = """
MATH101 Mathematics A01 Monday 10:00-12:00 Room101
PHYS101 Physics B01 Monday 10:00-12:00 Room201
"""

# Edge case: Partial time overlap
PARTIAL_TIME_OVERLAP = """
MATH101 Mathematics A01 Monday 10:00-12:00 Room101
PHYS101 Physics B01 Monday 11:30-13:30 Room201
"""

# Edge case: Single class per subject
SINGLE_CLASS_TIMETABLE = """
MATH101 Mathematics A01 Monday 10:00-12:00 Room101
PHYS101 Physics B01 Tuesday 14:00-16:00 Room201
CHEM101 Chemistry C01 Wednesday 09:00-11:00 Lab1
"""

# Real-world university timetable sample
UNIVERSITY_SAMPLE = """
COMP1001 Computer Science Fundamentals LEC01 Monday 09:00-11:00 LT1
COMP1001 Computer Science Fundamentals LEC01 Wednesday 09:00-11:00 LT1
COMP1001 Computer Science Fundamentals TUT01 Friday 10:00-11:00 TR1
COMP1001 Computer Science Fundamentals LEC02 Monday 14:00-16:00 LT2
COMP1001 Computer Science Fundamentals LEC02 Wednesday 14:00-16:00 LT2
COMP1001 Computer Science Fundamentals TUT02 Friday 15:00-16:00 TR2
MATH1101 Calculus I LEC01 Tuesday 10:00-12:00 LT3
MATH1101 Calculus I LEC01 Thursday 10:00-12:00 LT3
MATH1101 Calculus I TUT01 Friday 11:00-12:00 TR3
MATH1101 Calculus I LEC02 Tuesday 15:00-17:00 LT4
MATH1101 Calculus I LEC02 Thursday 15:00-17:00 LT4
MATH1101 Calculus I TUT02 Friday 16:00-17:00 TR4
PHYS1201 Physics I LAB01 Monday 14:00-17:00 LAB1
PHYS1201 Physics I LAB02 Tuesday 14:00-17:00 LAB2
PHYS1201 Physics I LAB03 Wednesday 14:00-17:00 LAB3
ENG1301 English Composition SEC01 Monday 11:00-12:00 CR1
ENG1301 English Composition SEC01 Wednesday 11:00-12:00 CR1
ENG1301 English Composition SEC02 Tuesday 13:00-14:00 CR2
ENG1301 English Composition SEC02 Thursday 13:00-14:00 CR2
"""