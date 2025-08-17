# Timetable Optimizer Setup Guide

This guide will help you set up and run both the Flask backend and Next.js frontend.

## Quick Start

### Option 1: Automated Setup (Windows)
```bash
# Run the automated startup script
start_servers.bat
```

### Option 2: Manual Setup

#### Step 1: Start Flask Backend
```bash
# In the main directory
python run_dev.py
```
This will start the Flask server on http://localhost:5000

#### Step 2: Start Next.js Frontend
```bash
# In a new terminal, navigate to frontend directory
cd frontend

# Install dependencies (first time only)
npm install

# Start the development server
npm run dev
```
This will start the Next.js server on http://localhost:3000

## What Each Server Does

### Flask Backend (Port 5000)
- Handles Excel file parsing
- Runs timetable optimization algorithms
- Provides REST API endpoints:
  - `POST /api/upload` - Upload and parse Excel files
  - `POST /api/optimize` - Run optimization
  - `GET /api/download-sample` - Download sample Excel file

### Next.js Frontend (Port 3000)
- Modern React-based user interface
- Uses Shadcn UI components
- Communicates with Flask backend via API calls
- Provides pages:
  - `/` - Home page
  - `/upload` - File upload page
  - `/optimize` - Optimization settings page
  - `/results` - Results display page

## Usage Flow

1. **Open your browser** and go to http://localhost:3000
2. **Upload Excel file** on the upload page
3. **Select subjects** and customize preferences
4. **View optimized recommendations** with detailed schedules

## Development Features

### Hot Reload
Both servers support hot reload:
- **Flask**: Automatically reloads when Python files change
- **Next.js**: Automatically reloads when React components change

### API Proxy
Next.js automatically proxies API calls from `/api/*` to the Flask backend at `http://localhost:5000/api/*`

## Troubleshooting

### Port Conflicts
If ports 3000 or 5000 are already in use:

**For Flask (5000):**
```bash
# Set custom port
set FLASK_PORT=5001
python run_dev.py
```

**For Next.js (3000):**
```bash
# In frontend directory
npm run dev -- -p 3001
```

### CORS Issues
The Flask backend has CORS enabled for all origins in development mode.

### File Upload Issues
- Maximum file size: 16MB
- Supported formats: .xlsx, .xls
- Files are temporarily stored in the `uploads/` directory

## Project Structure

```
├── run_dev.py              # Flask development server
├── web_app.py              # Flask application
├── start_servers.bat       # Automated startup script
├── frontend/               # Next.js application
│   ├── src/
│   │   ├── app/           # Next.js app router pages
│   │   └── components/    # React components
│   ├── package.json       # Node.js dependencies
│   └── next.config.ts     # Next.js configuration
└── timetable_optimizer/   # Python optimization engine
```

## API Testing

You can test the API endpoints directly:

```bash
# Test file upload
curl -X POST -F "file=@your_timetable.xlsx" http://localhost:5000/api/upload

# Test optimization
curl -X POST -H "Content-Type: application/json" \
  -d '{"subjects":["MATH2001","CS101"],"top_n":5,"timetable_text":"..."}' \
  http://localhost:5000/api/optimize
```

## Production Deployment

For production deployment:

### Flask Backend
```bash
# Install production WSGI server
pip install gunicorn

# Run with gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 web_app:app
```

### Next.js Frontend
```bash
# In frontend directory
npm run build
npm start
```

## Environment Variables

Create `.env` files for configuration:

**Root directory (.env):**
```
FLASK_ENV=development
FLASK_DEBUG=True
SECRET_KEY=your-secret-key-here
```

**Frontend directory (.env.local):**
```
NEXT_PUBLIC_API_URL=http://localhost:5000
```

## Common Commands

```bash
# Install Python dependencies
pip install -r requirements.txt

# Install Node.js dependencies
cd frontend && npm install

# Run Flask server only
python run_dev.py

# Run Next.js server only
cd frontend && npm run dev

# Build Next.js for production
cd frontend && npm run build

# Run tests (if available)
python -m pytest
cd frontend && npm test
```

## Getting Help

1. Check both server logs for error messages
2. Ensure both servers are running on correct ports
3. Verify file formats match requirements
4. Try the sample Excel file first
5. Check browser developer console for frontend issues

## Next Steps

Once both servers are running:
1. Visit http://localhost:3000
2. Upload the provided `subject_timeslots.xlsx` file
3. Select subjects and customize preferences
4. View your optimized timetable recommendations!