"""
LangChain tools for Advanced Process Management
Voice-controlled process monitoring, control, startup management, and service control
"""

from langchain.tools import tool
from tools.process_manager import process_manager
from tools.safety_system import safe_tool_execution

@tool("list_processes", return_direct=True)
def list_processes_tool(sort_by: str = "memory", limit: int = 15) -> str:
    """
    List running processes sorted by resource usage.
    
    Args:
        sort_by: Sort by 'memory', 'cpu', or 'name' (default: memory)
        limit: Maximum number of processes to show (default: 15)
    
    Examples:
    - "List all processes"
    - "Show running processes"
    - "What processes are using the most memory?"
    - "Show processes sorted by CPU"
    """
    try:
        processes = process_manager.get_top_processes(count=limit, sort_by=sort_by)
        
        if not processes:
            return "No processes found."
        
        result = f"🖥️ **Top {len(processes)} Processes (sorted by {sort_by}):**\n\n"
        
        for i, proc in enumerate(processes, 1):
            status_icon = "🟢" if proc['status'] == 'running' else "⚪"
            
            result += f"**{i}. {proc['name']}** {status_icon}\n"
            result += f"   PID: {proc['pid']}\n"
            result += f"   💾 Memory: {proc['memory_mb']} MB ({proc['memory_percent']}%)\n"
            result += f"   ⚡ CPU: {proc['cpu_percent']}%\n"
            result += f"   🧵 Threads: {proc['num_threads']}\n\n"
        
        return result
    
    except Exception as e:
        return f"Error listing processes: {str(e)}"

@tool("get_system_stats", return_direct=True)
def get_system_stats_tool() -> str:
    """
    Get overall system resource statistics (CPU, memory, disk usage).
    
    Examples:
    - "Show system stats"
    - "What's my system resource usage?"
    - "How much memory is being used?"
    - "System performance"
    """
    try:
        stats = process_manager.get_system_stats()
        
        result = "📊 **System Resource Statistics:**\n\n"
        
        # CPU
        result += f"**🖥️ CPU:**\n"
        result += f"   Cores: {stats['cpu_count']}\n"
        result += f"   Total Usage: {stats['cpu_percent_total']}%\n"
        result += f"   Per Core: {', '.join(f'{x}%' for x in stats['cpu_percent_per_core'][:4])}"
        if len(stats['cpu_percent_per_core']) > 4:
            result += "...\n"
        else:
            result += "\n"
        result += "\n"
        
        # Memory
        result += f"**💾 Memory:**\n"
        result += f"   Total: {stats['memory_total_gb']} GB\n"
        result += f"   Used: {stats['memory_used_gb']} GB\n"
        result += f"   Usage: {stats['memory_percent']}%\n\n"
        
        # Disk
        result += f"**💿 Disk:**\n"
        result += f"   Total: {stats['disk_total_gb']} GB\n"
        result += f"   Used: {stats['disk_used_gb']} GB\n"
        result += f"   Usage: {stats['disk_percent']}%\n\n"
        
        # Processes
        result += f"**🔧 Processes:**\n"
        result += f"   Total Running: {stats['process_count']}\n"
        
        return result
    
    except Exception as e:
        return f"Error getting system stats: {str(e)}"

@tool("find_process", return_direct=True)
def find_process_tool(name: str) -> str:
    """
    Find processes by name (partial matching).
    
    Args:
        name: Process name or partial name to search for
    
    Examples:
    - "Find Chrome processes"
    - "Search for Python process"
    - "Is notepad running?"
    """
    try:
        processes = process_manager.get_process_by_name(name)
        
        if not processes:
            return f"❌ No processes found matching '{name}'"
        
        result = f"🔍 **Found {len(processes)} process(es) matching '{name}':**\n\n"
        
        for proc in processes:
            status_icon = "🟢" if proc['status'] == 'running' else "⚪"
            
            result += f"**{proc['name']}** {status_icon}\n"
            result += f"   PID: {proc['pid']}\n"
            result += f"   💾 Memory: {proc['memory_mb']} MB\n"
            result += f"   ⚡ CPU: {proc['cpu_percent']}%\n\n"
        
        return result
    
    except Exception as e:
        return f"Error finding process: {str(e)}"

