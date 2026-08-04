# YouTube Video Downloader - Enhanced Agent Prompt

## Primary Objective
Develop a user-friendly Python application that allows users to download YouTube videos by pasting links. The application should deliver a premium, modern experience with an intuitive interface and robust functionality.

---

## Visual Design Specifications

### Theme & Aesthetics
- **Color Palette**: Dark theme with navy blue (#1a1f3a), light gray (#e8e8e8), and pure white (#ffffff)
- **Layout**: Minimalist design with clean spacing and smooth transitions
- **Typography**: Modern, readable fonts (Sans-serif preferred)
- **Overall Feel**: Professional, sleek, and modern

---

## User Interface Components

### Header Section
- **Logo**: Branded icon or application logo (top-left)
- **Title**: "YouTube Video Downloader" displayed prominently
- **Settings Button**: Gear icon (top-right) for accessing application settings

### Sidebar Navigation
- **Navigation Items**:
  - 🏠 **Home**: Main download interface
  - 📁 **Gallery**: View downloaded videos with thumbnails
  - ⚙️ **Settings**: Application preferences and configurations
- **Visual Indicators**: Highlight active section
- **Collapsible**: Option to collapse/expand sidebar for more screen space

### Main Section - Download Interface
- **Input Field**: Text box for pasting YouTube links with placeholder "Paste YouTube link here..."
- **Quality Settings**: Dropdown menu for selecting download quality
  - High (1080p or best available)
  - Medium (720p)
  - Low (480p)
  - Audio Only (MP3 format)
- **Download Button**: Primary CTA button with hover effects and animations
- **Progress Bar**: Visual progress indicator during download with percentage display
- **Status Notification Area**: Real-time feedback messages (downloading, completed, failed)

---

## Gallery Functionality

### Grid Gallery Display
- **Responsive Layout**: Adapts to different screen sizes
- **Video Cards**: Each card displays:
  - Video thumbnail image
  - Video title
  - Duration
  - File size
  - Download date
- **Action Buttons** (on hover):
  - ▶️ Play: Open video in default media player
  - 🗑️ Delete: Remove video from storage (with confirmation)
  - 📋 Copy Path: Copy file path to clipboard
  - 📤 Open Folder: Reveal in file explorer

### Search & Filter
- Search bar to find videos by title
- Filter options: by date, quality, duration, or file size

---

## User Experience Enhancements

### Visual Feedback Mechanisms
- **Progress Indicators**:
  - Animated progress bar during download
  - Percentage text display
  - Animated dots or spinner for long operations
  
- **Success/Error Messages**:
  - Green success toast notifications: "Video downloaded successfully!"
  - Red error notifications with specific error details
  - Yellow warning notifications for potential issues
  - Auto-dismiss after 5-10 seconds
  
- **Loading States**: 
  - Disabled input during active download
  - Button state changes (enabled → downloading → completed)

### Animations
- Smooth transitions between pages/sections
- Button hover effects and clicks animations
- Gallery card hover effects
- Progress bar animations

---

## Technical Requirements

### Backend Framework
- **Language**: Python 3.8+
- **GUI Framework**: PyQt5 for cross-platform compatibility
- **Video Download Library**: yt-dlp for robust YouTube video downloading
- **Audio Processing**: FFmpeg integration for audio extraction

### Error Handling & Validation
- Validate YouTube URL format before download
- Handle network timeouts gracefully with retry logic
- Manage invalid/unavailable videos with user-friendly error messages
- Handle missing dependencies (FFmpeg) with helpful installation instructions
- Implement connection error recovery

### Download Management
- Multi-threaded downloads to prevent UI freezing
- Support for batch downloads (queue system)
- Pause/resume functionality
- Download history tracking

---

## Storage and Configuration

### File Organization
- **Default Downloads Folder**: `/downloads` (relative to application)
- **Alternative Paths**: Allow users to configure custom download locations
- **File Naming**: Auto-generate descriptive filenames with timestamps

### Configuration Settings (Settings Menu)
- **Download Location**: Browse and select custom save folder
- **Download Quality**: Set default quality preference
- **Auto-play**: Toggle to auto-open videos after download
- **Auto-delete**: Option to auto-delete videos after X days
- **Theme**: Light/Dark mode toggle
- **Notifications**: Enable/disable desktop notifications
- **Update Check**: Auto-check for application updates

### Persistent Storage
- Store user preferences in configuration file (JSON or INI)
- Maintain download history database
- Cache video thumbnails locally

---

## Icons & Animations

### High-Quality Icons
- Use professional vector icons (Material Design Icons or Font Awesome)
- Consistent icon sizing and styling
- Icons for: home, gallery, settings, download, play, delete, copy, folder, search, etc.

### Smooth Animations
- Download progress bar animation (0-100%)
- Button click ripple effects
- Gallery card entrance animations
- Page transitions with fade/slide effects
- Loading spinner for long operations

---

## Executable Application

### Packaging & Distribution
- **Build Tool**: PyInstaller or similar
- **Output**: Windows .exe file (standalone executable)
- **Installation**: No dependencies required from users
- **Portability**: Works on any Windows PC without Python installation
- **File Size**: Optimize to reasonable size (<200MB preferred)
- **Auto-Updater**: Optional built-in update mechanism

### Application Metadata
- **Application Name**: YouTube Video Downloader
- **Version**: 1.0.0 (follow semantic versioning)
- **Publisher**: Your Organization
- **Icon**: Professional application icon
- **File Description**: "Download YouTube videos with ease"

---

## Additional Features (Premium Enhancements)

### Advanced Features
- **Batch Downloading**: Download multiple videos from a playlist or list
- **Format Conversion**: Convert downloaded videos to different formats
- **Video Information**: Display detailed video metadata (uploader, description, etc.)
- **Favorites**: Star/bookmark favorite videos
- **Export**: Export download history or create video lists
- **Shortcuts**: Keyboard shortcuts for common actions

### Performance Optimizations
- Efficient memory usage during downloads
- Cache management for thumbnails
- Database indexing for fast searches
- Lazy loading for gallery items

### Security & Privacy
- HTTPS connections only
- No tracking or telemetry
- Secure storage of configuration files
- User data protection

---

## Development Workflow

1. **Setup**: Initialize project structure with proper organization
2. **Core Download Engine**: Implement yt-dlp integration
3. **UI Development**: Build PyQt5 interface with all components
4. **Gallery System**: Implement video gallery with thumbnails
5. **Settings System**: Create settings panel and persistence
6. **Error Handling**: Comprehensive error management
7. **Testing**: Test all features and edge cases
8. **Packaging**: Build standalone .exe using PyInstaller
9. **Documentation**: Create user guide and documentation
10. **Distribution**: Prepare for release

---

## Success Criteria

- ✅ Application downloads YouTube videos without errors
- ✅ Modern, professional UI with dark theme
- ✅ Responsive gallery with thumbnail display
- ✅ Customizable quality settings
- ✅ Real-time progress feedback
- ✅ Comprehensive error handling
- ✅ Standalone .exe executable
- ✅ No additional setup required on target PC
- ✅ Smooth animations and professional feel
- ✅ Persistent user settings and download history
