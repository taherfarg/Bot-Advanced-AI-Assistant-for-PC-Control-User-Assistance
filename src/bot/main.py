"""
Bot AI Assistant - Main Entry Point
Professional modular structure entry point
"""

import sys
from pathlib import Path

# Add project root to path for imports
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

# Import and run the original main
# This maintains backward compatibility while using new structure
if __name__ == "__main__":
    from main import main as run_bot
    run_bot()

