from langchain.tools import tool
import json
import os
from datetime import datetime, timedelta
from typing import List, Dict, Any
import re

CONVERSATION_HISTORY_FILE = "conversation_history.json"
CONTEXT_MEMORY_FILE = "context_memory.json"

class ConversationContext:
    def __init__(self):
        self.current_session = []
        self.context_memory = self.load_context_memory()
        self.conversation_history = self.load_conversation_history()
        
    def load_context_memory(self) -> Dict:
        if os.path.exists(CONTEXT_MEMORY_FILE):
            try:
                with open(CONTEXT_MEMORY_FILE, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return {"topics": {}, "patterns": {}, "preferences": {}}
        return {"topics": {}, "patterns": {}, "preferences": {}}
    
    def save_context_memory(self):
        with open(CONTEXT_MEMORY_FILE, 'w', encoding='utf-8') as f:
            json.dump(self.context_memory, f, indent=2, ensure_ascii=False)
    
    def load_conversation_history(self) -> List:
        if os.path.exists(CONVERSATION_HISTORY_FILE):
            try:
                with open(CONVERSATION_HISTORY_FILE, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return []
        return []
    
    def save_conversation_history(self):
        # Keep only last 100 conversations
        if len(self.conversation_history) > 100:
            self.conversation_history = self.conversation_history[-100:]
        
        with open(CONVERSATION_HISTORY_FILE, 'w', encoding='utf-8') as f:
            json.dump(self.conversation_history, f, indent=2, ensure_ascii=False)

# Global context instance
conversation_context = ConversationContext()

@tool("analyze_conversation_context", return_direct=True)
def analyze_conversation_context() -> str:
    """
    Analyzes the current conversation context and provides insights.
    Use when you need to understand the conversation flow or provide contextual responses.
    """
    try:
        context = conversation_context
        
        if not context.current_session:
            return "This is the beginning of our conversation, sir. How may I assist you today?"
        
        recent_topics = []
        for entry in context.current_session[-5:]:  # Last 5 interactions
            if 'topic' in entry:
                recent_topics.append(entry['topic'])
        
        analysis = "Based on our conversation:\n"
        
        if recent_topics:
            analysis += f"• Recent topics: {', '.join(set(recent_topics))}\n"
        
        # Check for patterns
        if len(context.current_session) > 3:
            analysis += f"• We've been discussing this for {len(context.current_session)} exchanges\n"
        
        # Check for follow-up opportunities
        last_entry = context.current_session[-1]
        if 'tools_used' in last_entry:
            analysis += f"• Last action: {', '.join(last_entry['tools_used'])}\n"
        
        return analysis
        
    except Exception as e:
        return f"Error analyzing context: {str(e)}"

@tool("add_conversation_entry", return_direct=False)
def add_conversation_entry(user_input: str, bot_response: str, tools_used: List[str] = None) -> str:
    """
    Adds an entry to the conversation context for better continuity.
    """
    try:
        entry = {
            "timestamp": datetime.now().isoformat(),
            "user_input": user_input,
            "bot_response": bot_response,
            "tools_used": tools_used or [],
            "topic": extract_topic(user_input)
        }
        
        conversation_context.current_session.append(entry)
        conversation_context.conversation_history.append(entry)
        conversation_context.save_conversation_history()
        
        return "Context updated"
        
    except Exception as e:
        return f"Error updating context: {str(e)}"

@tool("get_conversation_summary", return_direct=True)
def get_conversation_summary() -> str:
    """
    Provides a summary of the current conversation session.
    """
    try:
        context = conversation_context
        
        if not context.current_session:
            return "No conversation history in this session yet, sir."
        
        total_exchanges = len(context.current_session)
        topics = set()
        tools_used = set()
        
        for entry in context.current_session:
            if entry.get('topic'):
                topics.add(entry['topic'])
            if entry.get('tools_used'):
                tools_used.update(entry['tools_used'])
        
        summary = f"📊 **Conversation Summary:**\n\n"
        summary += f"• **Exchanges:** {total_exchanges}\n"
        summary += f"• **Topics discussed:** {', '.join(topics) if topics else 'General conversation'}\n"
        summary += f"• **Tools used:** {', '.join(tools_used) if tools_used else 'None'}\n"
        summary += f"• **Duration:** Since session started\n"
        
        return summary
        
    except Exception as e:
        return f"Error generating summary: {str(e)}"

def extract_topic(text: str) -> str:
    """Extract the main topic from user input"""
    text_lower = text.lower()
    
    # Common topics
    if any(word in text_lower for word in ['time', 'clock', 'hour']):
        return "time_queries"
    elif any(word in text_lower for word in ['weather', 'temperature', 'rain', 'sunny']):
        return "weather"
    elif any(word in text_lower for word in ['file', 'folder', 'directory', 'document']):
        return "file_management"
    elif any(word in text_lower for word in ['search', 'find', 'look up', 'google']):
        return "web_search"
    elif any(word in text_lower for word in ['open', 'start', 'launch', 'run']):
        return "system_control"
    elif any(word in text_lower for word in ['remember', 'remind', 'note', 'save']):
        return "memory_management"
    elif any(word in text_lower for word in ['screen', 'display', 'window', 'see']):
        return "screen_analysis"
    else:
        return "general"

@tool("suggest_next_action", return_direct=True)
def suggest_next_action() -> str:
    """
    Suggests relevant next actions based on conversation context and user patterns.
    """
    try:
        context = conversation_context
        
        if not context.current_session:
            return "I'm ready to help you with anything, sir. You could ask me about the time, weather, search the web, manage files, or control your system."
        
        last_entry = context.current_session[-1]
        last_topic = last_entry.get('topic', 'general')
        
        suggestions = {
            "time_queries": "Would you like me to check the time in another city or set a reminder?",
            "weather": "Shall I search for weather forecasts or help you plan based on the weather?",
            "file_management": "Would you like me to organize more files or help you find something specific?",
            "web_search": "Would you like me to search for related information or open any of these links?",
            "system_control": "Is there another application you'd like me to open or system task to perform?",
            "memory_management": "Would you like to review your reminders or add more information to remember?",
            "screen_analysis": "Shall I continue monitoring your screen or help with what's currently displayed?",
            "general": "What would you like to explore next? I can help with files, system control, web searches, or answer questions."
        }
        
        suggestion = suggestions.get(last_topic, suggestions["general"])
        return f"💡 **Suggestion:** {suggestion}"
        
    except Exception as e:
        return f"Error generating suggestions: {str(e)}"
