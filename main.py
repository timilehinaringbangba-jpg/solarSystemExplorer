"""
Solar System Explorer - Main Application Entry Point

This is the main entry point for the Solar System Explorer application.
It handles system requirements checking, error handling, and launches the appropriate interface.
"""

import sys
import os
import traceback
from pathlib import Path

# Add src directory to Python path to import our modules
src_path = Path(__file__).parent / 'src'
sys.path.insert(0, str(src_path))

try:
    from console_ui import ConsoleInterface
    from solar_system import SolarSystemDataError
except ImportError as e:
    print(f"❌ Error importing required modules: {e}")
    print("Please make sure all files are present and Python can access them.")
    sys.exit(1)


def check_python_version() -> bool:
    """
    Check if Python version is compatible.
    
    Returns:
        bool: True if version is compatible
    """
    if sys.version_info < (3, 7):
        print("❌ Error: Python 3.7 or higher is required.")
        print(f"Current version: {sys.version}")
        return False
    return True


def check_data_files() -> bool:
    """
    Check if required data files exist.
    
    Returns:
        bool: True if all required files exist
    """
    required_files = [
        Path(__file__).parent / 'data' / 'planets.json',
    ]
    
    missing_files = []
    for file_path in required_files:
        if not file_path.exists():
            missing_files.append(str(file_path))
    
    if missing_files:
        print("❌ Error: Required data files are missing:")
        for file_path in missing_files:
            print(f"  - {file_path}")
        return False
    
    return True


def print_system_info():
    """Print system information for debugging."""
    print("🖥️  System Information:")
    print(f"   Python version: {sys.version}")
    print(f"   Platform: {sys.platform}")
    print(f"   Current directory: {os.getcwd()}")
    print(f"   Script location: {Path(__file__).parent}")
    print()


def main():
    """
    Main entry point with comprehensive error handling.
    """
    try:
        # Print welcome message
        print("=" * 80)
        print("🚀 Welcome to Solar System Explorer!")
        print("=" * 80)
        
        # System checks
        print("Performing system checks...")
        
        if not check_python_version():
            sys.exit(1)
        
        if not check_data_files():
            print("\n💡 Tip: Make sure you're running this script from the solar_system_explorer directory")
            print("and that the data/planets.json file exists.")
            sys.exit(1)
        
        print("✅ All system checks passed!\n")
        
        # Launch the console interface
        interface = ConsoleInterface()
        interface.run()
        
    except KeyboardInterrupt:
        print("\n\n👋 Application interrupted by user. Goodbye!")
    except SolarSystemDataError as e:
        print(f"\n❌ Data Error: {e}")
        print("Please check your data files and try again.")
        sys.exit(1)
    except ImportError as e:
        print(f"\n❌ Import Error: {e}")
        print("Please make sure all required Python files are present.")
        print_system_info()
        sys.exit(1)
    except Exception as e:
        print(f"\n💥 Unexpected Error: {e}")
        print("\nFull error details:")
        traceback.print_exc()
        print("\nIf this error persists, please check your Python installation and file permissions.")
        sys.exit(1)


if __name__ == "__main__":
    main()