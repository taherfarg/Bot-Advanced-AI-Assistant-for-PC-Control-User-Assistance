"""
Advanced Voice Customization Tools for Bot AI Assistant
Provides detailed voice testing, profile management, and fine-tuning
"""

import pyttsx3
import json
import os
from typing import List, Dict, Optional
from datetime import datetime
from tools.config_manager import config_manager, update_setting, get_setting
import logging

class VoiceCustomizer:
    """Advanced voice customization and testing"""
    
    def __init__(self):
        self.engine = None
        self.available_voices = []
        self._init_engine()
    
    def _init_engine(self):
        """Initialize TTS engine"""
        try:
            self.engine = pyttsx3.init()
            self.available_voices = self.engine.getProperty('voices')
        except Exception as e:
            logging.error(f"Error initializing TTS engine: {e}")
    
    def list_available_voices(self) -> List[Dict[str, str]]:
        """List all available system voices"""
        voices = []
        try:
            for voice in self.available_voices:
                voices.append({
                    "id": voice.id,
                    "name": voice.name,
                    "languages": voice.languages if hasattr(voice, 'languages') else [],
                    "gender": voice.gender if hasattr(voice, 'gender') else "unknown"
                })
        except Exception as e:
            logging.error(f"Error listing voices: {e}")
        return voices
    
    def test_voice(self, voice_id: Optional[str] = None, rate: int = 180, volume: float = 1.0, test_text: str = "Hello, I am Bot, your AI assistant.") -> bool:
        """Test a voice with specific settings"""
        try:
            if not self.engine:
                self._init_engine()
            
            if voice_id:
                self.engine.setProperty('voice', voice_id)
            
            self.engine.setProperty('rate', rate)
            self.engine.setProperty('volume', volume)
            
            print(f"\n🔊 Testing voice...")
            print(f"   Voice: {voice_id or 'default'}")
            print(f"   Rate: {rate}")
            print(f"   Volume: {volume}")
            print(f"   Text: '{test_text}'\n")
            
            self.engine.say(test_text)
            self.engine.runAndWait()
            
            return True
        except Exception as e:
            logging.error(f"Error testing voice: {e}")
            return False
    
    def find_voice_by_name(self, name_fragment: str) -> Optional[Dict[str, str]]:
        """Find a voice by name fragment"""
        name_lower = name_fragment.lower()
        for voice in self.available_voices:
            if name_lower in voice.name.lower():
                return {
                    "id": voice.id,
                    "name": voice.name
                }
        return None
    
    def interactive_voice_selection(self) -> Optional[str]:
        """Interactive voice selection with testing"""
        print("\n🎤 Voice Selection")
        print("=" * 50)
        
        voices = self.list_available_voices()
        
        if not voices:
            print("❌ No voices available!")
            return None
        
        print(f"\n✅ Found {len(voices)} voice(s):\n")
        
        for i, voice in enumerate(voices, 1):
            gender = voice.get('gender', 'unknown')
            name = voice['name']
            print(f"  [{i}] {name} ({gender})")
        
        while True:
            try:
                choice_input = input(f"\nSelect voice [1-{len(voices)}] to test (or 'q' to quit): ").strip()
                
                if choice_input.lower() == 'q':
                    return None
                
                choice = int(choice_input) - 1
                
                if 0 <= choice < len(voices):
                    selected_voice = voices[choice]
                    print(f"\n▶️  Testing: {selected_voice['name']}")
                    
                    # Test the voice
                    self.test_voice(
                        voice_id=selected_voice['id'],
                        rate=get_setting('voice', 'voice_rate') or 180,
                        volume=get_setting('voice', 'voice_volume') or 1.0
                    )
                    
                    use_it = input("\nUse this voice? (y/n): ").strip().lower()
                    if use_it == 'y':
                        return selected_voice['id']
                else:
                    print("❌ Invalid selection. Try again.")
            
            except ValueError:
                print("❌ Please enter a number.")
            except KeyboardInterrupt:
                print("\n\nCancelled.")
                return None


