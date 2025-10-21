from langchain.tools import tool
import subprocess
import platform
import os
import psutil
import webbrowser
from datetime import datetime
from tools.safety_system import safe_tool_execution

try:
    import sys
    sys.path.append('.')
    from tools.app_finder import open_application_smart, get_application_path
    HAS_APP_FINDER = True
except ImportError:
    HAS_APP_FINDER = False

@tool("open_application", return_direct=True)
def open_application(app_name: str) -> str:
    """
    Opens applications on Windows.
    Examples: "open calculator", "open notepad", "open chrome", "open spotify"
    """
    try:
        system = platform.system()
        app_name = app_name.lower().strip()
        
        if system == "Windows":
            # Try smart app finder first for common applications
            if HAS_APP_FINDER and app_name in ['chrome', 'google chrome', 'firefox', 'mozilla firefox', 'vscode', 'visual studio code', 'code']:
                return open_application_smart(app_name)
            # Common Windows applications with better paths
            apps = {
                "calculator": "calc",
                "notepad": "notepad",
                "paint": "mspaint",
                "chrome": ["chrome", "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe", "C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe"],
                "firefox": ["firefox", "C:\\Program Files\\Mozilla Firefox\\firefox.exe", "C:\\Program Files (x86)\\Mozilla Firefox\\firefox.exe"],
                "edge": "msedge",
                "explorer": "explorer",
                "cmd": "cmd",
                "powershell": "powershell",
                "task manager": "taskmgr",
                "control panel": "control",
                "settings": "ms-settings:",
                "calendar": "outlookcal:",
                "mail": "outlookmail:",
                "photos": "ms-photos:",
                "weather": "bingweather:",
                "news": "bingnews:",
                "maps": "bingmaps:",
                "store": "ms-windows-store:",
                "camera": "microsoft.windows.camera:",
                "clock": "ms-clock:",
                "snipping tool": "ms-screenclip:",
                "spotify": ["spotify", "C:\\Users\\%USERNAME%\\AppData\\Roaming\\Spotify\\Spotify.exe"],
                "discord": ["discord", "C:\\Users\\%USERNAME%\\AppData\\Local\\Discord\\app-*\\Discord.exe"],
                "steam": ["steam", "C:\\Program Files (x86)\\Steam\\steam.exe", "C:\\Program Files\\Steam\\steam.exe"],
                "vscode": ["code", "C:\\Users\\%USERNAME%\\AppData\\Local\\Programs\\Microsoft VS Code\\Code.exe", "C:\\Program Files\\Microsoft VS Code\\Code.exe"],
                "visual studio code": ["code", "C:\\Users\\%USERNAME%\\AppData\\Local\\Programs\\Microsoft VS Code\\Code.exe"],
                "word": "winword",
                "excel": "excel",
                "powerpoint": "powerpnt",
                "outlook": "outlook",
                "teams": "ms-teams:",
                "onenote": "onenote:"
            }
            
            if app_name in apps:
                # Handle URL protocol apps (ms-settings:, outlookcal:, etc.)
                url_protocol_apps = ["settings", "calendar", "mail", "photos", "weather", "news", "maps", "store", "camera", "clock", "snipping tool", "teams", "onenote"]
                if app_name in url_protocol_apps:
                    try:
                        os.startfile(apps[app_name])
                        return f"Opening {app_name.title()} for you, sir."
                    except Exception as e:
                        return f"Could not open {app_name.title()}. It may not be installed. Error: {str(e)}"
                else:
                    app_paths = apps[app_name]
                    if isinstance(app_paths, list):
                        # Try multiple paths
                        opened = False
                        for path in app_paths:
                            try:
                                # Expand environment variables
                                expanded_path = os.path.expandvars(path)
                                if os.path.exists(expanded_path):
                                    subprocess.Popen([expanded_path], shell=False)
                                    opened = True
                                    break
                                else:
                                    # Try as shell command
                                    subprocess.Popen([path], shell=True)
                                    opened = True
                                    break
                            except:
                                continue
                        
                        if opened:
                            return f"Opening {app_name.title()} for you, sir."
                        else:
                            return f"Could not find {app_name.title()}. It may not be installed or in a different location."
                    else:
                        # Single path/command
                        try:
                            subprocess.Popen([app_paths], shell=True)
                            return f"Opening {app_name.title()} for you, sir."
                        except Exception as e:
                            return f"Error opening {app_name.title()}: {str(e)}"
            else:
                # Try to open it directly
                try:
                    subprocess.Popen([app_name], shell=True)
                    return f"Attempting to open {app_name.title()}, sir."
                except Exception as e:
                    return f"Could not open {app_name.title()}. Error: {str(e)}"
        else:
            return f"Application opening is currently optimized for Windows. Your system: {system}"
            
    except Exception as e:
        return f"Could not open {app_name}: {str(e)}"

