<<<<<<< HEAD
# PULSE-X | Hardware Side-Channel Exfiltration Framework 🛰️

**Pulse-X** is an advanced security research tool designed to exfiltrate data from air-gapped systems by modulating Electromagnetic Interference (EMI) via the DDR4/DDR5 memory bus. 

### 🧠 The Science
By manipulating memory access patterns, Pulse-X forces the system hardware to act as a radio transmitter. It bypasses traditional EDR, Antivirus, and Network-based security by operating entirely within the physical layer.

### ✨ Key Features
- **Signal Integrity:** Implements Hamming(7,4) Error Correction to maintain data quality through electronic noise.
- **Protocol Layering:** Uses custom Preamble/Postamble framing for receiver synchronization.
- **Real-Time Telemetry:** Live monitoring of CPU/RAM utilization and signal bit-stream visualization.
- **Stealth:** Operates without network hooks, Bluetooth, or Wi-Fi signatures.

### 🧪 Experimental Verification
Verified using the **Physics Toolbox Sensor Suite (Magnetometer)**. 
- **Baseline:** 95.00 μT
- **Peak Pulse:** 107.80 μT
- **Signal Delta:** ~12.80 μT
- **Effective Range:** [Enter your distance here, e.g., 10cm]

### 📜 Research & Documentation
Full technical methodology and defensive countermeasures are available in the `/docs` folder.

---
*Disclaimer: Developed for educational and authorized Red Team research only.*
=======
# Pulse-X
Side-channel exfiltration framework using RAM-generated EMI.
>>>>>>> 9ca64d06d43923e40d88e611cdd5ab1789d4c3c6
