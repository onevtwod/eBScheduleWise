# 🚀 Timetable Optimizer - Quick Start Guide

## What You Have Now

✅ **Flask Backend** - Python API server with timetable optimization algorithms  
✅ **Next.js Frontend** - Modern React web interface with Shadcn UI components  
✅ **Excel Parser** - Handles various Excel timetable formats  
✅ **Smart Optimization** - AI-powered schedule recommendations  

## How to Start Both Servers

### Option 1: Automated (Windows)
```bash
# Double-click this file or run in terminal:
start_servers.bat
```

### Option 2: Manual Setup

#### Terminal 1 - Flask Backend
```bash
# In the main project directory
python run_dev.py
```
**Flask will run on:** http://localhost:5000

#### Terminal 2 - Next.js Frontend  
```bash
# Navigate to frontend directory
cd frontend

# Install dependencies (first time only)
npm install

# Start development server
npm run dev
```
**Next.js will run on:** http://localhost:3000

## 🌐 Access the Application

1. **Open your browser** and go to: **http://localhost:3000**
2. **Upload your Excel file** (or use the sample file)
3. **Select subjects** and customize preferences  
4. **View optimized recommendations**

## 📁 Test with Sample Data

Use the provided `subject_timeslots.xlsx` file to test the system:
1. Click "Upload Timetable" on the home page
2. Upload the `subject_timeslots.xlsx` file
3. Select a few subjects (e.g., LMPU3192, MATH2001, CS101)
4. Click "Generate Recommendations"

## 🔧 Development Features

- **Hot Reload**: Both servers automatically reload when you make changes
- **API Proxy**: Frontend automatically routes `/api/*` calls to Flask backend
- **Modern UI**: Built with Shadcn UI components and Tailwind CSS
- **Error Handling**: Comprehensive error messages and validation

## 📊 What the System Does

1. **Parses Excel files** with timetable data
2. **Generates all possible combinations** of selected subjects
3. **Filters out conflicts** (overlapping times)
4. **Scores each valid timetable** based on your preferences:
   - Minimizes early morning classes
   - Reduces gaps between classes  
   - Prefers compact schedules (fewer days)
   - Avoids late evening classes
5. **Ranks and displays** the best recommendations

## 🛠️ Troubleshooting

### Ports Already in Use?
- **Flask (5000)**: Set `FLASK_PORT=5001` and restart
- **Next.js (3000)**: Run `npm run dev -- -p 3001`

### Upload Issues?
- Check file format (.xlsx or .xls)
- Maximum file size: 16MB
- Ensure Excel has proper column headers

### No Valid Timetables?
- Try selecting fewer subjects
- Check for scheduling conflicts in your data
- Use the sample file to test first

## 📝 Excel File Format

Your Excel file should have these columns:
- **CODE**: Subject code (e.g., MATH2001)
- **SUBJECT**: Subject name (e.g., Calculus I)  
- **SECTION**: Class section (e.g., A01, FCI1)
- **DAY**: Day of week (e.g., Monday, Tuesday)
- **CLASS BEGIN**: Start time (e.g., 10:00 AM, 14:30)
- **CLASS END**: End time (e.g., 12:00 PM, 16:30)
- **VENUE**: Location (optional)

## 🎯 Next Steps

1. **Start both servers** using the instructions above
2. **Open http://localhost:3000** in your browser
3. **Upload the sample Excel file** to test
4. **Explore the optimization features**
5. **Try with your own timetable data**

## 📚 Additional Resources

- `README_SETUP.md` - Detailed setup instructions
- `CLI_USAGE.md` - Command-line interface documentation  
- `README_WEB.md` - Web application documentation

---

**🎉 You're all set! The Timetable Optimizer is ready to help you create the perfect class schedule.**