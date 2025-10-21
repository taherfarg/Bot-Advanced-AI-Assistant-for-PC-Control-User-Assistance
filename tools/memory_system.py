from langchain.tools import tool
import json
import os
from datetime import datetime
from typing import Dict, List
from tools.safety_system import safe_tool_execution

MEMORY_FILE = "Bot_memory.json"

def load_memory() -> Dict:
    """Load memory from file"""
    if os.path.exists(MEMORY_FILE):
        try:
            with open(MEMORY_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return {"preferences": {}, "facts": {}, "conversations": [], "reminders": []}
    return {"preferences": {}, "facts": {}, "conversations": [], "reminders": []}

def save_memory(memory_data: Dict):
    """Save memory to file"""
    try:
        with open(MEMORY_FILE, 'w', encoding='utf-8') as f:
            json.dump(memory_data, f, indent=2, ensure_ascii=False)
    except Exception as e:
        print(f"Error saving memory: {e}")

@tool("remember_fact", return_direct=True)
def remember_fact(key: str, value: str) -> str:
    """
    Remember a fact about the user or something important.
    Examples: "remember my name is John", "remember I like coffee", "remember my birthday is March 15"
    """
    try:
        memory = load_memory()
        memory["facts"][key.lower()] = {
            "value": value,
            "timestamp": datetime.now().isoformat()
        }
        save_memory(memory)
        return f"I'll remember that {key}: {value}, sir."
    except Exception as e:
        return f"Error saving memory: {str(e)}"

@tool("recall_fact", return_direct=True)
def recall_fact(key: str) -> str:
    """
    Recall a previously remembered fact.
    Examples: "what's my name?", "do you remember my birthday?", "what do I like?"
    """
    try:
        memory = load_memory()
        key_lower = key.lower()
        
        # Direct key match
        if key_lower in memory["facts"]:
            fact = memory["facts"][key_lower]
            return f"I remember: {key} is {fact['value']}"
        
        # Fuzzy search through facts
        matches = []
        for fact_key, fact_data in memory["facts"].items():
            if key_lower in fact_key or any(word in fact_key for word in key_lower.split()):
                matches.append(f"{fact_key}: {fact_data['value']}")
        
        if matches:
            return f"I found these related facts:\n" + "\n".join(matches)
        else:
            return f"I don't have any information about {key} in my memory."
    except Exception as e:
        return f"Error recalling memory: {str(e)}"

@tool("set_reminder", return_direct=True)
def set_reminder(reminder_text: str, when: str = "later") -> str:
    """
    Set a reminder for later.
    Examples: "remind me to call mom", "set reminder to buy groceries", "remind me about the meeting tomorrow"
    """
    try:
        memory = load_memory()
        reminder = {
            "text": reminder_text,
            "when": when,
            "created": datetime.now().isoformat(),
            "completed": False
        }
        memory["reminders"].append(reminder)
        save_memory(memory)
        return f"I've set a reminder: {reminder_text} ({when}), sir."
    except Exception as e:
        return f"Error setting reminder: {str(e)}"

@tool("show_reminders", return_direct=True)
def show_reminders() -> str:
    """
    Show all active reminders.
    Examples: "show my reminders", "what reminders do I have?"
    """
    try:
        memory = load_memory()
        active_reminders = [r for r in memory["reminders"] if not r.get("completed", False)]
        
        if not active_reminders:
            return "You have no active reminders, sir."
        
        result = "Your active reminders:\n\n"
        for i, reminder in enumerate(active_reminders, 1):
            created_date = datetime.fromisoformat(reminder["created"]).strftime("%m/%d %H:%M")
            result += f"{i}. {reminder['text']} ({reminder['when']}) - set on {created_date}\n"
        
        return result
    except Exception as e:
        return f"Error showing reminders: {str(e)}"

@tool("complete_reminder", return_direct=True)
def complete_reminder(reminder_number: int) -> str:
    """
    Mark a reminder as completed.
    Examples: "complete reminder 1", "mark reminder 2 as done"
    """
    try:
        memory = load_memory()
        active_reminders = [i for i, r in enumerate(memory["reminders"]) if not r.get("completed", False)]
        
        if reminder_number < 1 or reminder_number > len(active_reminders):
            return f"Invalid reminder number. You have {len(active_reminders)} active reminders."
        
        reminder_index = active_reminders[reminder_number - 1]
        memory["reminders"][reminder_index]["completed"] = True
        memory["reminders"][reminder_index]["completed_at"] = datetime.now().isoformat()
        
        reminder_text = memory["reminders"][reminder_index]["text"]
        save_memory(memory)
        
        return f"Marked reminder '{reminder_text}' as completed, sir."
    except Exception as e:
        return f"Error completing reminder: {str(e)}"

@tool("set_preference", return_direct=True)
def set_preference(setting: str, value: str) -> str:
    """
    Set a user preference or setting.
    Examples: "set my favorite color to blue", "my preferred temperature is 22 degrees"
    """
    try:
        memory = load_memory()
        memory["preferences"][setting.lower()] = {
            "value": value,
            "timestamp": datetime.now().isoformat()
        }
        save_memory(memory)
        return f"I've noted your preference: {setting} is {value}, sir."
    except Exception as e:
        return f"Error setting preference: {str(e)}"

@tool("show_memory", return_direct=True)
def show_memory() -> str:
    """
    Show a summary of all stored memories, facts, and preferences.
    Examples: "show my memory", "what do you know about me?"
    """
    try:
        memory = load_memory()
        
        result = "📚 **Memory Summary**\n\n"
        
        # Facts
        if memory["facts"]:
            result += "🧠 **Facts I Remember:**\n"
            for key, data in memory["facts"].items():
                result += f"• {key}: {data['value']}\n"
            result += "\n"
        
        # Preferences
        if memory["preferences"]:
            result += "⚙️ **Your Preferences:**\n"
            for key, data in memory["preferences"].items():
                result += f"• {key}: {data['value']}\n"
            result += "\n"
        
        # Active reminders
        active_reminders = [r for r in memory["reminders"] if not r.get("completed", False)]
        if active_reminders:
            result += f"📝 **Active Reminders:** {len(active_reminders)}\n"
            for i, reminder in enumerate(active_reminders[:3], 1):  # Show first 3
                result += f"• {reminder['text']}\n"
            if len(active_reminders) > 3:
                result += f"... and {len(active_reminders) - 3} more\n"
            result += "\n"
        
        # Conversation count
        result += f"💬 **Conversations logged:** {len(memory.get('conversations', []))}\n"
        
        if not memory["facts"] and not memory["preferences"] and not active_reminders:
            result = "I don't have any specific memories about you yet, sir. You can teach me by saying things like 'remember my name is...' or 'my favorite color is...'"
        
        return result
    except Exception as e:
        return f"Error showing memory: {str(e)}"

@tool("clear_memory", return_direct=True)
@safe_tool_execution("clear_memory", requires_confirmation=True)
def clear_memory(memory_type: str = "all") -> str:
    """
    Clear specific types of memory. Types: 'facts', 'preferences', 'reminders', 'all'
    Examples: "clear my reminders", "clear all memory", "forget my preferences"
    
    ⚠️ SAFETY: This operation requires confirmation and is logged.
    """
    try:
        memory = load_memory()
        
        if memory_type.lower() == "facts":
            memory["facts"] = {}
            message = "Cleared all facts from memory, sir."
        elif memory_type.lower() == "preferences":
            memory["preferences"] = {}
            message = "Cleared all preferences from memory, sir."
        elif memory_type.lower() == "reminders":
            memory["reminders"] = []
            message = "Cleared all reminders from memory, sir."
        elif memory_type.lower() == "all":
            memory = {"preferences": {}, "facts": {}, "conversations": [], "reminders": []}
            message = "Cleared all memory, sir. Starting fresh."
        else:
            return "Available memory types to clear: facts, preferences, reminders, all"
        
        save_memory(memory)
        return message
    except Exception as e:
        return f"Error clearing memory: {str(e)}"
