"""
Test Text-to-Speech System
"""

import sys
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except:
        pass

print("Testing Text-to-Speech System...")
print("=" * 50)
print()

# Test 1: Import pyttsx3
print("[1] Testing pyttsx3 import...")
try:
    import pyttsx3
    print("   [OK] pyttsx3 imported successfully")
except Exception as e:
    print(f"   [ERROR] Failed to import pyttsx3: {e}")
    sys.exit(1)

# Test 2: Initialize engine
print("\n[2] Initializing TTS engine...")
try:
    engine = pyttsx3.init()
    print("   [OK] Engine initialized")
except Exception as e:
    print(f"   [ERROR] Failed to initialize engine: {e}")
    sys.exit(1)

# Test 3: Get voices
print("\n[3] Getting available voices...")
try:
    voices = engine.getProperty('voices')
    print(f"   [OK] Found {len(voices)} voices:")
    for i, voice in enumerate(voices):
        print(f"      [{i}] {voice.name} (ID: {voice.id[:50]}...)")
except Exception as e:
    print(f"   [ERROR] Failed to get voices: {e}")

# Test 4: Get current settings
print("\n[4] Current TTS settings:")
try:
    rate = engine.getProperty('rate')
    volume = engine.getProperty('volume')
    voice = engine.getProperty('voice')
    print(f"   Rate: {rate}")
    print(f"   Volume: {volume}")
    print(f"   Voice: {voice[:50] if voice else 'None'}...")
except Exception as e:
    print(f"   [ERROR] Failed to get settings: {e}")

# Test 5: Simple speech test
print("\n[5] Testing speech output...")
print("   [!] You should hear 'Hello, this is a test'")
try:
    engine.say("Hello, this is a test")
    engine.runAndWait()
    print("   [OK] Speech completed without errors")
except Exception as e:
    print(f"   [ERROR] Speech failed: {e}")

# Test 6: Test with different voice (if available)
print("\n[6] Testing with Microsoft Zira voice...")
try:
    for voice in voices:
        if "zira" in voice.name.lower():
            engine.setProperty('voice', voice.id)
            print(f"   [OK] Switched to: {voice.name}")
            break
    engine.say("Testing Microsoft Zira voice")
    engine.runAndWait()
    print("   [OK] Speech completed")
except Exception as e:
    print(f"   [ERROR] Failed: {e}")

# Test 7: Test with adjusted rate
print("\n[7] Testing with adjusted speech rate...")
try:
    engine.setProperty('rate', 180)
    engine.say("Testing speech rate at 180 words per minute")
    engine.runAndWait()
    print("   [OK] Speech completed")
except Exception as e:
    print(f"   [ERROR] Failed: {e}")

# Clean up
print("\n[8] Cleaning up...")
try:
    engine.stop()
    print("   [OK] Engine stopped")
except Exception as e:
    print(f"   [WARNING] Stop failed: {e}")

print("\n" + "=" * 50)
print("TTS DIAGNOSTIC COMPLETE!")
print()
print("If you heard all test messages, TTS is working correctly.")
print("If you heard nothing, there may be an audio output issue.")
print("=" * 50)

