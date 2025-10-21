"""
LangChain tools for Configuration Management
Allows voice-based settings control
"""

from langchain.tools import tool
from tools.config_manager import config_manager, get_config, update_setting, get_setting
import json

@tool("show_bot_settings", return_direct=True)
def show_bot_settings(category: str = "all") -> str:
    """
    Show current Bot configuration settings.
    Categories: 'all', 'voice', 'microphone', 'behavior', 'assistant', 'advanced'
    
    Examples:
    - "Show my settings"
    - "What are the current settings?"
    - "Show voice settings"
    - "Show microphone configuration"
    """
    try:
        config = get_config()
        
        if category == "all":
            result = "⚙️ **Bot AI Assistant Configuration:**\n\n"
            
            # Voice Settings
            result += "🎤 **Voice Settings:**\n"
            voice = config.get('voice', {})
            result += f"  Wake Word: {voice.get('wake_word', 'bot')}\n"
            result += f"  Preferred Voice: {voice.get('preferred_voice', 'jamie')}\n"
            result += f"  Voice Rate: {voice.get('voice_rate', 180)}\n"
            result += f"  Voice Volume: {voice.get('voice_volume', 1.0)}\n"
            result += f"  Language: {voice.get('language', 'en-US')}\n\n"
            
            # Microphone Settings
            result += "🎙️ **Microphone Settings:**\n"
            mic = config.get('microphone', {})
            result += f"  Energy Threshold: {mic.get('energy_threshold', 4000)}\n"
            result += f"  Pause Threshold: {mic.get('pause_threshold', 2.5)}s\n"
            result += f"  Phrase Time Limit: {mic.get('phrase_time_limit', 15)}s\n"
            result += f"  Timeout: {mic.get('timeout', 15)}s\n\n"
            
            # Behavior Settings
            result += "🤖 **Behavior Settings:**\n"
            behavior = config.get('behavior', {})
            result += f"  Conversation Timeout: {behavior.get('conversation_timeout', 30)}s\n"
            result += f"  Friendly Mode: {behavior.get('friendly_mode', True)}\n"
            result += f"  Verbose Mode: {behavior.get('verbose_mode', False)}\n\n"
            
            # Assistant Settings
            result += "👤 **Assistant Settings:**\n"
            assistant = config.get('assistant', {})
            result += f"  User Name: {assistant.get('user_name', 'User')}\n"
            result += f"  Assistant Name: {assistant.get('assistant_name', 'Bot')}\n"
            result += f"  Greeting Style: {assistant.get('greeting_style', 'formal')}\n"
            result += f"  Response Length: {assistant.get('response_length', 'balanced')}\n"
            
            return result
        else:
            if category in config:
                result = f"⚙️ **{category.title()} Settings:**\n\n"
                for key, value in config[category].items():
                    result += f"  {key.replace('_', ' ').title()}: {value}\n"
                return result
            else:
                return f"Unknown category: {category}. Available: voice, microphone, behavior, assistant, advanced"
    
    except Exception as e:
        return f"Error showing settings: {str(e)}"

@tool("update_bot_setting", return_direct=True)
def update_bot_setting(category: str, setting_name: str, value: str) -> str:
    """
    Update a specific Bot setting.
    
    Args:
        category: Setting category (voice, microphone, behavior, assistant, advanced)
        setting_name: Name of the setting to update
        value: New value for the setting
    
    Examples:
    - "Set wake word to hey bot"
    - "Change voice rate to 200"
    - "Set pause threshold to 3"
    - "Update user name to John"
    """
    try:
        # Convert value to appropriate type
        converted_value = value
        
        # Try to convert to number if applicable
        try:
            if '.' in value:
                converted_value = float(value)
            else:
                converted_value = int(value)
        except:
            # Check for boolean
            if value.lower() in ['true', 'yes', 'on', 'enabled']:
                converted_value = True
            elif value.lower() in ['false', 'no', 'off', 'disabled']:
                converted_value = False
            else:
                converted_value = value
        
        # Update the setting
        success = update_setting(category, setting_name, converted_value)
        
        if success:
            return f"✅ Setting updated: {category}.{setting_name} = {converted_value}"
        else:
            return f"❌ Failed to update setting: {category}.{setting_name}"
    
    except Exception as e:
        return f"Error updating setting: {str(e)}"

@tool("change_wake_word", return_direct=True)
def change_wake_word(new_wake_word: str) -> str:
    """
    Change the wake word that activates Bot.
    
    Args:
        new_wake_word: New wake word to use
    
    Examples:
    - "Change wake word to Hey Bot"
    - "Set activation word to Computer"
    - "Update wake word to Assistant"
    """
    try:
        success = update_setting('voice', 'wake_word', new_wake_word.lower())
        
        if success:
            return f"✅ Wake word changed to '{new_wake_word}'. Restart Bot for this change to take effect."
        else:
            return "❌ Failed to change wake word."
    
    except Exception as e:
        return f"Error changing wake word: {str(e)}"

