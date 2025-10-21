"""
Bot AI Assistant Launcher
Ensures proper UTF-8 encoding for emoji support
"""

import sys
import os
import subprocess

def setup_utf8_console():
    """Configure console for UTF-8 encoding"""
    if sys.platform == 'win32':
        try:
            # Set Windows console to UTF-8 code page
            os.system('chcp 65001 >nul 2>&1')
            
            # Reconfigure stdout/stderr for UTF-8
            sys.stdout.reconfigure(encoding='utf-8')
            sys.stderr.reconfigure(encoding='utf-8')
        except Exception as e:
            print(f"Warning: Could not set UTF-8 encoding: {e}")
    
    # Set environment variable for UTF-8
    os.environ['PYTHONIOENCODING'] = 'utf-8'

def main():
    """Launch Bot with proper encoding"""
    print("🤖 Starting Bot AI Assistant...")
    print("=" * 50)
    print()
    
    # Setup UTF-8 encoding
    setup_utf8_console()
    
    # Import and run the main bot
    try:
        # Add current directory to path
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        
        # Import main module
        import main as bot_main
        
        # Run the bot
        bot_main.write()
        
    except KeyboardInterrupt:
        print("\n\n👋 Bot shutting down...")
    except Exception as e:
        print(f"\n❌ Error starting Bot: {e}")
        import traceback
        traceback.print_exc()
        input("\nPress Enter to exit...")

if __name__ == "__main__":
    main()

