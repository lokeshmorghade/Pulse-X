import sys
from gui.app import PulseXApp

def main():
    print("""
    =========================================
    PULSE-X | Hardware-Level Exfiltration Tool
    Developed for Advanced Red Team Research
    =========================================
    """)
    app = PulseXApp()
    app.mainloop()

if __name__ == "__main__":
    main()