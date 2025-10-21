# 🤖 Bot – Advanced AI Assistant for PC Control & User Assistance

**Bot** is a sophisticated, voice-activated AI assistant designed to control your PC and provide comprehensive user assistance. Powered by a local LLM (Ollama) with extensive tool-calling capabilities, Bot can help you with system control, file management, web searches, weather, reminders, and much more!

> 🆕 **Version 2.0** - Now with professional project structure, Docker support, and 100+ tools!  
> See [PROJECT_STRUCTURE.md](PROJECT_STRUCTURE.md) for the new architecture.

---

## 🚀 Quick Start

### **Option 1: Traditional Run**
```bash
pip install -r requirements.txt
python main.py
```

### **Option 2: Docker (Recommended for Production)**
```bash
docker-compose up -d
docker-compose logs -f bot
```

### **Option 3: Make Commands**
```bash
make install    # Install dependencies
make run        # Run Bot
make docker-up  # Start with Docker
```

---

## 🚀 Enhanced Features

### 🎙️ **Core Voice System**
- 🗣 Voice-activated with customizable wake word (default: **"Bot"**)
- 🧠 Local language model (gpt-oss:20b via Ollama) 
- 🔊 Natural text-to-speech responses
- ⚡ Improved audio processing and recognition
- 💻 Full PC control and automation capabilities

### 🌍 **Time & Weather**
- 🕐 Get current time for 25+ major cities worldwide
- 🌤️ Real-time weather information (with API key)
- 🗓️ Date and timezone information

### 🔍 **Enhanced Web & Search**
- 🌐 Comprehensive web search with multiple results
- 📰 Latest news search by topic
- ❓ Quick factual answers and definitions
- 🔗 Smart website opening

### 💻 **System Control & Automation**
- 🖥️ Open applications (Calculator, Chrome, VS Code, etc.)
- 📊 System information (CPU, memory, disk usage)
- 🔊 Volume control (mute, unmute, up, down)
- ⚡ System power management (shutdown, restart, sleep)
- 🌐 Open websites and common platforms

### 🪟 **Advanced Window Control** *(NEW)*
- 📋 List all open windows and active applications
- 🔍 Get detailed information about windows
- ⬇️ Minimize, maximize, restore windows
- ❌ Close windows by name or current focus
- 🔄 Switch between applications seamlessly
- ↔️ Split-screen: snap windows left/right
- 🖥️ Multi-monitor support: move windows between displays
- 📐 Precise positioning and resizing
- 🎯 Window focus and activation management

### 📁 **Smart File Management**
- 📂 List files and folders in any directory
- 📁 Create, copy, and delete files/folders
- 🔍 Search for files by name
- 📱 Open file explorer at specific locations
- 💾 Support for Desktop, Documents, Downloads shortcuts

### 🧠 **Memory & Learning System**
- 🧠 Remember facts about you and preferences
- 📝 Set and manage reminders
- ⚙️ Store user preferences
- 📚 Recall stored information
- 🗑️ Clear specific memory types

### 👁️ **Advanced Screen Reading**
- 📺 Comprehensive screen analysis and description
- 📄 Extract and read all text from screen
- 🔍 Analyze specific screen elements or areas
- 🖼️ Active window content analysis
- 🎨 UI element identification
- 🖥️ Application detection

### 🧠 **Advanced AI Intelligence**
- 🎭 Emotion detection and sentiment analysis from voice
- 🤖 Proactive system monitoring and suggestions
- 🔗 Smart task chaining and automation rules
- 🔮 Predictive user needs based on patterns
- 📊 Complex problem-solving with step-by-step reasoning
- 🎯 Strategic planning and decision matrix analysis
- 💭 Advanced conversation context and memory
- 🔄 Adaptive learning from user behavior

### 🎭 **Emotional Intelligence**
- 😊 Voice emotion detection (happy, frustrated, excited, etc.)
- 🎯 Adaptive response styles based on user mood
- 💬 Intelligent conversation continuity
- ⏸️ Smart interruption handling with context preservation

### 🎯 **Productivity Tools**
- 📸 Take screenshots
- 👁️ OCR text recognition from images
- 🎬 Matrix mode (fun terminal animation)
- 🌐 Network device scanning

