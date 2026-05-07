import time
import threading
import random
from core.hardware_hook import HardwareHook
from protocol.encoder import ReedSolomonEncoder  # Upgraded from Hamming
from protocol.framer import ProtocolFramer

class PulseModulator:
    def __init__(self, mode="FSK"):
        # Initialize the hardware engine
        self.hook = HardwareHook()
        
        # Initialize the upgraded protocol layers
        self.encoder = ReedSolomonEncoder()
        self.framer = ProtocolFramer()
        
        self.mode = mode  # Options: FSK, OFDM, or GHOST
        self.bit_duration = 0.1 

        # --- MODULATION INTENSITY PARAMETERS ---
        self.INTENSITY_LOW = 25    # Baseline for 0 or Low Tone
        self.INTENSITY_HIGH = 160  # Peak for 1 or High Tone
        
        # Sub-carriers for OFDM (Parallel channels)
        self.SUB_CARRIER_A = 60  
        self.SUB_CARRIER_B = 140 

    def string_to_bits(self, data):
        """Converts text to a list of raw binary bits."""
        return [int(b) for b in ''.join(format(ord(c), '08b') for c in data)]

    def transmit(self, message):
        """Master Controller for advanced modulation modes."""
        raw_bits = self.string_to_bits(message)
        
        # 1. Apply Reed-Solomon Encoding
        encoded_bits = self.encoder.encode_data(raw_bits)
        
        # 2. Apply Framing (Preamble/Postamble)
        final_frame = self.framer.frame_data(encoded_bits)
        
        print(f"[*] Pulse-X | Mode: {self.mode} | Signal: {len(final_frame)} bits.")

        # 3. Execution Layer
        if self.mode == "OFDM":
            self._transmit_ofdm(final_frame)
        elif self.mode == "GHOST":
            self._transmit_ghost(final_frame)
        else: # Default FSK
            for bit in final_frame:
                self._send_bit_fsk(bit)

        print(f"[+] {self.mode} Transmission Complete.")

    # --- MODE 1: OFDM (PARALLEL SUB-CARRIERS) ---
    def _transmit_ofdm(self, bits):
        """Sends two bits at once using parallel intensity channels."""
        stream_a = bits[0::2]
        stream_b = bits[1::2]
        
        def channel_worker(bit_stream, intensity):
            for bit in bit_stream:
                if bit == 1:
                    self.hook.generate_emi_tone(intensity, self.bit_duration * 1000)
                else:
                    # In OFDM, a '0' on one sub-carrier still allows others to transmit
                    time.sleep(self.bit_duration)

        t1 = threading.Thread(target=channel_worker, args=(stream_a, self.SUB_CARRIER_A))
        t2 = threading.Thread(target=channel_worker, args=(stream_b, self.SUB_CARRIER_B))
        
        t1.start(); t2.start()
        t1.join(); t2.join()

    # --- MODE 2: GHOST MODE (SPREAD SPECTRUM) ---
    def _transmit_ghost(self, bits):
        """Uses 'Jitter' to mask the signal as background system noise."""
        for bit in bits:
            # Adds ±5MB of noise to break the recognizable square wave
            jitter = random.randint(-5, 5)
            target_intensity = (self.INTENSITY_HIGH if bit == 1 else self.INTENSITY_LOW) + jitter
            
            # Pulse width modulation: Breaks one bit into smaller bursts
            for _ in range(10):
                self.hook.generate_emi_tone(target_intensity, (self.bit_duration * 100))
                time.sleep(0.001)

    # --- MODE 3: FSK (FREQUENCY SHIFT KEYING) ---
    def _send_bit_fsk(self, bit):
        """Standard dual-tone generation."""
        intensity = self.INTENSITY_HIGH if bit == 1 else self.INTENSITY_LOW
        self.hook.generate_emi_tone(intensity, self.bit_duration * 1000)