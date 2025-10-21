"""
Test TTS on all audio devices
"""

import sys
import subprocess
import time

if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except:
        pass

print("=" * 60)
print("Testing TTS - You should hear voice on YOUR speakers")
print("=" * 60)
print()

print("Your audio devices:")
print("  - Realtek High Definition Audio")
print("  - USB Audio Device")
print("  - NVIDIA High Definition Audio")
print()

print("[TEST 1] Playing system beep...")
try:
    import winsound
    for i in range(3):
        winsound.Beep(1000, 200)
        time.sleep(0.2)
    print("    [DONE] Did you hear 3 beeps?")
except Exception as e:
    print(f"    [ERROR] {e}")

print()

print("[TEST 2] Speaking with pyttsx3...")
print("    You should hear: 'Hello, this is a test'")
print()
try:
    import pyttsx3
    engine = pyttsx3.init()
    engine.setProperty('rate', 180)
    engine.setProperty('volume', 1.0)
    
    # Get and display voices
    voices = engine.getProperty('voices')
    print(f"    Available voices: {len(voices)}")
    for i, voice in enumerate(voices):
        print(f"      [{i}] {voice.name}")
    
    # Use female voice if available
    for voice in voices:
        if "zira" in voice.name.lower():
            engine.setProperty('voice', voice.id)
            print(f"    Using: {voice.name}")
            break
    
    print()
    print("    [SPEAKING NOW...]")
    engine.say("Hello, this is a test")
    engine.runAndWait()
    print("    [DONE]")
    
    engine.stop()
except Exception as e:
    print(f"    [ERROR] {e}")
    import traceback
    traceback.print_exc()

print()

print("[TEST 3] Speaking with PowerShell...")
print("    You should hear: 'Testing PowerShell voice'")
print()
try:
    ps_command = """
Add-Type -AssemblyName System.Speech
$speak = New-Object System.Speech.Synthesis.SpeechSynthesizer
$speak.Rate = 1
$speak.Volume = 100
Write-Host '    [SPEAKING NOW...]'
$speak.Speak('Testing PowerShell voice')
Write-Host '    [DONE]'
"""
    
    result = subprocess.run(
        ["powershell", "-Command", ps_command],
        timeout=10
    )
    
    if result.returncode != 0:
        print(f"    [ERROR] PowerShell failed with code {result.returncode}")
except Exception as e:
    print(f"    [ERROR] {e}")

print()
print("=" * 60)
print("SUMMARY")
print("=" * 60)
print()
print("If you heard:")
print("  - 3 beeps: Audio output is working")
print("  - 'Hello, this is a test': pyttsx3 is working")  
print("  - 'Testing PowerShell voice': PowerShell TTS is working")
print()
print("If you heard NOTHING:")
print("  1. Check which audio device is your default")
print("  2. Right-click speaker icon -> Sound settings")
print("  3. Select the correct output device")
print("  4. Make sure volume is up and not muted")
print()
print("If you heard on WRONG speakers:")
print("  - TTS is working but on different audio device")
print("  - Change default playback device in Windows")
print()
print("=" * 60)


