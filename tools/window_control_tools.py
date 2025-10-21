"""
LangChain tools for Advanced Window Control
Voice-controlled window management, positioning, and multi-monitor support
"""

from langchain.tools import tool
from tools.window_manager import window_manager
from tools.safety_system import safe_tool_execution

@tool("list_open_windows", return_direct=True)
def list_open_windows() -> str:
    """
    List all currently open windows with their titles and processes.
    
    Examples:
    - "List all windows"
    - "What windows are open?"
    - "Show me all open apps"
    """
    try:
        windows = window_manager.list_all_windows()
        
        if not windows:
            return "No windows found."
        
        result = f"📋 **Open Windows ({len(windows)}):**\n\n"
        
        # Group by process
        by_process = {}
        for window in windows:
            process = window['process']
            if process not in by_process:
                by_process[process] = []
            by_process[process].append(window)
        
        for process, wins in by_process.items():
            result += f"**{process}** ({len(wins)} window(s)):\n"
            for window in wins[:3]:  # Show max 3 windows per process
                title = window['title'][:50] + "..." if len(window['title']) > 50 else window['title']
                state = "🔽" if window['is_minimized'] else "🔼" if window['is_maximized'] else "▪️"
                result += f"  {state} {title}\n"
            if len(wins) > 3:
                result += f"  ... and {len(wins) - 3} more\n"
            result += "\n"
        
        return result
    
    except Exception as e:
        return f"Error listing windows: {str(e)}"

@tool("get_active_window", return_direct=True)
def get_active_window_tool() -> str:
    """
    Get information about the currently active (focused) window.
    
    Examples:
    - "What window is active?"
    - "What am I looking at?"
    - "What's the current window?"
    """
    try:
        window = window_manager.get_active_window()
        
        if not window:
            return "No active window found."
        
        result = "🖼️ **Active Window:**\n\n"
        result += f"**Title:** {window['title']}\n"
        result += f"**Process:** {window['process']}\n"
        
        rect = window['rect']
        result += f"**Position:** ({rect[0]}, {rect[1]})\n"
        result += f"**Size:** {rect[2]-rect[0]} x {rect[3]-rect[1]}\n"
        
        if window['state'] == 1:  # SW_SHOWNORMAL
            result += f"**State:** Normal\n"
        elif window['state'] == 2:  # SW_SHOWMINIMIZED
            result += f"**State:** Minimized\n"
        elif window['state'] == 3:  # SW_SHOWMAXIMIZED
            result += f"**State:** Maximized\n"
        
        return result
    
    except Exception as e:
        return f"Error getting active window: {str(e)}"

@tool("minimize_window", return_direct=True)
def minimize_window_tool(window_title: str = "") -> str:
    """
    Minimize a window by title, or minimize the active window if no title given.
    
    Args:
        window_title: Partial or full window title (optional)
    
    Examples:
    - "Minimize this window"
    - "Minimize Chrome"
    - "Minimize Visual Studio Code"
    """
    try:
        if window_title:
            window = window_manager.find_window_by_title(window_title)
            if not window:
                return f"❌ Window not found: '{window_title}'"
        else:
            window = window_manager.get_active_window()
            if not window:
                return "❌ No active window to minimize"
        
        success = window_manager.minimize_window(window['handle'])
        
        if success:
            return f"✅ Minimized: {window['title']}"
        else:
            return f"❌ Failed to minimize window"
    
    except Exception as e:
        return f"Error minimizing window: {str(e)}"

@tool("maximize_window", return_direct=True)
def maximize_window_tool(window_title: str = "") -> str:
    """
    Maximize a window by title, or maximize the active window if no title given.
    
    Args:
        window_title: Partial or full window title (optional)
    
    Examples:
    - "Maximize this window"
    - "Maximize Chrome"
    - "Make Visual Studio Code fullscreen"
    """
    try:
        if window_title:
            window = window_manager.find_window_by_title(window_title)
            if not window:
                return f"❌ Window not found: '{window_title}'"
        else:
            window = window_manager.get_active_window()
            if not window:
                return "❌ No active window to maximize"
        
        success = window_manager.maximize_window(window['handle'])
        
        if success:
            return f"✅ Maximized: {window['title']}"
        else:
            return f"❌ Failed to maximize window"
    
    except Exception as e:
        return f"Error maximizing window: {str(e)}"

