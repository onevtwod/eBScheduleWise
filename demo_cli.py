#!/usr/bin/env python3
"""
Quick demonstration script for the Timetable Optimizer CLI.

This script provides a simple interactive demo of the CLI functionality.
"""

import subprocess
import sys
from pathlib import Path


def check_requirements():
    """Check if required files exist."""
    required_files = [
        "cli.py",
        "sample_data/sample_timetable.txt",
        "sample_data/sample_preferences.json"
    ]
    
    missing_files = []
    for file_path in required_files:
        if not Path(file_path).exists():
            missing_files.append(file_path)
    
    if missing_files:
        print("Error: Missing required files:")
        for file_path in missing_files:
            print(f"  - {file_path}")
        print("\nPlease ensure all sample files are created.")
        return False
    
    return True


def run_demo_command(description, command):
    """Run a demo command and display results."""
    print(f"\n{'='*60}")
    print(f"DEMO: {description}")
    print(f"Command: {' '.join(command)}")
    print('='*60)
    
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=30)
        
        if result.returncode == 0:
            print(result.stdout)
        else:
            print(f"Command failed with exit code {result.returncode}")
            if result.stderr:
                print("Error output:")
                print(result.stderr)
    
    except subprocess.TimeoutExpired:
        print("Command timed out after 30 seconds")
    except Exception as e:
        print(f"Error running command: {e}")


def main():
    """Run CLI demonstration."""
    print("Timetable Optimizer CLI Demonstration")
    print("=" * 60)
    
    # Check requirements
    if not check_requirements():
        sys.exit(1)
    
    print("This demo will show basic CLI functionality.")
    print("Press Enter to continue or Ctrl+C to exit...")
    try:
        input()
    except KeyboardInterrupt:
        print("\nDemo cancelled.")
        sys.exit(0)
    
    # Demo 1: List available subjects
    run_demo_command(
        "List available subjects",
        [sys.executable, "cli.py", "-f", "sample_data/sample_timetable.txt", "--list-subjects"]
    )
    
    # Demo 2: Basic optimization
    run_demo_command(
        "Basic optimization with 3 subjects",
        [sys.executable, "cli.py", "-f", "sample_data/sample_timetable.txt", "-s", "LMPU3192,MATH2001,CS101", "-n", "2"]
    )
    
    # Demo 3: Custom preferences
    run_demo_command(
        "Optimization with custom preferences",
        [sys.executable, "cli.py", "-f", "sample_data/sample_timetable.txt", "-s", "MATH2001,CS101", "-p", "sample_data/sample_preferences.json"]
    )
    
    print(f"\n{'='*60}")
    print("CLI DEMONSTRATION COMPLETE")
    print("="*60)
    print("\nTo explore more features, try:")
    print("  python cli.py --help")
    print("  python examples/basic_cli_usage.py")
    print("  python examples/api_usage_examples.py")


if __name__ == "__main__":
    main()