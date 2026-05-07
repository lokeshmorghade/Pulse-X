import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import numpy as np

class TelemetryGraph:
    def __init__(self, master_frame):
        # Setup the plot aesthetic (Dark Mode)
        plt.style.use('dark_background')
        self.fig, self.ax = plt.subplots(figsize=(5, 2), dpi=100)
        self.fig.patch.set_facecolor('#2b2b2b')
        self.ax.set_facecolor('#1e1e1e')
        
        # Data storage for the graph (Starting at the Low Tone baseline)
        self.x_data = list(range(50))
        self.y_data = [25] * 50
        
        # Plot styling: Neon Green for the 'Signal'
        self.line, = self.ax.plot(self.x_data, self.y_data, color='#00ff41', linewidth=2)
        
        # --- FSK AXIS CONFIGURATION ---
        # We set the limits to show the shift between 25MB and 160MB
        self.ax.set_ylim(0, 200)
        self.ax.set_yticks([25, 160])
        self.ax.set_yticklabels(['LOW (25MB)', 'HIGH (160MB)'], fontsize=8)
        self.ax.get_xaxis().set_visible(False)
        
        # Tight layout to maximize graph space
        self.fig.tight_layout()
        
        # Integrate into Tkinter
        self.canvas = FigureCanvasTkAgg(self.fig, master=master_frame)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

    def update_graph(self, bit):
        """
        Maps the binary bit (0 or 1) to the FSK intensity levels
        for visual representation.
        """
        # Map the bit to the intensities defined in the modulator
        intensity = 160 if bit == 1 else 25
        
        self.y_data.pop(0)
        self.y_data.append(intensity)
        self.line.set_ydata(self.y_data)
        
        # Efficiently redraw the graph
        self.canvas.draw_idle()