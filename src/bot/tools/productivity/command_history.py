"""
Command History & Shortcuts System for Bot AI Assistant
Provides command logging, aliases, shortcuts, and macro recording
"""

import json
import os
from datetime import datetime
from typing import List, Dict, Optional
import logging

class CommandHistory:
    """Manages voice command history and shortcuts"""
    
    def __init__(self, history_file: str = "command_history.json"):
        self.history_file = history_file
        self.history: List[Dict] = []
        self.aliases: Dict[str, str] = {}
        self.macros: Dict[str, List[str]] = {}
        self.max_history = 500
        self.load_history()
    
    def load_history(self):
        """Load command history from file"""
        try:
            if os.path.exists(self.history_file):
                with open(self.history_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.history = data.get('history', [])
                    self.aliases = data.get('aliases', {})
                    self.macros = data.get('macros', {})
        except Exception as e:
            logging.error(f"Error loading command history: {e}")
            self.history = []
            self.aliases = {}
            self.macros = {}
    
    def save_history(self):
        """Save command history to file"""
        try:
            data = {
                'history': self.history,
                'aliases': self.aliases,
                'macros': self.macros
            }
            with open(self.history_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            logging.error(f"Error saving command history: {e}")
    
    def add_command(self, command: str, response: str = "", status: str = "success"):
        """
        Add a command to history.
        
        Args:
            command: The voice command
            response: Bot's response (optional)
            status: Command status ('success', 'error', 'cancelled')
        """
        entry = {
            'timestamp': datetime.now().isoformat(),
            'command': command,
            'response': response[:200] if response else "",  # Limit response length
            'status': status
        }
        
        self.history.append(entry)
        
        # Keep only last max_history commands
        if len(self.history) > self.max_history:
            self.history = self.history[-self.max_history:]
        
        self.save_history()
    
    def get_history(self, limit: int = 20, status_filter: Optional[str] = None) -> List[Dict]:
        """
        Get command history.
        
        Args:
            limit: Maximum number of commands to return
            status_filter: Filter by status (optional)
        
        Returns:
            List of command history entries
        """
        history = self.history
        
        if status_filter:
            history = [h for h in history if h.get('status') == status_filter]
        
        return history[-limit:]
    
    def get_last_command(self) -> Optional[Dict]:
        """Get the last command from history"""
        if self.history:
            return self.history[-1]
        return None
    
    def search_history(self, query: str, limit: int = 10) -> List[Dict]:
        """
        Search command history.
        
        Args:
            query: Search query
            limit: Maximum number of results
        
        Returns:
            List of matching commands
        """
        query_lower = query.lower()
        results = []
        
        for entry in reversed(self.history):
            if query_lower in entry['command'].lower():
                results.append(entry)
                if len(results) >= limit:
                    break
        
        return results
    
    def clear_history(self):
        """Clear all command history"""
        self.history = []
        self.save_history()
    
    def add_alias(self, alias: str, command: str):
        """
        Add a command alias/shortcut.
        
        Args:
            alias: The alias name
            command: The full command
        """
        self.aliases[alias.lower()] = command
        self.save_history()
    
    def remove_alias(self, alias: str) -> bool:
        """
        Remove a command alias.
        
        Args:
            alias: The alias name
        
        Returns:
            True if alias was removed, False if not found
        """
        alias_lower = alias.lower()
        if alias_lower in self.aliases:
            del self.aliases[alias_lower]
            self.save_history()
            return True
        return False
    
    def get_alias(self, alias: str) -> Optional[str]:
        """
        Get the command for an alias.
        
        Args:
            alias: The alias name
        
        Returns:
            The command or None if not found
        """
        return self.aliases.get(alias.lower())
    
    def get_all_aliases(self) -> Dict[str, str]:
        """Get all aliases"""
        return self.aliases.copy()
    
    def resolve_alias(self, command: str) -> str:
        """
        Resolve a command through aliases.
        
        Args:
            command: The command (may be an alias)
        
        Returns:
            The resolved command
        """
        # Check if the command starts with an alias
        words = command.split()
        if words and words[0].lower() in self.aliases:
            alias_command = self.aliases[words[0].lower()]
            # Replace the alias with the command
            return alias_command + " " + " ".join(words[1:])
        return command
    
    def start_macro_recording(self, macro_name: str):
        """
        Start recording a macro.
        
        Args:
            macro_name: Name of the macro
        """
        self.macros[macro_name] = []
        self._recording_macro = macro_name
        self.save_history()
    
    def add_to_macro(self, command: str):
        """
        Add a command to the currently recording macro.
        
        Args:
            command: The command to add
        """
        if hasattr(self, '_recording_macro') and self._recording_macro:
            if self._recording_macro in self.macros:
                self.macros[self._recording_macro].append(command)
                self.save_history()
    
    def stop_macro_recording(self) -> Optional[str]:
        """
        Stop recording the current macro.
        
        Returns:
            Name of the macro that was being recorded, or None
        """
        if hasattr(self, '_recording_macro'):
            macro_name = self._recording_macro
            self._recording_macro = None
            self.save_history()
            return macro_name
        return None
    
    def is_recording_macro(self) -> bool:
        """Check if currently recording a macro"""
        return hasattr(self, '_recording_macro') and self._recording_macro is not None
    
    def get_macro(self, macro_name: str) -> Optional[List[str]]:
        """
        Get a macro's commands.
        
        Args:
            macro_name: Name of the macro
        
        Returns:
            List of commands or None if not found
        """
        return self.macros.get(macro_name)
    
    def get_all_macros(self) -> Dict[str, List[str]]:
        """Get all macros"""
        return self.macros.copy()
    
    def delete_macro(self, macro_name: str) -> bool:
        """
        Delete a macro.
        
        Args:
            macro_name: Name of the macro
        
        Returns:
            True if deleted, False if not found
        """
        if macro_name in self.macros:
            del self.macros[macro_name]
            self.save_history()
            return True
        return False
    
    def get_stats(self) -> Dict:
        """Get command history statistics"""
        total_commands = len(self.history)
        
        if not total_commands:
            return {
                'total_commands': 0,
                'successful': 0,
                'failed': 0,
                'total_aliases': 0,
                'total_macros': 0
            }
        
        successful = sum(1 for h in self.history if h.get('status') == 'success')
        failed = sum(1 for h in self.history if h.get('status') == 'error')
        
        # Get most used commands
        command_counts = {}
        for entry in self.history:
            cmd = entry['command'][:50]  # First 50 chars
            command_counts[cmd] = command_counts.get(cmd, 0) + 1
        
        most_used = sorted(command_counts.items(), key=lambda x: x[1], reverse=True)[:5]
        
        return {
            'total_commands': total_commands,
            'successful': successful,
            'failed': failed,
            'success_rate': round((successful / total_commands) * 100, 1) if total_commands > 0 else 0,
            'total_aliases': len(self.aliases),
            'total_macros': len(self.macros),
            'most_used': most_used
        }

# Global command history instance
command_history = CommandHistory()

