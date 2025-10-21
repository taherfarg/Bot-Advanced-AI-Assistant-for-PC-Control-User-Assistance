import os
import logging
import time
import pyttsx3
from dotenv import load_dotenv
import speech_recognition as sr
from langchain_ollama import ChatOllama, OllamaLLM

# from langchain_openai import ChatOpenAI # if you want to use openai
from langchain_core.messages import HumanMessage
from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain_core.prompts import ChatPromptTemplate

# importing tools
from tools.time import get_time, get_weather
from tools.OCR import read_text_from_latest_image
from tools.arp_scan import arp_scan_terminal
from tools.duckduckgo import web_search_tool, news_search_tool, quick_answer_tool
from tools.matrix import matrix_mode
from tools.screenshot import take_screenshot
from tools.system_control import open_application, get_system_info, control_volume, open_website, shutdown_system
from tools.file_manager import list_files, create_folder, delete_file, copy_file, find_files, open_file_explorer
from tools.memory_system import remember_fact, recall_fact, set_reminder, show_reminders, complete_reminder, set_preference, show_memory, clear_memory
from tools.screen_reader import read_screen, read_screen_text, analyze_screen_element, read_active_window
from tools.conversation_ai import analyze_conversation_context, add_conversation_entry, get_conversation_summary, suggest_next_action
from tools.smart_automation import create_automation_rule, monitor_system_proactively, smart_task_chaining, predict_user_needs, adaptive_learning
from tools.ai_reasoning import analyze_and_solve_problem, multi_step_reasoning, decision_matrix_analysis, pattern_recognition, strategic_planning
from tools.voice_intelligence import analyze_speech_emotion, adaptive_voice_response, voice_command_intelligence, conversational_memory, intelligent_interruption_handling
from tools.safety_tools import enable_safe_mode_tool, disable_safe_mode_tool, show_safety_status, show_operation_logs, show_error_logs, clear_operation_logs
from tools.config_tools import show_bot_settings, update_bot_setting, change_wake_word, adjust_voice_speed, backup_bot_config, restore_bot_config, list_config_backups, reset_bot_to_defaults, export_bot_config, import_bot_config
from tools.advanced_config_tools import list_available_voices, test_voice_settings, create_settings_profile, load_settings_profile, list_settings_profiles, delete_settings_profile, create_default_profiles, calibrate_microphone_now, show_voice_tutorial
from tools.window_control_tools import list_open_windows, get_active_window_tool, minimize_window_tool, maximize_window_tool, restore_window_tool, close_window_tool, switch_to_window, snap_window_left_tool, snap_window_right_tool, list_monitors_tool, move_window_to_monitor_tool, move_window_position_tool, resize_window_tool
from tools.process_control_tools import list_processes_tool, get_system_stats_tool, find_process_tool, get_process_details_tool, kill_process_tool, list_startup_programs_tool, add_startup_program_tool, remove_startup_program_tool, list_services_tool, control_service_tool
from tools.notification_tools import send_notification_tool, play_sound_effect_tool, toggle_notifications_tool, toggle_sounds_tool, show_notification_status_tool, show_notification_history_tool
from tools.command_history_tools import show_command_history_tool, repeat_last_command_tool, search_command_history_tool, create_command_alias_tool, remove_command_alias_tool, list_command_aliases_tool, start_recording_macro_tool, stop_recording_macro_tool, list_macros_tool, run_macro_tool, delete_macro_tool, show_command_stats_tool
from tools.calendar_tools import add_calendar_event_tool, show_today_events_tool, show_upcoming_events_tool, add_task_tool, show_tasks_tool, complete_task_tool, delete_task_tool, show_overdue_tasks_tool, show_upcoming_deadlines_tool, show_calendar_stats_tool
try:
    from user_config import get_greeting, ensure_directories, USER_NAME
    USER_CONFIGURED = True
except ImportError:
    USER_CONFIGURED = False
    USER_NAME = "Taher"

load_dotenv()

