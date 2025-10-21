"""
Interactive Settings Wizard and Calibration Tools for Bot AI Assistant
Provides CLI-based setup and microphone calibration
"""

import speech_recognition as sr
import time
import os
from typing import Dict, List, Tuple, Optional
from tools.config_manager import config_manager, update_setting, get_setting
import logging

class SettingsWizard:
    """Interactive settings configuration wizard"""
    
    def __init__(self):
        self.recognizer = sr.Recognizer()
        self.microphone = None
        
    def run_full_setup(self) -> Dict[str, any]:
        """Run complete interactive setup wizard"""
        print("\n" + "="*60)
        print("🎙️  BOT AI ASSISTANT - INTERACTIVE SETUP WIZARD")
        print("="*60 + "\n")
        
        results = {
            "microphone_calibrated": False,
            "voice_configured": False,
            "assistant_configured": False,
            "success": False
        }
        
        try:
            # Step 1: Microphone Setup
            print("📍 Step 1/3: Microphone Calibration\n")
            mic_results = self.calibrate_microphone()
            results["microphone_calibrated"] = mic_results["success"]
            
            # Step 2: Voice Configuration
            print("\n📍 Step 2/3: Voice Configuration\n")
            voice_results = self.configure_voice()
            results["voice_configured"] = voice_results["success"]
            
            # Step 3: Assistant Personalization
            print("\n📍 Step 3/3: Assistant Personalization\n")
            assistant_results = self.configure_assistant()
            results["assistant_configured"] = assistant_results["success"]
            
            results["success"] = all([
                results["microphone_calibrated"],
                results["voice_configured"],
                results["assistant_configured"]
            ])
            
            if results["success"]:
                print("\n" + "="*60)
                print("✅ SETUP COMPLETE! All settings configured successfully.")
                print("="*60)
                print("\n💡 Tip: You can reconfigure anytime using voice commands!")
                print("   Try: 'Bot, show my settings' or 'Bot, backup my settings'\n")
            
            return results
            
        except KeyboardInterrupt:
            print("\n\n⚠️  Setup cancelled by user.")
            return results
        except Exception as e:
            print(f"\n❌ Error during setup: {e}")
            return results
    
    def calibrate_microphone(self) -> Dict[str, any]:
        """Interactive microphone calibration"""
        results = {
            "success": False,
            "energy_threshold": None,
            "pause_threshold": None,
            "device_index": None
        }
        
        try:
            print("🎤 Microphone Calibration")
            print("-" * 40)
            print("This will help optimize Bot for your microphone and environment.\n")
            
            # List available microphones
            print("📋 Detecting microphones...")
            microphones = self._list_microphones()
            
            if not microphones:
                print("❌ No microphones detected!")
                return results
            
            print(f"\n✅ Found {len(microphones)} microphone(s):\n")
            for idx, name in microphones:
                print(f"  [{idx}] {name}")
            
            # Select microphone
            if len(microphones) == 1:
                device_index = microphones[0][0]
                print(f"\n✓ Using: {microphones[0][1]}")
            else:
                while True:
                    try:
                        choice = input(f"\nSelect microphone [0-{len(microphones)-1}] (or press Enter for default): ").strip()
                        if not choice:
                            device_index = None
                            print("✓ Using default microphone")
                            break
                        device_index = int(choice)
                        if any(idx == device_index for idx, _ in microphones):
                            selected_name = next(name for idx, name in microphones if idx == device_index)
                            print(f"✓ Selected: {selected_name}")
                            break
                        else:
                            print("❌ Invalid selection. Try again.")
                    except ValueError:
                        print("❌ Please enter a number.")
            
            # Initialize microphone
            self.microphone = sr.Microphone(device_index=device_index)
            
            # Calibrate ambient noise
            print("\n🔇 Calibrating for ambient noise...")
            print("   Please be QUIET for 3 seconds...\n")
            time.sleep(1)
            
            with self.microphone as source:
                print("   [Listening to ambient noise...]")
                self.recognizer.adjust_for_ambient_noise(source, duration=3)
                energy_threshold = self.recognizer.energy_threshold
                
            print(f"   ✓ Energy threshold set to: {int(energy_threshold)}")
            
            # Test recording
            print("\n🗣️  Testing microphone...")
            print("   Say something when you see [SPEAK]...\n")
            time.sleep(1)
            
            test_successful = False
            with self.microphone as source:
                print("   [SPEAK NOW] - Say: 'Testing one two three'")
                try:
                    audio = self.recognizer.listen(source, timeout=10, phrase_time_limit=5)
                    print("   [Processing...]")
                    text = self.recognizer.recognize_google(audio)
                    print(f"   ✓ Heard: '{text}'")
                    test_successful = True
                except sr.WaitTimeoutError:
                    print("   ⚠️  Timeout - no speech detected")
                except sr.UnknownValueError:
                    print("   ⚠️  Could not understand audio")
                except Exception as e:
                    print(f"   ❌ Error: {e}")
            
            if test_successful:
                # Configure pause threshold
                print("\n⏱️  Pause Threshold Configuration")
                print("   How long should Bot wait after you stop speaking?")
                print("   - 2.0s = Fast response (may cut you off)")
                print("   - 2.5s = Balanced (recommended)")
                print("   - 3.0s = Patient (waits longer)")
                
                while True:
                    pause_input = input("\n   Enter pause threshold [2.0-4.0] (or press Enter for 2.5): ").strip()
                    if not pause_input:
                        pause_threshold = 2.5
                        break
                    try:
                        pause_threshold = float(pause_input)
                        if 2.0 <= pause_threshold <= 4.0:
                            break
                        else:
                            print("   ❌ Please enter a value between 2.0 and 4.0")
                    except ValueError:
                        print("   ❌ Please enter a valid number")
                
                print(f"   ✓ Pause threshold set to: {pause_threshold}s")
                
                # Save settings
                update_setting('microphone', 'device_index', device_index)
                update_setting('microphone', 'energy_threshold', int(energy_threshold))
                update_setting('microphone', 'pause_threshold', pause_threshold)
                
                results["success"] = True
                results["energy_threshold"] = int(energy_threshold)
                results["pause_threshold"] = pause_threshold
                results["device_index"] = device_index
                
                print("\n✅ Microphone calibration complete!")
            else:
                print("\n⚠️  Microphone test failed. Using default settings.")
                
        except Exception as e:
            print(f"\n❌ Calibration error: {e}")
            logging.error(f"Microphone calibration error: {e}")
        
        return results
    
    def configure_voice(self) -> Dict[str, any]:
        """Interactive voice configuration"""
        results = {"success": False}
        
        try:
            print("🔊 Voice Configuration")
            print("-" * 40)
            print("Customize how Bot speaks to you.\n")
            
            # Wake word
            print("1️⃣  Wake Word (word to activate Bot)")
            current_wake = get_setting('voice', 'wake_word') or 'bot'
            print(f"   Current: '{current_wake}'")
            new_wake = input("   Enter new wake word (or press Enter to keep): ").strip().lower()
            if new_wake:
                update_setting('voice', 'wake_word', new_wake)
                print(f"   ✓ Wake word set to: '{new_wake}'")
            else:
                print(f"   ✓ Keeping: '{current_wake}'")
            
            # Voice rate
            print("\n2️⃣  Speaking Speed")
            current_rate = get_setting('voice', 'voice_rate') or 180
            print(f"   Current: {current_rate}")
            print("   Recommended: 150 (slow), 180 (normal), 220 (fast)")
            rate_input = input("   Enter speed [100-300] (or press Enter to keep): ").strip()
            if rate_input:
                try:
                    new_rate = int(rate_input)
                    if 100 <= new_rate <= 300:
                        update_setting('voice', 'voice_rate', new_rate)
                        print(f"   ✓ Voice speed set to: {new_rate}")
                    else:
                        print("   ⚠️  Invalid range. Keeping current setting.")
                except ValueError:
                    print("   ⚠️  Invalid input. Keeping current setting.")
            else:
                print(f"   ✓ Keeping: {current_rate}")
            
            # Voice volume
            print("\n3️⃣  Speaking Volume")
            current_volume = get_setting('voice', 'voice_volume') or 1.0
            print(f"   Current: {current_volume}")
            print("   Range: 0.0 (silent) to 1.0 (maximum)")
            volume_input = input("   Enter volume [0.0-1.0] (or press Enter to keep): ").strip()
            if volume_input:
                try:
                    new_volume = float(volume_input)
                    if 0.0 <= new_volume <= 1.0:
                        update_setting('voice', 'voice_volume', new_volume)
                        print(f"   ✓ Volume set to: {new_volume}")
                    else:
                        print("   ⚠️  Invalid range. Keeping current setting.")
                except ValueError:
                    print("   ⚠️  Invalid input. Keeping current setting.")
            else:
                print(f"   ✓ Keeping: {current_volume}")
            
            results["success"] = True
            print("\n✅ Voice configuration complete!")
            
        except Exception as e:
            print(f"\n❌ Voice configuration error: {e}")
            logging.error(f"Voice configuration error: {e}")
        
        return results
    
    def configure_assistant(self) -> Dict[str, any]:
        """Interactive assistant personalization"""
        results = {"success": False}
        
        try:
            print("👤 Assistant Personalization")
            print("-" * 40)
            print("Make Bot feel more personal.\n")
            
            # User name
            print("1️⃣  Your Name")
            current_name = get_setting('assistant', 'user_name') or 'User'
            print(f"   Current: '{current_name}'")
            new_name = input("   Enter your name (or press Enter to keep): ").strip()
            if new_name:
                update_setting('assistant', 'user_name', new_name)
                print(f"   ✓ Your name set to: '{new_name}'")
            else:
                print(f"   ✓ Keeping: '{current_name}'")
            
            # Greeting style
            print("\n2️⃣  Greeting Style")
            print("   Options: formal, casual, professional")
            current_style = get_setting('assistant', 'greeting_style') or 'formal'
            print(f"   Current: '{current_style}'")
            new_style = input("   Enter style (or press Enter to keep): ").strip().lower()
            if new_style and new_style in ['formal', 'casual', 'professional']:
                update_setting('assistant', 'greeting_style', new_style)
                print(f"   ✓ Greeting style set to: '{new_style}'")
            elif new_style:
                print("   ⚠️  Invalid option. Keeping current setting.")
            else:
                print(f"   ✓ Keeping: '{current_style}'")
            
            # Response length
            print("\n3️⃣  Response Length")
            print("   Options: concise, balanced, detailed")
            current_length = get_setting('assistant', 'response_length') or 'balanced'
            print(f"   Current: '{current_length}'")
            new_length = input("   Enter length (or press Enter to keep): ").strip().lower()
            if new_length and new_length in ['concise', 'balanced', 'detailed']:
                update_setting('assistant', 'response_length', new_length)
                print(f"   ✓ Response length set to: '{new_length}'")
            elif new_length:
                print("   ⚠️  Invalid option. Keeping current setting.")
            else:
                print(f"   ✓ Keeping: '{current_length}'")
            
            # Conversation timeout
            print("\n4️⃣  Conversation Timeout")
            print("   How long before Bot exits conversation mode?")
            current_timeout = get_setting('behavior', 'conversation_timeout') or 30
            print(f"   Current: {current_timeout} seconds")
            timeout_input = input("   Enter timeout [10-120] seconds (or press Enter to keep): ").strip()
            if timeout_input:
                try:
                    new_timeout = int(timeout_input)
                    if 10 <= new_timeout <= 120:
                        update_setting('behavior', 'conversation_timeout', new_timeout)
                        print(f"   ✓ Timeout set to: {new_timeout} seconds")
                    else:
                        print("   ⚠️  Invalid range. Keeping current setting.")
                except ValueError:
                    print("   ⚠️  Invalid input. Keeping current setting.")
            else:
                print(f"   ✓ Keeping: {current_timeout} seconds")
            
            results["success"] = True
            print("\n✅ Assistant personalization complete!")
            
        except Exception as e:
            print(f"\n❌ Personalization error: {e}")
            logging.error(f"Assistant personalization error: {e}")
        
        return results
    
    def _list_microphones(self) -> List[Tuple[int, str]]:
        """List all available microphones"""
        microphones = []
        try:
            for index, name in enumerate(sr.Microphone.list_microphone_names()):
                microphones.append((index, name))
        except Exception as e:
            logging.error(f"Error listing microphones: {e}")
        return microphones

def run_setup_wizard():
    """Run the interactive setup wizard"""
    wizard = SettingsWizard()
    return wizard.run_full_setup()

def quick_calibrate_microphone():
    """Quick microphone calibration (can be called from main)"""
    wizard = SettingsWizard()
    return wizard.calibrate_microphone()

if __name__ == "__main__":
    # Allow running wizard standalone
    run_setup_wizard()

