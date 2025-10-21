"""
Advanced Window Management System for Bot AI Assistant
Provides window control, positioning, and multi-monitor support
"""

import win32gui
import win32con
import win32api
import win32process
import psutil
from typing import List, Dict, Optional, Tuple
import re
import logging

class WindowManager:
    """Manages window operations and multi-monitor support"""
    
    def __init__(self):
        self.windows_cache = []
        self.monitors_cache = []
        self._refresh_monitors()
    
    def _refresh_monitors(self):
        """Refresh list of available monitors"""
        try:
            self.monitors_cache = []
            
            # Get all monitors using win32api
            monitors = win32api.EnumDisplayMonitors()
            
            for monitor in monitors:
                hMonitor = monitor[0]
                monitor_info = win32api.GetMonitorInfo(hMonitor)
                self.monitors_cache.append({
                    'handle': hMonitor,
                    'rect': monitor_info['Monitor'],
                    'work_area': monitor_info['Work'],
                    'is_primary': monitor_info['Flags'] == 1
                })
        except Exception as e:
            logging.error(f"Error refreshing monitors: {e}")
            # Fallback: create a default monitor entry
            if not self.monitors_cache:
                self.monitors_cache = [{
                    'handle': 0,
                    'rect': (0, 0, 1920, 1080),
                    'work_area': (0, 0, 1920, 1040),
                    'is_primary': True
                }]
    
    def get_monitors(self) -> List[Dict]:
        """Get list of all monitors with their properties"""
        self._refresh_monitors()
        return self.monitors_cache
    
    def get_primary_monitor(self) -> Optional[Dict]:
        """Get the primary monitor"""
        for monitor in self.monitors_cache:
            if monitor['is_primary']:
                return monitor
        return self.monitors_cache[0] if self.monitors_cache else None
    
    def list_all_windows(self, include_hidden: bool = False) -> List[Dict]:
        """List all windows with their properties"""
        windows = []
        
        def enum_callback(hwnd, results):
            if not include_hidden and not win32gui.IsWindowVisible(hwnd):
                return True
            
            title = win32gui.GetWindowText(hwnd)
            if not title:
                return True
            
            try:
                # Get window position and size
                rect = win32gui.GetWindowRect(hwnd)
                
                # Get window state
                placement = win32gui.GetWindowPlacement(hwnd)
                state = placement[1]  # SW_SHOWNORMAL, SW_SHOWMINIMIZED, SW_SHOWMAXIMIZED
                
                # Get process name
                _, pid = win32process.GetWindowThreadProcessId(hwnd)
                try:
                    process = psutil.Process(pid)
                    process_name = process.name()
                except:
                    process_name = "Unknown"
                
                windows.append({
                    'handle': hwnd,
                    'title': title,
                    'process': process_name,
                    'pid': pid,
                    'rect': rect,
                    'state': state,
                    'is_visible': win32gui.IsWindowVisible(hwnd),
                    'is_minimized': state == win32con.SW_SHOWMINIMIZED,
                    'is_maximized': state == win32con.SW_SHOWMAXIMIZED
                })
            except Exception as e:
                logging.debug(f"Error getting window info for {hwnd}: {e}")
            
            return True
        
        try:
            win32gui.EnumWindows(enum_callback, windows)
        except Exception as e:
            logging.error(f"Error enumerating windows: {e}")
        
        return windows
    
    def find_window_by_title(self, title_pattern: str, exact: bool = False) -> Optional[Dict]:
        """Find a window by title (supports partial matching)"""
        windows = self.list_all_windows()
        
        for window in windows:
            if exact:
                if window['title'].lower() == title_pattern.lower():
                    return window
            else:
                if title_pattern.lower() in window['title'].lower():
                    return window
        
        return None
    
    def find_windows_by_process(self, process_name: str) -> List[Dict]:
        """Find all windows belonging to a process"""
        windows = self.list_all_windows()
        process_lower = process_name.lower()
        
        matching = []
        for window in windows:
            if process_lower in window['process'].lower():
                matching.append(window)
        
        return matching
    
    def get_active_window(self) -> Optional[Dict]:
        """Get the currently active (focused) window"""
        try:
            hwnd = win32gui.GetForegroundWindow()
            
            if hwnd:
                title = win32gui.GetWindowText(hwnd)
                rect = win32gui.GetWindowRect(hwnd)
                placement = win32gui.GetWindowPlacement(hwnd)
                
                _, pid = win32process.GetWindowThreadProcessId(hwnd)
                try:
                    process = psutil.Process(pid)
                    process_name = process.name()
                except:
                    process_name = "Unknown"
                
                return {
                    'handle': hwnd,
                    'title': title,
                    'process': process_name,
                    'pid': pid,
                    'rect': rect,
                    'state': placement[1],
                    'is_visible': win32gui.IsWindowVisible(hwnd)
                }
        except Exception as e:
            logging.error(f"Error getting active window: {e}")
        
        return None
    
    def minimize_window(self, hwnd: int) -> bool:
        """Minimize a window"""
        try:
            win32gui.ShowWindow(hwnd, win32con.SW_MINIMIZE)
            return True
        except Exception as e:
            logging.error(f"Error minimizing window: {e}")
            return False
    
    def maximize_window(self, hwnd: int) -> bool:
        """Maximize a window"""
        try:
            win32gui.ShowWindow(hwnd, win32con.SW_MAXIMIZE)
            return True
        except Exception as e:
            logging.error(f"Error maximizing window: {e}")
            return False
    
    def restore_window(self, hwnd: int) -> bool:
        """Restore a minimized/maximized window to normal"""
        try:
            win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
            return True
        except Exception as e:
            logging.error(f"Error restoring window: {e}")
            return False
    
    def close_window(self, hwnd: int) -> bool:
        """Close a window gracefully"""
        try:
            win32gui.PostMessage(hwnd, win32con.WM_CLOSE, 0, 0)
            return True
        except Exception as e:
            logging.error(f"Error closing window: {e}")
            return False
    
    def focus_window(self, hwnd: int) -> bool:
        """Bring a window to the foreground and focus it"""
        try:
            # Restore if minimized
            if win32gui.IsIconic(hwnd):
                win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
            
            # Bring to foreground
            win32gui.SetForegroundWindow(hwnd)
            return True
        except Exception as e:
            logging.error(f"Error focusing window: {e}")
            return False
    
    def move_window(self, hwnd: int, x: int, y: int, width: int = None, height: int = None) -> bool:
        """Move and optionally resize a window"""
        try:
            if width is None or height is None:
                # Get current size if not specified
                rect = win32gui.GetWindowRect(hwnd)
                if width is None:
                    width = rect[2] - rect[0]
                if height is None:
                    height = rect[3] - rect[1]
            
            win32gui.MoveWindow(hwnd, x, y, width, height, True)
            return True
        except Exception as e:
            logging.error(f"Error moving window: {e}")
            return False
    
    def resize_window(self, hwnd: int, width: int, height: int) -> bool:
        """Resize a window"""
        try:
            rect = win32gui.GetWindowRect(hwnd)
            x = rect[0]
            y = rect[1]
            
            win32gui.MoveWindow(hwnd, x, y, width, height, True)
            return True
        except Exception as e:
            logging.error(f"Error resizing window: {e}")
            return False
    
    def move_window_to_monitor(self, hwnd: int, monitor_index: int) -> bool:
        """Move a window to a specific monitor"""
        try:
            monitors = self.get_monitors()
            
            if monitor_index < 0 or monitor_index >= len(monitors):
                logging.error(f"Invalid monitor index: {monitor_index}")
                return False
            
            monitor = monitors[monitor_index]
            work_area = monitor['work_area']
            
            # Get current window size
            rect = win32gui.GetWindowRect(hwnd)
            width = rect[2] - rect[0]
            height = rect[3] - rect[1]
            
            # Calculate centered position on the target monitor
            x = work_area[0] + (work_area[2] - work_area[0] - width) // 2
            y = work_area[1] + (work_area[3] - work_area[1] - height) // 2
            
            return self.move_window(hwnd, x, y, width, height)
        except Exception as e:
            logging.error(f"Error moving window to monitor: {e}")
            return False
    
    def tile_windows_horizontal(self, hwnds: List[int]) -> bool:
        """Tile windows horizontally across the screen"""
        try:
            if not hwnds:
                return False
            
            monitor = self.get_primary_monitor()
            if not monitor:
                return False
            
            work_area = monitor['work_area']
            
            width = (work_area[2] - work_area[0]) // len(hwnds)
            height = work_area[3] - work_area[1]
            
            for i, hwnd in enumerate(hwnds):
                x = work_area[0] + (i * width)
                y = work_area[1]
                self.move_window(hwnd, x, y, width, height)
            
            return True
        except Exception as e:
            logging.error(f"Error tiling windows: {e}")
            return False
    
    def tile_windows_vertical(self, hwnds: List[int]) -> bool:
        """Tile windows vertically across the screen"""
        try:
            if not hwnds:
                return False
            
            monitor = self.get_primary_monitor()
            if not monitor:
                return False
            
            work_area = monitor['work_area']
            
            width = work_area[2] - work_area[0]
            height = (work_area[3] - work_area[1]) // len(hwnds)
            
            for i, hwnd in enumerate(hwnds):
                x = work_area[0]
                y = work_area[1] + (i * height)
                self.move_window(hwnd, x, y, width, height)
            
            return True
        except Exception as e:
            logging.error(f"Error tiling windows: {e}")
            return False
    
    def snap_window_left(self, hwnd: int) -> bool:
        """Snap window to left half of screen"""
        try:
            monitor = self.get_primary_monitor()
            if not monitor:
                return False
            
            work_area = monitor['work_area']
            
            width = (work_area[2] - work_area[0]) // 2
            height = work_area[3] - work_area[1]
            
            return self.move_window(hwnd, work_area[0], work_area[1], width, height)
        except Exception as e:
            logging.error(f"Error snapping window left: {e}")
            return False
    
    def snap_window_right(self, hwnd: int) -> bool:
        """Snap window to right half of screen"""
        try:
            monitor = self.get_primary_monitor()
            if not monitor:
                return False
            
            work_area = monitor['work_area']
            
            width = (work_area[2] - work_area[0]) // 2
            height = work_area[3] - work_area[1]
            x = work_area[0] + width
            
            return self.move_window(hwnd, x, work_area[1], width, height)
        except Exception as e:
            logging.error(f"Error snapping window right: {e}")
            return False

# Global window manager instance
window_manager = WindowManager()

