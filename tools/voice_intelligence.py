from langchain.tools import tool
import speech_recognition as sr
import json
import re
from datetime import datetime
from typing import Dict, List, Tuple
import os

VOICE_ANALYSIS_FILE = "voice_analysis.json"

@tool("analyze_speech_emotion", return_direct=True)
def analyze_speech_emotion(transcript: str) -> str:
    """
    Analyzes emotion and sentiment from speech transcript.
    """
    try:
        # Analyze emotional indicators in text
        emotion_analysis = detect_emotion_from_text(transcript)
        
        # Analyze speech patterns
        speech_patterns = analyze_speech_patterns(transcript)
        
        # Generate emotional response
        emotional_response = generate_emotional_response(emotion_analysis)
        
        result = f"🎭 **Voice Intelligence Analysis:**\n\n"
        result += f"**Detected Emotion:** {emotion_analysis['primary_emotion']}\n"
        result += f"**Confidence:** {emotion_analysis['confidence']}%\n"
        result += f"**Sentiment:** {emotion_analysis['sentiment']}\n\n"
        
        result += f"**Speech Patterns:**\n"
        for pattern in speech_patterns:
            result += f"• {pattern}\n"
        
        result += f"\n**Appropriate Response:** {emotional_response}"
        
        return result
        
    except Exception as e:
        return f"Error in emotion analysis: {str(e)}"

@tool("adaptive_voice_response", return_direct=True) 
def adaptive_voice_response(user_input: str, detected_emotion: str = "neutral") -> str:
    """
    Adapts Bot's response style based on detected user emotion and context.
    """
    try:
        # Analyze user state
        user_state = analyze_user_state(user_input, detected_emotion)
        
        # Generate appropriate response style
        response_style = determine_response_style(user_state)
        
        # Create adaptive response
        adaptive_response = create_adaptive_response(user_input, response_style)
        
        result = f"🎯 **Adaptive Response System:**\n\n"
        result += f"**User State:** {user_state}\n"
        result += f"**Response Style:** {response_style}\n\n"
        result += f"**Adaptive Response:** {adaptive_response}"
        
        return result
        
    except Exception as e:
        return f"Error in adaptive response: {str(e)}"

@tool("voice_command_intelligence", return_direct=True)
def voice_command_intelligence(command: str) -> str:
    """
    Provides intelligent interpretation of voice commands, including handling ambiguity and context.
    """
    try:
        # Parse command intent
        intent = parse_command_intent(command)
        
        # Handle ambiguity
        ambiguity_resolution = handle_command_ambiguity(command, intent)
        
        # Suggest clarifications if needed
        clarifications = suggest_clarifications(command, intent)
        
        result = f"🧠 **Voice Command Intelligence:**\n\n"
        result += f"**Command:** {command}\n"
        result += f"**Detected Intent:** {intent['action']} - {intent['object']}\n"
        result += f"**Confidence:** {intent['confidence']}%\n\n"
        
        if ambiguity_resolution:
            result += f"**Ambiguity Resolution:** {ambiguity_resolution}\n\n"
        
        if clarifications:
            result += f"**Suggested Clarifications:**\n"
            for clarification in clarifications:
                result += f"• {clarification}\n"
        
        return result
        
    except Exception as e:
        return f"Error in command intelligence: {str(e)}"

@tool("conversational_memory", return_direct=True)
def conversational_memory(current_input: str) -> str:
    """
    Maintains conversational context and references previous interactions intelligently.
    """
    try:
        # Load conversation history
        history = load_conversation_memory()
        
        # Analyze references to previous conversation
        references = find_conversation_references(current_input, history)
        
        # Update memory with current interaction
        update_conversation_memory(current_input, history)
        
        result = f"💭 **Conversational Memory:**\n\n"
        
        if references:
            result += f"**References to Previous Conversation:**\n"
            for ref in references:
                result += f"• {ref}\n"
            result += "\n"
        
        result += f"**Context Continuity:** Maintained across {len(history)} interactions\n"
        result += f"**Memory Status:** Active and learning"
        
        return result
        
    except Exception as e:
        return f"Error in conversational memory: {str(e)}"