@tool("system_info", return_direct=True)
def get_system_info() -> str:
    """
    Get comprehensive system information including CPU, memory, disk usage.
    Use when user asks about system status, performance, or hardware info.
    """
    try:
        # CPU Information
        cpu_percent = psutil.cpu_percent(interval=1)
        cpu_count = psutil.cpu_count()
        
        # Memory Information
        memory = psutil.virtual_memory()
        memory_total = round(memory.total / (1024**3), 2)  # GB
        memory_used = round(memory.used / (1024**3), 2)    # GB
        memory_percent = memory.percent
        
        # Disk Information
        disk = psutil.disk_usage('/')
        disk_total = round(disk.total / (1024**3), 2)  # GB
        disk_used = round(disk.used / (1024**3), 2)    # GB
        disk_percent = round((disk_used / disk_total) * 100, 1)
        
        # System Information
        system_info = platform.uname()
        
        return f"""System Status Report:
        
🖥️ System: {system_info.system} {system_info.release}
💻 Machine: {system_info.machine}
🔧 Processor: {system_info.processor}

⚡ CPU: {cpu_percent}% usage ({cpu_count} cores)
🧠 Memory: {memory_used}GB / {memory_total}GB ({memory_percent}% used)
💾 Disk: {disk_used}GB / {disk_total}GB ({disk_percent}% used)

All systems operational, sir."""
        
    except Exception as e:
        return f"Error getting system information: {str(e)}"

@tool("volume_control", return_direct=True)
def control_volume(action: str, level: int = 50) -> str:
    """
    Control system volume. Actions: 'mute', 'unmute', 'set', 'up', 'down'
    Level: 0-100 for 'set' action
    Examples: "mute volume", "set volume to 75", "volume up"
    """
    try:
        system = platform.system()
        action = action.lower().strip()
        
        if system == "Windows":
            if action == "mute":
                subprocess.run(["powershell", "-c", "(New-Object -comObject WScript.Shell).SendKeys([char]173)"], 
                             shell=True, check=True)
                return "Volume muted, sir."
            elif action == "unmute":
                # Unmute by setting volume to 50%
                subprocess.run(["powershell", "-c", f"(New-Object -comObject WScript.Shell).SendKeys([char]175)"], 
                             shell=True, check=True)
                return "Volume unmuted, sir."
            elif action == "up":
                subprocess.run(["powershell", "-c", "(New-Object -comObject WScript.Shell).SendKeys([char]175)"], 
                             shell=True, check=True)
                return "Volume increased, sir."
            elif action == "down":
                subprocess.run(["powershell", "-c", "(New-Object -comObject WScript.Shell).SendKeys([char]174)"], 
                             shell=True, check=True)
                return "Volume decreased, sir."
            elif action == "set":
                # This is more complex on Windows, would need additional libraries
                return f"Setting volume to specific levels requires additional setup on Windows. Use 'up', 'down', 'mute', or 'unmute'."
            else:
                return "Available volume actions: mute, unmute, up, down"
        else:
            return f"Volume control is currently optimized for Windows. Your system: {system}"
            
    except Exception as e:
        return f"Error controlling volume: {str(e)}"

@tool("open_website", return_direct=True)
def open_website(url: str) -> str:
    """
    Open a website in the default browser.
    Examples: "open google.com", "go to youtube", "open github"
    """
    try:
        # Add protocol if not present
        if not url.startswith(('http://', 'https://')):
            # Handle common sites
            common_sites = {
                "google": "https://google.com",
                "youtube": "https://youtube.com",
                "github": "https://github.com",
                "stackoverflow": "https://stackoverflow.com",
                "reddit": "https://reddit.com",
                "twitter": "https://twitter.com",
                "facebook": "https://facebook.com",
                "linkedin": "https://linkedin.com",
                "instagram": "https://instagram.com",
                "amazon": "https://amazon.com",
                "netflix": "https://netflix.com",
                "spotify": "https://spotify.com"
            }
            
            url_lower = url.lower().strip()
            if url_lower in common_sites:
                url = common_sites[url_lower]
            else:
                url = f"https://{url}"
        
        webbrowser.open(url)
        return f"Opening {url} in your browser, sir."
        
    except Exception as e:
        return f"Error opening website: {str(e)}"

@tool("shutdown_system", return_direct=True)
@safe_tool_execution("shutdown_system", requires_confirmation=True)
def shutdown_system(action: str, minutes: int = 0) -> str:
    """
    System power management. Actions: 'shutdown', 'restart', 'sleep', 'cancel'
    Minutes: delay in minutes (0 for immediate)
    Examples: "shutdown computer", "restart in 5 minutes", "put computer to sleep"
    
    ⚠️ SAFETY: This operation requires confirmation and is logged.
    """
    try:
        system = platform.system()
        action = action.lower().strip()
        
        if system == "Windows":
            if action == "shutdown":
                if minutes > 0:
                    subprocess.run([f"shutdown", "/s", "/t", str(minutes * 60)], shell=True)
                    return f"System will shutdown in {minutes} minutes, sir."
                else:
                    return "Are you sure you want to shutdown immediately? This is a safety feature - please specify a delay like 'shutdown in 1 minute'."
            elif action == "restart":
                if minutes > 0:
                    subprocess.run([f"shutdown", "/r", "/t", str(minutes * 60)], shell=True)
                    return f"System will restart in {minutes} minutes, sir."
                else:
                    return "Are you sure you want to restart immediately? Please specify a delay like 'restart in 1 minute'."
            elif action == "sleep":
                subprocess.run(["rundll32.exe", "powrprof.dll,SetSuspendState", "0,1,0"], shell=True)
                return "Putting the system to sleep, sir."
            elif action == "cancel":
                subprocess.run(["shutdown", "/a"], shell=True)
                return "Cancelled any pending shutdown or restart, sir."
            else:
                return "Available actions: shutdown, restart, sleep, cancel"
        else:
            return f"Power management is currently optimized for Windows. Your system: {system}"
            
    except Exception as e:
        return f"Error with power management: {str(e)}"
