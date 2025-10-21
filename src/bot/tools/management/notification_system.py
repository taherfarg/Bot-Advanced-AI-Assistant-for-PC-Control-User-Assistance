"""
Notification & Feedback System for Bot AI Assistant
Provides toast notifications, sound effects, and visual feedback
"""

from win10toast import ToastNotifier
import winsound
import threading
import logging
from typing import Optional
from enum import Enum

class NotificationType(Enum):
    """Types of notifications"""
    INFO = "info"
    SUCCESS = "success"
    WARNING = "warning"
    ERROR = "error"
    COMMAND = "command"

class SoundEffect(Enum):
    """Available sound effects"""
    SUCCESS = "SystemAsterisk"
    ERROR = "SystemHand"
    WARNING = "SystemExclamation"
    INFO = "SystemDefault"
    COMMAND_RECEIVED = "SystemQuestion"

class NotificationManager:
    """Manages notifications and user feedback"""
    
    def __init__(self):
        self.toaster = ToastNotifier()
        self.enabled = True
        self.sound_enabled = True
        self.notification_history = []
    
    def show_toast(
        self,
        title: str,
        message: str,
        duration: int = 5,
        icon_path: Optional[str] = None,
        threaded: bool = True
    ) -> bool:
        """
        Show a Windows toast notification.
        
        Args:
            title: Notification title
            message: Notification message
            duration: Duration in seconds (default: 5)
            icon_path: Path to icon file (optional)
            threaded: Run in separate thread (default: True)
        
        Returns:
            True if notification was shown, False otherwise
        """
        if not self.enabled:
            return False
        
        try:
            # Log notification
            self.notification_history.append({
                'title': title,
                'message': message,
                'type': 'toast'
            })
            
            # Keep only last 50 notifications
            if len(self.notification_history) > 50:
                self.notification_history = self.notification_history[-50:]
            
            # Show toast notification
            self.toaster.show_toast(
                title=title,
                msg=message,
                duration=duration,
                icon_path=icon_path,
                threaded=threaded
            )
            
            return True
        except Exception as e:
            logging.error(f"Error showing toast notification: {e}")
            return False
    
    def play_sound(self, sound: SoundEffect) -> bool:
        """
        Play a system sound effect.
        
        Args:
            sound: Sound effect to play
        
        Returns:
            True if sound was played, False otherwise
        """
        if not self.sound_enabled:
            return False
        
        try:
            # Play system sound asynchronously
            winsound.PlaySound(sound.value, winsound.SND_ALIAS | winsound.SND_ASYNC)
            return True
        except Exception as e:
            logging.error(f"Error playing sound: {e}")
            return False
    
    def notify_success(self, title: str, message: str, with_sound: bool = True) -> bool:
        """Show success notification with optional sound"""
        success = self.show_toast(f"✅ {title}", message, duration=3)
        
        if with_sound and self.sound_enabled:
            self.play_sound(SoundEffect.SUCCESS)
        
        return success
    
    def notify_error(self, title: str, message: str, with_sound: bool = True) -> bool:
        """Show error notification with optional sound"""
        success = self.show_toast(f"❌ {title}", message, duration=5)
        
        if with_sound and self.sound_enabled:
            self.play_sound(SoundEffect.ERROR)
        
        return success
    
    def notify_warning(self, title: str, message: str, with_sound: bool = True) -> bool:
        """Show warning notification with optional sound"""
        success = self.show_toast(f"⚠️ {title}", message, duration=4)
        
        if with_sound and self.sound_enabled:
            self.play_sound(SoundEffect.WARNING)
        
        return success
    
    def notify_info(self, title: str, message: str, with_sound: bool = False) -> bool:
        """Show info notification with optional sound"""
        success = self.show_toast(f"ℹ️ {title}", message, duration=3)
        
        if with_sound and self.sound_enabled:
            self.play_sound(SoundEffect.INFO)
        
        return success
    
    def notify_command_received(self, command: str) -> bool:
        """Show notification that command was received"""
        success = self.show_toast(
            "🎤 Bot Listening",
            f"Processing: {command[:50]}...",
            duration=2
        )
        
        if self.sound_enabled:
            self.play_sound(SoundEffect.COMMAND_RECEIVED)
        
        return success
    
    def notify_command_complete(self, command: str) -> bool:
        """Show notification that command was completed"""
        return self.show_toast(
            "✅ Command Complete",
            f"Finished: {command[:50]}...",
            duration=2
        )
    
    def enable_notifications(self):
        """Enable notifications"""
        self.enabled = True
        logging.info("Notifications enabled")
    
    def disable_notifications(self):
        """Disable notifications"""
        self.enabled = False
        logging.info("Notifications disabled")
    
    def enable_sounds(self):
        """Enable sound effects"""
        self.sound_enabled = True
        logging.info("Sound effects enabled")
    
    def disable_sounds(self):
        """Disable sound effects"""
        self.sound_enabled = False
        logging.info("Sound effects disabled")
    
    def is_enabled(self) -> bool:
        """Check if notifications are enabled"""
        return self.enabled
    
    def is_sound_enabled(self) -> bool:
        """Check if sounds are enabled"""
        return self.sound_enabled
    
    def get_history(self, limit: int = 10) -> list:
        """Get recent notification history"""
        return self.notification_history[-limit:]
    
    def clear_history(self):
        """Clear notification history"""
        self.notification_history = []

# Global notification manager instance
notification_manager = NotificationManager()

# Convenience functions
def notify(title: str, message: str, notification_type: NotificationType = NotificationType.INFO, with_sound: bool = True):
    """
    Send a notification with the specified type.
    
    Args:
        title: Notification title
        message: Notification message
        notification_type: Type of notification
        with_sound: Play sound effect (default: True)
    """
    if notification_type == NotificationType.SUCCESS:
        notification_manager.notify_success(title, message, with_sound)
    elif notification_type == NotificationType.ERROR:
        notification_manager.notify_error(title, message, with_sound)
    elif notification_type == NotificationType.WARNING:
        notification_manager.notify_warning(title, message, with_sound)
    elif notification_type == NotificationType.INFO:
        notification_manager.notify_info(title, message, with_sound)
    elif notification_type == NotificationType.COMMAND:
        notification_manager.notify_command_received(message)

def play_sound(sound_type: str = "success"):
    """
    Play a sound effect.
    
    Args:
        sound_type: Type of sound ('success', 'error', 'warning', 'info', 'command')
    """
    sound_map = {
        'success': SoundEffect.SUCCESS,
        'error': SoundEffect.ERROR,
        'warning': SoundEffect.WARNING,
        'info': SoundEffect.INFO,
        'command': SoundEffect.COMMAND_RECEIVED
    }
    
    sound = sound_map.get(sound_type.lower(), SoundEffect.INFO)
    notification_manager.play_sound(sound)