@tool("restore_window", return_direct=True)
def restore_window_tool(window_title: str = "") -> str:
    """
    Restore a minimized or maximized window to normal size.
    
    Args:
        window_title: Partial or full window title (optional)
    
    Examples:
    - "Restore this window"
    - "Restore Chrome to normal"
    - "Un-maximize this window"
    """
    try:
        if window_title:
            window = window_manager.find_window_by_title(window_title)
            if not window:
                return f"❌ Window not found: '{window_title}'"
        else:
            window = window_manager.get_active_window()
            if not window:
                return "❌ No active window to restore"
        
        success = window_manager.restore_window(window['handle'])
        
        if success:
            return f"✅ Restored: {window['title']}"
        else:
            return f"❌ Failed to restore window"
    
    except Exception as e:
        return f"Error restoring window: {str(e)}"

@tool("close_window", return_direct=True)
@safe_tool_execution("close_window", requires_confirmation=False)
def close_window_tool(window_title: str = "") -> str:
    """
    Close a window by title, or close the active window if no title given.
    
    Args:
        window_title: Partial or full window title (optional)
    
    Examples:
    - "Close this window"
    - "Close Chrome"
    - "Close Visual Studio Code"
    
    ⚠️ SAFETY: This operation is logged.
    """
    try:
        if window_title:
            window = window_manager.find_window_by_title(window_title)
            if not window:
                return f"❌ Window not found: '{window_title}'"
        else:
            window = window_manager.get_active_window()
            if not window:
                return "❌ No active window to close"
        
        success = window_manager.close_window(window['handle'])
        
        if success:
            return f"✅ Closed: {window['title']}"
        else:
            return f"❌ Failed to close window"
    
    except Exception as e:
        return f"Error closing window: {str(e)}"

@tool("switch_to_window", return_direct=True)
def switch_to_window(window_title: str) -> str:
    """
    Switch focus to a window by its title.
    
    Args:
        window_title: Partial or full window title
    
    Examples:
    - "Switch to Chrome"
    - "Focus on Visual Studio Code"
    - "Go to Terminal"
    """
    try:
        window = window_manager.find_window_by_title(window_title)
        
        if not window:
            return f"❌ Window not found: '{window_title}'"
        
        success = window_manager.focus_window(window['handle'])
        
        if success:
            return f"✅ Switched to: {window['title']}"
        else:
            return f"❌ Failed to switch to window"
    
    except Exception as e:
        return f"Error switching window: {str(e)}"

@tool("snap_window_left", return_direct=True)
def snap_window_left_tool(window_title: str = "") -> str:
    """
    Snap a window to the left half of the screen.
    
    Args:
        window_title: Partial or full window title (optional)
    
    Examples:
    - "Snap this window to the left"
    - "Move Chrome to left side"
    - "Split screen left"
    """
    try:
        if window_title:
            window = window_manager.find_window_by_title(window_title)
            if not window:
                return f"❌ Window not found: '{window_title}'"
        else:
            window = window_manager.get_active_window()
            if not window:
                return "❌ No active window"
        
        success = window_manager.snap_window_left(window['handle'])
        
        if success:
            return f"✅ Snapped left: {window['title']}"
        else:
            return f"❌ Failed to snap window"
    
    except Exception as e:
        return f"Error snapping window: {str(e)}"

@tool("snap_window_right", return_direct=True)
def snap_window_right_tool(window_title: str = "") -> str:
    """
    Snap a window to the right half of the screen.
    
    Args:
        window_title: Partial or full window title (optional)
    
    Examples:
    - "Snap this window to the right"
    - "Move Chrome to right side"
    - "Split screen right"
    """
    try:
        if window_title:
            window = window_manager.find_window_by_title(window_title)
            if not window:
                return f"❌ Window not found: '{window_title}'"
        else:
            window = window_manager.get_active_window()
            if not window:
                return "❌ No active window"
        
        success = window_manager.snap_window_right(window['handle'])
        
        if success:
            return f"✅ Snapped right: {window['title']}"
        else:
            return f"❌ Failed to snap window"
    
    except Exception as e:
        return f"Error snapping window: {str(e)}"

