#!/usr/bin/env python3
"""
Comprehensive test runner for the Timetable Optimizer system.
Runs all test categories and generates a detailed report.
"""

import sys
import time
import subprocess
from pathlib import Path


def run_test_category(category_name: str, test_pattern: str) -> dict:
    """
    Run a specific category of tests.
    
    Args:
        category_name: Name of the test category
        test_pattern: Pytest pattern to match tests
        
    Returns:
        dict: Test results
    """
    print(f"\n{'='*60}")
    print(f"Running {category_name} Tests")
    print(f"{'='*60}")
    
    start_time = time.time()
    
    try:
        result = subprocess.run([
            sys.executable, '-m', 'pytest', 
            test_pattern, 
            '-v', 
            '--tb=short',
            '--durations=10'
        ], capture_output=True, text=True, cwd=Path(__file__).parent.parent)
        
        end_time = time.time()
        duration = end_time - start_time
        
        # Parse results
        output_lines = result.stdout.split('\n')
        summary_line = [line for line in output_lines if 'passed' in line and 'failed' in line]
        
        if summary_line:
            summary = summary_line[-1]
        else:
            summary = "No summary available"
        
        return {
            'category': category_name,
            'duration': duration,
            'return_code': result.returncode,
            'summary': summary,
            'stdout': result.stdout,
            'stderr': result.stderr
        }
        
    except Exception as e:
        return {
            'category': category_name,
            'duration': 0,
            'return_code': -1,
            'summary': f"Error running tests: {e}",
            'stdout': "",
            'stderr': str(e)
        }


def main():
    """Run comprehensive test suite."""
    print("Timetable Optimizer - Comprehensive Test Suite")
    print("=" * 60)
    
    # Define test categories
    test_categories = [
        ("Unit Tests - Models", "tests/test_class_slot.py tests/test_timetable.py tests/test_preferences.py"),
        ("Unit Tests - Parsers", "tests/test_timetable_parser.py"),
        ("Unit Tests - Engines", "tests/test_combination_engine.py tests/test_constraint_solver.py tests/test_scoring_engine.py"),
        ("Unit Tests - Optimizer", "tests/test_optimizer.py"),
        ("Unit Tests - Utils", "tests/test_time_utils.py tests/test_validation_utils.py tests/test_logging_utils.py"),
        ("Integration Tests", "tests/test_integration.py"),
        ("Performance Tests", "tests/test_performance.py"),
        ("Edge Cases", "tests/test_edge_cases.py"),
    ]
    
    results = []
    total_start_time = time.time()
    
    # Run each test category
    for category_name, test_pattern in test_categories:
        result = run_test_category(category_name, test_pattern)
        results.append(result)
        
        # Print immediate feedback
        if result['return_code'] == 0:
            print(f"✅ {category_name}: PASSED ({result['duration']:.2f}s)")
        else:
            print(f"❌ {category_name}: FAILED ({result['duration']:.2f}s)")
            if result['stderr']:
                print(f"   Error: {result['stderr'][:200]}...")
    
    total_duration = time.time() - total_start_time
    
    # Generate summary report
    print(f"\n{'='*60}")
    print("COMPREHENSIVE TEST REPORT")
    print(f"{'='*60}")
    print(f"Total execution time: {total_duration:.2f} seconds")
    print()
    
    passed_categories = 0
    failed_categories = 0
    
    for result in results:
        status = "PASSED" if result['return_code'] == 0 else "FAILED"
        status_icon = "✅" if result['return_code'] == 0 else "❌"
        
        print(f"{status_icon} {result['category']:<25} {status:<8} ({result['duration']:.2f}s)")
        
        if result['return_code'] == 0:
            passed_categories += 1
        else:
            failed_categories += 1
            
        # Show summary for each category
        if result['summary']:
            print(f"   {result['summary']}")
        print()
    
    # Overall summary
    print(f"{'='*60}")
    print(f"OVERALL RESULTS:")
    print(f"  Categories passed: {passed_categories}")
    print(f"  Categories failed: {failed_categories}")
    print(f"  Success rate: {(passed_categories / len(results)) * 100:.1f}%")
    print(f"{'='*60}")
    
    # Show detailed failures if any
    failed_results = [r for r in results if r['return_code'] != 0]
    if failed_results:
        print("\nDETAILED FAILURE INFORMATION:")
        print("=" * 60)
        
        for result in failed_results:
            print(f"\n{result['category']} FAILURES:")
            print("-" * 40)
            
            # Extract failure information from stdout
            if result['stdout']:
                lines = result['stdout'].split('\n')
                failure_lines = []
                in_failure = False
                
                for line in lines:
                    if 'FAILURES' in line or 'FAILED' in line:
                        in_failure = True
                    elif 'short test summary' in line:
                        in_failure = False
                    
                    if in_failure or 'AssertionError' in line or 'Error:' in line:
                        failure_lines.append(line)
                
                if failure_lines:
                    for line in failure_lines[:20]:  # Show first 20 lines
                        print(line)
                    if len(failure_lines) > 20:
                        print(f"... ({len(failure_lines) - 20} more lines)")
                else:
                    print("No detailed failure information available")
            
            if result['stderr']:
                print(f"STDERR: {result['stderr']}")
    
    # Exit with appropriate code
    if failed_categories > 0:
        print(f"\n❌ {failed_categories} test categories failed!")
        sys.exit(1)
    else:
        print(f"\n✅ All {passed_categories} test categories passed!")
        sys.exit(0)


if __name__ == "__main__":
    main()