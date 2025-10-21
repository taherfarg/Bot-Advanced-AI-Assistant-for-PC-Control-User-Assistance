"""
LangChain tools for Command History & Shortcuts
Voice-controlled command history, aliases, and macros
"""

from langchain.tools import tool
from tools.command_history import command_history

@tool("show_command_history", return_direct=True)
def show_command_history_tool(limit: int = 10) -> str:
    """
    Show recent command history.
    
    Args:
        limit: Number of recent commands to show (default: 10)
    
    Examples:
    - "Show command history"
    - "What commands did I run?"
    - "Show my last 20 commands"
    """
    try:
        history = command_history.get_history(limit=limit)
        
        if not history:
            return "No command history yet."
        
        result = f"📜 **Recent Commands ({len(history)}):**\n\n"
        
        for i, entry in enumerate(reversed(history), 1):
            status_icon = "✅" if entry.get('status') == 'success' else "❌" if entry.get('status') == 'error' else "⚠️"
            timestamp = entry.get('timestamp', '')[:19]  # YYYY-MM-DD HH:MM:SS
            
            result += f"**{i}. {status_icon} {entry['command'][:60]}...**\n" if len(entry['command']) > 60 else f"**{i}. {status_icon} {entry['command']}**\n"
            result += f"   Time: {timestamp}\n"
            if entry.get('response'):
                result += f"   Response: {entry['response'][:80]}...\n" if len(entry['response']) > 80 else f"   Response: {entry['response']}\n"
            result += "\n"
        
        return result
    
    except Exception as e:
        return f"Error showing command history: {str(e)}"

@tool("repeat_last_command", return_direct=False)
def repeat_last_command_tool() -> str:
    """
    Get the last command to repeat it.
    
    Examples:
    - "Repeat last command"
    - "Do that again"
    - "Run the last command again"
    """
    try:
        last = command_history.get_last_command()
        
        if not last:
            return "No previous command to repeat."
        
        # Return the command so the agent can execute it
        return f"Repeating command: {last['command']}"
    
    except Exception as e:
        return f"Error repeating command: {str(e)}"

@tool("search_command_history", return_direct=True)
def search_command_history_tool(query: str, limit: int = 10) -> str:
    """
    Search command history for specific commands.
    
    Args:
        query: Search query
        limit: Maximum number of results (default: 10)
    
    Examples:
    - "Search history for window commands"
    - "Find commands about processes"
    - "Search for screenshot commands"
    """
    try:
        results = command_history.search_history(query, limit=limit)
        
        if not results:
            return f"No commands found matching '{query}'"
        
        result = f"🔍 **Found {len(results)} command(s) matching '{query}':**\n\n"
        
        for i, entry in enumerate(results, 1):
            status_icon = "✅" if entry.get('status') == 'success' else "❌"
            timestamp = entry.get('timestamp', '')[:19]
            
            result += f"**{i}. {status_icon} {entry['command']}**\n"
            result += f"   Time: {timestamp}\n\n"
        
        return result
    
    except Exception as e:
        return f"Error searching command history: {str(e)}"

@tool("create_command_alias", return_direct=True)
def create_command_alias_tool(alias: str, command: str) -> str:
    """
    Create a shortcut alias for a command.
    
    Args:
        alias: Short alias name
        command: Full command
    
    Examples:
    - "Create alias 'stats' for 'show system stats'"
    - "Make a shortcut 'wins' for 'list open windows'"
    - "Alias 'procs' to 'list processes'"
    """
    try:
        command_history.add_alias(alias, command)
        return f"✅ Created alias '{alias}' → '{command}'"
    
    except Exception as e:
        return f"Error creating alias: {str(e)}"

@tool("remove_command_alias", return_direct=True)
def remove_command_alias_tool(alias: str) -> str:
    """
    Remove a command alias.
    
    Args:
        alias: Alias name to remove
    
    Examples:
    - "Remove alias 'stats'"
    - "Delete shortcut 'wins'"
    """
    try:
        success = command_history.remove_alias(alias)
        
        if success:
            return f"✅ Removed alias '{alias}'"
        else:
            return f"❌ Alias '{alias}' not found"
    
    except Exception as e:
        return f"Error removing alias: {str(e)}"

@tool("list_command_aliases", return_direct=True)
def list_command_aliases_tool() -> str:
    """
    List all command aliases.
    
    Examples:
    - "List all aliases"
    - "Show my shortcuts"
    - "What aliases do I have?"
    """
    try:
        aliases = command_history.get_all_aliases()
        
        if not aliases:
            return "No command aliases configured."
        
        result = f"⚡ **Command Aliases ({len(aliases)}):**\n\n"
        
        for alias, command in sorted(aliases.items()):
            result += f"**{alias}** → {command}\n"
        
        return result
    
    except Exception as e:
        return f"Error listing aliases: {str(e)}"

