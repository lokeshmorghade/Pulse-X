import os
from pathlib import Path

def initialize_pulse_x():
    # Your specific project location
    root_path = Path(r"C:\Users\lokes\Documents\project\Pulse-X")
    
    # Defining the professional structure
    structure = {
        "core": ["modulator.py", "hardware_hook.py"],
        "gui": ["app.py", "telemetry_view.py"],
        "protocol": ["encoder.py", "framer.py"],
        "docs": ["whitepaper.md", "research_notes.md"],
        "tests": ["test_modulation.py"],
        "data": []  # Just the folder
    }
    
    root_files = ["pulse_x.py", "requirements.txt", "README.md", ".gitignore"]

    print(f"🚀 Initializing Pulse-X at: {root_path}")

    # Create root if it doesn't exist
    root_path.mkdir(parents=True, exist_ok=True)

    # Building the sub-directories and files
    for folder, files in structure.items():
        folder_path = root_path / folder
        folder_path.mkdir(exist_ok=True)
        
        # Create __init__.py for modularity
        (folder_path / "__init__.py").touch()
        
        for file in files:
            (folder_path / file).touch()
            print(f"  [+] Created: {folder}\\{file}")

    # Creating root-level files
    for file in root_files:
        (root_path / file).touch()
        print(f"  [+] Created root file: {file}")

    print("\n✅ Pulse-X directory structure is complete and ready for code.")

if __name__ == "__main__":
    initialize_pulse_x()