@tool("adjust_voice_speed", return_direct=True)
def adjust_voice_speed(speed: int) -> str:
    """
    Adjust Bot's voice speaking speed.
    
    Args:
        speed: Voice rate (100-300, default: 180)
    
    Examples:
    - "Speak faster" (will increase by 20)
    - "Slow down" (will decrease by 20)
    - "Set voice speed to 200"
    - "Change speaking rate to 150"
    """
    try:
        # Handle relative adjustments
        if speed == 0:  # This might be "faster" or "slower"
            current_rate = get_setting('voice', 'voice_rate') or 180
            return f"Current voice rate is {current_rate}. Please specify a number between 100-300."
        
        # Clamp speed to reasonable range
        speed = max(100, min(300, speed))
        
        success = update_setting('voice', 'voice_rate', speed)
        
        if success:
            return f"✅ Voice speed set to {speed}. Restart Bot for this change to take effect."
        else:
            return "❌ Failed to adjust voice speed."
    
    except Exception as e:
        return f"Error adjusting voice speed: {str(e)}"

@tool("backup_bot_config", return_direct=True)
def backup_bot_config(backup_name: str = "") -> str:
    """
    Create a backup of current Bot configuration.
    
    Args:
        backup_name: Optional name for the backup
    
    Examples:
    - "Backup my settings"
    - "Create configuration backup"
    - "Save current settings"
    """
    try:
        if backup_name:
            backup_path = config_manager.backup_config(f"{backup_name}.json")
        else:
            backup_path = config_manager.backup_config()
        
        return f"✅ Configuration backed up to: {backup_path}"
    
    except Exception as e:
        return f"Error backing up configuration: {str(e)}"

@tool("restore_bot_config", return_direct=True)
def restore_bot_config(backup_name: str) -> str:
    """
    Restore Bot configuration from a backup.
    
    Args:
        backup_name: Name of the backup to restore
    
    Examples:
    - "Restore settings from backup"
    - "Load previous configuration"
    """
    try:
        import os
        backup_path = os.path.join(config_manager.CONFIG_BACKUP_DIR, backup_name)
        
        if not backup_name.endswith('.json'):
            backup_path += '.json'
        
        success = config_manager.restore_config(backup_path)
        
        if success:
            return f"✅ Configuration restored from {backup_name}. Restart Bot for changes to take effect."
        else:
            return f"❌ Failed to restore configuration from {backup_name}."
    
    except Exception as e:
        return f"Error restoring configuration: {str(e)}"

@tool("list_config_backups", return_direct=True)
def list_config_backups() -> str:
    """
    List all available configuration backups.
    
    Examples:
    - "Show configuration backups"
    - "List saved settings"
    - "What backups do I have?"
    """
    try:
        backups = config_manager.list_backups()
        
        if not backups:
            return "No configuration backups found."
        
        result = f"📦 **Configuration Backups ({len(backups)}):**\n\n"
        
        for i, backup in enumerate(backups, 1):
            name = backup['name']
            created = backup['created'][:19]  # Remove milliseconds
            size_kb = backup['size'] / 1024
            
            result += f"{i}. **{name}**\n"
            result += f"   Created: {created}\n"
            result += f"   Size: {size_kb:.1f} KB\n\n"
        
        return result
    
    except Exception as e:
        return f"Error listing backups: {str(e)}"

@tool("reset_bot_to_defaults", return_direct=True)
def reset_bot_to_defaults() -> str:
    """
    Reset all Bot settings to default values.
    ⚠️ This will create a backup before resetting.
    
    Examples:
    - "Reset to default settings"
    - "Restore factory defaults"
    - "Reset all configuration"
    """
    try:
        success = config_manager.reset_to_defaults()
        
        if success:
            return "✅ All settings reset to defaults. A backup was created automatically. Restart Bot for changes to take effect."
        else:
            return "❌ Failed to reset settings."
    
    except Exception as e:
        return f"Error resetting settings: {str(e)}"

@tool("export_bot_config", return_direct=True)
def export_bot_config(file_path: str) -> str:
    """
    Export Bot configuration to a file.
    
    Args:
        file_path: Path where to save the configuration
    
    Examples:
    - "Export settings to Desktop/bot_config.json"
    - "Save configuration to my_settings.json"
    """
    try:
        success = config_manager.export_config(file_path)
        
        if success:
            return f"✅ Configuration exported to: {file_path}"
        else:
            return f"❌ Failed to export configuration."
    
    except Exception as e:
        return f"Error exporting configuration: {str(e)}"

@tool("import_bot_config", return_direct=True)
def import_bot_config(file_path: str) -> str:
    """
    Import Bot configuration from a file.
    ⚠️ This will create a backup before importing.
    
    Args:
        file_path: Path to the configuration file
    
    Examples:
    - "Import settings from Desktop/bot_config.json"
    - "Load configuration from my_settings.json"
    """
    try:
        success = config_manager.import_config(file_path)
        
        if success:
            return f"✅ Configuration imported from: {file_path}. A backup was created automatically. Restart Bot for changes to take effect."
        else:
            return f"❌ Failed to import configuration."
    
    except Exception as e:
        return f"Error importing configuration: {str(e)}"