@tool("get_process_details", return_direct=True)
def get_process_details_tool(pid: int) -> str:
    """
    Get detailed information about a specific process by PID.
    
    Args:
        pid: Process ID
    
    Examples:
    - "Show details for process 1234"
    - "Get info about PID 5678"
    """
    try:
        proc = process_manager.get_process_by_pid(pid)
        
        if not proc:
            return f"❌ Process with PID {pid} not found or access denied"
        
        result = f"📋 **Process Details (PID {pid}):**\n\n"
        result += f"**Name:** {proc['name']}\n"
        result += f"**Executable:** {proc['exe']}\n"
        result += f"**Command Line:** {proc['cmdline'][:100]}{'...' if len(proc['cmdline']) > 100 else ''}\n"
        result += f"**User:** {proc['username']}\n"
        result += f"**Status:** {proc['status']}\n"
        result += f"**Started:** {proc['create_time']}\n\n"
        
        result += f"**Resources:**\n"
        result += f"   ⚡ CPU: {proc['cpu_percent']}%\n"
        result += f"   💾 Memory: {proc['memory_mb']} MB ({proc['memory_percent']}%)\n"
        result += f"   🧵 Threads: {proc['num_threads']}\n"
        result += f"   🔧 Handles: {proc['num_handles']}\n"
        
        return result
    
    except Exception as e:
        return f"Error getting process details: {str(e)}"

@tool("kill_process", return_direct=True)
@safe_tool_execution("kill_process", requires_confirmation=True)
def kill_process_tool(pid: int = None, name: str = None, force: bool = False) -> str:
    """
    Kill a process by PID or name.
    
    Args:
        pid: Process ID to kill (optional if name provided)
        name: Process name to kill (optional if pid provided)
        force: Force kill if normal termination fails (default: False)
    
    Examples:
    - "Kill process 1234"
    - "Kill Chrome"
    - "Force kill notepad"
    - "Terminate process 5678"
    
    ⚠️ SAFETY: This is a potentially dangerous operation requiring confirmation.
    """
    try:
        if pid:
            # Kill by PID
            proc_info = process_manager.get_process_by_pid(pid)
            if not proc_info:
                return f"❌ Process with PID {pid} not found"
            
            success = process_manager.kill_process(pid, force=force)
            
            if success:
                return f"✅ Successfully killed process: {proc_info['name']} (PID {pid})"
            else:
                return f"❌ Failed to kill process {pid}. May require administrator privileges."
        
        elif name:
            # Kill by name
            count = process_manager.kill_process_by_name(name)
            
            if count > 0:
                return f"✅ Successfully killed {count} process(es) matching '{name}'"
            else:
                return f"❌ No processes found matching '{name}' or failed to kill"
        
        else:
            return "❌ Please provide either a PID or process name"
    
    except Exception as e:
        return f"Error killing process: {str(e)}"

@tool("list_startup_programs", return_direct=True)
def list_startup_programs_tool() -> str:
    """
    List programs that start automatically with Windows.
    
    Examples:
    - "List startup programs"
    - "What programs start with Windows?"
    - "Show autostart programs"
    """
    try:
        programs = process_manager.get_startup_programs()
        
        if not programs:
            return "No startup programs found."
        
        result = f"🚀 **Windows Startup Programs ({len(programs)}):**\n\n"
        
        # Group by location
        current_user = [p for p in programs if p['location'] == 'Current User']
        local_machine = [p for p in programs if p['location'] == 'Local Machine']
        
        if current_user:
            result += f"**👤 Current User ({len(current_user)}):**\n"
            for prog in current_user:
                type_icon = "🔄" if prog['type'] == 'RunOnce' else "♾️"
                result += f"   {type_icon} **{prog['name']}**\n"
                result += f"      Command: {prog['command'][:80]}{'...' if len(prog['command']) > 80 else ''}\n"
            result += "\n"
        
        if local_machine:
            result += f"**🖥️ Local Machine ({len(local_machine)}):**\n"
            for prog in local_machine:
                type_icon = "🔄" if prog['type'] == 'RunOnce' else "♾️"
                result += f"   {type_icon} **{prog['name']}**\n"
                result += f"      Command: {prog['command'][:80]}{'...' if len(prog['command']) > 80 else ''}\n"
        
        return result
    
    except Exception as e:
        return f"Error listing startup programs: {str(e)}"