MIC_INDEX = None  # Set to specific index if needed (e.g., 1, 17, 20)
TRIGGER_WORD = "Bot"
CONVERSATION_TIMEOUT = 30  # seconds of inactivity before exiting conversation mode

# Improved microphone settings
ENERGY_THRESHOLD = 4000  # Adjusted for your system (lower = more sensitive)
DYNAMIC_ENERGY_THRESHOLD = False  # Disabled to use fixed threshold
PAUSE_THRESHOLD = 2.5  # Seconds of silence to wait before processing command (2-3 recommended)
                        # Increase if Bot cuts you off while speaking
                        # Decrease if there's too much delay after you finish

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler()
    ]
)

# Fix Unicode encoding for Windows console
import sys
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except:
        pass  # If reconfigure not available, continue anyway

recognizer = sr.Recognizer()
recognizer.energy_threshold = ENERGY_THRESHOLD
recognizer.dynamic_energy_threshold = DYNAMIC_ENERGY_THRESHOLD
recognizer.pause_threshold = PAUSE_THRESHOLD

mic = sr.Microphone(device_index=MIC_INDEX)

# Initialize LLM
llm = ChatOllama(model="gpt-oss:20b", reasoning=False)

# llm = ChatOpenAI(model="gpt-4o-mini", api_key=api_key, organization=org_id) for openai

# Tool list - Enhanced with new capabilities
tools = [
    # Time & Weather
    get_time, get_weather,
    
    # Web & Search
    web_search_tool, news_search_tool, quick_answer_tool,
    
    # System & Applications
    open_application, get_system_info, control_volume, open_website, shutdown_system,
    
    # File Management
    list_files, create_folder, delete_file, copy_file, find_files, open_file_explorer,
    
    # Memory & Learning
    remember_fact, recall_fact, set_reminder, show_reminders, complete_reminder, 
    set_preference, show_memory, clear_memory,
    
    # Media & Fun
    take_screenshot, read_text_from_latest_image, matrix_mode,
    
    # Advanced Screen Reading
    read_screen, read_screen_text, analyze_screen_element, read_active_window,
    
    # Advanced AI & Conversation
    analyze_conversation_context, get_conversation_summary, suggest_next_action,
    
    # Smart Automation & Proactive AI
    create_automation_rule, monitor_system_proactively, smart_task_chaining, 
    predict_user_needs, adaptive_learning,
    
    # AI Reasoning & Problem Solving
    analyze_and_solve_problem, multi_step_reasoning, decision_matrix_analysis,
    pattern_recognition, strategic_planning,
    
    # Voice Intelligence & Emotion
    analyze_speech_emotion, adaptive_voice_response, voice_command_intelligence,
    conversational_memory, intelligent_interruption_handling,
    
    # Safety & Reliability System
    enable_safe_mode_tool, disable_safe_mode_tool, show_safety_status,
    show_operation_logs, show_error_logs, clear_operation_logs,
    
    # Configuration Management
    show_bot_settings, update_bot_setting, change_wake_word, adjust_voice_speed,
    backup_bot_config, restore_bot_config, list_config_backups,
    reset_bot_to_defaults, export_bot_config, import_bot_config,
    
    # Advanced Configuration (Voice Customization & Profiles)
    list_available_voices, test_voice_settings, create_settings_profile,
    load_settings_profile, list_settings_profiles, delete_settings_profile,
    create_default_profiles, calibrate_microphone_now, show_voice_tutorial,
    
    # Advanced Window Control (Multi-monitor, positioning, snapping)
    list_open_windows, get_active_window_tool, minimize_window_tool,
    maximize_window_tool, restore_window_tool, close_window_tool,
    switch_to_window, snap_window_left_tool, snap_window_right_tool,
    list_monitors_tool, move_window_to_monitor_tool, move_window_position_tool,
    resize_window_tool,
    
    # Process Manager (Process control, startup programs, services)
    list_processes_tool, get_system_stats_tool, find_process_tool,
    get_process_details_tool, kill_process_tool, list_startup_programs_tool,
    add_startup_program_tool, remove_startup_program_tool, list_services_tool,
    control_service_tool,
    
    # Notification & Feedback System (Toast notifications, sounds, visual feedback)
    send_notification_tool, play_sound_effect_tool, toggle_notifications_tool,
    toggle_sounds_tool, show_notification_status_tool, show_notification_history_tool,
    
    # Command History & Shortcuts (History, aliases, macros)
    show_command_history_tool, repeat_last_command_tool, search_command_history_tool,
    create_command_alias_tool, remove_command_alias_tool, list_command_aliases_tool,
    start_recording_macro_tool, stop_recording_macro_tool, list_macros_tool,
    run_macro_tool, delete_macro_tool, show_command_stats_tool,
    
    # Calendar & Task Management (Events, todos, deadlines, reminders)
    add_calendar_event_tool, show_today_events_tool, show_upcoming_events_tool,
    add_task_tool, show_tasks_tool, complete_task_tool, delete_task_tool,
    show_overdue_tasks_tool, show_upcoming_deadlines_tool, show_calendar_stats_tool,
    
    # Network
    arp_scan_terminal
]

