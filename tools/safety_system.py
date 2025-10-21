"""
Safety System for Bot AI Assistant
Provides error handling, confirmation prompts, and operation logging
"""

import json
import os
import logging
from datetime import datetime
from typing import Callable, Any, Optional, List
from functools import wraps
import traceback

# Safety configuration file
SAFETY_CONFIG_FILE = "safety_config.json"
OPERATIONS_LOG_FILE = "operations_log.json"

# Default safety settings
DEFAULT_SAFETY_CONFIG = {
    "require_confirmation": {
        "shutdown": True,
        "restart": True,
        "delete_file": True,
        "delete_folder": True,
        "system_commands": True,
        "clear_memory": True
    },
    "enable_logging": True,
    "max_retries": 3,
    "retry_delay": 1.0,
    "dangerous_operations": [
        "shutdown", "restart", "delete", "clear", "remove", 
        "kill", "terminate", "format", "wipe"
    ],
    "safe_mode": False  # When True, blocks all dangerous operations
}

class SafetySystem:
    """Manages safety features for Bot AI Assistant"""
    
    def __init__(self):
        self.config = self.load_config()
        self.setup_logging()
    
    def load_config(self) -> dict:
        """Load safety configuration"""
        if os.path.exists(SAFETY_CONFIG_FILE):
            try:
                with open(SAFETY_CONFIG_FILE, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return DEFAULT_SAFETY_CONFIG.copy()
        return DEFAULT_SAFETY_CONFIG.copy()
    
    def save_config(self):
        """Save safety configuration"""
        try:
            with open(SAFETY_CONFIG_FILE, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=2, ensure_ascii=False)
        except Exception as e:
            logging.error(f"Failed to save safety config: {e}")
    
    def setup_logging(self):
        """Setup operation logging"""
        import sys
        
        # Configure logging with UTF-8 encoding for Windows
        handlers = [
            logging.FileHandler('bot_operations.log', encoding='utf-8'),
            logging.StreamHandler()
        ]
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=handlers
        )
        
        # Fix Windows console encoding
        if sys.platform == 'win32':
            try:
                sys.stdout.reconfigure(encoding='utf-8')
                sys.stderr.reconfigure(encoding='utf-8')
            except:
                pass
    
    def log_operation(self, operation: str, status: str, details: dict = None):
        """Log an operation to the operations log"""
        if not self.config.get("enable_logging", True):
            return
        
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "operation": operation,
            "status": status,
            "details": details or {}
        }
        
        try:
            operations_log = []
            if os.path.exists(OPERATIONS_LOG_FILE):
                with open(OPERATIONS_LOG_FILE, 'r', encoding='utf-8') as f:
                    operations_log = json.load(f)
            
            operations_log.append(log_entry)
            
            # Keep only last 1000 entries
            if len(operations_log) > 1000:
                operations_log = operations_log[-1000:]
            
            with open(OPERATIONS_LOG_FILE, 'w', encoding='utf-8') as f:
                json.dump(operations_log, f, indent=2, ensure_ascii=False)
            
            logging.info(f"Operation logged: {operation} - {status}")
        except Exception as e:
            logging.error(f"Failed to log operation: {e}")
    
    def is_dangerous_operation(self, operation_name: str) -> bool:
        """Check if an operation is considered dangerous"""
        operation_lower = operation_name.lower()
        dangerous_keywords = self.config.get("dangerous_operations", [])
        
        return any(keyword in operation_lower for keyword in dangerous_keywords)
    
    def requires_confirmation(self, operation_name: str) -> bool:
        """Check if an operation requires user confirmation"""
        if self.config.get("safe_mode", False):
            return self.is_dangerous_operation(operation_name)
        
        # Check specific confirmation settings
        confirm_settings = self.config.get("require_confirmation", {})
        
        operation_lower = operation_name.lower()
        for key, value in confirm_settings.items():
            if key in operation_lower and value:
                return True
        
        return False
    
    def get_user_confirmation(self, operation: str, details: str = "") -> bool:
        """
        Get user confirmation for a dangerous operation
        In a voice-based system, this would integrate with TTS/STT
        For now, returns True with a logged warning
        """
        logging.warning(f"⚠️ CONFIRMATION REQUIRED: {operation}")
        if details:
            logging.warning(f"Details: {details}")
        
        # In production, this should:
        # 1. Speak the confirmation request
        # 2. Listen for "yes", "confirm", "proceed" or "no", "cancel", "stop"
        # 3. Return True/False based on response
        
        # For now, we'll log the request and return True
        # This will be enhanced in the voice integration
        logging.warning("⚠️ Auto-confirming in current implementation. Add voice confirmation in production.")
        return True

# Global safety system instance
safety_system = SafetySystem()

