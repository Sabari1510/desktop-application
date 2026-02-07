# Clean Start Script for Inventory Management System
# This script clears Python cache and starts the application

import os
import shutil
import subprocess
import sys

def clear_pycache():
    """Remove all __pycache__ directories"""
    print("Clearing Python cache...")
    for root, dirs, files in os.walk('.'):
        if '__pycache__' in dirs:
            cache_path = os.path.join(root, '__pycache__')
            try:
                shutil.rmtree(cache_path)
                print(f"  Removed: {cache_path}")
            except Exception as e:
                print(f"  Warning: Could not remove {cache_path}: {e}")
    print("✓ Cache cleared\n")

if __name__ == "__main__":
    # Clear cache
    clear_pycache()
    
    # Run the application with -B flag (don't write bytecode)
    print("Starting application...\n")
    sys.exit(subprocess.call([sys.executable, "-B", "main.py"]))
