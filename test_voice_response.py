"""
Test Voice Response with New Error Handling
"""

import sys
import time
import logging

# Setup encoding
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except:
        pass

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

print("=" * 60)
print("Testing Bot Voice Response System")
print("=" * 60)
print()

# Test 1: Import pyttsx3
print("[1] Testing pyttsx3...")
try:
    import pyttsx3
    engine = pyttsx3.init()
    voices = engine.getProperty('voices')
    
    # Set voice
    for voice in voices:
        if "zira" in voice.name.lower():
            engine.setProperty('voice', voice.id)
            print(f"    Using: {voice.name}")
            break
    
    engine.setProperty('rate', 180)
    engine.setProperty('volume', 1.0)
    
    print("    Testing: 'Yes sir?'")
    engine.stop()  # Clear any previous
    engine.say("Yes sir?")
    engine.runAndWait()
    print("    [OK] pyttsx3 test completed")
    time.sleep(0.5)
    
    engine.stop()
except Exception as e:
    print(f"    [ERROR] pyttsx3 failed: {e}")
    import traceback
    traceback.print_exc()

print()

# Test 2: PowerShell fallback
print("[2] Testing PowerShell TTS fallback...")
try:
    import subprocess
    
    text = "Yes sir?"
    text_escaped = text.replace("'", "''")
    
    ps_command = f"""
Add-Type -AssemblyName System.Speech
$speak = New-Object System.Speech.Synthesis.SpeechSynthesizer
$speak.Rate = 1
$speak.Volume = 100
$speak.Speak('{text_escaped}')
"""
    
    print("    Testing: 'Yes sir?' via PowerShell")
    result = subprocess.run(
        ["powershell", "-Command", ps_command],
        capture_output=True,
        timeout=10
    )
    
    if result.returncode == 0:
        print("    [OK] PowerShell TTS test completed")
    else:
        print(f"    [ERROR] PowerShell returned code {result.returncode}")
        if result.stderr:
            print(f"    Error: {result.stderr.decode()}")
    
except Exception as e:
    print(f"    [ERROR] PowerShell TTS failed: {e}")
    import traceback
    traceback.print_exc()

print()
print("=" * 60)
print("TEST COMPLETE")
print()
print("Did you hear 'Yes sir?' spoken twice (once from each method)?")
print("If yes: TTS is working correctly")
print("If no: Check your audio output device")
print("=" * 60)