@tool("intelligent_interruption_handling", return_direct=True)
def intelligent_interruption_handling(interruption_context: str) -> str:
    """
    Handles interruptions intelligently, maintaining context and resuming appropriately.
    """
    try:
        # Analyze interruption type
        interruption_type = classify_interruption(interruption_context)
        
        # Determine appropriate response
        response_strategy = determine_interruption_response(interruption_type)
        
        # Save context for resumption
        save_interruption_context(interruption_context)
        
        result = f"⏸️ **Interruption Handling:**\n\n"
        result += f"**Interruption Type:** {interruption_type}\n"
        result += f"**Response Strategy:** {response_strategy}\n"
        result += f"**Context Saved:** Yes, ready to resume when appropriate"
        
        return result
        
    except Exception as e:
        return f"Error in interruption handling: {str(e)}"

def detect_emotion_from_text(text: str) -> Dict:
    """Detect emotion from text analysis"""
    text_lower = text.lower()
    
    # Emotion keywords
    emotions = {
        "happy": ["great", "awesome", "excellent", "wonderful", "fantastic", "good", "nice"],
        "frustrated": ["annoying", "stupid", "hate", "terrible", "awful", "bad", "wrong"],
        "excited": ["amazing", "incredible", "wow", "fantastic", "love", "perfect"],
        "confused": ["don't understand", "confused", "unclear", "what", "how", "help"],
        "urgent": ["quickly", "urgent", "asap", "immediately", "hurry", "fast"],
        "tired": ["tired", "exhausted", "sleepy", "worn out"],
        "grateful": ["thank", "thanks", "appreciate", "grateful"]
    }
    
    emotion_scores = {}
    for emotion, keywords in emotions.items():
        score = sum(1 for keyword in keywords if keyword in text_lower)
        if score > 0:
            emotion_scores[emotion] = score
    
    if emotion_scores:
        primary_emotion = max(emotion_scores, key=emotion_scores.get)
        confidence = min(emotion_scores[primary_emotion] * 30, 95)
    else:
        primary_emotion = "neutral"
        confidence = 60
    
    # Determine sentiment
    positive_words = ["good", "great", "nice", "love", "like", "excellent", "perfect"]
    negative_words = ["bad", "hate", "terrible", "awful", "wrong", "stupid"]
    
    positive_count = sum(1 for word in positive_words if word in text_lower)
    negative_count = sum(1 for word in negative_words if word in text_lower)
    
    if positive_count > negative_count:
        sentiment = "positive"
    elif negative_count > positive_count:
        sentiment = "negative"
    else:
        sentiment = "neutral"
    
    return {
        "primary_emotion": primary_emotion,
        "confidence": confidence,
        "sentiment": sentiment,
        "emotion_scores": emotion_scores
    }

def analyze_speech_patterns(transcript: str) -> List[str]:
    """Analyze speech patterns"""
    patterns = []
    
    # Check for urgency indicators
    if any(word in transcript.lower() for word in ["quickly", "urgent", "asap", "hurry"]):
        patterns.append("Urgency detected in speech")
    
    # Check for question patterns
    if "?" in transcript or transcript.lower().startswith(("what", "how", "when", "where", "why", "can", "could", "would")):
        patterns.append("Interrogative pattern - seeking information")
    
    # Check for command patterns
    if transcript.lower().startswith(("please", "can you", "could you", "would you")):
        patterns.append("Polite request pattern")
    elif any(transcript.lower().startswith(word) for word in ["open", "close", "start", "stop", "show", "find"]):
        patterns.append("Direct command pattern")
    
    # Check for length and complexity
    word_count = len(transcript.split())
    if word_count > 20:
        patterns.append("Complex, detailed request")
    elif word_count < 5:
        patterns.append("Brief, concise request")
    
    return patterns if patterns else ["Standard conversational pattern"]