### 🛡️ **Safety & Reliability** *(NEW)*
- 🔒 Operation confirmation for dangerous actions
- 📊 Comprehensive operation logging and error tracking
- 🔄 Automatic retry with fallback mechanisms
- ⛔ Safe mode to block all dangerous operations
- 📝 Detailed error messages with technical logging

### ⚙️ **Configuration Management** *(NEW)*
- 🎛️ Easy voice-based settings control
- 💾 Backup and restore configurations
- 🎤 Interactive microphone calibration wizard
- 🔊 Voice customization (speed, volume, voice selection)
- 📤 Import/export settings
- 📦 Profile system for different scenarios (work, gaming, relaxed)
- 🎙️ Voice testing before selection
- 🧙 Interactive setup wizard for first-time users

### 🔧 **Process Manager** *(NEW)*
- 📊 Real-time process monitoring with CPU/memory usage
- 🔍 Search and find processes by name
- ❌ Terminate processes safely with logging
- 🚀 Startup program management
- ⚙️ Windows service control (start, stop, restart)
- 📈 System resource statistics
- 🎯 Detailed process information and analytics

### 🔔 **Notification & Feedback System** *(NEW)*
- 📬 Windows toast notifications
- 🔊 System sound effects for feedback
- ✅ Success/error/warning/info notifications
- 🎤 Command confirmation feedback
- 📜 Notification history
- 🔕 Toggle notifications and sounds

### 📜 **Command History & Shortcuts** *(NEW)*
- 📋 Command history logging and search
- 🔄 Repeat last command
- ⚡ Custom command aliases and shortcuts
- 🎬 Macro recording and playback
- 📊 Command usage statistics
- 🔍 Search command history
- 💾 Persistent alias and macro storage

### 📅 **Calendar & Task Management** *(NEW)*
- 📅 Calendar event scheduling
- ✅ Task and todo list management
- 🔴 Priority levels (high, medium, low)
- ⏰ Due dates and deadline tracking
- ⚠️ Overdue task alerts
- 📊 Productivity statistics
- 🗓️ Natural language date parsing

---


## ▶️ How It Works (`main.py`)

1. **Startup & local LLM Setup**
   - Initializes a local Ollama model (`gpt-oss:20b`) via `ChatOllama`
   - Registers all PC control and assistance tools using LangChain

2. **Wake Word Listening**
   - Listens via microphone (e.g., `device_index=0`)
   - If it hears the wake word **"Bot"**, it enters "conversation mode"

3. **Voice Command Handling**
   - Records the user's spoken command
   - Passes the command to the LLM, which may invoke appropriate tools
   - Responds using `pyttsx3` text-to-speech (with optional custom voice)

4. **Timeout**
   - If the user is inactive for more than 30 seconds in conversation mode, it resets to wait for the wake word again.

---

## 🤖 How To Start Bot

1. **Install Dependencies**  
   Make sure you have installed all required dependencies listed in `requirements.txt`:
   ```bash
   pip install -r requirements.txt
   ```

2. **Set Up the Local Model**  
   Ensure you have the `gpt-oss:20b` model available in Ollama:
   ```bash
   ollama pull gpt-oss:20b
   ```

3. **Run Bot**  
   Start the assistant by running:
   ```bash
   python main.py
   ```

---

## 🗣️ **Example Voice Commands**

### 🌍 **Time & Weather**
- *"Bot, what time is it in Tokyo?"*
- *"What's the time in New York?"*
- *"Get weather for London"* (requires API key)

### 🔍 **Web & Search**
- *"Search for Python tutorials"*
- *"Get latest AI news"*
- *"What is machine learning?"*
- *"Open Google"*

### 💻 **PC Control & System Management**
- *"Open calculator"*
- *"Show system information"*
- *"Mute volume"*
- *"Open VS Code"*
- *"Restart computer in 5 minutes"*
- *"Monitor my PC performance"*

### 🪟 **Advanced Window Control** *(NEW)*
- *"List all open windows"* - See all running windows
- *"What window is active?"* - Get info about current window
- *"Minimize this window"* - Minimize current or specific window
- *"Maximize Chrome"* - Maximize a window by name
- *"Restore Visual Studio Code"* - Return window to normal size
- *"Close this window"* - Close active window
- *"Switch to Notepad"* - Focus on a specific window
- *"Snap window left"* - Split-screen: snap to left half
- *"Snap window right"* - Split-screen: snap to right half
- *"List monitors"* - Show all connected displays
- *"Move window to monitor 2"* - Move to specific display
- *"Move window to position 100 200"* - Set exact position
- *"Resize window to 1920 by 1080"* - Set exact size

