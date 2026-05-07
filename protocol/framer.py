class ProtocolFramer:
    def __init__(self):
        # Unique 8-bit pattern to mark the start of transmission
        self.PREAMBLE = [1, 0, 1, 0, 1, 0, 1, 0]
        # Unique pattern to mark the end
        self.POSTAMBLE = [0, 1, 1, 1, 1, 1, 1, 0]

    def frame_data(self, encoded_bits):
        """Wraps encoded data with a start and end frame."""
        return self.PREAMBLE + encoded_bits + self.POSTAMBLE