def generate_emotional_response(emotion_analysis: Dict) -> str:
    """Generate appropriate emotional response"""
    emotion = emotion_analysis["primary_emotion"]
    
    responses = {
        "happy": "I'm glad to hear you're in good spirits! How can I help you today?",
        "frustrated": "I understand you might be feeling frustrated. Let me help you resolve this issue.",
        "excited": "I can sense your enthusiasm! I'm here to help you achieve your goals.",
        "confused": "No worries, I'm here to clarify things for you. Let's work through this together.",
        "urgent": "I understand this is urgent. Let me assist you as quickly as possible.",
        "tired": "I notice you might be tired. I'll keep my responses concise and helpful.",
        "grateful": "You're very welcome! I'm always happy to help.",
        "neutral": "I'm ready to assist you with whatever you need."
    }
    
    return responses.get(emotion, responses["neutral"])

def analyze_user_state(user_input: str, emotion: str) -> str:
    """Analyze overall user state"""
    input_lower = user_input.lower()
    
    if emotion in ["frustrated", "confused"] or any(word in input_lower for word in ["problem", "issue", "error"]):
        return "Problem-solving mode"
    elif emotion in ["excited", "happy"] or any(word in input_lower for word in ["new", "learn", "try"]):
        return "Exploration mode"
    elif emotion == "urgent" or any(word in input_lower for word in ["quick", "fast", "asap"]):
        return "Efficiency mode"
    elif any(word in input_lower for word in ["help", "how", "what", "guide"]):
        return "Learning mode"
    else:
        return "Standard interaction mode"

def determine_response_style(user_state: str) -> str:
    """Determine appropriate response style"""
    styles = {
        "Problem-solving mode": "Supportive and methodical",
        "Exploration mode": "Encouraging and detailed",
        "Efficiency mode": "Concise and direct",
        "Learning mode": "Educational and patient",
        "Standard interaction mode": "Conversational and helpful"
    }
    
    return styles.get(user_state, "Conversational and helpful")

def create_adaptive_response(user_input: str, style: str) -> str:
    """Create response adapted to style"""
    if style == "Supportive and methodical":
        return "I understand the challenge you're facing. Let me break this down into manageable steps for you."
    elif style == "Encouraging and detailed":
        return "Excellent choice! I'd be happy to provide detailed information to help you explore this fully."
    elif style == "Concise and direct":
        return "Understood. I'll get right to it and provide you with the most efficient solution."
    elif style == "Educational and patient":
        return "Great question! Let me explain this clearly and thoroughly so you understand completely."
    else:
        return "I'm here to help you with whatever you need, sir."

def parse_command_intent(command: str) -> Dict:
    """Parse command to extract intent"""
    command_lower = command.lower()
    
    # Action words
    actions = {
        "open": ["open", "start", "launch", "run"],
        "close": ["close", "exit", "quit", "stop"],
        "find": ["find", "search", "locate", "look for"],
        "show": ["show", "display", "list", "view"],
        "create": ["create", "make", "new", "add"],
        "delete": ["delete", "remove", "clear", "erase"]
    }
    
    detected_action = "unknown"
    for action, keywords in actions.items():
        if any(keyword in command_lower for keyword in keywords):
            detected_action = action
            break
    
    # Extract object (simplified)
    words = command_lower.split()
    potential_objects = [word for word in words if len(word) > 3 and word not in ["bot", "please", "could", "would"]]
    detected_object = potential_objects[0] if potential_objects else "unknown"
    
    # Calculate confidence
    confidence = 80 if detected_action != "unknown" and detected_object != "unknown" else 50
    
    return {
        "action": detected_action,
        "object": detected_object,
        "confidence": confidence
    }

