#!/usr/bin/env python3
import pytest
import sys
import os
import csv
import coverage # type: ignore
from pathlib import Path

def should_ignore_file(file_path):
    """Check if a file should be ignored during test collection"""
    path = Path(file_path)
    ignore_patterns = {'.html', '.css', '.js'}
    ignore_dirs = {'templates', 'static', '__pycache__', 'venv', 'coverage_html'}
    return (
        path.suffix in ignore_patterns or
        any(part in ignore_dirs for part in path.parts)
    )

def generate_csv_report(cov):
    """Generate a CSV coverage report"""
    with open('coverage.csv', 'w', newline='') as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(['File', 'Statements', 'Missing', 'Coverage'])
        
        # Get coverage data
        data = cov.get_data()
        for filename in data.measured_files():
            if should_ignore_file(filename):
                continue
            analysis = cov.analysis2(filename)
            statements = len(analysis[1])
            missing = len(analysis[2])
            if statements > 0:
                coverage_pct = round(100 * (statements - missing) / statements, 2)
            else:
                coverage_pct = 0
            writer.writerow([filename, statements, missing, f"{coverage_pct}%"])

def run_tests():
    """Run the test suite with coverage reporting"""
    # Configure coverage
    cov = coverage.Coverage(
        branch=True,
        source=['.'],
        omit=[
            'tests/*',
            '*/__init__.py',
            'venv/*',
            '*/site-packages/*',
            'run_tests.py',
            'templates/*',
            'static/*',
            '*.html',
            '*.css',
            '*.js'
        ],
        include=[
            'app.py',
            'models/*.py',
            'utils/*.py'
        ],
        data_file='.coverage'
    )
    
    try:
        # Start coverage
        cov.start()
        
        # Run pytest with explicit test path and ignore patterns
        test_args = [
            '-v',
            '--import-mode=importlib',
            '--no-cov',  # Disable pytest-cov to avoid conflicts
            '--ignore=templates',
            '--ignore=static',
            '--ignore=*.html',
            '--ignore=*.css',
            '--ignore=*.js',
            '--ignore=coverage_html',
            'tests'
        ]
        
        # Add custom pytest args
        def pytest_ignore_collect(path, config):
            return should_ignore_file(str(path))
            
        # Add the collection hook to pytest
        test_args.extend(['-p', 'no:templates'])  # Disable template collection plugin
        
        # Add any additional args
        test_args.extend(sys.argv[1:])
        
        # Run the tests
        result = pytest.main(test_args)
        
        # Stop coverage
        cov.stop()
        cov.save()
        
        print("\nGenerating coverage reports...")
        
        # Terminal report
        print("\nCoverage Report:")
        cov.report(show_missing=True)
        
        # HTML report
        print("\nGenerating HTML report...")
        cov.html_report(directory='coverage_html')
        
        # CSV report
        print("\nGenerating CSV report...")
        generate_csv_report(cov)
        
        return result
        
    except Exception as e:
        print(f"Error during test execution: {str(e)}")
        return 1
    finally:
        # Ensure coverage is stopped
        try:
            cov.stop()
        except:
            pass

if __name__ == '__main__':
    # Ensure we're in the project root directory
    project_root = os.path.dirname(os.path.abspath(__file__))
    os.chdir(project_root)
    
    # Create coverage directory if it doesn't exist
    if not os.path.exists('coverage_html'):
        os.makedirs('coverage_html')
    
    # Run tests and exit with appropriate status code
    sys.exit(run_tests()) 