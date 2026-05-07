import customtkinter as ctk
import threading
import time
from core.modulator import PulseModulator
from core.hardware_hook import HardwareHook
from gui.telemetry_view import TelemetryGraph

class PulseXApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        # --- SHUTDOWN SAFETY ---
        self.is_running = True
        self.protocol("WM_DELETE_WINDOW", self.on_closing)

        # Window Configuration
        self.title("PULSE-X | Advanced Exfiltration Framework")
        self.geometry("800x700")
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        # Initialize Engines
        self.modulator = PulseModulator() # Modulator now handles FSK, OFDM, GHOST
        self.telemetry = HardwareHook()

        # --- UI LAYOUT ---
        self.grid_columnconfigure(1, weight=1)

        # Sidebar for Status & Configuration
        self.sidebar = ctk.CTkFrame(self, width=220, corner_radius=0)
        self.sidebar.grid(row=0, column=0, rowspan=6, sticky="nsew")
        
        self.logo = ctk.CTkLabel(self.sidebar, text="PULSE-X", font=ctk.CTkFont(size=24, weight="bold"))
        self.logo.pack(pady=20)

        # Telemetry Labels
        self.cpu_label = ctk.CTkLabel(self.sidebar, text="CPU: 0%", font=ctk.CTkFont(size=14))
        self.cpu_label.pack(pady=10)
        self.ram_label = ctk.CTkLabel(self.sidebar, text="RAM: 0%", font=ctk.CTkFont(size=14))
        self.ram_label.pack(pady=10)

        # --- NEW: MODULATION MODE SELECTOR ---
        self.mode_label = ctk.CTkLabel(self.sidebar, text="Modulation Mode:", font=ctk.CTkFont(size=12, weight="bold"))
        self.mode_label.pack(pady=(30, 5))
        
        self.mode_option = ctk.CTkOptionMenu(self.sidebar, values=["FSK", "OFDM", "GHOST"], 
                                            command=self.change_mode)
        self.mode_option.pack(pady=10)
        self.mode_option.set("FSK")

        # Main Area
        self.label = ctk.CTkLabel(self, text="Sensitive Data to Exfiltrate:", font=ctk.CTkFont(size=16))
        self.label.grid(row=0, column=1, pady=(20, 0))

        self.entry = ctk.CTkEntry(self, width=450, placeholder_text="e.g., SECRET_KEY=12345...")
        self.entry.grid(row=1, column=1, pady=10)

        self.transmit_btn = ctk.CTkButton(self, text="BEGIN TRANSMISSION", command=self.start_broadcast_thread, 
                                         fg_color="#d32f2f", hover_color="#b71c1c", height=40)
        self.transmit_btn.grid(row=2, column=1, pady=10)

        # --- TELEMETRY GRAPH ---
        self.graph_frame = ctk.CTkFrame(self, height=200, fg_color="#1e1e1e")
        self.graph_frame.grid(row=3, column=1, pady=10, padx=20, sticky="nsew")
        self.visualizer = TelemetryGraph(self.graph_frame)

        self.status_box = ctk.CTkTextbox(self, width=450, height=180)
        self.status_box.grid(row=4, column=1, pady=20)
        self.status_box.insert("0.0", "[*] System Ready. Awaiting input...\n")

        self.update_telemetry()

    def change_mode(self, new_mode):
        self.modulator.mode = new_mode
        self.log(f"[!] System switched to {new_mode} modulation.")

    def update_telemetry(self):
        if not self.is_running: return
        try:
            stats = self.telemetry.get_system_telemetry()
            self.cpu_label.configure(text=f"CPU: {stats['cpu_usage']}%")
            self.ram_label.configure(text=f"RAM: {stats['ram_usage']}%")
            self.after(1000, self.update_telemetry)
        except:
            pass

    def log(self, text):
        if self.is_running:
            self.status_box.insert("end", f"{text}\n")
            self.status_box.see("end")

    def on_closing(self):
        self.is_running = False
        self.destroy()

    def start_broadcast_thread(self):
        data = self.entry.get()
        if not data:
            self.log("[!] Error: No data entered.")
            return
        
        self.transmit_btn.configure(state="disabled")
        thread = threading.Thread(target=self.run_broadcast, args=(data,), daemon=True)
        thread.start()

    def run_broadcast(self, data):
        if not self.is_running: return
        
        mode = self.modulator.mode
        self.log(f"[*] Initializing {mode} Transmission...")
        
        # 1. Protocol Layer
        raw_bits = self.modulator.string_to_bits(data)
        encoded_bits = self.modulator.encoder.encode_data(raw_bits)
        final_frame = self.modulator.framer.frame_data(encoded_bits)
        
        self.log(f"[*] Signal Layer: {len(final_frame)} bits.")

        # 2. Execution Layer (Calls our upgraded modulator modes)
        if mode == "OFDM":
            self.log("[*] Parallelizing sub-carriers...")
            self.modulator._transmit_ofdm(final_frame)
        elif mode == "GHOST":
            self.log("[*] Engaging Spread Spectrum (Stealth Mode)...")
            self.modulator._transmit_ghost(final_frame)
        else:
            for bit in final_frame:
                if not self.is_running: break
                self.visualizer.update_graph(bit)
                self.modulator._send_bit_fsk(bit)
            
        self.log(f"[+] {mode} Transmission successfully completed.")
        if self.is_running:
            self.transmit_btn.configure(state="normal")

if __name__ == "__main__":
    app = PulseXApp()
    app.mainloop()