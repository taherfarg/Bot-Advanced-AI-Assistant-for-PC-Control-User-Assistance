"""
Advanced Process Manager for Bot AI Assistant
Provides process monitoring, control, startup management, and service control
"""

import psutil
import subprocess
import os
import winreg
from typing import List, Dict, Optional
import logging
from datetime import datetime

class ProcessManager:
    """Manages system processes, startup programs, and services"""
    
    def __init__(self):
        self.process_cache = {}
        self.startup_locations = [
            (winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Run"),
            (winreg.HKEY_LOCAL_MACHINE, r"Software\Microsoft\Windows\CurrentVersion\Run"),
            (winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\RunOnce"),
            (winreg.HKEY_LOCAL_MACHINE, r"Software\Microsoft\Windows\CurrentVersion\RunOnce"),
        ]
    
    def get_all_processes(self, sort_by: str = "memory") -> List[Dict]:
        """Get all running processes with detailed information"""
        processes = []
        
        for proc in psutil.process_iter(['pid', 'name', 'username', 'memory_percent', 'cpu_percent', 'status', 'create_time']):
            try:
                pinfo = proc.info
                
                # Get additional details
                try:
                    memory_info = proc.memory_info()
                    memory_mb = memory_info.rss / (1024 * 1024)
                except:
                    memory_mb = 0
                
                try:
                    cpu_percent = proc.cpu_percent(interval=0.1)
                except:
                    cpu_percent = 0
                
                try:
                    num_threads = proc.num_threads()
                except:
                    num_threads = 0
                
                processes.append({
                    'pid': pinfo['pid'],
                    'name': pinfo['name'],
                    'username': pinfo.get('username', 'N/A'),
                    'memory_mb': round(memory_mb, 2),
                    'memory_percent': round(pinfo.get('memory_percent', 0), 2),
                    'cpu_percent': round(cpu_percent, 2),
                    'status': pinfo.get('status', 'unknown'),
                    'num_threads': num_threads,
                    'create_time': pinfo.get('create_time', 0)
                })
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                continue
        
        # Sort processes
        if sort_by == "memory":
            processes.sort(key=lambda x: x['memory_mb'], reverse=True)
        elif sort_by == "cpu":
            processes.sort(key=lambda x: x['cpu_percent'], reverse=True)
        elif sort_by == "name":
            processes.sort(key=lambda x: x['name'].lower())
        
        return processes
    
    def get_process_by_name(self, name: str) -> List[Dict]:
        """Find processes by name (partial matching)"""
        all_procs = self.get_all_processes()
        name_lower = name.lower()
        
        matching = []
        for proc in all_procs:
            if name_lower in proc['name'].lower():
                matching.append(proc)
        
        return matching
    
    def get_process_by_pid(self, pid: int) -> Optional[Dict]:
        """Get detailed information about a specific process"""
        try:
            proc = psutil.Process(pid)
            
            memory_info = proc.memory_info()
            
            return {
                'pid': proc.pid,
                'name': proc.name(),
                'exe': proc.exe() if hasattr(proc, 'exe') else 'N/A',
                'cmdline': ' '.join(proc.cmdline()) if proc.cmdline() else 'N/A',
                'username': proc.username() if hasattr(proc, 'username') else 'N/A',
                'status': proc.status(),
                'create_time': datetime.fromtimestamp(proc.create_time()).strftime('%Y-%m-%d %H:%M:%S'),
                'cpu_percent': round(proc.cpu_percent(interval=0.1), 2),
                'memory_mb': round(memory_info.rss / (1024 * 1024), 2),
                'memory_percent': round(proc.memory_percent(), 2),
                'num_threads': proc.num_threads(),
                'num_handles': proc.num_handles() if hasattr(proc, 'num_handles') else 'N/A',
            }
        except (psutil.NoSuchProcess, psutil.AccessDenied) as e:
            logging.error(f"Error getting process {pid}: {e}")
            return None
    
    def kill_process(self, pid: int, force: bool = False) -> bool:
        """Kill a process by PID"""
        try:
            proc = psutil.Process(pid)
            
            if force:
                proc.kill()  # SIGKILL
            else:
                proc.terminate()  # SIGTERM
            
            # Wait for process to terminate
            try:
                proc.wait(timeout=3)
            except psutil.TimeoutExpired:
                if not force:
                    # If terminate didn't work, force kill
                    proc.kill()
                    proc.wait(timeout=3)
            
            return True
        except (psutil.NoSuchProcess, psutil.AccessDenied) as e:
            logging.error(f"Error killing process {pid}: {e}")
            return False
    
    def kill_process_by_name(self, name: str) -> int:
        """Kill all processes matching a name. Returns count of killed processes."""
        matching = self.get_process_by_name(name)
        killed_count = 0
        
        for proc in matching:
            if self.kill_process(proc['pid']):
                killed_count += 1
        
        return killed_count
    
    def get_system_stats(self) -> Dict:
        """Get overall system resource statistics"""
        cpu_percent = psutil.cpu_percent(interval=1, percpu=True)
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage('/')
        
        return {
            'cpu_count': psutil.cpu_count(),
            'cpu_percent_per_core': [round(x, 1) for x in cpu_percent],
            'cpu_percent_total': round(sum(cpu_percent) / len(cpu_percent), 1),
            'memory_total_gb': round(memory.total / (1024**3), 2),
            'memory_used_gb': round(memory.used / (1024**3), 2),
            'memory_percent': round(memory.percent, 1),
            'disk_total_gb': round(disk.total / (1024**3), 2),
            'disk_used_gb': round(disk.used / (1024**3), 2),
            'disk_percent': round(disk.percent, 1),
            'process_count': len(psutil.pids())
        }
    
    def get_top_processes(self, count: int = 10, sort_by: str = "memory") -> List[Dict]:
        """Get top N processes by resource usage"""
        all_procs = self.get_all_processes(sort_by=sort_by)
        return all_procs[:count]
    
    def get_startup_programs(self) -> List[Dict]:
        """Get list of programs that start with Windows"""
        startup_items = []
        
        for hkey, path in self.startup_locations:
            try:
                key = winreg.OpenKey(hkey, path, 0, winreg.KEY_READ)
                
                i = 0
                while True:
                    try:
                        name, value, _ = winreg.EnumValue(key, i)
                        
                        location = "Current User" if hkey == winreg.HKEY_CURRENT_USER else "Local Machine"
                        run_type = "RunOnce" if "RunOnce" in path else "Run"
                        
                        startup_items.append({
                            'name': name,
                            'command': value,
                            'location': location,
                            'type': run_type,
                            'registry_path': path
                        })
                        
                        i += 1
                    except OSError:
                        break
                
                winreg.CloseKey(key)
            except FileNotFoundError:
                continue
            except Exception as e:
                logging.error(f"Error reading startup programs from {path}: {e}")
        
        return startup_items
    
    def add_startup_program(self, name: str, command: str, current_user: bool = True) -> bool:
        """Add a program to Windows startup"""
        try:
            hkey = winreg.HKEY_CURRENT_USER if current_user else winreg.HKEY_LOCAL_MACHINE
            path = r"Software\Microsoft\Windows\CurrentVersion\Run"
            
            key = winreg.OpenKey(hkey, path, 0, winreg.KEY_WRITE)
            winreg.SetValueEx(key, name, 0, winreg.REG_SZ, command)
            winreg.CloseKey(key)
            
            return True
        except Exception as e:
            logging.error(f"Error adding startup program: {e}")
            return False
    
    def remove_startup_program(self, name: str, location: str = "Current User") -> bool:
        """Remove a program from Windows startup"""
        try:
            hkey = winreg.HKEY_CURRENT_USER if location == "Current User" else winreg.HKEY_LOCAL_MACHINE
            path = r"Software\Microsoft\Windows\CurrentVersion\Run"
            
            key = winreg.OpenKey(hkey, path, 0, winreg.KEY_WRITE)
            winreg.DeleteValue(key, name)
            winreg.CloseKey(key)
            
            return True
        except FileNotFoundError:
            # Try RunOnce
            try:
                path = r"Software\Microsoft\Windows\CurrentVersion\RunOnce"
                key = winreg.OpenKey(hkey, path, 0, winreg.KEY_WRITE)
                winreg.DeleteValue(key, name)
                winreg.CloseKey(key)
                return True
            except:
                pass
        except Exception as e:
            logging.error(f"Error removing startup program: {e}")
        
        return False
    
    def list_services(self) -> List[Dict]:
        """List Windows services (requires admin privileges for full info)"""
        services = []
        
        try:
            # Use Windows sc command to list services
            result = subprocess.run(
                ['sc', 'query', 'type=', 'service', 'state=', 'all'],
                capture_output=True,
                text=True,
                timeout=10
            )
            
            # Parse output
            current_service = {}
            for line in result.stdout.split('\n'):
                line = line.strip()
                
                if line.startswith('SERVICE_NAME:'):
                    if current_service:
                        services.append(current_service)
                    current_service = {'name': line.split(':', 1)[1].strip()}
                elif line.startswith('DISPLAY_NAME:'):
                    current_service['display_name'] = line.split(':', 1)[1].strip()
                elif line.startswith('STATE'):
                    # Extract state (e.g., "STATE : 4  RUNNING")
                    parts = line.split(':')
                    if len(parts) > 1:
                        state_parts = parts[1].strip().split()
                        if len(state_parts) > 1:
                            current_service['state'] = state_parts[1]
            
            if current_service:
                services.append(current_service)
        
        except Exception as e:
            logging.error(f"Error listing services: {e}")
        
        return services
    
    def control_service(self, service_name: str, action: str) -> bool:
        """Control a Windows service (start, stop, restart)"""
        try:
            if action == "start":
                result = subprocess.run(['sc', 'start', service_name], capture_output=True, timeout=10)
            elif action == "stop":
                result = subprocess.run(['sc', 'stop', service_name], capture_output=True, timeout=10)
            elif action == "restart":
                subprocess.run(['sc', 'stop', service_name], capture_output=True, timeout=10)
                import time
                time.sleep(2)
                result = subprocess.run(['sc', 'start', service_name], capture_output=True, timeout=10)
            else:
                return False
            
            return result.returncode == 0
        except Exception as e:
            logging.error(f"Error controlling service {service_name}: {e}")
            return False

# Global process manager instance
process_manager = ProcessManager()