### 📁 **File Management**
- *"List files on desktop"*
- *"Create folder called Projects"*
- *"Find files containing report"*
- *"Open file explorer"*

### 🧠 **Memory & Learning**
- *"Remember my name is John"*
- *"Set reminder to call mom"*
- *"What's my name?"*
- *"Show my reminders"*
- *"My favorite color is blue"*

### 👁️ **Screen Reading**
- *"What's on my screen?"*
- *"Read my screen"*
- *"Describe what you see"*
- *"Read the text on my screen"*
- *"What's in the top right corner?"*
- *"Describe the active window"*

### 🧠 **Advanced AI Features & PC Assistance**
- *"Analyze this problem for me"*
- *"Help me plan my project strategy"*
- *"Monitor my PC and suggest optimizations"*
- *"Chain these tasks together"*
- *"What patterns do you notice?"*
- *"Predict what I might need"*
- *"Automate my routine PC tasks"*
- *"Remember our conversation context"*

### 🎯 **Productivity**
- *"Take a screenshot"*
- *"Read text from the screen"*
- *"Enter matrix mode"*
- *"Show devices on network"*

### 🛡️ **Safety & Reliability**
- *"Enable safe mode"* - Block all dangerous operations
- *"Show safety status"* - View safety system status
- *"Show operation logs"* - See what Bot has been doing
- *"Show recent errors"* - View error history
- *"Disable safe mode"* - Allow operations with confirmation

### ⚙️ **Configuration Management**
- *"Show my settings"* - View all current settings
- *"Change wake word to Hey Bot"* - Customize activation word
- *"Set voice speed to 200"* - Adjust speaking rate
- *"Backup my settings"* - Create configuration backup
- *"Show configuration backups"* - List saved configs
- *"Reset to default settings"* - Restore factory defaults

### 🎤 **Advanced Voice & Profiles**
- *"List available voices"* - See all system voices
- *"Test voice with David"* - Test a voice before using it
- *"Create profile called work"* - Save settings as a profile
- *"Load gaming profile"* - Switch to a different profile
- *"List profiles"* - Show all saved profiles
- *"Create default profiles"* - Set up work/gaming/relaxed profiles
- *"Show voice tutorial"* - Learn about voice customization
- *"Calibrate my microphone"* - Run mic calibration

### 🔧 **Process Manager** *(NEW)*
- *"List all processes"* - View running processes with CPU/memory usage
- *"Show system stats"* - System resource statistics
- *"Find Chrome processes"* - Search for specific processes
- *"Kill process 1234"* - Terminate a process by PID
- *"Kill Chrome"* - Terminate processes by name
- *"List startup programs"* - View Windows autostart programs
- *"Remove OneDrive from startup"* - Disable startup program
- *"List Windows services"* - View all system services
- *"Start Windows Update service"* - Control services

### 🔔 **Notifications & Feedback** *(NEW)*
- *"Send me a notification that task is done"* - Desktop toast notification
- *"Play success sound"* - System sound effects
- *"Disable notifications"* - Toggle notifications
- *"Enable sound effects"* - Toggle sounds
- *"Show notification history"* - Recent notifications
- *"Show notification status"* - Current settings

### 📜 **Command History & Shortcuts** *(NEW)*
- *"Show command history"* - Recent commands
- *"Repeat last command"* - Run previous command again
- *"Create alias 'stats' for 'show system stats'"* - Create shortcut
- *"List all aliases"* - View saved shortcuts
- *"Start recording macro 'morning_routine'"* - Record command sequence
- *"Stop recording macro"* - Finish macro
- *"Run macro 'morning_routine'"* - Execute saved macro
- *"Show command statistics"* - Usage analytics

### 📅 **Calendar & Tasks** *(NEW)*
- *"Add event Team Meeting tomorrow at 3pm"* - Schedule calendar event
- *"What's on my calendar today?"* - Today's events
- *"Show upcoming events"* - Next 7 days
- *"Add task Finish report with high priority"* - Create todo
- *"Show my tasks"* - View task list
- *"Complete task Buy groceries"* - Mark task done
- *"Show overdue tasks"* - Late tasks
- *"Show upcoming deadlines"* - Tasks due soon
- *"Calendar statistics"* - Productivity stats

---

