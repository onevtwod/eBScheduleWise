# Timetable Optimizer Web Application

A web-based interface for the Timetable Optimizer that allows users to upload Excel files and get optimized timetable recommendations.

## Features

- 📁 **Excel File Upload**: Support for .xlsx and .xls files
- 🔍 **Smart Parsing**: Automatically detects timetable structure
- ⚙️ **Customizable Preferences**: Adjust optimization parameters
- 📊 **Visual Results**: Interactive schedule display
- 📱 **Responsive Design**: Works on desktop and mobile
- 🔄 **Hot Reload**: Development server with automatic reloading

## Quick Start

### Option 1: Using the Development Script (Recommended)

```bash
# Windows
run_dev.bat

# Linux/macOS
python run_dev.py
```

### Option 2: Direct Flask Run

```bash
# Install dependencies
pip install -r requirements.txt

# Set environment variables (optional)
cp .env.example .env

# Run the application
python web_app.py
```

### Option 3: Using Flask CLI

```bash
# Set environment variables
export FLASK_APP=web_app.py
export FLASK_ENV=development
export FLASK_DEBUG=True

# Run with hot reload
flask run --host=0.0.0.0 --port=5000 --reload
```

## Development Features

### Hot Reload
The development server automatically reloads when you make changes to:
- Python files (`.py`)
- HTML templates (`.html`)
- CSS files (`.css`)
- JavaScript files (`.js`)
- Configuration files

### Development Indicator
A green "DEV MODE" badge appears in the top-right corner when running in development mode.

### Debug Mode
- Detailed error pages with stack traces
- Interactive debugger in the browser
- Template auto-reload
- Static file cache disabled

## File Structure

```
├── web_app.py              # Main Flask application
├── config.py               # Configuration settings
├── run_dev.py              # Development server runner
├── run_dev.bat             # Windows batch file
├── requirements.txt        # Python dependencies
├── .env.example           # Environment variables template
├── templates/             # HTML templates
│   ├── base.html         # Base template
│   ├── index.html        # Home page
│   ├── upload.html       # File upload page
│   ├── optimize.html     # Optimization form
│   └── results.html      # Results display
├── static/               # Static files
│   └── css/
│       └── custom.css    # Custom styles
├── uploads/              # Temporary file uploads
└── timetable_optimizer/  # Core optimizer package
```

## Usage

1. **Start the Server**
   ```bash
   python run_dev.py
   ```

2. **Open Your Browser**
   Navigate to: http://localhost:5000

3. **Upload Excel File**
   - Click "Upload and Parse"
   - Select your timetable Excel file
   - The system will automatically parse the data

4. **Select Subjects**
   - Choose subjects you want to include
   - Adjust optimization preferences
   - Click "Generate Recommendations"

5. **View Results**
   - See optimized timetable recommendations
   - View detailed schedules and scores
   - Print or save results

## Excel File Format

Your Excel file should contain columns for:

| Column | Description | Example | Required |
|--------|-------------|---------|----------|
| CODE | Subject code | MATH2001, CS101 | ✅ Yes |
| SUBJECT | Subject name | Calculus I, Programming | ✅ Yes |
| SECTION | Class section | A01, FCI1, SEC1 | ✅ Yes |
| DAY | Day of week | Monday, Tuesday | ✅ Yes |
| CLASS BEGIN | Start time | 10:00 AM, 14:30 | ✅ Yes |
| CLASS END | End time | 12:00 PM, 16:30 | ✅ Yes |
| VENUE | Location | Room 101, Lab A | ❌ No |

## Configuration

### Environment Variables

Create a `.env` file (copy from `.env.example`):

```bash
FLASK_ENV=development
FLASK_DEBUG=True
FLASK_HOST=0.0.0.0
FLASK_PORT=5000
SECRET_KEY=your-secret-key-here
```

### Optimization Preferences

The web interface allows customizing:
- **Base Score**: Starting score for all timetables
- **Early Morning Penalty**: Points deducted for 8 AM classes
- **Late Evening Penalty**: Points deducted for classes after 6 PM
- **Gap Penalty**: Points deducted per hour of gaps
- **Day Bonuses**: Points added for compact schedules

### Preset Configurations
- **Early Bird**: Favors morning classes
- **Night Owl**: Penalizes early morning classes
- **Compact**: Maximizes schedule density

## API Endpoints

The application also provides REST API endpoints:

- `GET /api/subjects` - Get available subjects
- `POST /api/optimize` - Run optimization

Example API usage:
```javascript
fetch('/api/optimize', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({
        subjects: ['MATH2001', 'CS101'],
        top_n: 5,
        preferences: {
            base_score: 100,
            early_morning_penalty: 25
        }
    })
})
```

## Troubleshooting

### Hot Reload Not Working
1. Make sure you're using the development server: `python run_dev.py`
2. Check that `FLASK_DEBUG=True` is set
3. Verify files are being saved properly
4. Try restarting the server

### File Upload Issues
1. Check file size (max 16MB)
2. Ensure file format is .xlsx or .xls
3. Verify Excel file has proper column headers
4. Check upload folder permissions

### Parsing Errors
1. Download the sample file to see expected format
2. Ensure column names match expected values
3. Check for empty rows or malformed data
4. Verify time formats (supports both 12-hour and 24-hour)

### Performance Issues
1. Reduce number of selected subjects
2. Lower the number of recommendations
3. Check for very large Excel files
4. Monitor server resources

## Development Tips

### Adding New Features
1. Templates are in `templates/` directory
2. Static files go in `static/` directory
3. Add new routes in `web_app.py`
4. Update configuration in `config.py`

### Debugging
- Use `app.logger.debug()` for logging
- Check browser developer tools for client-side issues
- Flask debug mode shows detailed error pages
- Use `print()` statements for quick debugging

### Testing
```bash
# Test the Excel parser
python -c "from timetable_optimizer.parsers.excel_parser import ExcelTimetableParser; parser = ExcelTimetableParser(); print(parser.parse_excel_file('your_file.xlsx'))"

# Test the optimizer
python -c "from timetable_optimizer.optimizer import TimetableOptimizer; optimizer = TimetableOptimizer(); print('Optimizer loaded successfully')"
```

## Production Deployment

For production deployment:

1. Set `FLASK_ENV=production`
2. Use a proper WSGI server (gunicorn, uWSGI)
3. Set a secure `SECRET_KEY`
4. Configure proper file upload limits
5. Set up SSL/HTTPS
6. Use a reverse proxy (nginx, Apache)

Example with gunicorn:
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 web_app:app
```

## Support

If you encounter issues:
1. Check this README
2. Look at the console output for error messages
3. Verify your Excel file format
4. Try the sample file first
5. Check the browser developer console

## License

This project is part of the Timetable Optimizer system.