"""
LangChain tools for advanced configuration features
Voice customization, profiles, and calibration
"""

from langchain.tools import tool
from tools.voice_customization import voice_customizer, profile_manager
from tools.settings_wizard import quick_calibrate_microphone

@tool("list_available_voices", return_direct=True)
def list_available_voices() -> str:
    """
    List all available text-to-speech voices on the system.
    
    Examples:
    - "List available voices"
    - "What voices do you have?"
    - "Show me all voices"
    """
    try:
        voices = voice_customizer.list_available_voices()
        
        if not voices:
            return "❌ No voices available on this system."
        
        result = f"🎤 **Available Voices ({len(voices)}):**\n\n"
        
        for i, voice in enumerate(voices, 1):
            name = voice['name']
            gender = voice.get('gender', 'unknown')
            result += f"{i}. **{name}** ({gender})\n"
        
        result += "\n💡 Tip: Use 'test voice [name]' to try a voice before using it!"
        
        return result
    
    except Exception as e:
        return f"Error listing voices: {str(e)}"

@tool("test_voice_settings", return_direct=True)
def test_voice_settings(voice_name: str = "", rate: int = 0, volume: float = 0) -> str:
    """
    Test voice settings with current or specified parameters.
    
    Args:
        voice_name: Name (or part of name) of voice to test
        rate: Speaking rate (100-300), 0 = use current
        volume: Volume (0.0-1.0), 0 = use current
    
    Examples:
    - "Test my voice"
    - "Test voice with David"
    - "Test voice at speed 200"
    """
    try:
        from tools.config_manager import get_setting
        
        # Get voice ID if name provided
        voice_id = None
        if voice_name:
            voice_info = voice_customizer.find_voice_by_name(voice_name)
            if voice_info:
                voice_id = voice_info['id']
                test_voice_name = voice_info['name']
            else:
                return f"❌ Voice not found: '{voice_name}'. Use 'list available voices' to see options."
        else:
            test_voice_name = "current"
        
        # Use current settings if not specified
        if rate == 0:
            rate = get_setting('voice', 'voice_rate') or 180
        if volume == 0:
            volume = get_setting('voice', 'voice_volume') or 1.0
        
        # Test the voice
        success = voice_customizer.test_voice(
            voice_id=voice_id,
            rate=rate,
            volume=volume
        )
        
        if success:
            return f"✅ Voice test complete!\n\n**Settings:**\n- Voice: {test_voice_name}\n- Rate: {rate}\n- Volume: {volume}\n\nDid you like it? Say 'set voice to [name]' to use it!"
        else:
            return "❌ Voice test failed. Check your audio settings."
    
    except Exception as e:
        return f"Error testing voice: {str(e)}"

@tool("create_settings_profile", return_direct=True)
def create_settings_profile(profile_name: str, description: str = "") -> str:
    """
    Create a settings profile from current configuration.
    Profiles let you quickly switch between different setups.
    
    Args:
        profile_name: Name for the profile (e.g., "work", "gaming", "relaxed")
        description: Optional description of when to use this profile
    
    Examples:
    - "Create profile called work"
    - "Save current settings as gaming profile"
    - "Create profile relaxed for evening use"
    """
    try:
        success = profile_manager.create_profile(profile_name, description)
        
        if success:
            return f"✅ Profile created: '{profile_name}'\n\n" + \
                   f"Description: {description if description else 'No description'}\n\n" + \
                   "You can load this profile anytime with: 'load profile {profile_name}'"
        else:
            return f"❌ Failed to create profile: '{profile_name}'"
    
    except Exception as e:
        return f"Error creating profile: {str(e)}"

@tool("load_settings_profile", return_direct=True)
def load_settings_profile(profile_name: str) -> str:
    """
    Load a previously saved settings profile.
    
    Args:
        profile_name: Name of the profile to load
    
    Examples:
    - "Load work profile"
    - "Switch to gaming profile"
    - "Use relaxed settings"
    """
    try:
        success = profile_manager.load_profile(profile_name)
        
        if success:
            return f"✅ Profile loaded: '{profile_name}'\n\n" + \
                   "Settings have been updated. Restart Bot for changes to take effect.\n\n" + \
                   "A backup of previous settings was created automatically."
        else:
            return f"❌ Profile not found: '{profile_name}'\n\nUse 'list profiles' to see available profiles."
    
    except Exception as e:
        return f"Error loading profile: {str(e)}"