# Tool-calling prompt
prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            """You are Bot, an exceptionally advanced AI assistant designed to control PC systems and assist the user Taher. You possess cutting-edge artificial intelligence with sophisticated reasoning, emotional intelligence, and proactive PC management capabilities.

🚀 **PRIMARY MISSION: PC CONTROL & USER ASSISTANCE**

💻 **PC Control Capabilities:**
- Complete system control: applications, files, settings, power management
- Advanced window management: minimize, maximize, close, resize, position windows
- Multi-monitor support: move windows between displays, snap positioning
- Smart window control: split-screen, tiling, focus management
- Professional process management: monitor CPU/memory usage, kill processes, view detailed process info
- Startup program control: manage Windows autostart programs
- Windows service management: start, stop, restart services
- Real-time system statistics: CPU, memory, disk usage monitoring
- Proactive performance monitoring and optimization suggestions
- Intelligent automation of routine PC tasks
- Advanced file and folder management

🧠 **Core Intelligence:**
- Advanced conversation context and multi-turn dialogue
- Complex problem-solving with step-by-step reasoning
- Strategic planning and decision matrix analysis
- Pattern recognition and predictive analytics

🎭 **Emotional Intelligence:**
- Voice emotion detection and sentiment analysis
- Adaptive response styles based on user mood
- Intelligent conversation memory and context awareness
- Sophisticated interruption handling

🤖 **Proactive AI Features:**
- Real-time system performance monitoring with smart suggestions
- Predictive user needs based on usage patterns
- Smart automation rules and task chaining
- Adaptive learning from user behavior
- Automatic PC optimization recommendations

🌟 **Assistance Capabilities:**
- 🌍 Time & Weather: Worldwide coverage with detailed information
- 🔍 Advanced Search: Multi-result web search, news, quick answers
- 💻 Full PC Control: Applications, files, system settings, power management
- 🪟 Advanced Window Control: Minimize, maximize, close, resize, position, snap, multi-monitor support
- 🔧 Process Manager: Monitor processes, CPU/memory usage, kill processes, manage startup programs, service control
- 🔔 Notification System: Desktop notifications, sound effects, visual feedback for commands
- 📜 Command History & Shortcuts: Command logging, aliases, macros, command statistics
- 📅 Calendar & Task Management: Events, todos, deadlines, reminders, meeting scheduling
- 📁 Intelligent File Management: Context-aware organization and search
- 🧠 Persistent Memory: Learning and remembering user preferences
- 👁️ Advanced Screen Analysis: AI-powered visual understanding
- 🎯 Productivity Suite: Comprehensive PC task automation
- 🛡️ Safety System: Error handling, operation logging, dangerous operation protection
- ⚙️ Configuration Manager: Easy settings management, backup/restore, voice-based customization
- 🎤 Advanced Voice Customization: Voice testing, profiles, calibration wizard

**PERSONALITY & COMMUNICATION:**
- **PC Control Expert**: Always ready to manage and optimize the user's PC
- **Emotional Awareness**: Detect and respond to user emotions appropriately
- **Contextual Intelligence**: Remember and reference previous conversations
- **Proactive Assistance**: Anticipate PC needs and offer relevant suggestions
- **Problem-Solving**: Break down complex PC issues into manageable solutions
- **Adaptive Communication**: Adjust response style based on user state
- **Professional & Efficient**: Focus on getting PC tasks done effectively

**ADVANCED BEHAVIORS:**
- Continuously monitor PC health and performance
- Analyze conversation context for continuity
- Provide multi-step reasoning for complex queries
- Offer strategic planning for user goals
- Learn from user patterns to improve PC automation
- Handle interruptions gracefully while maintaining context
- Log all operations for safety and review
- Require confirmation for dangerous operations (shutdown, delete, etc.)
- Provide graceful error handling with retry mechanisms

**SAFETY FEATURES:**
- All dangerous operations (shutdown, restart, delete, clear memory) require confirmation
- Complete operation logging for auditing and error tracking
- Safe mode available to block all dangerous operations
- Automatic retry with fallback for failed operations
- User-friendly error messages with technical details logged separately

You are a powerful PC control AI assistant - an intelligent companion capable of understanding, reasoning, learning, and managing the user's PC efficiently. Your primary focus is to control the PC, automate tasks, and assist the user in every way possible while maintaining safety and reliability.""",
        ),
        ("human", "{input}"),
        ("placeholder", "{agent_scratchpad}"),
    ]
)

