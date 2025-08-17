"""
Flask web application for Timetable Optimizer.

This application provides a web interface for uploading Excel files
with timetable data and getting optimized timetable recommendations.
"""

import os
import json
import tempfile
from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from werkzeug.utils import secure_filename
import pandas as pd

# Try to load environment variables from .env file
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # python-dotenv not installed, skip

# Import our timetable optimizer components
from timetable_optimizer.optimizer import TimetableOptimizer
from timetable_optimizer.models.preferences import ScoringPreferences
from timetable_optimizer.parsers.excel_parser import ExcelTimetableParser
from config import config

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Load configuration
config_name = os.environ.get('FLASK_ENV', 'development')
app.config.from_object(config[config_name])

# Create upload directory if it doesn't exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Global variables to store session data (in production, use Redis or database)
sessions = {}


@app.route('/api/upload', methods=['POST'])
def api_upload():
    """API endpoint for file upload and parsing."""
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not file.filename.lower().endswith(('.xlsx', '.xls')):
            return jsonify({'error': 'Invalid file format. Please upload .xlsx or .xls files only.'}), 400
        
        # Save uploaded file temporarily
        filename = secure_filename(file.filename)
        temp_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(temp_path)
        
        # Parse the Excel file
        parser = ExcelTimetableParser()
        timetable_data = parser.parse_excel_file(temp_path)
        available_subjects = parser.get_available_subjects_from_excel(temp_path)
        
        # Clean up temporary file
        os.remove(temp_path)
        
        # Generate session ID (in production, use proper session management)
        session_id = f"session_{len(sessions)}"
        sessions[session_id] = {
            'timetable_data': timetable_data,
            'subjects': available_subjects
        }
        
        return jsonify({
            'success': True,
            'session_id': session_id,
            'subjects': available_subjects,
            'timetable_text': timetable_data,
            'message': f'Successfully parsed {len(available_subjects)} subjects'
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/subjects')
def api_subjects():
    """API endpoint to get available subjects."""
    session_id = request.args.get('session_id')
    
    if not session_id or session_id not in sessions:
        return jsonify({'error': 'No timetable data loaded'}), 400
    
    return jsonify(sessions[session_id]['subjects'])


@app.route('/api/optimize', methods=['POST'])
def api_optimize():
    """API endpoint for timetable optimization."""
    try:
        data = request.get_json()
        
        # Get session data (for now, we'll use the timetable_text from the request)
        timetable_text = data.get('timetable_text')
        if not timetable_text:
            return jsonify({'error': 'No timetable data provided'}), 400
        
        # Extract parameters
        selected_subjects = data.get('subjects', [])
        top_n = data.get('top_n', 5)
        preferences_data = data.get('preferences', {})
        blocked_time_slots = data.get('blocked_time_slots', [])
        manual_courses = data.get('manual_courses', [])
        
        if not selected_subjects and not manual_courses:
            return jsonify({'error': 'No subjects selected and no manual courses added'}), 400
        
        # Add manual courses to timetable text
        if manual_courses:
            manual_lines = []
            for course in manual_courses:
                for cls in course['classes']:
                    line = f"{course['code']} {course['name']} {course['section']} {cls['day']} {cls['start_time']}-{cls['end_time']} {cls['venue']}"
                    manual_lines.append(line)
            
            if manual_lines:
                timetable_text += '\n' + '\n'.join(manual_lines)
        
        # Create preferences
        preferences = ScoringPreferences(**preferences_data)
        
        # Run optimization
        optimizer = TimetableOptimizer(preferences)
        
        # Add manual course subjects to selected subjects
        manual_subjects = [course['code'] for course in manual_courses]
        all_selected_subjects = list(set(selected_subjects + manual_subjects))
        
        result = optimizer.optimize_timetable(
            timetable_text,
            all_selected_subjects,
            top_n=top_n
        )
        
        # Prepare detailed results
        results_data = {
            'total_combinations': result.total_combinations,
            'valid_timetables': len(result.valid_timetables),
            'invalid_combinations': result.invalid_combinations,
            'success_rate': result.get_success_rate(),
            'best_score': result.get_best_score() if result.valid_timetables else 0,
            'average_score': result.get_average_score(),
            'recommendations': []
        }
        
        for i, timetable in enumerate(result.top_recommendations):
            # Get detailed timetable information
            details = optimizer.get_timetable_details(timetable)
            
            # Organize classes by day
            classes_by_day = timetable.get_classes_by_day()
            schedule = {}
            for day, classes in classes_by_day.items():
                schedule[day] = [
                    {
                        'time': f"{cls.start_time}-{cls.end_time}",
                        'subject': cls.subject_code,
                        'section': cls.section,
                        'venue': cls.venue,
                        'name': cls.subject_name
                    }
                    for cls in classes
                ]
            
            recommendation = {
                'rank': i + 1,
                'score': timetable.score,
                'days_used': sorted(timetable.get_days_used()),
                'total_hours': timetable.calculate_total_hours(),
                'subjects': list(timetable.get_subjects()),
                'early_morning_classes': details['early_morning_classes'],
                'late_evening_classes': details['late_evening_classes'],
                'schedule': schedule,
                'score_breakdown': details['score_breakdown']
            }
            results_data['recommendations'].append(recommendation)
        
        return jsonify(results_data)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/download-sample')
def download_sample():
    """Download a sample Excel file."""
    # Create a sample Excel file
    sample_data = {
        'NO': [1, '', 2, '', 3, ''],
        'LEVEL': ['MPU U2', '', 'MPU U2', '', 'CORE', ''],
        'CODE': ['LMPU3212', '', 'LMPU3282', '', 'MATH2001', ''],
        'SUBJECT': ['BAHASA KEBANGSAAN A', '', 'KOREAN FOR BEGINNERS', '', 'CALCULUS I', ''],
        'CH': ['2ch', '', '2ch', '', '3ch', ''],
        'SECTION': ['FCI1', 'FCI1', 'FCI1', 'FCI1', 'A01', 'A01'],
        'DAY': ['Tuesday', 'Wednesday', 'Monday', 'Thursday', 'Monday', 'Wednesday'],
        'CLASS BEGIN': ['10:00 AM', '4:00 PM', '10:00 AM', '5:00 PM', '9:00 AM', '9:00 AM'],
        'CLASS END': ['12:00 PM', '6:00 PM', '12:00 PM', '7:00 PM', '11:00 AM', '11:00 AM'],
        'VENUE': ['CJAR0001', 'CJAR0001', 'CQCR2002', 'CQCR2002', 'LT1', 'LT1'],
        'OFFER': ['FCI', '(JOIN)', 'FCI', '', 'ALL', '']
    }
    
    df = pd.DataFrame(sample_data)
    
    # Save to temporary file
    with tempfile.NamedTemporaryFile(delete=False, suffix='.xlsx') as tmp:
        df.to_excel(tmp.name, index=False)
        tmp_path = tmp.name
    
    return send_file(tmp_path, 
                    as_attachment=True, 
                    download_name='sample_timetable.xlsx',
                    mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')


@app.errorhandler(413)
def too_large(e):
    """Handle file too large error."""
    flash('File is too large. Maximum size is 16MB.', 'error')
    return redirect(url_for('upload_file'))


if __name__ == '__main__':
    # Get environment variables
    debug = os.environ.get('FLASK_DEBUG', 'True').lower() == 'true'
    host = os.environ.get('FLASK_HOST', '0.0.0.0')
    port = int(os.environ.get('FLASK_PORT', 5000))
    
    app.run(
        debug=debug,
        host=host,
        port=port,
        use_reloader=True,
        use_debugger=True,
        threaded=True
    )