@tool("list_settings_profiles", return_direct=True)
def list_settings_profiles() -> str:
    """
    List all available settings profiles.
    
    Examples:
    - "List profiles"
    - "Show my profiles"
    - "What profiles do I have?"
    """
    try:
        profiles = profile_manager.list_profiles()
        
        if not profiles:
            return "📦 No profiles found.\n\nCreate one with: 'create profile [name]'\n\n" + \
                   "💡 Tip: Profiles let you quickly switch between different settings (work, gaming, etc.)"
        
        result = f"📦 **Settings Profiles ({len(profiles)}):**\n\n"
        
        for i, profile in enumerate(profiles, 1):
            name = profile['name']
            desc = profile['description']
            created = profile['created'][:10] if profile['created'] != 'Unknown' else 'Unknown'
            
            result += f"{i}. **{name}**\n"
            if desc:
                result += f"   {desc}\n"
            result += f"   Created: {created}\n\n"
        
        result += "💡 Use: 'load profile [name]' to switch to a profile"
        
        return result
    
    except Exception as e:
        return f"Error listing profiles: {str(e)}"

@tool("delete_settings_profile", return_direct=True)
def delete_settings_profile(profile_name: str) -> str:
    """
    Delete a settings profile.
    
    Args:
        profile_name: Name of the profile to delete
    
    Examples:
    - "Delete work profile"
    - "Remove gaming profile"
    """
    try:
        success = profile_manager.delete_profile(profile_name)
        
        if success:
            return f"✅ Profile deleted: '{profile_name}'"
        else:
            return f"❌ Profile not found: '{profile_name}'"
    
    except Exception as e:
        return f"Error deleting profile: {str(e)}"

@tool("create_default_profiles", return_direct=True)
def create_default_profiles() -> str:
    """
    Create useful default profiles (work, gaming, relaxed).
    
    Examples:
    - "Create default profiles"
    - "Set up standard profiles"
    """
    try:
        profile_manager.create_default_profiles()
        
        return "✅ Default profiles created:\n\n" + \
               "1. **work** - Fast responses, professional tone\n" + \
               "2. **gaming** - Quick responses, minimal interruption\n" + \
               "3. **relaxed** - Slower pace, detailed responses\n\n" + \
               "Use: 'load profile [name]' to switch between them!"
    
    except Exception as e:
        return f"Error creating default profiles: {str(e)}"

@tool("calibrate_microphone_now", return_direct=True)
def calibrate_microphone_now() -> str:
    """
    Run microphone calibration to optimize voice recognition.
    This will test your microphone and set optimal thresholds.
    
    Examples:
    - "Calibrate my microphone"
    - "Optimize microphone settings"
    - "Fix microphone detection"
    """
    try:
        return "🎤 Microphone calibration requires interactive setup.\n\n" + \
               "Please run this command in terminal:\n" + \
               "```\npython -c \"from tools.settings_wizard import quick_calibrate_microphone; quick_calibrate_microphone()\"\n```\n\n" + \
               "Or run the full setup wizard:\n" + \
               "```\npython tools/settings_wizard.py\n```"
    
    except Exception as e:
        return f"Error: {str(e)}"

@tool("show_voice_tutorial", return_direct=True)
def show_voice_tutorial() -> str:
    """
    Show a tutorial on customizing Bot's voice and settings.
    
    Examples:
    - "Show voice tutorial"
    - "How do I customize the voice?"
    - "Help with voice settings"
    """
    try:
        return """🎓 **Voice Customization Tutorial**

**1. List Available Voices:**
   Say: "List available voices"
   → See all voices on your system

**2. Test a Voice:**
   Say: "Test voice with [name]"
   → Hear how a voice sounds

**3. Change Voice Speed:**
   Say: "Set voice speed to [number]"
   → Range: 100-300 (180 = normal)

**4. Adjust Volume:**
   Say: "Update setting voice voice_volume [0.0-1.0]"
   → 1.0 = maximum volume

**5. Create Profiles:**
   Say: "Create profile called [name]"
   → Save current settings as a profile

**6. Switch Profiles:**
   Say: "Load [name] profile"
   → Quickly switch between setups

**7. Default Profiles:**
   Say: "Create default profiles"
   → Get work, gaming, and relaxed profiles

**💡 Pro Tips:**
- Test voices before choosing one
- Create profiles for different situations
- Backup settings before experimenting
- Use slower speed (150-160) for learning
- Use faster speed (200-220) for productivity

**Need help?** Say: "Show my settings" to see current configuration!
"""
    
    except Exception as e:
        return f"Error: {str(e)}"

