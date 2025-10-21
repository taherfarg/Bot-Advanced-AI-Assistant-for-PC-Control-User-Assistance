"""
Bot Configuration Management
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class BotConfig:
    """Bot configuration settings"""
    
    # Project paths
    PROJECT_ROOT = Path(__file__).parent.parent.parent.parent
    SRC_ROOT = PROJECT_ROOT / "src"
    CONFIG_DIR = PROJECT_ROOT / "config"
    DATA_DIR = PROJECT_ROOT / "data"
    
    # Bot settings
    TRIGGER_WORD = os.getenv("TRIGGER_WORD", "Bot")
    PAUSE_THRESHOLD = float(os.getenv("PAUSE_THRESHOLD", "2.5"))
    CONVERSATION_TIMEOUT = int(os.getenv("CONVERSATION_TIMEOUT", "30"))
    
    # Microphone settings
    MIC_INDEX = os.getenv("MIC_INDEX", None)
    ENERGY_THRESHOLD = int(os.getenv("ENERGY_THRESHOLD", "4000"))
    DYNAMIC_ENERGY_THRESHOLD = os.getenv("DYNAMIC_ENERGY_THRESHOLD", "False") == "True"
    
    # LLM settings
    OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "gpt-oss:20b")
    OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    
    # Data files
    MEMORY_FILE = str(DATA_DIR / "bot_memory.json")
    COMMAND_HISTORY_FILE = str(DATA_DIR / "command_history.json")
    CALENDAR_FILE = str(DATA_DIR / "calendar_data.json")
    SAFETY_CONFIG_FILE = str(DATA_DIR / "safety_config.json")
    BOT_CONFIG_FILE = str(DATA_DIR / "bot_config.json")
    
    # User settings
    USER_NAME = os.getenv("USER_NAME", "User")
    USER_DESKTOP = str(Path.home() / "Desktop")
    
    @classmethod
    def ensure_data_directories(cls):
        """Ensure all necessary directories exist"""
        cls.DATA_DIR.mkdir(parents=True, exist_ok=True)
        cls.CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        (cls.DATA_DIR / "config_backups").mkdir(exist_ok=True)
        (cls.DATA_DIR / "config_profiles").mkdir(exist_ok=True)
        (cls.DATA_DIR / "screenshots").mkdir(exist_ok=True)

