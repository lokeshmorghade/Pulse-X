import pandas as pd
import numpy as np
import argparse
import sys
import os

# 1. PATH CONFIGURATION
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

try:
    from protocol.encoder import ReedSolomonEncoder
except ImportError:
    print("[!] Error: Could not find 'protocol.encoder'. Ensure you are running from the Pulse-X root.")
    sys.exit(1)

class PulseXReceiver:
    def __init__(self, bit_duration_ms=100, sample_rate_hz=56.62):
        self.rs = ReedSolomonEncoder()
        # Samples per bit: (100ms / 1000) * 56.62Hz = ~5.66 samples per bit
        self.samples_per_bit = (bit_duration_ms / 1000) * sample_rate_hz

    def _apply_smoothing(self, signal, window_size=3):
        return np.convolve(signal, np.ones(window_size)/window_size, mode='same')

    def analyze_capture(self, csv_path):
        # 1. Load Data
        df = pd.read_csv(csv_path)
        
        potential_headers = ['BT', 'total', 'Total', 'mag', 'Total Magnitude']
        signal_col = next((h for h in potential_headers if h in df.columns), None)

        if not signal_col:
            return "Error: Signal column not found."
        
        raw_signal = df[signal_col].values
        
        # 2. Pre-Processing
        signal = self._apply_smoothing(raw_signal)
        
        # 3. ADAPTIVE THRESHOLDING
        low_plateau = np.percentile(signal, 10)
        high_plateau = np.percentile(signal, 90)
        threshold = (low_plateau + high_plateau) / 2
        
        delta = high_plateau - low_plateau
        snr_db = 10 * np.log10(delta / np.std(signal)) if np.std(signal) > 0 else 0
        
        print(f"[*] Calibration: Low={low_plateau:.2f}uT | High={high_plateau:.2f}uT")
        print(f"[*] Adaptive Threshold: {threshold:.2f}uT")
        print(f"[*] Signal Quality: SNR = {snr_db:.2f} dB")

        # 4. DIGITIZATION & CLOCK RECOVERY
        decoded_bits = []
        # Use floating point range for better precision with non-integer samples_per_bit
        current_idx = 0.0
        while current_idx + self.samples_per_bit <= len(signal):
            start = int(current_idx)
            end = int(current_idx + self.samples_per_bit)
            chunk = signal[start : end]
            
            avg_mag = np.mean(chunk)
            decoded_bits.append(1 if avg_mag > threshold else 0)
            current_idx += self.samples_per_bit

        # 5. Reed-Solomon Correction
        print(f"[*] Extracted {len(decoded_bits)} raw bits. Running RS-Decoder...")
        try:
            original_bits = self.rs.decode_data(decoded_bits)
            return self.bits_to_string(original_bits)
        except Exception as e:
            # We print the error but try to return the raw string as a fallback
            print(f"[!] RS Decode Error: {e}")
            return self.bits_to_string(decoded_bits)

    def bits_to_string(self, bits):
        chars = []
        for i in range(0, len(bits), 8):
            byte_bits = bits[i : i + 8]
            if len(byte_bits) < 8: break
            
            bit_str = "".join(str(int(b)) for b in byte_bits)
            char_code = int(bit_str, 2)
            
            if 32 <= char_code <= 126:
                chars.append(chr(char_code))
        
        return "".join(chars) if chars else "[!] No valid ASCII detected."

# --- MAIN EXECUTION ---
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Pulse-X Professional Decoder")
    parser.add_argument("--file", help="Magnetometer CSV file", required=True)
    args = parser.parse_args()

    # CRITICAL: Matched to the 56.62Hz rate of capture_complete.csv
    rx = PulseXReceiver(bit_duration_ms=100, sample_rate_hz=56.62)

    print("\n" + "="*50)
    print("      PULSE-X | SYNCHRONIZED SIGNAL DECODER")
    print("="*50)

    result = rx.analyze_capture(args.file)

    print("\n" + "-"*50)
    print(f"DECODED MESSAGE: {result}")
    print("-"*50 + "\n")