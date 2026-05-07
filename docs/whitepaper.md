# Pulse-X: Air-Gapped Data Exfiltration via Memory Bus Modulation

## 1. Executive Summary
Pulse-X is a proof-of-concept (PoC) security research tool designed to demonstrate data exfiltration from air-gapped systems using software-controlled Electromagnetic Interference (EMI). By manipulating memory access patterns, the tool bypasses traditional EDR and Network monitoring tools.

## 2. Technical Methodology
The tool operates at the Physical Layer of the OSI model:
- **Modulation:** Pulse-Width Modulation (PWM) applied to the DDR4/DDR5 memory bus.
- **Physical Vector:** Rapid allocation of large 50MB buffers creates measurable voltage fluctuations in the laptop's motherboard, emitting RF signals.
- **Protocol:** Implements Hamming(7,4) Error Correction to ensure signal integrity against electronic noise.

## 3. Security Implications
Pulse-X proves that physical isolation (Air-Gapping) is not a complete defense. Security teams must consider:
- **TEMPEST Shielding:** The necessity of electromagnetic shielding in high-security environments.
- **Process Telemetry:** Monitoring for high-frequency, periodic resource spikes that do not correlate with known application signatures.

## 4. Usage for Red Teaming
During authorized audits, Pulse-X can be used to test the effectiveness of Faraday cages and secure room protocols.