"""
LangChain tools for Notification & Feedback System
Voice-controlled notifications and sound effects
"""

from langchain.tools import tool
from tools.notification_system import notification_manager, NotificationType, SoundEffect

@tool("send_notification", return_direct=True)
def send_notification_tool(title: str, message: str, notification_type: str = "info", with_sound: bool = True) -> str:
    """
    Send a desktop notification to the user.
    
    Args:
        title: Notification title
        message: Notification message
        notification_type: Type ('info', 'success', 'warning', 'error')
        with_sound: Play sound effect (default: True)
    
    Examples:
    - "Notify me that the task is complete"
    - "Send me a warning notification"
    - "Show me a success message"
    """
    try:
        type_map = {
            'info': NotificationType.INFO,
            'success': NotificationType.SUCCESS,
            'warning': NotificationType.WARNING,
            'error': NotificationType.ERROR
        }
        
        ntype = type_map.get(notification_type.lower(), NotificationType.INFO)
        
        if ntype == NotificationType.SUCCESS:
            notification_manager.notify_success(title, message, with_sound)
        elif ntype == NotificationType.ERROR:
            notification_manager.notify_error(title, message, with_sound)
        elif ntype == NotificationType.WARNING:
            notification_manager.notify_warning(title, message, with_sound)
        else:
            notification_manager.notify_info(title, message, with_sound)
        
        return f"✅ Notification sent: {title}"
    
    except Exception as e:
        return f"Error sending notification: {str(e)}"

@tool("play_sound_effect", return_direct=True)
def play_sound_effect_tool(sound_type: str = "success") -> str:
    """
    Play a system sound effect.
    
    Args:
        sound_type: Type of sound ('success', 'error', 'warning', 'info', 'command')
    
    Examples:
    - "Play success sound"
    - "Play an error sound"
    - "Make a beep"
    """
    try:
        sound_map = {
            'success': SoundEffect.SUCCESS,
            'error': SoundEffect.ERROR,
            'warning': SoundEffect.WARNING,
            'info': SoundEffect.INFO,
            'command': SoundEffect.COMMAND_RECEIVED,
            'beep': SoundEffect.INFO
        }
        
        sound = sound_map.get(sound_type.lower(), SoundEffect.INFO)
        notification_manager.play_sound(sound)
        
        return f"🔊 Played {sound_type} sound"
    
    except Exception as e:
        return f"Error playing sound: {str(e)}"

@tool("toggle_notifications", return_direct=True)
def toggle_notifications_tool(enable: bool) -> str:
    """
    Enable or disable desktop notifications.
    
    Args:
        enable: True to enable, False to disable
    
    Examples:
    - "Enable notifications"
    - "Turn off notifications"
    - "Disable desktop alerts"
    """
    try:
        if enable:
            notification_manager.enable_notifications()
            return "✅ Notifications enabled"
        else:
            notification_manager.disable_notifications()
            return "🔇 Notifications disabled"
    
    except Exception as e:
        return f"Error toggling notifications: {str(e)}"

@tool("toggle_sounds", return_direct=True)
def toggle_sounds_tool(enable: bool) -> str:
    """
    Enable or disable sound effects.
    
    Args:
        enable: True to enable, False to disable
    
    Examples:
    - "Enable sounds"
    - "Turn off sound effects"
    - "Mute Bot sounds"
    """
    try:
        if enable:
            notification_manager.enable_sounds()
            return "✅ Sound effects enabled"
        else:
            notification_manager.disable_sounds()
            return "🔇 Sound effects disabled"
    
    except Exception as e:
        return f"Error toggling sounds: {str(e)}"

@tool("show_notification_status", return_direct=True)
def show_notification_status_tool() -> str:
    """
    Show the current status of notification and sound settings.
    
    Examples:
    - "Are notifications enabled?"
    - "Show notification settings"
    - "Notification status"
    """
    try:
        notifications_status = "Enabled ✅" if notification_manager.is_enabled() else "Disabled 🔇"
        sounds_status = "Enabled ✅" if notification_manager.is_sound_enabled() else "Disabled 🔇"
        
        result = "🔔 **Notification System Status:**\n\n"
        result += f"**Desktop Notifications:** {notifications_status}\n"
        result += f"**Sound Effects:** {sounds_status}\n"
        
        return result
    
    except Exception as e:
        return f"Error getting notification status: {str(e)}"

@tool("show_notification_history", return_direct=True)
def show_notification_history_tool(limit: int = 10) -> str:
    """
    Show recent notification history.
    
    Args:
        limit: Number of recent notifications to show (default: 10)
    
    Examples:
    - "Show notification history"
    - "What notifications did I receive?"
    - "Recent alerts"
    """
    try:
        history = notification_manager.get_history(limit)
        
        if not history:
            return "No notifications in history."
        
        result = f"📜 **Recent Notifications ({len(history)}):**\n\n"
        
        for i, notif in enumerate(reversed(history), 1):
            result += f"**{i}. {notif['title']}**\n"
            result += f"   {notif['message']}\n\n"
        
        return result
    
    except Exception as e:
        return f"Error showing notification history: {str(e)}"