def safe_tool_execution(tool_name: str, requires_confirmation: bool = False):
    """
    Decorator to add safety features to tool functions
    
    Args:
        tool_name: Name of the tool/operation
        requires_confirmation: Whether this operation requires user confirmation
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            try:
                # Check if operation requires confirmation
                needs_confirmation = (
                    requires_confirmation or 
                    safety_system.requires_confirmation(tool_name)
                )
                
                # If in safe mode and operation is dangerous, block it
                if safety_system.config.get("safe_mode", False) and \
                   safety_system.is_dangerous_operation(tool_name):
                    error_msg = f"⛔ Operation blocked by safe mode: {tool_name}"
                    safety_system.log_operation(
                        tool_name, 
                        "blocked", 
                        {"reason": "safe_mode_enabled"}
                    )
                    return error_msg
                
                # Get confirmation if needed
                if needs_confirmation:
                    if not safety_system.get_user_confirmation(tool_name, str(kwargs)):
                        safety_system.log_operation(
                            tool_name, 
                            "cancelled", 
                            {"reason": "user_declined"}
                        )
                        return f"Operation cancelled: {tool_name}"
                
                # Log operation start
                safety_system.log_operation(
                    tool_name, 
                    "started", 
                    {"args": str(args)[:100], "kwargs": str(kwargs)[:100]}
                )
                
                # Execute the tool with retry logic
                max_retries = safety_system.config.get("max_retries", 3)
                last_error = None
                
                for attempt in range(max_retries):
                    try:
                        result = func(*args, **kwargs)
                        
                        # Log successful operation
                        safety_system.log_operation(
                            tool_name, 
                            "success", 
                            {"attempt": attempt + 1}
                        )
                        
                        return result
                    
                    except Exception as e:
                        last_error = e
                        logging.warning(f"Attempt {attempt + 1}/{max_retries} failed for {tool_name}: {str(e)}")
                        
                        # If this is the last attempt, raise the error
                        if attempt == max_retries - 1:
                            raise
                        
                        # Wait before retry
                        import time
                        time.sleep(safety_system.config.get("retry_delay", 1.0))
            
            except Exception as e:
                # Log error
                error_details = {
                    "error": str(e),
                    "error_type": type(e).__name__,
                    "traceback": traceback.format_exc()
                }
                
                safety_system.log_operation(
                    tool_name, 
                    "error", 
                    error_details
                )
                
                logging.error(f"Error in {tool_name}: {str(e)}")
                
                # Return user-friendly error message
                return f"I encountered an error while trying to {tool_name}: {str(e)}. The error has been logged for review."
        
        return wrapper
    return decorator

def get_operation_logs(limit: int = 50, status_filter: Optional[str] = None) -> List[dict]:
    """
    Retrieve operation logs
    
    Args:
        limit: Maximum number of logs to return
        status_filter: Filter by status (success, error, cancelled, etc.)
    
    Returns:
        List of operation log entries
    """
    try:
        if not os.path.exists(OPERATIONS_LOG_FILE):
            return []
        
        with open(OPERATIONS_LOG_FILE, 'r', encoding='utf-8') as f:
            logs = json.load(f)
        
        # Filter by status if specified
        if status_filter:
            logs = [log for log in logs if log.get("status") == status_filter]
        
        # Return most recent logs
        return logs[-limit:] if len(logs) > limit else logs
    
    except Exception as e:
        logging.error(f"Error retrieving logs: {e}")
        return []

def update_safety_setting(setting_name: str, value: Any) -> str:
    """
    Update a safety configuration setting
    
    Args:
        setting_name: Name of the setting to update
        value: New value for the setting
    
    Returns:
        Confirmation message
    """
    try:
        if setting_name in safety_system.config:
            old_value = safety_system.config[setting_name]
            safety_system.config[setting_name] = value
            safety_system.save_config()
            
            safety_system.log_operation(
                "update_safety_setting",
                "success",
                {"setting": setting_name, "old_value": old_value, "new_value": value}
            )
            
            return f"Safety setting updated: {setting_name} = {value}"
        else:
            return f"Unknown safety setting: {setting_name}"
    
    except Exception as e:
        return f"Error updating safety setting: {str(e)}"

def enable_safe_mode() -> str:
    """Enable safe mode (blocks all dangerous operations)"""
    return update_safety_setting("safe_mode", True)

def disable_safe_mode() -> str:
    """Disable safe mode"""
    return update_safety_setting("safe_mode", False)

def get_safety_status() -> dict:
    """Get current safety system status"""
    return {
        "safe_mode": safety_system.config.get("safe_mode", False),
        "logging_enabled": safety_system.config.get("enable_logging", True),
        "max_retries": safety_system.config.get("max_retries", 3),
        "total_operations_logged": len(get_operation_logs(limit=999999)),
        "recent_errors": len(get_operation_logs(limit=100, status_filter="error"))
    }