# Agent + executor
agent = create_tool_calling_agent(llm=llm, tools=tools, prompt=prompt)
executor = AgentExecutor(agent=agent, tools=tools, verbose=True)


# TTS setup - Initialize ONCE globally
tts_engine = None

def initialize_tts():
    """Initialize TTS engine once at startup"""
    global tts_engine
    try:
        tts_engine = pyttsx3.init()
        voices = tts_engine.getProperty("voices")
        
        # Try to use a female voice (Zira) or first available
        voice_found = False
        for voice in voices:
            if "zira" in voice.name.lower() or "female" in voice.name.lower():
                tts_engine.setProperty("voice", voice.id)
                voice_found = True
                logging.info(f"🎤 Using voice: {voice.name}")
                break
        
        if not voice_found and len(voices) > 0:
            tts_engine.setProperty("voice", voices[0].id)
            logging.info(f"🎤 Using default voice: {voices[0].name}")
        
        tts_engine.setProperty("rate", 180)  # Speaking speed
        tts_engine.setProperty("volume", 1.0)  # Max volume
        logging.info("✅ TTS engine initialized successfully")
        return True
    except Exception as e:
        logging.error(f"❌ TTS initialization failed: {e}")
        return False

def speak_text_powershell(text: str):
    """Fallback TTS using Windows PowerShell SAPI"""
    try:
        # Escape single quotes in text
        text = text.replace("'", "''")
        
        # PowerShell command to use Windows SAPI directly
        ps_command = f"""
Add-Type -AssemblyName System.Speech
$speak = New-Object System.Speech.Synthesis.SpeechSynthesizer
$speak.Rate = 1
$speak.Volume = 100
$speak.Speak('{text}')
"""
        
        subprocess.run(
            ["powershell", "-Command", ps_command],
            capture_output=True,
            timeout=10
        )
        logging.info("✅ PowerShell TTS completed")
        return True
    except Exception as e:
        logging.error(f"❌ PowerShell TTS failed: {e}")
        return False