@tool("start_recording_macro", return_direct=True)
def start_recording_macro_tool(macro_name: str) -> str:
    """
    Start recording a macro (sequence of commands).
    
    Args:
        macro_name: Name for the macro
    
    Examples:
    - "Start recording macro 'morning_routine'"
    - "Record macro 'cleanup'"
    """
    try:
        command_history.start_macro_recording(macro_name)
        return f"🔴 Recording macro '{macro_name}'. Commands will be saved until you stop recording."
    
    except Exception as e:
        return f"Error starting macro recording: {str(e)}"

@tool("stop_recording_macro", return_direct=True)
def stop_recording_macro_tool() -> str:
    """
    Stop recording the current macro.
    
    Examples:
    - "Stop recording macro"
    - "Finish macro"
    """
    try:
        if not command_history.is_recording_macro():
            return "❌ No macro is currently being recorded"
        
        macro_name = command_history.stop_macro_recording()
        macro = command_history.get_macro(macro_name)
        
        return f"⏹️ Stopped recording macro '{macro_name}' ({len(macro)} commands)"
    
    except Exception as e:
        return f"Error stopping macro recording: {str(e)}"

@tool("list_macros", return_direct=True)
def list_macros_tool() -> str:
    """
    List all saved macros.
    
    Examples:
    - "List all macros"
    - "Show my macros"
    - "What macros do I have?"
    """
    try:
        macros = command_history.get_all_macros()
        
        if not macros:
            return "No macros saved."
        
        result = f"🎬 **Saved Macros ({len(macros)}):**\n\n"
        
        for name, commands in sorted(macros.items()):
            result += f"**{name}** ({len(commands)} commands):\n"
            for i, cmd in enumerate(commands[:3], 1):  # Show first 3 commands
                result += f"   {i}. {cmd[:50]}...\n" if len(cmd) > 50 else f"   {i}. {cmd}\n"
            if len(commands) > 3:
                result += f"   ... and {len(commands) - 3} more\n"
            result += "\n"
        
        return result
    
    except Exception as e:
        return f"Error listing macros: {str(e)}"

@tool("run_macro", return_direct=False)
def run_macro_tool(macro_name: str) -> str:
    """
    Run a saved macro (execute all commands in sequence).
    
    Args:
        macro_name: Name of the macro to run
    
    Examples:
    - "Run macro 'morning_routine'"
    - "Execute macro 'cleanup'"
    """
    try:
        macro = command_history.get_macro(macro_name)
        
        if not macro:
            return f"❌ Macro '{macro_name}' not found"
        
        # Return info about the macro
        return f"▶️ Running macro '{macro_name}' with {len(macro)} commands: {', '.join(macro)}"
    
    except Exception as e:
        return f"Error running macro: {str(e)}"

@tool("delete_macro", return_direct=True)
def delete_macro_tool(macro_name: str) -> str:
    """
    Delete a saved macro.
    
    Args:
        macro_name: Name of the macro to delete
    
    Examples:
    - "Delete macro 'old_routine'"
    - "Remove macro 'test'"
    """
    try:
        success = command_history.delete_macro(macro_name)
        
        if success:
            return f"✅ Deleted macro '{macro_name}'"
        else:
            return f"❌ Macro '{macro_name}' not found"
    
    except Exception as e:
        return f"Error deleting macro: {str(e)}"

@tool("show_command_stats", return_direct=True)
def show_command_stats_tool() -> str:
    """
    Show command history statistics.
    
    Examples:
    - "Show command statistics"
    - "What are my command stats?"
    - "Command usage statistics"
    """
    try:
        stats = command_history.get_stats()
        
        result = "📊 **Command History Statistics:**\n\n"
        result += f"**Total Commands:** {stats['total_commands']}\n"
        result += f"**Successful:** {stats['successful']} ✅\n"
        result += f"**Failed:** {stats['failed']} ❌\n"
        result += f"**Success Rate:** {stats['success_rate']}%\n\n"
        
        result += f"**Aliases:** {stats['total_aliases']}\n"
        result += f"**Macros:** {stats['total_macros']}\n\n"
        
        if stats['most_used']:
            result += "**Most Used Commands:**\n"
            for i, (cmd, count) in enumerate(stats['most_used'], 1):
                result += f"   {i}. {cmd} ({count} times)\n"
        
        return result
    
    except Exception as e:
        return f"Error getting command stats: {str(e)}"

