from unireedsolomon import rs

class ReedSolomonEncoder:
    def __init__(self):
        # RS(15, 9) - 15 total symbols, 9 data symbols.
        # Symbols are 4-bit (GF 2^4).
        self.coder = rs.RSCoder(15, 9)

    def encode_data(self, bits):
        # 1. Group bits into 4-bit symbols (nibbles)
        symbols = []
        for i in range(0, len(bits), 4):
            chunk = bits[i:i+4]
            while len(chunk) < 4: chunk.append(0)
            val = int("".join(map(str, chunk)), 2)
            symbols.append(chr(val))
        
        data_str = "".join(symbols)
        
        # 2. Pad to multiple of 9 symbols for RS(15,9)
        padding_len = (9 - (len(data_str) % 9)) % 9
        data_str += chr(0) * padding_len
        
        encoded_bits = []
        for i in range(0, len(data_str), 9):
            chunk = data_str[i:i+9]
            # unireedsolomon returns a string of symbols
            encoded_chunk = self.coder.encode(chunk)
            
            # 3. Fix: Convert each symbol character back to 4 bits
            for symbol in encoded_chunk:
                val = ord(symbol) # Get integer value of the character symbol
                # Convert 0-15 value to 4-bit binary string
                bin_val = format(val, '04b')
                encoded_bits.extend([int(b) for b in bin_val])
                
        return encoded_bits

    def decode_data(self, encoded_bits):
        """Used by the Receiver: Fixes bits and restores text."""
        # Reconstruct 4-bit symbols from bitstream
        symbols = []
        for i in range(0, len(encoded_bits), 4):
            chunk = encoded_bits[i:i+4]
            if len(chunk) < 4: break
            val = int("".join(map(str, chunk)), 2)
            symbols.append(chr(val))
            
        data_str = "".join(symbols)
        decoded_output_bits = []
        
        for i in range(0, len(data_str), 15):
            chunk = data_str[i:i+15]
            if len(chunk) < 15: break
            try:
                # The 'Magic': Auto-corrects up to 3 corrupted symbols
                decoded_chunk, _ = self.coder.decode(chunk)
                for symbol in decoded_chunk:
                    val = ord(symbol)
                    bin_val = format(val, '04b')
                    decoded_output_bits.extend([int(b) for b in bin_val])
            except Exception:
                # If signal is too noisy to fix, fill with zeros
                decoded_output_bits.extend([0] * (9 * 4))
                
        return decoded_output_bits