@tool("add_startup_program", return_direct=True)
@safe_tool_execution("add_startup_program", requires_confirmation=True)
def add_startup_program_tool(name: str, command: str, current_user: bool = True) -> str:
    """
    Add a program to Windows startup.
    
    Args:
        name: Name for the startup entry
        command: Full path to the executable or command
        current_user: True for current user, False for all users (requires admin)
    
    Examples:
    - "Add Notepad to startup"
    - "Make Chrome start with Windows"
    
    ⚠️ SAFETY: This modifies system startup configuration.
    """
    try:
        success = process_manager.add_startup_program(name, command, current_user)
        
        location = "Current User" if current_user else "Local Machine"
        
        if success:
            return f"✅ Added '{name}' to startup ({location})"
        else:
            return f"❌ Failed to add startup program. May require administrator privileges."
    
    except Exception as e:
        return f"Error adding startup program: {str(e)}"

@tool("remove_startup_program", return_direct=True)
@safe_tool_execution("remove_startup_program", requires_confirmation=True)
def remove_startup_program_tool(name: str, location: str = "Current User") -> str:
    """
    Remove a program from Windows startup.
    
    Args:
        name: Name of the startup entry to remove
        location: "Current User" or "Local Machine"
    
    Examples:
    - "Remove Notepad from startup"
    - "Disable Chrome from autostart"
    
    ⚠️ SAFETY: This modifies system startup configuration.
    """
    try:
        success = process_manager.remove_startup_program(name, location)
        
        if success:
            return f"✅ Removed '{name}' from startup ({location})"
        else:
            return f"❌ Failed to remove startup program '{name}'. Not found or access denied."
    
    except Exception as e:
        return f"Error removing startup program: {str(e)}"

@tool("list_services", return_direct=True)
def list_services_tool() -> str:
    """
    List Windows services.
    
    Examples:
    - "List Windows services"
    - "Show services"
    - "What services are running?"
    
    Note: May require administrator privileges for full information.
    """
    try:
        services = process_manager.list_services()
        
        if not services:
            return "No services found or insufficient permissions."
        
        # Group by state
        running = [s for s in services if s.get('state') == 'RUNNING']
        stopped = [s for s in services if s.get('state') == 'STOPPED']
        other = [s for s in services if s.get('state') not in ['RUNNING', 'STOPPED']]
        
        result = f"🔧 **Windows Services:**\n\n"
        
        result += f"**🟢 Running ({len(running)}):**\n"
        for svc in running[:10]:  # Show first 10
            result += f"   • {svc.get('display_name', svc['name'])}\n"
        if len(running) > 10:
            result += f"   ... and {len(running) - 10} more\n"
        result += "\n"
        
        result += f"**⚪ Stopped ({len(stopped)}):**\n"
        for svc in stopped[:10]:  # Show first 10
            result += f"   • {svc.get('display_name', svc['name'])}\n"
        if len(stopped) > 10:
            result += f"   ... and {len(stopped) - 10} more\n"
        
        if other:
            result += f"\n**🔵 Other ({len(other)}):**\n"
            for svc in other[:5]:
                result += f"   • {svc.get('display_name', svc['name'])} - {svc.get('state', 'unknown')}\n"
        
        result += f"\n**Total Services:** {len(services)}"
        
        return result
    
    except Exception as e:
        return f"Error listing services: {str(e)}"

@tool("control_service", return_direct=True)
@safe_tool_execution("control_service", requires_confirmation=True)
def control_service_tool(service_name: str, action: str) -> str:
    """
    Control a Windows service (start, stop, restart).
    
    Args:
        service_name: Name of the service
        action: Action to perform ('start', 'stop', 'restart')
    
    Examples:
    - "Start Windows Update service"
    - "Stop Print Spooler"
    - "Restart DHCP Client"
    
    ⚠️ SAFETY: This requires administrator privileges and can affect system functionality.
    """
    try:
        if action.lower() not in ['start', 'stop', 'restart']:
            return f"❌ Invalid action. Use 'start', 'stop', or 'restart'"
        
        success = process_manager.control_service(service_name, action.lower())
        
        if success:
            return f"✅ Successfully {action}ed service: {service_name}"
        else:
            return f"❌ Failed to {action} service '{service_name}'. May require administrator privileges or service not found."
    
    except Exception as e:
        return f"Error controlling service: {str(e)}"