def handle_command_ambiguity(command: str, intent: Dict) -> str:
    """Handle ambiguous commands"""
    if intent["confidence"] < 60:
        return "Command appears ambiguous. I'll do my best to interpret your request."
    elif intent["action"] == "unknown":
        return "I'm not sure what action you want me to perform."
    elif intent["object"] == "unknown":
        return "I understand the action but need clarification on what to act upon."
    else:
        return None

def suggest_clarifications(command: str, intent: Dict) -> List[str]:
    """Suggest clarifications for ambiguous commands"""
    clarifications = []
    
    if intent["confidence"] < 70:
        clarifications.append("Could you rephrase your request more specifically?")
    
    if intent["action"] == "unknown":
        clarifications.append("What would you like me to do? (open, find, create, etc.)")
    
    if intent["object"] == "unknown":
        clarifications.append("What should I perform this action on?")
    
    return clarifications

def load_conversation_memory() -> List[Dict]:
    """Load conversation memory"""
    if os.path.exists("conversation_memory.json"):
        try:
            with open("conversation_memory.json", 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return []
    return []

def find_conversation_references(current_input: str, history: List[Dict]) -> List[str]:
    """Find references to previous conversation"""
    references = []
    input_lower = current_input.lower()
    
    # Look for referential words
    if any(word in input_lower for word in ["that", "it", "this", "before", "earlier", "previous"]):
        if history:
            last_topic = history[-1].get("topic", "previous discussion")
            references.append(f"Referring to {last_topic}")
    
    return references

def update_conversation_memory(current_input: str, history: List[Dict]):
    """Update conversation memory"""
    entry = {
        "timestamp": datetime.now().isoformat(),
        "input": current_input,
        "topic": extract_topic(current_input)
    }
    
    history.append(entry)
    
    # Keep only last 50 entries
    if len(history) > 50:
        history = history[-50:]
    
    with open("conversation_memory.json", 'w', encoding='utf-8') as f:
        json.dump(history, f, indent=2, ensure_ascii=False)

def extract_topic(text: str) -> str:
    """Extract main topic from text"""
    # Simplified topic extraction
    text_lower = text.lower()
    
    if any(word in text_lower for word in ["file", "folder", "document"]):
        return "file management"
    elif any(word in text_lower for word in ["time", "schedule", "calendar"]):
        return "time management"
    elif any(word in text_lower for word in ["search", "find", "look"]):
        return "search"
    elif any(word in text_lower for word in ["open", "start", "launch"]):
        return "application control"
    else:
        return "general"

def classify_interruption(context: str) -> str:
    """Classify type of interruption"""
    context_lower = context.lower()
    
    if "urgent" in context_lower:
        return "urgent"
    elif "phone" in context_lower or "call" in context_lower:
        return "phone_call"
    elif "door" in context_lower:
        return "visitor"
    elif "email" in context_lower or "message" in context_lower:
        return "notification"
    else:
        return "general"

def determine_interruption_response(interruption_type: str) -> str:
    """Determine how to respond to interruption"""
    responses = {
        "urgent": "Pausing immediately. I'll be ready to continue when you return.",
        "phone_call": "I'll pause our conversation. Take your call, and I'll be here when you're ready.",
        "visitor": "I'll wait while you attend to your visitor. Just say 'Bot' when you're ready to continue.",
        "notification": "I'll pause briefly. Let me know when you'd like to continue.",
        "general": "I'll pause and wait for you to return."
    }
    
    return responses.get(interruption_type, responses["general"])

def save_interruption_context(context: str):
    """Save context for resumption after interruption"""
    interruption_data = {
        "timestamp": datetime.now().isoformat(),
        "context": context,
        "saved_state": "conversation_paused"
    }
    
    with open("interruption_context.json", 'w', encoding='utf-8') as f:
        json.dump(interruption_data, f, indent=2, ensure_ascii=False)
