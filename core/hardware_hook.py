import os
import psutil
import numpy as np
import time

class HardwareHook:
    def __init__(self):
        self.process = psutil.Process(os.getpid())
        self._set_high_priority()

    def _set_high_priority(self):
        """
        Gives Pulse-X 'Realtime' priority on Windows. 
        Crucial for FSK to prevent OS task-switching from breaking the tone.
        """
        try:
            # Setting process priority to REALTIME_PRIORITY_CLASS
            self.process.nice(psutil.REALTIME_PRIORITY_CLASS)
            print("[+] Process priority set to REALTIME.")
        except Exception as e:
            print(f"[!] Could not set high priority. Try running as Admin: {e}")

    def generate_emi_tone(self, intensity_mb, duration_ms):
        """
        FSK UPGRADE: Creates a specific magnetic 'pitch' by 
        shuffling a specific volume of data.
        
        intensity_mb: Size of the memory buffer (e.g., 20 for '0', 150 for '1')
        duration_ms: How long to hold the tone
        """
        # Create the specific buffer size for this bit's 'frequency'
        # We use a large enough array to bypass CPU Cache
        data = np.random.bytes(intensity_mb * 1024 * 1024) 
        
        # High-precision timer for the bit duration
        end_time = time.perf_counter() + (duration_ms / 1000.0)
        
        # Sustain the tone for the exact duration
        while time.perf_counter() < end_time:
            # The slicing operation [::-1] forces the RAM controller 
            # to move every byte in the array across the bus.
            _ = data[::-1] 
            
        return True

    def get_system_telemetry(self):
        """
        Gathers real-time hardware stats for our GUI.
        """
        return {
            "cpu_usage": psutil.cpu_percent(),
            "ram_usage": psutil.virtual_memory().percent,
            "cpu_freq": psutil.cpu_freq().current if psutil.cpu_freq() else "N/A"
        }