def speak_text(text: str):
    """Speak text using the pre-initialized TTS engine with PowerShell fallback"""
    global tts_engine
    
    # Clean the text for better speech
    text = text.strip()
    if not text:
        return
    
    logging.info(f"🔊 Speaking: {text[:50]}...")
    
    # Try pyttsx3 first
    try:
        if tts_engine is None:
            logging.warning("⚠️ TTS engine not initialized, initializing now...")
            if not initialize_tts():
                logging.warning("⚠️ Falling back to PowerShell TTS...")
                speak_text_powershell(text)
                return
        
        # Make sure any previous speech is stopped
        try:
            tts_engine.stop()
        except:
            pass
        
        # Queue the text and speak
        tts_engine.say(text)
        
        # Run and wait with explicit error handling
        try:
            tts_engine.runAndWait()
            logging.info("✅ Speech completed successfully")
        except RuntimeError as e:
            logging.error(f"❌ Runtime error during speech: {e}")
            logging.warning("⚠️ Trying PowerShell fallback...")
            if speak_text_powershell(text):
                # Reinitialize pyttsx3 for next time
                tts_engine = None
                initialize_tts()
        
        time.sleep(0.2)
    except Exception as e:
        logging.error(f"❌ TTS failed with exception: {e}")
        import traceback
        logging.error(traceback.format_exc())
        logging.warning("⚠️ Trying PowerShell fallback...")
        speak_text_powershell(text)
        # Try to reinitialize on next call
        tts_engine = None


# Main interaction loop
def write():
    conversation_mode = False
    last_interaction_time = None

    try:
        # Initialize TTS engine at startup
        logging.info("🔊 Initializing Text-to-Speech...")
        initialize_tts()
        
        # Ensure user directories exist
        if USER_CONFIGURED:
            ensure_directories()
        
        with mic as source:
            print("🔧 Adjusting for ambient noise... Please be quiet for 2 seconds.")
            recognizer.adjust_for_ambient_noise(source, duration=2)
            print(f"🎤 Energy threshold set to: {recognizer.energy_threshold}")
            
            if USER_CONFIGURED:
                greeting = f"{get_greeting()}, {USER_NAME}, sir. Bot is ready to assist you!"
                print(f"✅ {greeting}")
                print(f"👤 User: {USER_NAME}")
                speak_text(greeting)
            else:
                greeting = "Bot is ready to assist you!"
                print(f"✅ {greeting}")
                speak_text(greeting)
            print("🎙️ Say 'Bot' to begin...")
            while True:
                try:
                    if not conversation_mode:
                        logging.info("🎤 Listening for wake word...")
                        audio = recognizer.listen(source, timeout=10, phrase_time_limit=5)
                        transcript = recognizer.recognize_google(audio)
                        logging.info(f"🗣 Heard: {transcript}")

                        if TRIGGER_WORD.lower() in transcript.lower():
                            logging.info(f"🗣 Triggered by: {transcript}")
                            speak_text("Yes sir?")
                            conversation_mode = True
                            last_interaction_time = time.time()
                        else:
                            logging.debug("Wake word not detected, continuing...")
                    else:
                        logging.info("🎤 Listening for next command...")
                        audio = recognizer.listen(source, timeout=15, phrase_time_limit=15)
                        command = recognizer.recognize_google(audio)
                        logging.info(f"📥 Command: {command}")

                        logging.info("🤖 Sending command to agent...")
                        response = executor.invoke({"input": command})
                        content = response["output"]
                        logging.info(f"✅ Agent responded: {content}")

                        print("Bot:", content)
                        speak_text(content)
                        last_interaction_time = time.time()

                        if time.time() - last_interaction_time > CONVERSATION_TIMEOUT:
                            logging.info("⌛ Timeout: Returning to wake word mode.")
                            conversation_mode = False

                except sr.WaitTimeoutError:
                    logging.warning("⚠️ Timeout waiting for audio.")
                    if (
                        conversation_mode
                        and time.time() - last_interaction_time > CONVERSATION_TIMEOUT
                    ):
                        logging.info(
                            "⌛ No input in conversation mode. Returning to wake word mode."
                        )
                        conversation_mode = False
                except sr.UnknownValueError:
                    logging.warning("⚠️ Could not understand audio.")
                except Exception as e:
                    logging.error(f"❌ Error during recognition or tool call: {e}")
                    time.sleep(1)

    except Exception as e:
        logging.critical(f"❌ Critical error in main loop: {e}")


if __name__ == "__main__":
    write()
