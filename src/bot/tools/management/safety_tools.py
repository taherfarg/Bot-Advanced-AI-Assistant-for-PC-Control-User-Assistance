"""
LangChain tools for Safety System control
"""

from langchain.tools import tool
from tools.safety_system import (
    safety_system,
    get_operation_logs,
    update_safety_setting,
    enable_safe_mode,
    disable_safe_mode,
    get_safety_status
)

@tool("enable_safe_mode", return_direct=True)
def enable_safe_mode_tool() -> str:
    """
    Enable safe mode - blocks all dangerous operations (shutdown, delete, etc.)
    Use this when you want maximum safety and prevent any potentially harmful actions.
    
    Examples:
    - "Enable safe mode"
    - "Turn on safety protections"
    - "Block dangerous operations"
    """
    try:
        result = enable_safe_mode()
        return f"✅ {result}\n\n⛔ Safe mode is now ACTIVE. All dangerous operations are blocked."
    except Exception as e:
        return f"Error enabling safe mode: {str(e)}"

@tool("disable_safe_mode", return_direct=True)
def disable_safe_mode_tool() -> str:
    """
    Disable safe mode - allows dangerous operations with confirmation.
    
    Examples:
    - "Disable safe mode"
    - "Turn off safe mode"
    - "Allow dangerous operations"
    """
    try:
        result = disable_safe_mode()
        return f"✅ {result}\n\n⚠️ Safe mode is now OFF. Dangerous operations will require confirmation."
    except Exception as e:
        return f"Error disabling safe mode: {str(e)}"

@tool("show_safety_status", return_direct=True)
def show_safety_status() -> str:
    """
    Show current safety system status and statistics.
    
    Examples:
    - "Show safety status"
    - "What's the safety status?"
    - "Show protection settings"
    """
    try:
        status = get_safety_status()
        
        result = "🛡️ **Safety System Status:**\n\n"
        result += f"**Safe Mode:** {'🔴 ENABLED' if status['safe_mode'] else '🟢 Disabled'}\n"
        result += f"**Operation Logging:** {'✅ Enabled' if status['logging_enabled'] else '❌ Disabled'}\n"
        result += f"**Max Retries:** {status['max_retries']}\n"
        result += f"**Total Operations Logged:** {status['total_operations_logged']}\n"
        result += f"**Recent Errors:** {status['recent_errors']}\n\n"
        
        if status['safe_mode']:
            result += "⛔ **Safe mode is active** - All dangerous operations are blocked."
        else:
            result += "⚠️ **Safe mode is off** - Dangerous operations require confirmation."
        
        return result
    except Exception as e:
        return f"Error getting safety status: {str(e)}"

@tool("show_operation_logs", return_direct=True)
def show_operation_logs(limit: int = 10) -> str:
    """
    Show recent operation logs to see what Bot has been doing.
    
    Args:
        limit: Number of recent operations to show (default: 10)
    
    Examples:
    - "Show operation logs"
    - "What have you been doing?"
    - "Show last 20 operations"
    """
    try:
        logs = get_operation_logs(limit=limit)
        
        if not logs:
            return "No operations logged yet."
        
        result = f"📋 **Recent Operations (Last {len(logs)}):**\n\n"
        
        for i, log in enumerate(reversed(logs), 1):
            timestamp = log.get('timestamp', 'Unknown time')
            operation = log.get('operation', 'Unknown')
            status = log.get('status', 'Unknown')
            
            # Status emoji
            status_emoji = {
                'success': '✅',
                'error': '❌',
                'cancelled': '🚫',
                'blocked': '⛔',
                'started': '▶️'
            }.get(status, '❓')
            
            result += f"{i}. {status_emoji} **{operation}** - {status}\n"
            result += f"   🕐 {timestamp[:19]}\n"
            
            # Show error details if available
            if status == 'error' and 'details' in log:
                error = log['details'].get('error', '')
                if error:
                    result += f"   ⚠️ Error: {error[:100]}\n"
            
            result += "\n"
        
        return result
    except Exception as e:
        return f"Error showing operation logs: {str(e)}"

@tool("show_error_logs", return_direct=True)
def show_error_logs(limit: int = 5) -> str:
    """
    Show recent errors that occurred during Bot operations.
    
    Args:
        limit: Number of recent errors to show (default: 5)
    
    Examples:
    - "Show recent errors"
    - "What errors happened?"
    - "Show error log"
    """
    try:
        all_logs = get_operation_logs(limit=1000, status_filter="error")
        logs = all_logs[-limit:] if len(all_logs) > limit else all_logs
        
        if not logs:
            return "✅ No errors logged recently. Everything is running smoothly!"
        
        result = f"❌ **Recent Errors (Last {len(logs)}):**\n\n"
        
        for i, log in enumerate(reversed(logs), 1):
            timestamp = log.get('timestamp', 'Unknown time')
            operation = log.get('operation', 'Unknown')
            details = log.get('details', {})
            error = details.get('error', 'Unknown error')
            error_type = details.get('error_type', 'Error')
            
            result += f"{i}. **{operation}**\n"
            result += f"   🕐 {timestamp[:19]}\n"
            result += f"   ⚠️ {error_type}: {error[:150]}\n\n"
        
        return result
    except Exception as e:
        return f"Error showing error logs: {str(e)}"

@tool("clear_operation_logs", return_direct=True)
def clear_operation_logs() -> str:
    """
    Clear all operation logs.
    
    Examples:
    - "Clear operation logs"
    - "Delete log history"
    """
    try:
        import os
        from tools.safety_system import OPERATIONS_LOG_FILE
        
        if os.path.exists(OPERATIONS_LOG_FILE):
            os.remove(OPERATIONS_LOG_FILE)
            return "✅ Operation logs have been cleared."
        else:
            return "No operation logs to clear."
    except Exception as e:
        return f"Error clearing logs: {str(e)}"

