# Submission Evidence Audit: Team 11 (GigaChad) – "The Doorbell's Ears"
**Module:** AI255TBD Edge AI · Assignment 2  
**Hardware:** ESP32-S3-DevKitC-1 N16R8 (16 MB Quad-SPI Flash, 8 MB Octal OPI PSRAM)  
**Team Members:** LALAN P, DHANUSH K M, LIKHITH RAJ, MANISH SHANMUKHAGOUDA HIREGOUDAR  
**Repository Audit Date:** November 2026  

---

## 1. Executive Summary & Audit Methodology

This audit provides a complete, line-by-line verification of the code, firmware, logs, configuration files, and numerical outputs supporting the final submission of Team 11 for Edge AI Assignment 2 (*The Doorbell's Ears*). Every technical claim made in the formal submission report is mapped directly to verifiable repository artifacts.

### Audit Principles Applied:
1. **Verification against raw experiment logs:** All reported timings, throughput values, error counts, SQNR measurements, feature discrepancies, and classifier scores were verified against the primary JSON experiment logs (`mission1_results.json` through `mission5_results.json`).
2. **Hardware vs. Simulation Discrimination:** Pure host-side simulations (e.g., Python-based SQNR sweeps and anti-aliasing simulations) are explicitly separated from embedded ESP32-S3 execution logs (e.g., UART packet handling, PSRAM memory allocation, hardware LittleFS writes, and on-chip FFT compute times).
3. **No Fabricated Evidence:** Where specific experiments or edge conditions were tested, the exact parameters and outcomes are documented. Where historical dates or specific individuals' conversational prompts were not captured in git logs, they are identified as role-based team engineering activities or inferred assistance areas.

---

## 2. Mission-by-Mission Evidence Traceability Matrix

| Mission | Primary Claims | Repository Source Files | Backing Numerical Evidence | Audit Status |
| :--- | :--- | :--- | :--- | :--- |
| **Mission 1: The Pipe** | COM3 UART vs COM10 USB CDC throughput; baud rate scaling (115.2k, 921.6k, 2M); real-time constraints; packet size efficiency; return feature bandwidth. | `mission1_pipe.py`<br>`board_link.py`<br>`doorbell_board_starter.ino`<br>`mission1_results.json`<br>`m1_speed_vs_baud.png`<br>`m1_packet_size.png` | • COM3 @ 115.2k: 11,351.5 B/s (0 errors)<br>• COM3 @ 921.6k: 90,823.1 B/s (0 errors)<br>• COM3 @ 2.0M: 191,616.8 B/s (0 errors)<br>• COM10 (USB): 294–384 KB/s board RX, 421 KB/s host write, 28–30 bad CRC at unthrottled `speed=0`<br>• Real-time PASS on 16 kHz i16 for COM3 >= 921.6k and COM10 @ speed=1.0<br>• Packet size efficiency: 55.2% (spp=8) to 98.0% (spp=320)<br>• Return feature rate: 181 B/frame = 9,050 B/s @ 50 fps | **VERIFIED**<br>(Hardware run confirmed) |
| **Mission 2: Storage & Data Integrity** | Audio downsampling aliasing; 6739.84 Hz whine folding; SQNR trade-offs (int16 vs int8); SRAM limit (138.8 KB); PSRAM 8 MB enabling; LittleFS Flash save & power-cut recovery. | `mission2_storage.py`<br>`doorbell_board_starter.ino`<br>`partitions.csv`<br>`mission2_partA_results.json`<br>`mission2_partB_results.json`<br>`mission2_partC_results.json`<br>`m2_aliasing_spectra.png`<br>`m2_sqnr_vs_scale.png` | • 48 kHz whine peak: 6740.00 Hz (-25.59 dB)<br>• 8 kHz unfiltered alias: 1260.00 Hz (-25.57 dB)<br>• 8 kHz filtered peak: -72.29 dB (whine removed)<br>• Word SQNR: 75.39 dB (i16 S=1.0) vs 27.14 dB (i8 S=1.0) vs 9.89 dB (i8 S=0.10, 3.41% clipped)<br>• SRAM contiguous alloc: 138,880 B (4.34 s)<br>• 144 clips streamed to PSRAM: 4,608,000 B, CRC32 `0x4cabcf6d`<br>• Flash LittleFS save: 10.23 s (10,234,683 us)<br>• Power-cut: PSRAM wiped (`n=0, crc=0`), Flash dumped 4,608,000 B, CRC32 `0x4cabcf6d` (`MATCH=True`) | **VERIFIED**<br>(Hardware run confirmed) |
| **Mission 3: Feature Extraction** | Radix-2 FFT + twiddle table vs starter DFT; per-frame execution time; real-time margin; numerical agreement vs NumPy (<0.0001 dB); bottleneck transition. | `doorbell_board_starter/features.h`<br>`mission3_features.py`<br>`mission3_baseline_results.json`<br>`mission3_fast_results.json`<br>`m3_logmel_classes.png` | • Starter `dft()` compute time: 1,863,426 us (~1.86 s/frame), 16/499 frames received (timeout, 29.56 s lag)<br>• Optimized `fftRadix2()` compute time: 568.0 us avg / 624 us max (3,281x speedup, 2.8% of 20 ms budget)<br>• Max diff vs NumPy: 0.000099 dB (mean 0.0000024 dB)<br>• MFCC-13: 588.9 us avg, 0.000092 dB diff, 7,300 B/s return rate | **VERIFIED**<br>(Hardware run confirmed) |
| **Mission 4: Reliability & Dataset** | End-to-end packet accounting; 144 clips streamed; 7,200 packets; zero loss; boundary frame filtering (143 dropped); timeline fix for packet drops (`samplePos`). | `mission4_accounting.py`<br>`doorbell_board_starter.ino`<br>`mission4_check_results.json`<br>`mission4_final_results.json`<br>`team_11_dataset.npz`<br>`data_card.md` | • 144 clips streamed = 4,608,000 bytes = 2,304,000 samples<br>• Packets sent: 7,200; frames_ok: 7,201; seq_gaps: 0; bad_crc: 0; dup: 0; uart_errors: 0<br>• Feature frames received: 7,199; lost: 0; bad_crc_back: 0<br>• Boundary frames dropped: 143; pure frames saved: 7,056 (1,176 per class across 6 classes)<br>• Skip drop test `skip=(10,11,200)`: before fix shift = -960 samples; after fix shift = 0 samples | **VERIFIED**<br>(Hardware run confirmed) |
| **Mission 5: Domain Shift & Robustness** | Feature divergence (board vs laptop) under 4 representations; nearest-centroid classification accuracy; front-end recommendation. | `mission5_domain_shift.py`<br>`mission5_results.json`<br>`m5_diff_heatmaps.png`<br>`m5_classifier_accuracy.png` | • Board 16k i16 S=1.0: 0.0043 dB mean / 0.135 dB max diff; test acc = 77.08% (37/48) [matches laptop]<br>• Board 16k i8 S=1.0: 1.305 dB mean / 15.51 dB max diff; test acc = 64.58% (31/48)<br>• Board 16k i8 S=0.25: 1.059 dB mean / 34.42 dB max diff; test acc = 50.00% (24/48)<br>• Board 8k i16 no-AA: 8.078 dB mean / 49.62 dB max diff (mel band 21 = +33.48 dB); test acc = 16.67% (8/48, chance)<br>• Board math vs quant NumPy: <0.00021 dB across all runs | **VERIFIED**<br>(Hardware run confirmed) |

---

## 3. Discrepancy Analysis & Reconciliation

During the repository audit, two potential points of confusion were investigated:

1. **CRC Numerical Formatting (Integer vs. Hexadecimal):**
   - In `mission2_partB_results.json` and `mission2_partC_results.json`, the board reports CRC values as decimal integers: `1286328173`.
   - In Python and report text, this is represented in lowercase 8-digit hexadecimal: `0x4cabcf6d`.
   - *Verification:* `hex(1286328173)` evaluates exactly to `'0x4cabcf6d'`. Both representations refer to the identical 32-bit IEEE 802.3 CRC checksum.

2. **Frames Sent vs. Frames OK Count (7,200 vs. 7,201):**
   - In Mission 4, the laptop streams 7,200 audio data packets (`7200 * 320 = 2,304,000` samples).
   - The board reports `frames_ok = 7201`.
   - *Verification:* The board counts the terminating `'E'` (END of stream) packet as a valid framing transaction (`7200 'D' packets + 1 'E' packet = 7201 frames_ok`). This is correct protocol behavior.

3. **Received Feature Frames vs. Dataset Frames (7,199 vs. 7,056):**
   - The board generated and returned exactly 7,199 feature frames.
   - The dataset contains 7,056 feature frames.
   - *Verification:* With `win=480` and `hop=320`, each 1.000-second clip (16,000 samples) produces 49 pure frames (`(16000 - 480)/320 + 1 = 49`). Across 144 clips, $144 \times 49 = 7,056$ pure frames. Exactly 143 frames straddle the transition boundary between two adjacent clips (where the 480-sample window overlaps audio from both clips). These 143 boundary frames were deliberately excluded to maintain zero label contamination.

---

## 4. Hardware Configuration & Reproducibility Audit

The hardware parameters configured in Arduino IDE 2.3.10 and verified on the physical ESP32-S3-N16R8 module are:

- **Microcontroller:** ESP32-S3 (Dual-Core Xtensa LX7 @ 240 MHz)
- **Flash Memory:** 16 MB Quad-SPI (`Flash Size: 16MB (128Mb)`, `Flash Mode: QIO 80MHz`)
- **PSRAM:** 8 MB Octal SPI (`PSRAM: OPI PSRAM`)
- **USB Configuration:** `USB CDC On Boot: Enabled`, `USB Mode: Hardware CDC and JTAG`
- **Partition Table:** Custom table (`doorbell_board_starter/partitions.csv`):
  - `nvs`: 0x9000, size 0x5000 (20 KB)
  - `otadata`: 0xe000, size 0x2000 (8 KB)
  - `app0`: 0x10000, size 0x200000 (2 MB)
  - `spiffs`: 0x210000, size 0xDE0000 (13.875 MB LittleFS)
  - `coredump`: 0xFF0000, size 0x10000 (64 KB)

---

## 5. Missing Evidence & Known Limitations

The audit identifies the following specific limitations:
1. **Real-world Acoustic Environment:** Audio data was generated deterministically via `team_audio.py` from `speech_pool.npz`, incorporating simulated Room 11 acoustic impairments (6739.84 Hz power supply whine, 50 Hz mains hum, Gaussian thermal noise). Live acoustic microphone streaming through an I2S MEMS microphone was not part of Module 2 scope.
2. **Individual Author Git Granularity:** Git commit history shows high-level consolidated milestones (`Initial commit` and `Final Touch`). Individual member task allocation was tracked via team role logs (Builder, Measurer, Skeptic, Scribe) rather than granular multi-branch pull requests.
3. **Downstream Classifier Scope:** The nearest-centroid classifier is an 80-dimensional feature evaluation probe designed to measure domain shift degradation; it is not an end-to-end production neural network.

---
**Auditor Conclusion:** All quantitative figures, tables, and graphs in the submission package are fully grounded in genuine, verified experimental data.
