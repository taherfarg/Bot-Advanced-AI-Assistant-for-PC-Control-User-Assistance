"""
Voice Diagnostic Script - Find the Issue
"""

import sys
import subprocess
import time

# Fix encoding
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except:
        pass

print("=" * 60)
print("VOICE DIAGNOSTIC - Finding the Problem")
print("=" * 60)
print()

# Test 1: Can we make ANY sound?
print("[TEST 1] Testing if Windows can make sounds...")
print(">>> Playing system beep...")
try:
    import winsound
    winsound.Beep(1000, 500)  # 1000Hz for 500ms
    print("    Did you HEAR a beep sound? (y/n): ", end='')
    heard_beep = input().strip().lower()
    if heard_beep == 'y':
        print("    [OK] Audio output is working!")
    else:
        print("    [ERROR] Cannot hear sounds - check speakers/volume!")
        print("    Please check:")
        print("      - Speakers/headphones are connected")
        print("      - Volume is turned up")
        print("      - Audio device is not muted")
except Exception as e:
    print(f"    [ERROR] Cannot make sounds: {e}")

print()

# Test 2: Try pyttsx3
print("[TEST 2] Testing pyttsx3...")
print(">>> Speaking 'Testing one two three' with pyttsx3...")
try:
    import pyttsx3
    engine = pyttsx3.init()
    engine.setProperty('rate', 180)
    engine.setProperty('volume', 1.0)
    
    print("    [Speaking now...]")
    engine.say("Testing one two three")
    engine.runAndWait()
    
    print("    Did you HEAR 'Testing one two three'? (y/n): ", end='')
    heard_pyttsx = input().strip().lower()
    if heard_pyttsx == 'y':
        print("    [OK] pyttsx3 is working!")
    else:
        print("    [ERROR] pyttsx3 not producing sound")
    
    engine.stop()
except Exception as e:
    print(f"    [ERROR] pyttsx3 failed: {e}")
    heard_pyttsx = 'n'

print()

# Test 3: Try PowerShell
print("[TEST 3] Testing PowerShell TTS...")
print(">>> Speaking 'Testing PowerShell' with Windows SAPI...")
try:
    ps_command = """
Add-Type -AssemblyName System.Speech
$speak = New-Object System.Speech.Synthesis.SpeechSynthesizer
$speak.Speak('Testing PowerShell')
"""
    
    print("    [Speaking now...]")
    result = subprocess.run(
        ["powershell", "-Command", ps_command],
        capture_output=True,
        timeout=10
    )
    
    if result.returncode == 0:
        print("    Did you HEAR 'Testing PowerShell'? (y/n): ", end='')
        heard_ps = input().strip().lower()
        if heard_ps == 'y':
            print("    [OK] PowerShell TTS is working!")
        else:
            print("    [ERROR] PowerShell TTS not producing sound")
    else:
        print(f"    [ERROR] PowerShell failed with code {result.returncode}")
        heard_ps = 'n'
except Exception as e:
    print(f"    [ERROR] PowerShell TTS failed: {e}")
    heard_ps = 'n'

print()

# Test 4: Check audio devices
print("[TEST 4] Checking audio output devices...")
try:
    ps_get_audio = """
Get-AudioDevice -List | Where-Object {$_.Type -eq "Playback"} | Select-Object Name, Default | Format-Table -AutoSize
"""
    result = subprocess.run(
        ["powershell", "-Command", ps_get_audio],
        capture_output=True,
        timeout=5,
        text=True
    )
    if result.stdout:
        print("    Available audio devices:")
        print(result.stdout)
    else:
        # Fallback method
        print("    [Using alternative method...]")
        ps_alt = "Get-WmiObject -Class Win32_SoundDevice | Select-Object Name, Status"
        result = subprocess.run(
            ["powershell", "-Command", ps_alt],
            capture_output=True,
            timeout=5,
            text=True
        )
        if result.stdout:
            print(result.stdout)
except Exception as e:
    print(f"    [WARNING] Could not list audio devices: {e}")

print()

# Summary
print("=" * 60)
print("DIAGNOSTIC SUMMARY")
print("=" * 60)
print()

if heard_beep != 'y':
    print("[CRITICAL] Cannot hear system sounds!")
    print()
    print("SOLUTION:")
    print("  1. Check if speakers/headphones are connected")
    print("  2. Check system volume (bottom-right speaker icon)")
    print("  3. Right-click speaker icon -> Open Sound settings")
    print("  4. Make sure correct output device is selected")
    print("  5. Click 'Test' to verify audio works")
    print()
elif heard_pyttsx == 'y':
    print("[SUCCESS] pyttsx3 TTS is working!")
    print()
    print("The issue is NOT with TTS - it's working fine.")
    print("Bot should speak. Let me check the Bot code...")
    print()
elif heard_ps == 'y':
    print("[PARTIAL] PowerShell TTS works, but pyttsx3 doesn't")
    print()
    print("SOLUTION:")
    print("  Bot will use PowerShell TTS as fallback.")
    print("  This is normal and should work fine.")
    print()
else:
    print("[ERROR] Neither TTS method is working!")
    print()
    print("SOLUTION:")
    print("  1. Check Windows Speech service:")
    print("     - Open Services (services.msc)")
    print("     - Find 'Windows Speech Recognition'")
    print("     - Make sure it's 'Running'")
    print()
    print("  2. Test Windows TTS manually:")
    print("     - Settings -> Time & Language -> Speech")
    print("     - Click 'Hear your voice'")
    print()
    print("  3. Restart Windows Audio service:")
    print("     - Open Services (services.msc)")
    print("     - Find 'Windows Audio'")
    print("     - Right-click -> Restart")
    print()

print("=" * 60)


