import os
import subprocess
import winreg
from typing import List, Optional

def find_chrome_path() -> Optional[str]:
    """Find Chrome installation path on Windows"""
    possible_paths = [
        # User installation
        os.path.expandvars(r"C:\Users\%USERNAME%\AppData\Local\Google\Chrome\Application\chrome.exe"),
        # System-wide installation
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    ]
    
    # Check direct paths first
    for path in possible_paths:
        if os.path.exists(path):
            return path
    
    # Check registry
    try:
        # Check HKEY_CURRENT_USER
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\chrome.exe")
        path = winreg.QueryValue(key, "")
        winreg.CloseKey(key)
        if os.path.exists(path):
            return path
    except:
        pass
    
    try:
        # Check HKEY_LOCAL_MACHINE
        key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\chrome.exe")
        path = winreg.QueryValue(key, "")
        winreg.CloseKey(key)
        if os.path.exists(path):
            return path
    except:
        pass
    
    return None

def find_firefox_path() -> Optional[str]:
    """Find Firefox installation path on Windows"""
    possible_paths = [
        r"C:\Program Files\Mozilla Firefox\firefox.exe",
        r"C:\Program Files (x86)\Mozilla Firefox\firefox.exe",
    ]
    
    for path in possible_paths:
        if os.path.exists(path):
            return path
    
    # Check registry
    try:
        key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\firefox.exe")
        path = winreg.QueryValue(key, "")
        winreg.CloseKey(key)
        if os.path.exists(path):
            return path
    except:
        pass
    
    return None

def find_vscode_path() -> Optional[str]:
    """Find VS Code installation path"""
    possible_paths = [
        os.path.expandvars(r"C:\Users\%USERNAME%\AppData\Local\Programs\Microsoft VS Code\Code.exe"),
        r"C:\Program Files\Microsoft VS Code\Code.exe",
        r"C:\Program Files (x86)\Microsoft VS Code\Code.exe",
    ]
    
    for path in possible_paths:
        if os.path.exists(path):
            return path
    
    return None

def get_application_path(app_name: str) -> Optional[str]:
    """Get the actual path for an application"""
    app_finders = {
        'chrome': find_chrome_path,
        'google chrome': find_chrome_path,
        'firefox': find_firefox_path,
        'mozilla firefox': find_firefox_path,
        'vscode': find_vscode_path,
        'visual studio code': find_vscode_path,
        'code': find_vscode_path,
    }
    
    finder = app_finders.get(app_name.lower())
    if finder:
        return finder()
    
    return None

def open_application_smart(app_name: str) -> str:
    """Smart application opening with path detection"""
    try:
        # First try to find the actual path
        app_path = get_application_path(app_name)
        
        if app_path:
            subprocess.Popen([app_path], shell=False)
            return f"Opening {app_name.title()} for you, sir."
        
        # Fallback to shell command
        try:
            subprocess.Popen([app_name], shell=True)
            return f"Opening {app_name.title()} for you, sir."
        except:
            return f"Could not find {app_name.title()}. Please check if it's installed."
            
    except Exception as e:
        return f"Error opening {app_name}: {str(e)}"
