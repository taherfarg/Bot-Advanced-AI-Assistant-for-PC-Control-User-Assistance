"""
Bot Diagnostic Script
Checks all systems to identify issues
"""

import sys
import os

# Fix Windows encoding
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except:
        pass

print("Bot AI Assistant - System Diagnostics")
print("=" * 50)
print()

# 1. Check Python version
print("[1] Python Version:")
print(f"   {sys.version}")
print()

# 2. Check critical packages
print("[2] Checking Critical Packages:")
packages = [
    'speech_recognition',
    'pyttsx3',
    'langchain',
    'langchain_ollama',
    'win10toast',
    'pywin32',
    'psutil',
    'pyaudio'
]

missing = []
for pkg in packages:
    try:
        __import__(pkg.replace('-', '_'))
        print(f"   [OK] {pkg}")
    except ImportError:
        print(f"   [MISSING] {pkg}")
        missing.append(pkg)

if missing:
    print(f"\n   [!] Missing packages: {', '.join(missing)}")
    print(f"   Fix: pip install {' '.join(missing)}")
print()

# 3. Check Ollama
print("[3] Checking Ollama Connection:")
try:
    import requests
    response = requests.get("http://localhost:11434/api/tags", timeout=5)
    if response.status_code == 200:
        models = response.json().get('models', [])
        print(f"   [OK] Ollama is running")
        print(f"   Models available: {len(models)}")
        for model in models:
            print(f"      - {model.get('name', 'unknown')}")
    else:
        print(f"   [!] Ollama responded with status {response.status_code}")
except Exception as e:
    print(f"   [ERROR] Ollama not accessible: {e}")
    print(f"   Fix: Start Ollama service")
    print(f"   Run: ollama serve")
print()

# 4. Check Microphone
print("[4] Checking Microphone:")
try:
    import speech_recognition as sr
    recognizer = sr.Recognizer()
    
    print(f"   Available microphones:")
    for index, name in enumerate(sr.Microphone.list_microphone_names()):
        print(f"      [{index}] {name}")
    
    # Try to access default microphone
    with sr.Microphone() as source:
        print(f"   [OK] Default microphone accessible")
        print(f"   Adjusting for ambient noise...")
        recognizer.adjust_for_ambient_noise(source, duration=1)
        print(f"   Energy threshold: {recognizer.energy_threshold}")
except Exception as e:
    print(f"   [ERROR] Microphone error: {e}")
    print(f"   Fix: Check microphone permissions and connections")
print()

# 5. Check Text-to-Speech
print("[5] Checking Text-to-Speech:")
try:
    import pyttsx3
    engine = pyttsx3.init()
    voices = engine.getProperty('voices')
    print(f"   [OK] TTS engine initialized")
    print(f"   Available voices: {len(voices)}")
    for i, voice in enumerate(voices[:3]):
        print(f"      [{i}] {voice.name}")
    engine.stop()
except Exception as e:
    print(f"   [ERROR] TTS error: {e}")
print()

# 6. Check Data Files
print("[6] Checking Data Files:")
files = [
    'Bot_memory.json',
    'command_history.json',
    'calendar_data.json',
    'bot_config.json',
]

for file in files:
    if os.path.exists(file):
        print(f"   [OK] {file}")
    else:
        print(f"   [!] {file} - will be created on first run")
print()

# 7. Test imports
print("[7] Testing Bot Imports:")
try:
    from tools.calendar_tools import show_today_events_tool
    print(f"   [OK] Calendar tools imported")
except Exception as e:
    print(f"   [ERROR] Calendar import error: {e}")

try:
    from tools.notification_tools import send_notification_tool
    print(f"   [OK] Notification tools imported")
except Exception as e:
    print(f"   [ERROR] Notification import error: {e}")
print()

# Summary
print("=" * 50)
print("DIAGNOSTIC SUMMARY:")
print()

if missing:
    print("[ERROR] ISSUES FOUND:")
    print(f"   - Missing packages: {', '.join(missing)}")
    print(f"   Fix: pip install {' '.join(missing)}")
    print()

# Check Ollama
try:
    import requests
    response = requests.get("http://localhost:11434/api/tags", timeout=2)
    if response.status_code != 200:
        print("[ERROR] Ollama not running:")
        print("   Fix: Start Ollama with 'ollama serve'")
        print()
except:
    print("[ERROR] Ollama not running:")
    print("   Fix: Start Ollama with 'ollama serve'")
    print("   Then pull model: ollama pull gpt-oss:20b")
    print()

if not missing:
    print("[OK] All packages installed")
    print()
    print("NEXT STEPS:")
    print("   1. Make sure Ollama is running: ollama serve")
    print("   2. Run Bot: python main.py")
    print("   3. Say 'Bot' to activate")
    print("   4. Then say your command (e.g., 'show today events')")

print()
print("=" * 50)

