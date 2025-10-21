# User-specific configuration for Bot AI Assistant
# This file contains personalized settings for Taher Farg

import os

# User Information
USER_NAME = "Taher Farg"
USER_FIRST_NAME = "Taher"
USER_PATH = r"C:\Users\U"

# Common User Directories
USER_DESKTOP = os.path.join(USER_PATH, "Desktop")
USER_DOCUMENTS = os.path.join(USER_PATH, "Documents")
USER_DOWNLOADS = os.path.join(USER_PATH, "Downloads")
USER_PICTURES = os.path.join(USER_PATH, "Pictures")
USER_VIDEOS = os.path.join(USER_PATH, "Videos")
USER_MUSIC = os.path.join(USER_PATH, "Music")

# Bot AI Assistant directories
BOT_HOME = os.path.join(USER_DESKTOP, "Bot")
SCREENSHOTS_DIR = os.path.join(BOT_HOME, "screenshots")
MEMORY_FILE = os.path.join(BOT_HOME, "Bot_memory.json")

# User Preferences (can be customized)
PREFERRED_VOICE = "jamie"
VOICE_RATE = 180
VOICE_VOLUME = 1.0
WAKE_WORD = "bot"

# Common Applications Paths (Windows-specific for user Taher)
COMMON_APPS = {
    "chrome": "chrome",
    "firefox": "firefox", 
    "edge": "msedge",
    "notepad": "notepad",
    "calculator": "calc",
    "explorer": "explorer",
    "cmd": "cmd",
    "powershell": "powershell",
    "vscode": "code",
    "word": "winword",
    "excel": "excel"
}

def get_user_info():
    """Get user information dictionary"""
    return {
        "name": USER_NAME,
        "first_name": USER_FIRST_NAME,
        "user_path": USER_PATH,
        "desktop": USER_DESKTOP,
        "documents": USER_DOCUMENTS,
        "downloads": USER_DOWNLOADS,
        "pictures": USER_PICTURES,
        "videos": USER_VIDEOS,
        "music": USER_MUSIC
    }

def get_greeting():
    """Get personalized greeting"""
    import datetime
    hour = datetime.datetime.now().hour
    
    if 5 <= hour < 12:
        time_greeting = "Good morning"
    elif 12 <= hour < 17:
        time_greeting = "Good afternoon"
    elif 17 <= hour < 22:
        time_greeting = "Good evening"
    else:
        time_greeting = "Good night"
    
    return f"{time_greeting}, {USER_FIRST_NAME}, sir."

def ensure_directories():
    """Ensure all necessary directories exist"""
    directories = [SCREENSHOTS_DIR]
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
