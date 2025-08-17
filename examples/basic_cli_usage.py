#!/usr/bin/env python3
"""
Example demonstrating basic CLI usage of the Timetable Optimizer.

This script shows how to use the command-line interface programmatically
and demonstrates various CLI options and features.
"""

import subprocess
import sys
from pathlib import Path


def run_command(cmd, description):
    """Run a CLI command and display results."""
    print(f"\n{'='*60}")
    print(f"EXAMPLE: {description}")
    print(f"COMMAND: {' '.join(cmd)}")
    print('='*60)
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        print(result.stdout)
        if result.stderr:
            print("STDERR:", result.stderr)
    except subprocess.CalledProcessError as e:
        print(f"Command failed with exit code {e.returncode}")
        print("STDOUT:", e.stdout)
        print("STDERR:", e.stderr)
    except FileNotFoundError:
        print("Error: CLI script not found. Make sure cli.py is in the current directory.")


def main():
    """Demonstrate various CLI usage examples."""
    print("Timetable Optimizer CLI Usage Examples")
    print("=" * 60)
    
    # Check if CLI script exists
    cli_script = Path("cli.py")
    if not cli_script.exists():
        print("Error: cli.py not found in current directory")
        sys.exit(1)
    
    # Example 1: List available subjects
    run_command([
        sys.executable, "cli.py",
        "-f", "sample_data/sample_timetable.txt",
        "--list-subjects"
    ], "List available subjects and sections")
    
    # Example 2: Basic optimization with default preferences
    run_command([
        sys.executable, "cli.py",
        "-f", "sample_data/sample_timetable.txt",
        "-s", "LMPU3192,MATH2001,CS101"
    ], "Basic optimization with 3 subjects")
    
    # Example 3: Optimization with custom preferences
    run_command([
        sys.executable, "cli.py",
        "-f", "sample_data/sample_timetable.txt",
        "-s", "LMPU3192,MATH2001,CS101,ENGL101",
        "-p", "sample_data/early_bird_preferences.json",
        "-n", "3"
    ], "Optimization with early bird preferences (top 3 results)")
    
    # Example 4: University timetable with night owl preferences
    run_command([
        sys.executable, "cli.py",
        "-f", "sample_data/university_timetable.txt",
        "-s", "COMP1001,MATH1101,PHYS1201",
        "-p", "sample_data/night_owl_preferences.json",
        "--no-details"
    ], "University timetable with night owl preferences (summary only)")
    
    # Example 5: Save results to JSON file
    run_command([
        sys.executable, "cli.py",
        "-f", "sample_data/sample_timetable.txt",
        "-s", "MATH2001,CS101",
        "-o", "optimization_results.json",
        "--format", "json"
    ], "Save optimization results to JSON file")
    
    # Example 6: Save results to text file
    run_command([
        sys.executable, "cli.py",
        "-f", "sample_data/sample_timetable.txt",
        "-s", "LMPU3192,ENGL101",
        "-o", "optimization_results.txt",
        "--format", "txt"
    ], "Save optimization results to text file")
    
    # Example 7: Verbose output for debugging
    run_command([
        sys.executable, "cli.py",
        "-f", "sample_data/sample_timetable.txt",
        "-s", "MATH2001,HIST101",
        "-v"
    ], "Verbose output for debugging")
    
    print(f"\n{'='*60}")
    print("CLI EXAMPLES COMPLETE")
    print("="*60)
    print("\nGenerated files:")
    print("- optimization_results.json")
    print("- optimization_results.txt")
    print("\nTry running the commands manually to explore more options!")


if __name__ == "__main__":
    main()