class ProfileManager:
    """Manage configuration profiles for different scenarios"""
    
    PROFILES_DIR = "config_profiles"
    
    def __init__(self):
        self.ensure_profiles_dir()
    
    def ensure_profiles_dir(self):
        """Ensure profiles directory exists"""
        if not os.path.exists(self.PROFILES_DIR):
            os.makedirs(self.PROFILES_DIR, exist_ok=True)
    
    def create_profile(self, profile_name: str, description: str = "") -> bool:
        """Create a new profile from current settings"""
        try:
            current_config = config_manager.get_all_settings()
            
            profile_data = {
                "name": profile_name,
                "description": description,
                "created": datetime.now().isoformat(),
                "config": current_config
            }
            
            profile_path = os.path.join(self.PROFILES_DIR, f"{profile_name}.json")
            
            with open(profile_path, 'w', encoding='utf-8') as f:
                json.dump(profile_data, f, indent=2, ensure_ascii=False)
            
            logging.info(f"Profile created: {profile_name}")
            return True
        
        except Exception as e:
            logging.error(f"Error creating profile: {e}")
            return False
    
    def load_profile(self, profile_name: str) -> bool:
        """Load a profile and apply its settings"""
        try:
            profile_path = os.path.join(self.PROFILES_DIR, f"{profile_name}.json")
            
            if not os.path.exists(profile_path):
                return False
            
            with open(profile_path, 'r', encoding='utf-8') as f:
                profile_data = json.load(f)
            
            # Backup current config before loading profile
            config_manager.backup_config(f"before_profile_{profile_name}.json")
            
            # Load profile config
            config_manager.config = profile_data['config']
            config_manager.save_config()
            
            logging.info(f"Profile loaded: {profile_name}")
            return True
        
        except Exception as e:
            logging.error(f"Error loading profile: {e}")
            return False
    
    def list_profiles(self) -> List[Dict[str, str]]:
        """List all available profiles"""
        profiles = []
        try:
            for filename in os.listdir(self.PROFILES_DIR):
                if filename.endswith('.json'):
                    profile_path = os.path.join(self.PROFILES_DIR, filename)
                    
                    with open(profile_path, 'r', encoding='utf-8') as f:
                        profile_data = json.load(f)
                    
                    profiles.append({
                        "name": profile_data.get('name', filename.replace('.json', '')),
                        "description": profile_data.get('description', ''),
                        "created": profile_data.get('created', 'Unknown'),
                        "path": profile_path
                    })
            
            # Sort by creation date
            profiles.sort(key=lambda x: x['created'], reverse=True)
        
        except Exception as e:
            logging.error(f"Error listing profiles: {e}")
        
        return profiles
    
    def delete_profile(self, profile_name: str) -> bool:
        """Delete a profile"""
        try:
            profile_path = os.path.join(self.PROFILES_DIR, f"{profile_name}.json")
            
            if os.path.exists(profile_path):
                os.remove(profile_path)
                logging.info(f"Profile deleted: {profile_name}")
                return True
            return False
        
        except Exception as e:
            logging.error(f"Error deleting profile: {e}")
            return False
    
    def create_default_profiles(self):
        """Create some useful default profiles"""
        # Work profile - fast, concise
        work_config = config_manager.get_all_settings()
        work_config['voice']['voice_rate'] = 200
        work_config['assistant']['response_length'] = 'concise'
        work_config['assistant']['greeting_style'] = 'professional'
        work_config['behavior']['conversation_timeout'] = 20
        
        self.create_profile(
            "work",
            "Fast responses, professional tone, short timeout for productivity"
        )
        
        # Relaxed profile - slower, detailed
        relaxed_config = config_manager.get_all_settings()
        relaxed_config['voice']['voice_rate'] = 160
        relaxed_config['assistant']['response_length'] = 'detailed'
        relaxed_config['assistant']['greeting_style'] = 'casual'
        relaxed_config['behavior']['conversation_timeout'] = 45
        
        self.create_profile(
            "relaxed",
            "Slower pace, casual tone, detailed responses for learning"
        )
        
        # Gaming profile - minimal interruption
        gaming_config = config_manager.get_all_settings()
        gaming_config['assistant']['response_length'] = 'concise'
        gaming_config['behavior']['conversation_timeout'] = 15
        gaming_config['behavior']['verbose_mode'] = False
        
        self.create_profile(
            "gaming",
            "Quick responses, minimal interruption, short timeout"
        )

# Global instances
voice_customizer = VoiceCustomizer()
profile_manager = ProfileManager()