@tool("list_monitors", return_direct=True)
def list_monitors_tool() -> str:
    """
    List all available monitors/displays.
    
    Examples:
    - "List monitors"
    - "Show me all displays"
    - "How many monitors do I have?"
    """
    try:
        monitors = window_manager.get_monitors()
        
        if not monitors:
            return "No monitors found."
        
        result = f"🖥️ **Monitors ({len(monitors)}):**\n\n"
        
        for i, monitor in enumerate(monitors):
            rect = monitor['rect']
            work_area = monitor['work_area']
            
            primary = "⭐ PRIMARY" if monitor['is_primary'] else ""
            
            result += f"**Monitor {i + 1}** {primary}\n"
            result += f"  Resolution: {rect[2] - rect[0]} x {rect[3] - rect[1]}\n"
            result += f"  Position: ({rect[0]}, {rect[1]})\n"
            result += f"  Work Area: {work_area[2] - work_area[0]} x {work_area[3] - work_area[1]}\n\n"
        
        return result
    
    except Exception as e:
        return f"Error listing monitors: {str(e)}"

@tool("move_window_to_monitor", return_direct=True)
def move_window_to_monitor_tool(monitor_number: int, window_title: str = "") -> str:
    """
    Move a window to a specific monitor.
    
    Args:
        monitor_number: Monitor number (1, 2, 3, etc.)
        window_title: Partial or full window title (optional)
    
    Examples:
    - "Move this window to monitor 2"
    - "Move Chrome to second monitor"
    - "Send to display 1"
    """
    try:
        if window_title:
            window = window_manager.find_window_by_title(window_title)
            if not window:
                return f"❌ Window not found: '{window_title}'"
        else:
            window = window_manager.get_active_window()
            if not window:
                return "❌ No active window"
        
        # Convert to 0-based index
        monitor_index = monitor_number - 1
        
        success = window_manager.move_window_to_monitor(window['handle'], monitor_index)
        
        if success:
            return f"✅ Moved {window['title']} to monitor {monitor_number}"
        else:
            return f"❌ Failed to move window to monitor {monitor_number}"
    
    except Exception as e:
        return f"Error moving window to monitor: {str(e)}"

@tool("move_window_position", return_direct=True)
def move_window_position_tool(x: int, y: int, window_title: str = "") -> str:
    """
    Move a window to a specific position on screen.
    
    Args:
        x: X coordinate (pixels from left)
        y: Y coordinate (pixels from top)
        window_title: Partial or full window title (optional)
    
    Examples:
    - "Move this window to position 100 200"
    - "Move Chrome to coordinates 500 300"
    """
    try:
        if window_title:
            window = window_manager.find_window_by_title(window_title)
            if not window:
                return f"❌ Window not found: '{window_title}'"
        else:
            window = window_manager.get_active_window()
            if not window:
                return "❌ No active window"
        
        success = window_manager.move_window(window['handle'], x, y)
        
        if success:
            return f"✅ Moved {window['title']} to ({x}, {y})"
        else:
            return f"❌ Failed to move window"
    
    except Exception as e:
        return f"Error moving window: {str(e)}"

@tool("resize_window", return_direct=True)
def resize_window_tool(width: int, height: int, window_title: str = "") -> str:
    """
    Resize a window to specific dimensions.
    
    Args:
        width: Width in pixels
        height: Height in pixels
        window_title: Partial or full window title (optional)
    
    Examples:
    - "Resize this window to 800 by 600"
    - "Make Chrome 1920 by 1080"
    - "Set window size to 1024 768"
    """
    try:
        if window_title:
            window = window_manager.find_window_by_title(window_title)
            if not window:
                return f"❌ Window not found: '{window_title}'"
        else:
            window = window_manager.get_active_window()
            if not window:
                return "❌ No active window"
        
        success = window_manager.resize_window(window['handle'], width, height)
        
        if success:
            return f"✅ Resized {window['title']} to {width}x{height}"
        else:
            return f"❌ Failed to resize window"
    
    except Exception as e:
        return f"Error resizing window: {str(e)}"

