# Advanced Features Guide

This document describes the advanced features added to the Timetable Optimizer web application.

## 🚀 New Features Overview

### 1. Export to Google Calendar
- **ICS File Download**: Generate calendar files compatible with Google Calendar, Outlook, and Apple Calendar
- **Direct Google Calendar Integration**: Open events directly in Google Calendar
- **Recurring Events**: Automatically creates weekly recurring events for the entire semester (16 weeks)
- **Detailed Event Information**: Includes subject name, section, venue, and class details

### 2. Enhanced PDF Export
- **A4 Format**: Professional PDF layout optimized for A4 paper size
- **Recommendation Selection**: Choose which specific recommendation to export
- **Comprehensive Content**: Includes weekly schedule table, score breakdown, and summary statistics
- **Print-Ready**: Optimized for printing with proper margins and formatting

### 3. Block Time Slots
- **Custom Time Blocking**: Block specific time slots to prevent classes from being scheduled
- **Visual Interface**: Intuitive drag-and-drop style interface for adding time blocks
- **Quick Block Options**: Pre-defined buttons for common blocking scenarios (8 AM, lunch time, Friday, etc.)
- **Conflict Prevention**: Automatically prevents overlapping time blocks
- **Color-Coded Display**: Visual representation of blocked time slots with different colors for different times

### 4. Manual Course Entry
- **Add Missing Courses**: Manually add courses that aren't in your uploaded timetable
- **Multiple Class Sessions**: Support for courses with multiple weekly sessions
- **Venue Information**: Include classroom/location details for each session
- **Integration with Optimization**: Manual courses are seamlessly integrated into the optimization process
- **Validation**: Prevents duplicate courses and validates time formats

## 📱 User Interface Enhancements

### Updated Optimize Page
- **Tabbed Interface**: Organized features in easy-to-navigate tabs
- **Real-time Feedback**: Live updates showing selected subjects, blocked slots, and manual courses
- **Enhanced Summary**: Comprehensive overview of all optimization parameters
- **Visual Indicators**: Color-coded badges and alerts for different types of data

### Enhanced Results Page
- **Export Options Card**: Dedicated section for all export functionality
- **Recommendation Selection**: Dropdown to choose which recommendation to export
- **Quick Actions**: One-click export buttons for common operations
- **Progress Indicators**: Visual feedback during export operations

## 🔧 Technical Implementation

### Frontend Components

#### BlockTimeSlots Component
```typescript
interface TimeSlot {
  day: string;
  startTime: string;
  endTime: string;
}
```
- Manages blocked time slots with validation
- Provides quick block options for common scenarios
- Integrates with the optimization process

#### ManualAddCourse Component
```typescript
interface Course {
  code: string;
  name: string;
  section: string;
  classes: CourseClass[];
}
```
- Form-based course entry with validation
- Support for multiple class sessions per course
- Real-time conflict detection

#### ExportOptions Component
- PDF export with jsPDF library
- ICS calendar file generation
- Google Calendar direct integration
- Recommendation selection interface

### Backend Integration

#### Enhanced API Endpoints
- **POST /api/optimize**: Now accepts blocked time slots and manual courses
- **Blocked Time Slots**: Integrated into constraint solving
- **Manual Courses**: Added to timetable data before optimization

#### Data Processing
```python
# Manual courses integration
manual_lines = []
for course in manual_courses:
    for cls in course['classes']:
        line = f"{course['code']} {course['name']} {course['section']} {cls['day']} {cls['start_time']}-{cls['end_time']} {cls['venue']}"
        manual_lines.append(line)

if manual_lines:
    timetable_text += '\n' + '\n'.join(manual_lines)
```

## 📋 Usage Instructions

### 1. Using Block Time Slots

1. **Navigate to Optimize Page**: Go to the optimization page after uploading your timetable
2. **Find Block Time Slots Section**: Located at the top of the page
3. **Add Individual Blocks**:
   - Select day, start time, and end time
   - Click "Add Block" to create the time block
4. **Use Quick Options**:
   - "Block 8 AM": Blocks 8-9 AM across all weekdays
   - "Block Lunch": Blocks 12-1 PM across all weekdays
   - "Block 5-6 PM": Blocks 5-6 PM across all weekdays
   - "Block Friday": Blocks entire Friday
5. **Manage Blocks**: Remove individual blocks or clear all blocks

### 2. Adding Manual Courses

1. **Click "Add New Course"**: In the Manual Course Entry section
2. **Enter Course Details**:
   - Course Code (e.g., MATH2001)
   - Course Name (e.g., Calculus I)
   - Section (e.g., A01)
