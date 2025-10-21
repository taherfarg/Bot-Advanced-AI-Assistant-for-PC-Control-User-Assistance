"""
Configuration Manager for Bot AI Assistant
Provides easy settings management, calibration, and customization
"""

import json
import os
import shutil
from datetime import datetime
from typing import Dict, Any, Optional, List
import logging

# Configuration files
BOT_CONFIG_FILE = "bot_config.json"
CONFIG_BACKUP_DIR = "config_backups"

# Default configuration
DEFAULT_CONFIG = {
    "voice": {
        "wake_word": "bot",
        "preferred_voice": "jamie",
        "voice_rate": 180,
        "voice_volume": 1.0,
        "language": "en-US"
    },
    "microphone": {
        "device_index": None,
        "energy_threshold": 4000,
        "pause_threshold": 2.5,
        "dynamic_energy_threshold": False,
        "phrase_time_limit": 15,
        "timeout": 15
    },
    "behavior": {
        "conversation_timeout": 30,
        "auto_confirm_safe_operations": True,
        "verbose_mode": False,
        "friendly_mode": True
    },
    "assistant": {
        "user_name": "User",
        "assistant_name": "Bot",
        "greeting_style": "formal",  # formal, casual, professional
        "response_length": "balanced"  # concise, balanced, detailed
    },
    "advanced": {
        "llm_model": "gpt-oss:20b",
        "llm_reasoning": False,
        "max_tool_retries": 3,
        "enable_proactive_suggestions": True
    }
}

class ConfigManager:
    """Manages Bot AI Assistant configuration"""
    
    def __init__(self):
        self.config = self.load_config()
        self.ensure_backup_dir()
    
    def load_config(self) -> Dict[str, Any]:
        """Load configuration from file"""
        if os.path.exists(BOT_CONFIG_FILE):
            try:
                with open(BOT_CONFIG_FILE, 'r', encoding='utf-8') as f:
                    loaded_config = json.load(f)
                # Merge with defaults to add any new settings
                return self._merge_configs(DEFAULT_CONFIG, loaded_config)
            except Exception as e:
                logging.error(f"Error loading config: {e}")
                return DEFAULT_CONFIG.copy()
        return DEFAULT_CONFIG.copy()
    
    def _merge_configs(self, default: Dict, loaded: Dict) -> Dict:
        """Merge loaded config with defaults to add missing settings"""
        result = default.copy()
        for key, value in loaded.items():
            if key in result and isinstance(value, dict) and isinstance(result[key], dict):
                result[key] = self._merge_configs(result[key], value)
            else:
                result[key] = value
        return result
    
    def save_config(self) -> bool:
        """Save configuration to file"""
        try:
            with open(BOT_CONFIG_FILE, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=2, ensure_ascii=False)
            logging.info("Configuration saved successfully")
            return True
        except Exception as e:
            logging.error(f"Error saving config: {e}")
            return False
    
    def ensure_backup_dir(self):
        """Ensure backup directory exists"""
        if not os.path.exists(CONFIG_BACKUP_DIR):
            os.makedirs(CONFIG_BACKUP_DIR, exist_ok=True)
    
    def backup_config(self, backup_name: Optional[str] = None) -> str:
        """Create a backup of current configuration"""
        try:
            if backup_name is None:
                backup_name = f"config_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            
            backup_path = os.path.join(CONFIG_BACKUP_DIR, backup_name)
            
            with open(backup_path, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=2, ensure_ascii=False)
            
            logging.info(f"Configuration backed up to {backup_path}")
            return backup_path
        except Exception as e:
            logging.error(f"Error backing up config: {e}")
            raise
    
    def restore_config(self, backup_path: str) -> bool:
        """Restore configuration from backup"""
        try:
            if not os.path.exists(backup_path):
                raise FileNotFoundError(f"Backup file not found: {backup_path}")
            
            with open(backup_path, 'r', encoding='utf-8') as f:
                backup_config = json.load(f)
            
            self.config = backup_config
            self.save_config()
            
            logging.info(f"Configuration restored from {backup_path}")
            return True
        except Exception as e:
            logging.error(f"Error restoring config: {e}")
            return False
    
    def list_backups(self) -> List[Dict[str, str]]:
        """List all available configuration backups"""
        try:
            if not os.path.exists(CONFIG_BACKUP_DIR):
                return []
            
            backups = []
            for filename in os.listdir(CONFIG_BACKUP_DIR):
                if filename.endswith('.json'):
                    filepath = os.path.join(CONFIG_BACKUP_DIR, filename)
                    stat = os.stat(filepath)
                    backups.append({
                        "name": filename,
                        "path": filepath,
                        "size": stat.st_size,
                        "created": datetime.fromtimestamp(stat.st_ctime).isoformat()
                    })
            
            # Sort by creation time, newest first
            backups.sort(key=lambda x: x['created'], reverse=True)
            return backups
        except Exception as e:
            logging.error(f"Error listing backups: {e}")
            return []
    
    def get_setting(self, category: str, key: str) -> Any:
        """Get a specific setting value"""
        if category in self.config and key in self.config[category]:
            return self.config[category][key]
        return None
    
    def set_setting(self, category: str, key: str, value: Any) -> bool:
        """Set a specific setting value"""
        try:
            if category not in self.config:
                self.config[category] = {}
            
            old_value = self.config[category].get(key)
            self.config[category][key] = value
            
            if self.save_config():
                logging.info(f"Setting updated: {category}.{key} = {value} (was {old_value})")
                return True
            return False
        except Exception as e:
            logging.error(f"Error setting config: {e}")
            return False
    
    def get_all_settings(self) -> Dict[str, Any]:
        """Get all current settings"""
        return self.config.copy()
    
    def reset_to_defaults(self) -> bool:
        """Reset all settings to defaults"""
        try:
            # Create backup before reset
            self.backup_config("pre_reset_backup.json")
            
            self.config = DEFAULT_CONFIG.copy()
            self.save_config()
            
            logging.info("Configuration reset to defaults")
            return True
        except Exception as e:
            logging.error(f"Error resetting config: {e}")
            return False
    
    def export_config(self, export_path: str) -> bool:
        """Export configuration to a specific location"""
        try:
            with open(export_path, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=2, ensure_ascii=False)
            
            logging.info(f"Configuration exported to {export_path}")
            return True
        except Exception as e:
            logging.error(f"Error exporting config: {e}")
            return False
    
    def import_config(self, import_path: str) -> bool:
        """Import configuration from a file"""
        try:
            # Backup current config before import
            self.backup_config("pre_import_backup.json")
            
            with open(import_path, 'r', encoding='utf-8') as f:
                imported_config = json.load(f)
            
            # Merge with defaults to ensure all required settings exist
            self.config = self._merge_configs(DEFAULT_CONFIG, imported_config)
            self.save_config()
            
            logging.info(f"Configuration imported from {import_path}")
            return True
        except Exception as e:
            logging.error(f"Error importing config: {e}")
            return False

# Global config manager instance
config_manager = ConfigManager()

def get_config() -> Dict[str, Any]:
    """Get current configuration"""
    return config_manager.get_all_settings()

def update_setting(category: str, key: str, value: Any) -> bool:
    """Update a specific setting"""
    return config_manager.set_setting(category, key, value)

def get_setting(category: str, key: str) -> Any:
    """Get a specific setting"""
    return config_manager.get_setting(category, key)