3. **Add Class Sessions**:
   - Select day, start time, end time, and venue
   - Click "Add Class" for each session
   - Add multiple sessions for the same course
4. **Save Course**: Click "Save Course" when all sessions are added
5. **Review**: Manual courses appear in the summary and are included in optimization

### 3. Exporting Results

#### PDF Export
1. **Go to Results Page**: After optimization is complete
2. **Find Export Options**: Located above the recommendations
3. **Select Recommendation**: Choose which recommendation to export
4. **Click "Export to PDF"**: Opens export dialog
5. **Confirm Export**: Click "Export PDF" to download

#### Google Calendar Export
1. **Click "Export to Calendar"**: In the export options
2. **Set Semester Start Date**: Choose the Monday of your first week
3. **Choose Export Method**:
   - **Download ICS**: Downloads calendar file for manual import
   - **Open in Google**: Opens events directly in Google Calendar
4. **Import to Calendar**: Follow your calendar app's import process

## 🎨 Visual Design

### Color Coding System
- **Orange**: Early morning classes (before 9 AM)
- **Green**: Morning classes (9 AM - 12 PM)
- **Blue**: Afternoon classes (12 PM - 5 PM)
- **Purple**: Evening classes (after 5 PM)
- **Red**: Blocked time slots
- **Gray**: Empty/available time slots

### Responsive Design
- **Mobile Optimized**: All new features work seamlessly on mobile devices
- **Touch Friendly**: Large buttons and touch targets for mobile users
- **Adaptive Layouts**: Components adjust to different screen sizes

## 🔒 Data Handling

### Session Management
- **Browser Storage**: Uses sessionStorage for temporary data persistence
- **No Server Storage**: Manual courses and blocked slots are stored client-side
- **Privacy Focused**: No personal data is permanently stored on servers

### Validation & Error Handling
- **Input Validation**: All user inputs are validated before processing
- **Conflict Detection**: Prevents overlapping time blocks and duplicate courses
- **Error Messages**: Clear, actionable error messages for all failure scenarios
- **Graceful Degradation**: Features degrade gracefully if dependencies are unavailable

## 🚀 Performance Considerations

### Optimization Impact
- **Blocked Time Slots**: Reduces search space, potentially improving performance
- **Manual Courses**: Minimal impact on optimization performance
- **Export Operations**: Client-side processing for fast export generation

### Memory Usage
- **Efficient Storage**: Optimized data structures for minimal memory usage
- **Cleanup**: Automatic cleanup of temporary data and resources
- **Lazy Loading**: Components load only when needed

## 🔮 Future Enhancements

### Planned Features
- **Recurring Block Patterns**: Save and reuse common blocking patterns
- **Course Templates**: Save manual course templates for reuse
- **Batch Export**: Export multiple recommendations at once
- **Calendar Sync**: Two-way sync with calendar applications
- **Advanced Filtering**: Filter recommendations by specific criteria

### Integration Opportunities
- **LMS Integration**: Direct integration with learning management systems
- **University APIs**: Automatic course data fetching from university systems
- **Mobile App**: Native mobile application with offline capabilities

## 📞 Support & Troubleshooting

### Common Issues

#### Export Not Working
- **Check Browser Compatibility**: Ensure modern browser with JavaScript enabled
- **Popup Blockers**: Disable popup blockers for Google Calendar integration
- **File Downloads**: Check browser download settings

#### Manual Courses Not Appearing
- **Validation Errors**: Check for validation error messages
- **Duplicate Detection**: Ensure course code and section combination is unique
- **Time Format**: Verify time format matches expected pattern

#### Blocked Slots Not Applied
- **Optimization Parameters**: Ensure blocked slots are saved before optimization
- **Time Conflicts**: Check for conflicts between blocked slots and available classes
- **Browser Storage**: Clear browser cache if issues persist

### Getting Help
- **Documentation**: Refer to this guide and the main README
- **Error Messages**: Pay attention to specific error messages for troubleshooting
- **Browser Console**: Check browser developer console for technical errors

## 📊 Analytics & Metrics

### Usage Tracking (Privacy-Focused)
- **Feature Usage**: Track which features are most commonly used
- **Export Formats**: Monitor preferred export formats
- **Error Rates**: Track and improve error scenarios
- **Performance Metrics**: Monitor export and optimization performance

### No Personal Data
- **Anonymous Usage**: All tracking is anonymous and aggregated
- **No Course Data**: Course content and personal schedules are not tracked
- **Local Processing**: All sensitive operations happen client-side

---

This advanced features guide provides comprehensive information about the new capabilities added to the Timetable Optimizer. For basic usage instructions, refer to the main README file.