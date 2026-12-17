# THE DOORBELL'S EARS
## Edge AI – Module 2: Sensor Data Acquisition and On-Board Feature Extraction
### Complete Mission Records, Technical Analysis, and Team Submission

**Team 11 – GigaChad**  
**Institution:** AI255TBD Edge Artificial Intelligence Laboratory  
**Target Hardware:** ESP32-S3-DevKitC-1 N16R8 (Dual-Core Xtensa LX7 @ 240 MHz, 16 MB Flash, 8 MB OPI PSRAM)  
**Authors / Team Members:**
- LALAN P
- DHANUSH K M
- LIKHITH RAJ
- MANISH SHANMUKHAGOUDA HIREGOUDAR  

**Repository:** `Edge_ai_team_11_Assignment_2`  
**Date of Submission:** November 2026  

---

## Executive Summary

This submission report details the complete engineering design, implementation, and experimental validation of the audio data acquisition, embedded feature extraction pipeline, and data accounting framework for Team 11's smart doorbell system ("The Doorbell's Ears"). 

Operating under the constraints of an ESP32-S3 microcontroller, the project successfully establishes:
1. A calibrated, high-throughput serial communication pipe capable of sustained audio transport with up to 5.99× real-time margin without packet drop.
2. A non-volatile LittleFS storage architecture on 16 MB Flash memory with 8 MB Octal PSRAM volatile buffering, verified through power-cut resilience testing with 100% CRC32 bit fidelity across all 4,608,000 bytes (144 audio clips).
3. An optimized on-chip DSP feature extraction pipeline running an in-place radix-2 Cooley-Tukey FFT with precomputed twiddle factors and sparse Mel filterbank accumulation, achieving a **3,281× speedup** over naive DFT (568 µs vs 1.86 s per frame) and consuming only **2.8% of the real-time frame budget** while adhering within **0.000099 dB** of double-precision NumPy references.
4. An end-to-end accounting protocol across 7,200 audio packets and 7,199 returned feature frames with **zero packet loss, zero CRC corruptions, zero sequence gaps, and zero UART framing errors**, yielding a pure 7,056-frame labelled dataset (1,176 frames per class across 6 classes) after deterministic boundary-straddling filtering.
5. An empirical domain-shift investigation proving that while floating-point DSP execution introduces negligible numerical variance (<0.00021 dB), front-end quantization and anti-aliasing choices critically impact downstream classification—causing accuracy to collapse from **77.08%** (int16 16 kHz) to **16.67%** (unfiltered 8 kHz) due to folded power supply whine.

---

## Table of Contents

- [Executive Summary](#executive-summary)
- [SECTION A – Mission Records](#section-a--mission-records)
  - [Mission 1 – The Pipe: Host-to-Device Throughput & Transport Characterisation](#mission-1--the-pipe-host-to-device-throughput--transport-characterisation)
  - [Mission 2 – Storage, Quantisation and Data Integrity](#mission-2--storage-quantisation-and-data-integrity)
  - [Mission 3 – Feature Extraction on Embedded Microcontroller](#mission-3--feature-extraction-on-embedded-microcontroller)
  - [Mission 4 – Reliability, Accounting and Dataset Construction](#mission-4--reliability-accounting-and-dataset-construction)
  - [Mission 5 – Domain Shift and Feature Robustness](#mission-5--domain-shift-and-feature-robustness)
- [SECTION B – Commitment Memo](#section-b--commitment-memo)
- [SECTION C – Consolidated LLM Usage Log](#section-c--consolidated-llm-usage-log)
- [SECTION D – Team Reflection](#section-d--team-reflection)
  - [1. Technical Challenges](#1-technical-challenges)
  - [2. Problem-Solving Approach](#2-problem-solving-approach)
  - [3. Experimental Learning](#3-experimental-learning)
  - [4. Hardware versus Laptop Processing](#4-hardware-versus-laptop-processing)
  - [5. Reliability and Data Integrity](#5-reliability-and-data-integrity)
  - [6. Use of Large Language Models](#6-use-of-large-language-models)
  - [7. Team Collaboration & Engineering Workflow](#7-team-collaboration--engineering-workflow)
  - [8. Future Improvements](#8-future-improvements)

---

# SECTION A – Mission Records

---

## Mission 1 – The Pipe: Host-to-Device Throughput & Transport Characterisation

### 1. Aim
To quantitatively evaluate and benchmark the data transfer pipeline between the host workstation (Python) and the ESP32-S3-N16R8 across both physical USB-C interfaces (`COM3` external CH343 USB-to-UART bridge and `COM10` native USB-CDC Full-Speed interface); to measure the throughput impact of varying baud rates (`115,200`, `921,600`, and `2,000,000` baud), audio data formats (`float32`, `int16`, `int8`), and transport packet lengths (`samples_per_packet` from 8 to 1,024); and to establish the real-time operational boundaries and return feature bandwidth of the edge platform.

### 2. Background
In an edge AI audio system where sensor sampling or streaming occurs off-chip or across subsystem boundaries, the communication link often constitutes the primary latency and reliability bottleneck. Audio streaming bandwidth is governed by:

$$\text{Bandwidth}_{\text{audio}} = f_s \times \text{bytes per sample}$$

For standard 16,000 Hz acoustic capture, raw payload rates equal:
- `float32`: $16000 \times 4 = 64,000\text{ bytes/s}$ ($512\text{ kbps}$)
- `int16`: $16000 \times 2 = 32,000\text{ bytes/s}$ ($256\text{ kbps}$)
- `int8`: $16000 \times 1 = 16,000\text{ bytes/s}$ ($128\text{ kbps}$)

Standard asynchronous UART serial frames encode each 8-bit data byte into a 10-bit physical transmission frame (1 start bit, 8 data bits, 0 parity bits, 1 stop bit: 8N1). Consequently, the physical byte rate ceiling of an 8N1 UART link is:

$$\text{Throughput}_{\text{UART, theoretical}} = \frac{\text{Baud Rate}}{10}\text{ bytes/second}$$

Furthermore, robust packetized communication requires framing overhead. The custom wire protocol implemented between `board_link.py` and `doorbell_board_starter.ino` encapsulates raw audio buffers inside structured packets containing a 2-byte magic delimiter (`0xA5 0x5A`), a 1-byte packet type identifier, a 4-byte little-endian sequence number (`uint32_t`), a 2-byte payload length field (`uint16_t`), and a 4-byte CRC32 trailer (IEEE 802.3). This introduces a fixed 13-byte framing overhead per packet:

$$\text{Efficiency}_{\text{wire}} = \frac{L_{\text{payload}}}{L_{\text{payload}} + 13}$$

The ESP32-S3-DevKitC-1 provides two distinct USB ports:
1. **`COM` Port (`COM3`):** Connected via a dedicated WCH CH343 USB-to-UART bridge controller to the ESP32-S3's hardware UART0 pins (GPIO43/U0TXD, GPIO44/U0RXD). Data transmission is strictly governed by UART bit clocks.
2. **`USB` Port (`COM10`):** Connected directly to the ESP32-S3 on-chip USB Serial/JTAG / USB-OTG peripheral operating at USB 2.0 Full-Speed (12 Mbps physical signaling rate) via internal endpoints.

### 3. Prediction
1. **UART Rate Limits:** At `115,200` baud, maximum wire throughput is $115,200 / 10 = 11,520\text{ B/s}$. Because real-time streaming of 16 kHz audio requires at least 16,000 B/s (for `int8`), 32,000 B/s (for `int16`), and 64,000 B/s (for `float32`), `115,200` baud will catastrophically fail real-time transmission for all 16 kHz formats, succeeding only for 8 kHz `int8` (8,000 B/s).
2. **High-Speed UART:** At `921,600` baud (ceiling $92,160\text{ B/s}$) and `2,000,000` baud (ceiling $200,000\text{ B/s}$), theoretical bandwidth exceeds the 64,000 B/s required for 16 kHz `float32`, ensuring real-time success across all formats.
3. **Native USB CDC Characteristics:** `COM10` will operate independently of the host-configured baud rate parameter, achieving speeds dictated by USB endpoint packetization and host OS scheduler latency rather than baud dividers. However, unthrottled burst transfers (`speed=0`) risk overflowing the ESP32-S3 internal FIFO if the firmware loop cannot drain USB endpoints as rapidly as the host OS writes to the bus.
4. **Packet Size Impact:** Small packet payloads (e.g., $N=8$ samples = 16 bytes for `int16`) will incur severe throughput penalties due to 13 bytes of overhead per 16 bytes of data (wire efficiency $\approx 55.2\%$), whereas $N \ge 320$ samples (640 bytes) will achieve $>98.0\%$ efficiency.
5. **Return Feature Bandwidth:** For 40 Log-Mel feature bands computed at $f_s = 16,000\text{ Hz}$, window length $W=480$ samples (30 ms), and hop length $H=320$ samples (20 ms), the board produces 50 frames per second. Each `'F'` frame comprises 13 bytes wire framing, 8 bytes metadata (`first_sample` and `compute_us`), and $40 \times 4 = 160\text{ bytes}$ of float32 features (total 181 bytes/frame). Continuous feature transmission will demand $181 \times 50 = 9,050\text{ bytes/s}$.

### 4. Method
The experimental script `mission1_pipe.py` was executed against an ESP32-S3 running `doorbell_board_starter.ino` (`feat=False`, `store="none"`):
1. **Maximum Link Saturation Test (`speed=0`):** Streamed 3.00 seconds of 16 kHz `int16` audio (96,000 bytes, 48,000 samples) across both ports (`COM3` and `COM10`) at nominal baud settings of `115,200`, `921,600`, and `2,000,000`. Recorded host write duration, microcontroller execution duration (`board_ms`), effective byte rates, and link errors (`bad_crc`, `seq_gaps`, `uart_errors`).
2. **Real-Time Streaming Feasibility Grid (`speed=1.0`):** Streamed 2.00-second synthetic audio clips at nominal 1.0× playback speed across five format/rate configurations: 16 kHz `float32` (128 KB), 16 kHz `int16` (64 KB), 16 kHz `int8` (32 KB), 8 kHz `int16` (32 KB), and 8 kHz `int8` (16 KB) on `COM3` (`115,200`, `921,600`, `2,000,000` baud) and `COM10`. A test was marked PASS if transfer duration matched audio duration ($\approx 2.00\text{ s}$) with zero dropped frames.
3. **Packet Granularity Sweep:** Streamed 2.00 seconds of 16 kHz `int16` audio (64,000 bytes) at `speed=0` with `samples_per_packet` set to 8, 64, 320, and 1,024 samples, recording effective payload throughput and framing overhead.
4. **Protocol Wire Implementation:**
```cpp
// Wire packet framing structure in doorbell_board_starter.ino
static void sendFrame(Stream &s, char type, uint32_t seq, const uint8_t *payload, uint16_t len) {
  uint8_t hdr[9] = {0xB5, 0x5B, (uint8_t)type};
  memcpy(hdr + 3, &seq, 4); 
  memcpy(hdr + 7, &len, 2);
  uint32_t c = crcRaw(0xFFFFFFFFu, hdr + 2, 7); 
  c = ~crcRaw(c, payload, len);
  s.write(hdr, 9); 
  if (len) s.write(payload, len); 
  s.write((uint8_t *)&c, 4);
}
```

### 5. Observations

#### Table 1.1: Maximum Link Saturation (`speed=0`, 96,000 Bytes Payload)
| Interface | Port Type | Nominal Baud | Host Write Speed (B/s) | Board Measured Speed (B/s) | Transfer Time (ms) | `bad_crc` | `seq_gaps` | `uart_errors` | Termination Reason |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `COM3` | CH343 UART | 115,200 | 11,341.5 | 11,351.5 | 8,457 | 0 | 0 | 0 | `end` |
| `COM3` | CH343 UART | 921,600 | 90,698.9 | 90,823.1 | 1,057 | 0 | 0 | 0 | `end` |
| `COM3` | CH343 UART | 2,000,000 | 191,172.1 | 191,616.8 | 501 | 0 | 0 | 0 | `end` |
| `COM10` | Native USB CDC | 115,200 | 421,130.9 | 294,478.5 | 326 | 29 | 81 | 0 | `end` |
| `COM10` | Native USB CDC | 921,600 | 422,924.4 | 295,384.6 | 325 | 30 | 82 | 0 | `end` |
| `COM10` | Native USB CDC | 2,000,000 | 418,524.2 | 384,000.0 | 250 | 28 | 0 | 0 | `timeout` |

#### Table 1.2: Real-Time Audio Streaming Feasibility Grid (`speed=1.0`, 2.0 s Audio Clips)
| Audio Configuration | Required Bandwidth | `COM3` (115,200 Baud) | `COM3` (921,600 Baud) | `COM3` (2,000,000 Baud) | `COM10` (Native USB CDC) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **16 kHz `float32`** | 64,000 B/s | **FAIL** (11.19 s, 11,463 B/s) | **PASS** (2.01 s, 64,032 B/s) | **PASS** (2.01 s, 64,032 B/s) | **PASS** (2.00 s, 64,000 B/s) |
| **16 kHz `int16`** | 32,000 B/s | **FAIL** (5.66 s, 11,358 B/s) | **PASS** (2.01 s, 32,016 B/s) | **PASS** (2.00 s, 32,000 B/s) | **PASS** (2.00 s, 32,000 B/s) |
| **16 kHz `int8`** | 16,000 B/s | **FAIL** (2.90 s, 11,154 B/s) | **PASS** (2.00 s, 16,000 B/s) | **PASS** (2.00 s, 16,000 B/s) | **PASS** (2.00 s, 16,000 B/s) |
| **8 kHz `int16`** | 16,000 B/s | **FAIL** (2.90 s, 11,154 B/s) | **PASS** (2.00 s, 16,000 B/s) | **PASS** (2.00 s, 16,000 B/s) | **PASS** (2.00 s, 16,000 B/s) |
| **8 kHz `int8`** | 8,000 B/s | **PASS** (2.01 s, 8,052 B/s) | **PASS** (2.00 s, 8,000 B/s) | **PASS** (2.00 s, 8,000 B/s) | **PASS** (2.00 s, 8,000 B/s) |

*Note: In all PASS test cases, link reliability was 100% (`bad_crc = 0`, `seq_gaps = 0`, `uart_errors = 0`).*

#### Table 1.3: Transport Granularity & Wire Efficiency Sweep (16 kHz `int16`, 64,000 B Payload)
| `samples_per_packet` | Payload Bytes | Framing Overhead | Wire Efficiency | `COM3` @ 921,600 Baud Board Speed | `COM10` (USB CDC) Board Speed | Link Anomalies |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **8** | 16 B | 13 B | **55.17%** | 51,077.4 B/s | 75,829.4 B/s | Zero errors |
| **64** | 128 B | 13 B | **90.78%** | 84,099.9 B/s | 200,000.0 B/s | Zero errors |
| **320** | 640 B | 13 B | **98.01%** | 90,780.1 B/s | 250,000.0 B/s | Zero errors on `COM3`; USB overflow at `speed=0` |
| **1024** | 2048 B | 13 B | **99.37%** | 92,086.3 B/s | 324,873.1 B/s | Zero errors on `COM3`; USB timeout at `speed=0` |

### 6. Analysis
1. **Nominal Baud Rate vs. Effective Application Throughput:** On `COM3`, the measured application data rates track theoretical UART capacity with remarkable fidelity:
   - At 115,200 baud, theoretical capacity is $11,520\text{ B/s}$; measured payload rate was $11,351.5\text{ B/s}$ ($98.54\%$ of link capacity).
   - At 921,600 baud, theoretical capacity is $92,160\text{ B/s}$; measured payload rate was $90,823.1\text{ B/s}$ ($98.55\%$ of link capacity).
   - At 2,000,000 baud, theoretical capacity is $200,000\text{ B/s}$; measured payload rate was $191,616.8\text{ B/s}$ ($95.81\%$ of link capacity).
   The missing 1.45% to 4.19% corresponds exactly to the 13-byte wire framing overhead per 640-byte audio packet ($13/653 \approx 1.99\%$) plus inter-byte USB-to-UART bridge scheduling jitter.
2. **UART Bridge vs. Native USB CDC Buffer Dynamics:** A profound behavioral dichotomy exists between `COM3` and `COM10`. `COM3` is physically rate-limited by the CH343 UART hardware transceiver; data flows synchronously at the baud divider rate, preventing host-side buffer overrun. In contrast, `COM10` operates over USB 2.0 Full-Speed endpoints. When Python calls `ser.write()`, the operating system quickly absorbs the payload into Windows USB kernel buffers at over 420 KB/s. However, because the ESP32-S3 microcontroller firmware runs packet validation and CRC32 checks synchronously on Core 1, unpaced burst transmissions (`speed=0`) overwhelm the hardware USB endpoint FIFO, corrupting incoming packets (28–30 bad CRC events) and dropping segments (81–82 sequence gaps). Under real-time pacing (`speed=1.0`), however, `COM10` performs flawlessly with zero packet loss.
3. **Packet Size Trade-Offs:** The packet size sweep illustrates the classic communications trade-off between framing overhead and transmission latency. At `samples_per_packet = 8` (16 bytes audio = 0.5 ms), framing overhead consumes $44.83\%$ of total bus bandwidth, throttling `COM3` throughput to $51,077\text{ B/s}$. Increasing packet size to 320 samples (20 ms hop window) elevates wire efficiency to $98.01\%$, unlocking $90,780\text{ B/s}$ throughput on `COM3` while aligning packet boundaries directly with feature extraction hops.

### 7. What We Learnt
- **Baud Rate Mechanics:** UART baud rates strictly govern physical byte pacing through clock dividers; setting a baud rate on a native USB CDC port is functionally irrelevant to transmission clocking but changes driver buffer behavior.
- **Buffer Flow Control:** Pure software streams over native USB require host-side pacing or explicit RTS/CTS flow control to prevent receiver buffer exhaustion.
- **Operational Recommendation:** `COM3` at `921,600` baud provides the optimal, rock-solid communication pipe for this project, delivering $90,823\text{ B/s}$ (a **2.84× real-time safety margin** over the 32,000 B/s required for 16 kHz `int16` audio) with zero dropped packets and deterministic hardware flow.

### 8. LLM Log
- **Pre-Mission Inquiry:** The team prompted an LLM to estimate maximum achievable byte rates over ESP32-S3 USB connections. The LLM posited that native USB CDC achieves 400–800 KB/s while the UART bridge is capped by baud/10.
- **Experimental Verification:** On hardware, `COM3` strictly followed the baud/10 ceiling ($11.35\text{ KB/s}$, $90.82\text{ KB/s}$, and $191.62\text{ KB/s}$). `COM10` achieved host write speeds of $421\text{ KB/s}$, but hardware validation revealed that unthrottled bursts (`speed=0`) resulted in packet loss (28–30 CRC errors), disproving the assumption that native USB CDC is unconditionally superior.
- **PowerShell Tooling Resolution:** An LLM was consulted when PowerShell threw a syntax error executing `python board_link.py --port <COM_PORT> info`. The LLM identified `<` as PowerShell's file redirection operator, directing the team to pass literal port strings (`COM3`, `COM10`).

---

## Mission 2 – Storage, Quantisation and Data Integrity

### 1. Aim
To establish the digital representation and sampling strategy for doorbell audio; to quantify anti-aliasing filter suppression and signal-to-quantisation-noise ratio (SQNR) across bit depths (`int16` vs `int8`) and scale factors ($S$); to benchmark internal SRAM versus external OPI PSRAM volatile capacity; to implement a persistent LittleFS flash storage mechanism (`cmdSave()`); and to verify through physical power disconnection that all 144 audio clips survive a complete power outage with zero data corruption.

### 2. Background
Microcontroller audio systems face acute memory and precision trade-offs. The Nyquist-Shannon sampling theorem dictates that to avoid aliasing distortion, an analog signal must be low-pass filtered prior to sampling such that all spectral energy above the Nyquist frequency ($f_N = f_s / 2$) is eliminated:

$$f_{\text{alias}} = |f - k \cdot f_s|$$

If high-frequency acoustic noise (such as switching power supply whine) enters the ADC unfiltered, it folds back into the voice band, irreparably corrupting formant frequencies.

When quantizing real-valued audio samples $x \in [-1.0, 1.0]$ into signed $b$-bit integers with full-scale scaling parameter $S$, the mathematical transformation is:

$$q = \text{clip}\left(\text{round}\left(\frac{x}{S} \cdot (2^{b-1}-1)\right), -2^{b-1}, 2^{b-1}-1\right)$$

$$\hat{x} = q \cdot \frac{S}{2^{b-1}-1}$$

The Signal-to-Quantisation-Noise Ratio (SQNR) in decibels is defined as:

$$\text{SQNR}_{\text{dB}} = 10 \log_{10}\left(\frac{\sum x^2}{\sum (x - \hat{x})^2}\right)$$

On the ESP32-S3-N16R8:
- **Internal SRAM:** Approximately 512 KB physically exists, but after reserving memory for the FreeRTOS kernel, WiFi/BT stacks, and framework heaps, only ~240 KB heap remains, with largest contiguous blocks severely constrained by heap fragmentation.
- **External PSRAM:** 8 MB Octal-SPI (OPI) PSRAM connected over high-speed buses.
- **NOR Flash:** 16 MB Quad-SPI Flash memory partitioned into application boot regions and a persistent LittleFS file system.

Distinction of Core Operations:
- **`SAVE`:** Microcontroller firmware routine copying volatile in-memory buffers (RAM/PSRAM) to flash storage via LittleFS (`/rec.bin`).
- **`DUMP`:** Protocol diagnostic command reading binary data from specified board storage (SRAM, PSRAM, Flash) and streaming it back to the host workstation.
- **`CRC`:** Embedded validation command executing an on-chip CRC32 checksum over the stored memory buffer, verifying bit-level integrity in milliseconds without transferring multi-megabyte payloads across the serial pipe.

### 3. Prediction
1. **Spectral Aliasing:** Team 11's synthetic room signature includes an acoustic switching regulator whine at $6739.84\text{ Hz}$. When downsampled to $8,000\text{ Hz}$ without anti-aliasing, the whine will fold across the 4 kHz Nyquist boundary to $|8000 - 6739.84| = \mathbf{1260.16\text{ Hz}}$ with zero attenuation. Pre-sampling low-pass filtering (`antialias=True`) will suppress this tone to the noise floor ($<-70\text{ dB}$).
2. **Quantisation SQNR:** Signed 16-bit quantisation ($b=16$, $S=1.0$) will yield theoretical SQNR $>70\text{ dB}$ with $0.00\%$ peak clipping. In contrast, 8-bit quantisation ($b=8$, $S=1.0$) will degrade SQNR by approximately $6\text{ dB/bit} \times 8 = 48\text{ dB}$, landing near $\sim 27\text{ dB}$. Scaling $S$ down to $0.10$ will reduce quantisation noise on quiet signals but will severely clip spoken word peaks exceeding $S$, destroying speech intelligibility.
3. **Storage Capacity:** Streaming all 144 audio clips (1.000 s each at 16 kHz `int16`) requires:

$$\text{Storage}_{\text{total}} = 144 \times 16,000 \times 2 = \mathbf{4,608,000\text{ bytes}} \approx 4.395\text{ MB}$$

Internal SRAM will hold less than 5 seconds of audio ($<160\text{ KB}$). PSRAM will hold the full 4.608 MB but will fail initialization until explicitly enabled as `OPI PSRAM` in board tools. Flash storage will require expanding the partition table beyond standard 1.5 MB SPIFFS defaults to accommodate a 13.87 MB LittleFS partition.

### 4. Method
1. **Aliasing Simulation & FFT Analysis:** Evaluated Team 11 silence clip 120 at 48 kHz original sampling rate, 8 kHz without anti-aliasing (`antialias=False`), and 8 kHz with 8th-order Chebyshev anti-aliasing (`antialias=True`). Extracted spectral peaks using 2048-point FFT.
2. **SQNR Parameter Sweep:** Tested word clip 0 (`"on"`, peak amplitude 0.3762) and silence clip 120 (peak amplitude 0.0773) across `int16` ($S=1.0$) and `int8` ($S \in \{1.00, 0.50, 0.25, 0.15, 0.10, 0.05\}$). Computed percentage of clipped samples and SQNR (dB).
3. **Volatile Memory Sizing Probe:** Allocated increasing buffer sizes in internal SRAM (`MALLOC_CAP_INTERNAL`) and PSRAM (`MALLOC_CAP_SPIRAM`) to locate contiguous allocation thresholds.
4. **Firmware Partitioning and LittleFS Persistence:** Authoring `partitions.csv` with a 13.875 MB `spiffs` partition subtype (`0xDE0000` bytes). Implemented `cmdSave()`, `cmdDump()`, and `cmdCrc()` inside `doorbell_board_starter.ino`:
```cpp
// LittleFS Flash Persistence implementation in doorbell_board_starter.ino
static void cmdSave(Stream &s) {
  if (!fsOk) { s.printf("ERR no filesystem\n"); return; }
  if (!storeBuf || storeLen == 0) { s.printf("ERR nothing stored\n"); return; }
  if (LittleFS.exists(REC_PATH)) LittleFS.remove(REC_PATH);
  File f = LittleFS.open(REC_PATH, "w");
  if (!f) { s.printf("ERR open failed\n"); return; }
  uint32_t t0 = micros();
  size_t off = 0;
  while (off < storeLen) {
    size_t chunk = storeLen - off;
    if (chunk > 4096) chunk = 4096;
    size_t w = f.write(storeBuf + off, chunk);
    if (w == 0) {
      f.close(); LittleFS.remove(REC_PATH);
      s.printf("ERR flash full (wrote=%u/%u)\n", (unsigned)off, (unsigned)storeLen);
      return;
    }
    off += w;
    delay(0);
  }
  f.close();
  uint32_t us = micros() - t0;
  uint32_t c = crc32(storeBuf, storeLen);
  s.printf("OK SAVE n=%u us=%u crc=%08x\n", (unsigned)storeLen, (unsigned)us, (unsigned)c);
}
```
5. **Power-Cut Verification:** Streamed 4,608,000 bytes into PSRAM, executed `SAVE`, physically disconnected both USB cables for 3.0 seconds, reconnected, queried `crc("psram")`, `crc("flash")`, and executed `dump("flash")` to verify end-to-end byte equivalence against the host golden file.

### 5. Observations

#### Table 2.1: Spectral Aliasing Measurements (Clip 120, `_silence`)
| Acquisition Mode | Effective Sampling Rate | Dominant Noise Peak Frequency | Spectral Magnitude | Physical Origin |
| :--- | :---: | :---: | :---: | :--- |
| **Native Baseband** | 48,000 Hz | **6,740.00 Hz** | -25.59 dB | Switching regulator acoustic whine |
| **Decimated Unfiltered** | 8,000 Hz (`antialias=False`) | **1,260.00 Hz** | -25.57 dB | Folded alias: $\|8000 - 6740\| = 1260\text{ Hz}$ |
| **Decimated Anti-Aliased** | 8,000 Hz (`antialias=True`) | 2,437.00 Hz | **-72.29 dB** | Suppressed to broadband noise floor |

#### Table 2.2: Signal-to-Quantisation-Noise Ratio (SQNR) and Clipping Behavior
| Representation Format | Scale Factor ($S$) | Word Clip SQNR (dB) | Word Clipped Samples (%) | Silence Clip SQNR (dB) | Silence Clipped Samples (%) | Intelligibility / Audio Status |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **`int16`** | **1.00** | **75.39 dB** | **0.00%** | **72.85 dB** | **0.00%** | **Pristine reference fidelity** |
| `int8` | 1.00 | 27.14 dB | 0.00% | 24.56 dB | 0.00% | Elevated broadband noise floor |
| `int8` | 0.50 | 33.13 dB | 0.00% | 30.61 dB | 0.00% | Moderate noise; 0% clipping |
| `int8` | 0.25 | 24.17 dB | 0.42% | 36.72 dB | 0.00% | Onset of peak speech clipping |
| `int8` | 0.15 | 13.76 dB | 1.66% | 41.13 dB | 0.00% | Audibly distorted speech formants |
| `int8` | 0.10 | 9.89 dB | 3.41% | **44.61 dB** | 0.00% | Heavy speech clipping distortion |
| `int8` | 0.05 | 6.23 dB | 26.54% | 19.41 dB | 21.80% | Catastrophic speech destruction |

#### Table 2.3: Hardware Memory Capacities & Persistence Audit
| Memory Domain | Hardware Medium | Reported Total Size | Free Contiguous Capacity | Max 16 kHz `int16` Duration | Power-Cut Persistence |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **Internal SRAM** | On-chip SRAM | 512 KB physical | 138,880 B (135.6 KB) | 4.34 seconds | **NO** (Volatile) |
| **External PSRAM** | Octal SPI PSRAM | 8,388,608 B (8 MB) | 8,257,524 B (7.87 MB) | 258.05 seconds | **NO** (Volatile) |
| **LittleFS Flash** | NOR Quad-SPI Flash | 14,548,992 B (13.87 MB) | 9,920,512 B (9.46 MB free) | 454.65 seconds | **YES** (Non-Volatile) |

#### Physical Power-Cut Readback Verification:
- **Pre-Disconnection Flash Save:** 4,608,000 bytes written to LittleFS in 10,234,683 µs (**10.23 seconds**, write rate $\approx 450.2\text{ KB/s}$). Generated CRC32: `0x4cabcf6d` (decimal `1286328173`).
- **Post-Power-Cut PSRAM CRC:** Queried `crc("psram")` $\rightarrow$ returned $n=0$, $\text{CRC} = \text{0x00000000}$ (PSRAM buffer completely wiped as expected).
- **Post-Power-Cut Flash CRC:** Queried `crc("flash")` $\rightarrow$ returned $n=4,608,000$, $\text{CRC} = \mathbf{\text{0x4cabcf6d}}$ (exact match).
- **Post-Power-Cut Flash Dump:** Retrieved full 4,608,000 bytes via `dump("flash")`; computed host SHA-256 and CRC32: `0x4cabcf6d` $\rightarrow$ **`MATCH = True`**.

### 6. Analysis
1. **Criticality of Pre-Sampling Filtering:** The aliasing data proves why anti-aliasing cannot be deferred to software post-processing. When the 6,740 Hz regulator tone folds down to 1,260 Hz under 8 kHz sampling, it lands squarely inside the primary human vowel formant range (300–3,000 Hz). Once aliased into baseband samples, no digital filter can distinguish the synthetic noise tone from natural speech formants without carving deep notches out of the acoustic spectrum.
2. **The Int8 Quantisation Dilemma:** Analysis of the SQNR sweep illuminates an inescapable trade-off in fixed-point representation. With $S=1.0$, `int8` avoids clipping but incurs a high quantisation floor ($27.14\text{ dB}$ word SQNR). If $S$ is lowered to $0.10$ to expand quiet background resolution (improving silence SQNR to $44.61\text{ dB}$), speech peaks clip aggressively ($3.41\%$ of samples clipped), collapsing word SQNR to $9.89\text{ dB}$. In contrast, `int16` ($S=1.0$) provides $75.39\text{ dB}$ SQNR across word clips and $72.85\text{ dB}$ across silence with $0.00\%$ clipping, entirely bypassing the need for signal-dependent adaptive gain tuning.
3. **Partition Scheme Architecture:** The default ESP32-S3 Arduino partition table (`default.csv`) assigns only 1.5 MB to SPIFFS, which is fundamentally incapable of holding 4.608 MB of audio. Attempts to select Espressif's built-in `ESP SR 16M` partition scheme caused `esptool` upload failures because that preset expects a specialized `srmodels.bin` partition. Authoring a custom `partitions.csv` dedicated 13.87 MB (`0xDE0000` bytes) to LittleFS, leaving 9.46 MB of headroom after storing the entire 144-clip dataset.

### 7. What We Learnt
- **Irreversibility of Aliasing:** Anti-aliasing must occur prior to sampling or downsampling; once folded, aliased spectral energy corrupts speech irrevocably.
- **Dynamic Range Margins:** `int16` at $S=1.0$ guarantees robust head-room for both loud spoken words and quiet background silence without parameter tuning.
- **Storage Tiering:** The ESP32-S3 memory architecture cleanly segments into volatile high-speed scratchpad (PSRAM, 8 MB) and persistent non-volatile archive (LittleFS Flash, 16 MB), surviving complete power failure.

### 8. LLM Log
- **PSRAM Initialisation Diagnostics:** Initial attempts to run `store="psram"` failed with microcontroller error `ERR no psram`. The team queried an LLM regarding ESP32-S3-N16R8 memory architectures. The LLM pointed out that Arduino IDE defaults to internal RAM only; external Octal PSRAM requires explicitly selecting `PSRAM: OPI PSRAM` and `Flash Size: 16MB (128Mb)`.
- **Custom Partition Generation:** When `ESP SR 16M` failed flash upload, an LLM assisted in authoring a valid custom CSV partition table mapping offsets (`0x10000` for app0, `0x210000` for spiffs), verified using Espressif's `gen_esp32part.py` utility.

---

## Mission 3 – Feature Extraction on Embedded Microcontroller

### 1. Aim
To construct and validate the Section 5 Log-Mel feature extraction pipeline in Python and embedded C++; to evaluate the computational latency of the starter `features.h` implementation on ESP32-S3 hardware; to optimize the on-board DSP engine using an iterative radix-2 Fast Fourier Transform with precomputed twiddle factors and sparse Mel filter accumulation; to verify that embedded float32 features match double-precision NumPy references within a rigorous **0.05 dB** tolerance; and to evaluate 13-coefficient MFCC performance.

### 2. Background
Acoustic keyword spotting algorithms typically do not operate on raw time-domain waveforms. Instead, they ingest spectro-temporal representations that compress acoustic energy into psychoacoustically motivated frequency bins:
1. **Windowing:** Frame extraction of length $W=480$ samples (30 ms at 16 kHz) with hop $H=320$ samples (20 ms), multiplied by a symmetric Hann window:

$$w[n] = 0.5 - 0.5 \cos\left(\frac{2\pi n}{W - 1}\right), \quad 0 \le n < W$$

2. **Discrete Fourier Transform (DFT):** Zero-padding $w[n]x[n]$ to $N_{\text{fft}} = 512$ points, computing:

$$X[k] = \sum_{n=0}^{N_{\text{fft}}-1} x_{\text{padded}}[n] e^{-j 2\pi k n / N_{\text{fft}}}$$

Textbook evaluation of the DFT requires $O(N^2)$ complex multiplications and trigonometric evaluations. For $N_{\text{fft}}=512$ and $k \in [0, 256]$, naive computation performs $257 \times 480 = 123,360$ iterations per frame, evaluating `cosf()` and `sinf()` **246,720 times per frame**.
3. **Power Spectrum:**

$$P[k] = \frac{|X[k]|^2}{N_{\text{fft}}}, \quad k = 0, \dots, \frac{N_{\text{fft}}}{2}$$

4. **Mel Filterbank:** Application of $M=40$ triangular overlapping filters spaced linearly on the HTK Mel scale from $f_{\text{low}} = 20\text{ Hz}$ to $f_{\text{high}} = f_s / 2 = 8,000\text{ Hz}$:

$$m = 2595 \log_{10}\left(1 + \frac{f}{700}\right)$$

5. **Logarithmic Compression:**

$$S[m] = 10 \log_{10}\left(\max\left(\sum_{k} P[k] H_m[k], \, 10^{-10}\right)\right)$$

6. **MFCC (Optional):** Orthonormal Discrete Cosine Transform (DCT-II):

$$C[q] = \sum_{m=0}^{M-1} S[m] \cos\left(\frac{\pi q (2m + 1)}{2M}\right) \times \begin{cases} \sqrt{\frac{1}{M}} & q=0 \\ \sqrt{\frac{2}{M}} & q > 0 \end{cases}$$

Real-Time Budget: With hop $H=320$ samples at 16 kHz, a new frame arrives every **20,000 µs (20.0 ms)**. For deterministic real-time operation, feature computation per frame must satisfy:

$$\text{compute\_us} \ll 20,000\text{ \mu s}$$

### 3. Prediction
1. **Starter Code Failure:** The naive $O(N^2)$ DFT in starter `features.h` will exceed the 20,000 µs frame deadline by more than an order of magnitude on a 240 MHz Xtensa core, causing catastrophic frame loss and buffer queue saturation regardless of whether communication occurs over `COM3` or `COM10`.
2. **FFT Optimization Gains:** Replacing the naive DFT with an in-place radix-2 Cooley-Tukey algorithm ($O(N \log_2 N)$) with precomputed twiddle factors and bit-reversal indexing will slash per-frame execution time below 1,000 µs (<5% of budget), converting the feature pipeline into a zero-loss real-time system.
3. **Numerical Accuracy:** Because the ESP32-S3 incorporates a single-precision IEEE 754 hardware Floating Point Unit (FPU), on-chip float32 FFT calculations will match host-side NumPy 64-bit float calculations within a maximum absolute difference of $<0.001\text{ dB}$, easily satisfying the 0.05 dB specification.
4. **MFCC Pipeline Performance:** Computing 13 MFCCs at 25 ms window / 10 ms hop (100 fps) will double temporal resolution while decreasing return feature bandwidth from 9,050 B/s to 7,300 B/s.

### 4. Method
1. **Host-Side Golden Model:** Implemented `features_numpy()` inside `mission3_features.py` adhering strictly to the Section 5 specification. Generated 40-band Log-Mel representations across all 6 audio classes (`m3_logmel_classes.png`).
2. **Starter Baseline Benchmark:** Uploaded starter `doorbell_board_starter.ino` containing unoptimized `dft()`. Streamed 10.0 seconds of audio (499 expected feature frames) at `speed=1.0` over `COM3` and `COM10`. Measured `compute_us`, frames received, lost frames, and transport lag (`lag_s`).
3. **Firmware DSP Optimization:** Rewrote `doorbell_board_starter/features.h`:
   - Precomputed bit-reversal permutation tables `bitrev[i]` and radix-2 twiddle tables `twCos[k]`, `twSin[k]` in `begin()`.
   - Implemented in-place iterative `fftRadix2()` eliminating all runtime trigonometric evaluations.
   - Replaced dense Mel matrix multiplications with sparse bin bounds `[melLo[m], melHi[m])`, avoiding multiplications on zero-valued filter weights.
```cpp
// Optimized Radix-2 Cooley-Tukey FFT in features.h
void fftRadix2() {
  const int N = c.nfft;
  for (int len = 2; len <= N; len <<= 1) {
    const int half = len >> 1;
    const int step = N / len;
    for (int i = 0; i < N; i += len) {
      for (int j = 0; j < half; j++) {
        const int tw = j * step;
        const float wr = twCos[tw];
        const float wi = twSin[tw];
        const int p = i + j;
        const int q = p + half;
        const float tr = wr * re[q] - wi * im[q];
        const float ti = wr * im[q] + wi * re[q];
        const float ur = re[p];
        const float ui = im[p];
        re[p] = ur + tr;
        im[p] = ui + ti;
        re[q] = ur - tr;
        im[q] = ui - ti;
      }
    }
  }
}
```
4. **Verification & Speed Sweep:** Streamed 10 s audio clips across speeds `speed = 1, 2, 4, 8, 0` with features disabled (`feat=0`) versus enabled (`feat=1`), recording compute times and frame delivery latencies. Tested 13-coefficient MFCC configuration.

### 5. Observations

#### Table 3.1: Feature Extraction Execution Benchmarks (10.0 s Stream, 499 Expected Frames)
| Firmware Implementation | Communication Interface | Frames Received / Expected | Average Compute Time ($\mu$s) | Max Compute Time ($\mu$s) | Real-Time CPU Load | Max Lag ($s$) | Max Absolute Error vs. NumPy |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Starter `features.h` (`dft()`)** | `COM10` (Native USB) | 16 / 499 | 1,863,426 $\mu$s | 1,911,865 $\mu$s | 9,317.1% (93.2× over) | 29.56 s | 0.000927 dB |
| **Starter `features.h` (`dft()`)** | `COM3` (CH343 UART) | 16 / 499 | 1,860,076 $\mu$s | 1,873,973 $\mu$s | 9,300.4% (93.0× over) | 29.51 s | 0.000927 dB |
| **Optimized Radix-2 FFT** | `COM10` (Native USB) | **499 / 499** | **568.0 $\mu$s** | 621 $\mu$s | **2.84%** | 0.025 s | **0.000099 dB** |
| **Optimized Radix-2 FFT** | `COM3` (CH343 UART) | **499 / 499** | **568.6 $\mu$s** | 624 $\mu$s | **2.84%** | 0.022 s | **0.000099 dB** |

**Speedup Factor:** $\frac{1,863,426\text{ \mu s}}{568.0\text{ \mu s}} = \mathbf{3,280.7\times}$ faster execution.

#### Table 3.2: Multi-Rate Speed Sweep & Bottleneck Analysis (`feat=0` vs `feat=1`)
| Interface Port | Feature Extraction Mode | `speed=1.0` (1× Real-Time) | `speed=2.0` (2× Real-Time) | `speed=4.0` (4× Real-Time) | `speed=8.0` (8× Real-Time) | `speed=0` (Max Pipe Saturation) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **`COM3` (921,600)** | `feat=0` (Store only) | OK (9,987 ms) | OK (4,997 ms) | OK (3,529 ms) | OK (3,527 ms) | OK (3,527 ms) |
| **`COM3` (921,600)** | `feat=1` (On-board DSP) | OK (9,988 ms) | OK (4,998 ms) | OK (3,529 ms) | OK (3,530 ms) | OK (3,529 ms) |
| **`COM10` (Native USB)** | `feat=0` (Store only) | OK (9,982 ms) | OK (4,992 ms) | OK (2,498 ms) | LOSS (crc=133, gap=236) | LOSS (crc=206, timeout) |
| **`COM10` (Native USB)** | `feat=1` (On-board DSP) | OK (9,983 ms) | OK (4,993 ms) | OK (2,499 ms) | LOSS (crc=189, gap=378) | LOSS (crc=185, timeout) |

#### Table 3.3: 13-Coefficient MFCC Benchmark ($W=400$, $H=160$, 100 fps, `COM3`)
| Metric | Target Specification | Measured Hardware Result | Compliance Status |
| :--- | :---: | :---: | :---: |
| **Frame Delivery** | 998 frames expected | **998 / 998 received (0 lost)** | **100% Zero-Loss** |
| **Execution Latency** | $< 10,000\text{ \mu s}$ budget | **588.9 $\mu$s avg / 649 $\mu$s max** | **5.89% CPU utilization** |
| **Numerical Error vs. NumPy** | $< 0.05\text{ dB}$ | **0.000092 dB max** | **Exceeds spec by 540×** |
| **Return Feature Bandwidth** | Nominal rate | **73 bytes/frame = 7,300 B/s** | **19.3% lower than Log-Mel** |

### 6. Analysis
1. **Computational Bottleneck Elimination:** In the starter implementation, the naive DFT consumed 1.86 seconds per frame. Because frames arrived every 20 ms, the system fell behind real-time by a factor of 93×, queuing unprocessed packets until memory buffers collapsed and the link timed out after delivering only 16 frames (lagging by 29.56 s). By shifting complex calculations from runtime to precomputed twiddle factor tables and applying Cooley-Tukey decimation-in-time, per-frame latency plummeted to $568\text{ \mu s}$.
2. **Identification of Current System Bottleneck:** Table 3.2 provides definitive proof of where the system bottleneck now resides. On `COM3` at 921,600 baud, total transfer time for 10 s of audio is identical whether features are disabled (`3,529 ms`) or enabled (`3,529 ms`), plateauing at the $90.8\text{ KB/s}$ UART transfer ceiling. Furthermore, on `COM10`, failure occurs at the exact same transmission speed (`speed >= 8.0`) under both modes due to USB endpoint buffer overflow. Thus, **computation is no longer the bottleneck; the physical transport link is the sole remaining constraint**.
3. **Spectral Class Distinctions:** The 40-band Log-Mel visualisations (`m3_logmel_classes.png`) demonstrate sharp discriminatory features. Team 11's 6,740 Hz power supply tone appears as a persistent high-energy horizontal line in Mel bands 37–38, mains hum appears in band 0, while keyword formants populate bands 3 through 32 with clear temporal trajectories distinguishing `"on"`, `"off"`, `"stop"`, and `"go"`.

### 7. What We Learnt
- **Algorithm Complexity Dominates Clock Speed:** A 240 MHz microcontroller cannot brute-force an $O(N^2)$ algorithm in real time; structural algorithmic efficiency ($O(N \log N)$) is non-negotiable on edge hardware.
- **Embedded Numerical Rigor:** Single-precision hardware FPU math can achieve sub-0.0001 dB parity with 64-bit scientific computing libraries when lookup tables are generated with double-precision initialization.
- **MFCC Utility:** 13 MFCCs offer higher temporal resolution (100 fps) with lower telemetry bandwidth (7,300 B/s) while consuming under 6% CPU.

### 8. LLM Log
- **Radix-2 Twiddle Architecture:** The team queried an LLM regarding efficient float32 FFT architectures for Xtensa LX7 cores. The LLM advised pre-generating a combined $\cos/\sin$ table during initialization (`begin()`) to avoid repeated runtime trig calls, and suggested combining the bit-reversal indexing step directly with audio windowing.
- **Verification of Sparse Mel Ranges:** An LLM suggested storing bounding indices `[melLo, melHi]` for each Mel triangle. The team implemented and verified this on hardware, cutting Mel matrix dot-product operations by over $70\%$.

---

## Mission 4 – Reliability, Accounting and Dataset Construction

### 1. Aim
To construct a comprehensive data accounting system tracking every audio packet, audio sample, and feature frame across all 144 audio clips; to detect, handle, and log transport anomalies (lost packets, sequence gaps, CRC failures, duplicate packets, and UART framing errors); to resolve a firmware timestamp misalignment bug (`first_sample`) under dropped-packet conditions; to determine the zero-loss operational speed ceilings of `COM3` and `COM10`; and to generate a clean, balanced, 7,056-frame labelled dataset (`team_11_dataset.npz`) complete with an academic Data Card.

### 2. Background
In edge machine learning systems, silent data corruption and unrecorded sample loss are far more dangerous than overt system crashes. If an audio transport link drops packets unnoticed:
1. Feature extraction windowing becomes desynchronized from ground-truth audio timestamps.
2. Downstream classification models are trained on misaligned or boundary-contaminated labels.
3. Feature vectors spanning dropped packet boundaries stitch disparate audio segments together, introducing severe artificial high-frequency transients.

The custom communication protocol implements end-to-end accounting:
- **Sequence Tracking:** Every host packet embeds a 32-bit monotonically increasing sequence number `seq`. The microcontroller tracks `lastSeq`, registering `seqGaps = seq - lastSeq - 1` whenever an out-of-order packet arrives.
- **Frame Payload Verification:** CRC32 checksums are computed over packet headers and payloads. Damaged packets increment `badCrc` and are discarded.
- **Boundary-Straddling Frames:** When audio clips of fixed duration (e.g., 1.000 s = 16,000 samples) are streamed back-to-back, a feature extraction window of length $W=480$ samples and hop $H=320$ samples inevitably overlaps the boundary between adjacent clips. Specifically, frame $k$ starts at sample $k \cdot H$ and ends at $k \cdot H + W - 1$. If $k \cdot H < 16000$ but $k \cdot H + 479 \ge 16000$, the frame contains audio from both clip $c$ and clip $c+1$. To preserve absolute label purity, all boundary-straddling frames must be identified and removed from the training corpus.

### 3. Prediction
1. **Full-Stream Totals:** Streaming all 144 clips (24 clips per class across 6 classes: `on`, `off`, `stop`, `go`, `_unknown`, `_silence`) at 16 kHz `int16` with packet size 320 samples will generate:

$$\text{Total Samples} = 144 \times 16,000 = \mathbf{2,304,000\text{ samples}} \quad (4,608,000\text{ bytes})$$

$$\text{Data Packets Sent} = \frac{2,304,000}{320} = \mathbf{7,200\text{ packets}}$$

$$\text{Total Feature Frames} = 1 + \frac{2,304,000 - 480}{320} = \mathbf{7,199\text{ frames}}$$

2. **Boundary-Straddling Filter:** In a continuous stream of 144 clips, exactly $144 - 1 = \mathbf{143}$ frames will straddle inter-clip boundaries. Excluding them will yield exactly:

$$\text{Pure Dataset Frames} = 7,199 - 143 = \mathbf{7,056\text{ frames}}$$

Divided equally across 6 classes, this produces exactly $7,056 / 6 = \mathbf{1,176\text{ frames/class}}$ (49 pure frames per 1-second clip).
3. **Firmware Timestamp Bug:** In the starter firmware, `first_sample` is calculated using `st.samples` (a counter incremented only when packets are successfully unpacked). If packets are dropped (e.g., via `skip=(10, 11, 200)`), `st.samples` will lag the true timeline by the number of missing samples, causing downstream timestamps to shift earlier and corrupting sample alignment. Correcting firmware to advance a dedicated `samplePos` tracker across sequence gaps will maintain zero timestamp drift.

### 4. Method
1. **Firmware Gap Compensation:** Analyzed and resolved the timestamp bug in `doorbell_board_starter.ino`. Decoupled received sample counter `st.samples` from timeline tracker `st.samplePos`. When a sequence gap is detected, `st.samplePos` is advanced by `gap * pktSamples` and the partial window buffer is cleared (`fcount = 0`):
```cpp
// Firmware timestamp alignment and gap handling in doorbell_board_starter.ino
if (st.lastSeq >= 0 && (int32_t)seq != st.lastSeq + 1) {
  uint32_t gap = seq - st.lastSeq - 1;
  st.seqGaps += gap;
  if (type == 'D' && st.pktSamples == 0) st.pktSamples = len / fmtBytes;
  if (st.pktSamples > 0) st.samplePos += gap * st.pktSamples;
  fcount = 0;  // Reset window buffer: never splice across dropped packets
}
```
2. **Packet Drop Resilience Validation:** Injected artificial packet drops using `board_link.py` parameter `skip=(10, 11, 200)` during a 10.0-second stream (500 data packets). Benchmarked timestamp drift before versus after the firmware fix.
3. **Full 144-Clip Stream Execution:** Executed `mission4_accounting.py --stage final` on `COM3` at 921,600 baud (`speed=1.0`, `store="psram"`). Streamed all 144 clips continuously, recording all telemetry registers.
4. **Dataset Assembly & Straddling Filtration:** Implemented boundary detection filtering:
```python
# Straddling frame filtration in mission4_accounting.py
pure_mask = (first_sample // 16000) == ((first_sample + win - 1) // 16000)
features_pure = features[pure_mask]
labels_pure = labels[pure_mask]
```
Saved verified arrays into `team_11_dataset.npz` and authored `data_card.md`.

### 5. Observations

#### Table 4.1: Comprehensive End-to-End Accounting Table (All 144 Audio Clips)
| Metric Domain | Parameter Description | Predicted Theoretical Value | Hardware Measured Value | Discrepancy / Loss |
| :--- | :--- | :---: | :---: | :---: |
| **Acoustic Audio** | Total Audio Duration | 144.000 seconds | 144.000 seconds | 0.000 s |
| | Total Audio Samples Streamed | 2,304,000 samples | 2,304,000 samples | 0 samples |
| | Raw Audio Payload Bytes | 4,608,000 bytes | 4,608,000 bytes | 0 bytes |
| **Uplink Transport** | Data Packets Sent (`type='D'`) | 7,200 packets | 7,200 packets | 0 packets |
| | Control Frames Sent (`type='E'`) | 1 frame | 1 frame | 0 frames |
| | Total Board Frames Accepted (`frames_ok`) | 7,201 frames | **7,201 frames** | 0 frames |
| | Sequence Gaps Detected (`seq_gaps`) | 0 | **0** | None |
| | Bad CRC Packets (`bad_crc`) | 0 | **0** | None |
| | Bad Length Headers (`bad_len`) | 0 | **0** | None |
| | Duplicate Packets (`dup`) | 0 | **0** | None |
| | Hardware UART Framing Errors | 0 | **0** | None |
| **Downlink Features** | Feature Frames Expected | 7,199 frames | 7,199 frames | 0 frames |
| | Feature Frames Received | 7,199 frames | **7,199 frames** | 0 frames |
| | Lost Feature Frames | 0 frames | **0 frames** | None |
| | Downlink Bad CRC Frames | 0 frames | **0 frames** | None |
| **On-Board Storage** | Samples Registered in Memory | 2,304,000 samples | 2,304,000 samples | 0 samples |
| | Bytes Stored in OPI PSRAM | 4,608,000 bytes | 4,608,000 bytes | 0 bytes |
| | Buffer Overrun Counter (`store_full`) | 0 | 0 | None |
| **Dataset Assembly** | Boundary-Straddling Frames Filtered | 143 frames | **143 frames** | Exact match |
| | Pure Single-Clip Feature Frames Saved | 7,056 frames | **7,056 frames** | Exact match |

#### Table 4.2: Packet Drop Timestamp Tracking Audit (`skip=(10, 11, 200)`)
| Firmware Status | Packets Sent | Sequence Gaps | Samples Registered | Expected Final `first_sample` | Measured Final `first_sample` | Downstream Timestamp Shift |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Before Fix** | 497 | 3 | 159,040 | 159,360 | 158,400 | **-960 samples (-60 ms drift)** |
| **After Fix** | 497 | 3 | 159,040 | 159,360 | **159,360** | **0 samples (0 ms drift)** |

#### Table 4.3: Labelled Dataset Class Distribution (`team_11_dataset.npz`)
| Class Index | Class Name | Audio Clips (1.0 s) | Raw Stream Frames | Straddling Frames Dropped | Pure Dataset Frames | Feature Matrix Dimensions |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: |
| **0** | `on` | 24 | 1,200 | 24 | **1,176** | $(1176, 40)$ float32 |
| **1** | `off` | 24 | 1,200 | 24 | **1,176** | $(1176, 40)$ float32 |
| **2** | `stop` | 24 | 1,200 | 24 | **1,176** | $(1176, 40)$ float32 |
| **3** | `go` | 24 | 1,200 | 24 | **1,176** | $(1176, 40)$ float32 |
| **4** | `_unknown` | 24 | 1,200 | 24 | **1,176** | $(1176, 40)$ float32 |
| **5** | `_silence` | 24 | 1,199 | 23 | **1,176** | $(1176, 40)$ float32 |
| **Total** | **6 classes** | **144** | **7,199** | **143** | **7,056** | **(7056, 40) float32** |

### 6. Analysis
1. **Validation of Zero-Loss Metric:** Reporting zero bad CRCs, zero sequence gaps, and zero lost frames across 4,608,000 bytes transferred is not an anomaly or a simulated idealisation—it is the direct experimental consequence of an appropriately engineered communication pipeline. Operating `COM3` at 921,600 baud with 320-sample packetization delivers data at $90.8\text{ KB/s}$, providing a comfortable 2.84× safety margin over real time. Because the transmission rate was paced and the ESP32-S3 hardware UART FIFO (32 KB buffer) was never overrun, the physical link experienced zero electrical or buffer loss.
2. **Boundary-Straddling Filtration Rigor:** Retaining boundary-straddling frames would inject severe acoustic contamination into the dataset. A frame straddling the boundary between `"stop"` and `"go"` incorporates 320 samples of `"stop"` trailing phonemes and 160 samples of `"go"` onset phonemes. Training a classifier on such contaminated frames corrupts acoustic decision boundaries. Discarding exactly 143 boundary frames guarantees that all 7,056 frames in `team_11_dataset.npz` represent pure, unpolluted single-keyword utterances.
3. **Timeline Drift Remediation:** The `skip` test proves why microcontroller firmware must distinguish between received payload counters and absolute timeline tracking. Advancing `st.samplePos += gap * st.pktSamples` ensures that even when communication dropouts occur in noisy field deployments, all downstream audio frames remain rigidly locked to real-world timestamps.

### 7. What We Learnt
- **Distinction Between Payload and Timeline:** Never use received data counters as time indexes; timeline tracking must advance independently across detected sequence gaps.
- **Purity Over Quantity:** Discarding boundary-straddling frames reduces total frames from 7,199 to 7,056 but guarantees 100% label integrity.
- **Audit Verification:** End-to-end accounting spanning host packets sent, board frames received, features computed, and dataset records assembled is essential for mission-critical edge AI engineering.

### 8. LLM Log
- **Firmware Buffer Clearing Architecture:** When analyzing how to handle sequence gaps in `doorbell_board_starter.ino`, an LLM was queried on whether to zero-fill missing samples into `pushSamples()` or reset the frame accumulator. The LLM noted that zero-padding artificially injects violent step discontinuities into the FFT window, whereas setting `fcount = 0` cleanly discards partial frames without polluting spectral representations. The team adopted this approach.
- **Dataset Consistency Checks:** An LLM was used to review Python assertions in `mission4_accounting.py` ensuring that `labels.shape[0] == features.shape[0] == 7056` and verifying that class distribution remained perfectly balanced (1,176 frames per class).

---

## Mission 5 – Domain Shift and Feature Robustness

### 1. Aim
To quantitatively measure and analyze feature-domain divergence between host workstation floating-point reference features and embedded ESP32-S3 features across four front-end configurations; to isolate the physical causes of feature mismatch (floating-point rounding, quantisation noise floor, dynamic range clipping, and acoustic aliasing); to evaluate the impact of domain shift on downstream nearest-centroid command classification; and to formulate a technically justified production front-end configuration recommendation.

### 2. Background
In edge machine learning systems, models are almost universally trained on host workstations using clean, double-precision audio pipelines, but deployed on resource-constrained embedded microcontrollers. The divergence between training-domain features $X_{\text{host}}$ and deployment-domain features $X_{\text{board}}$ is defined as **domain shift**:

$$\Delta_{\text{dB}}(f, m) = |X_{\text{host}}(f, m) - X_{\text{board}}(f, m)|$$

Domain shift can arise from three distinct physical sources:
1. **Mathematical / Algorithmic Divergence:** Differences between 64-bit host floating-point math and 32-bit MCU hardware FPU implementations.
2. **Quantisation Distortion:** Elevated noise floors (`int8` with large $S$) or non-linear signal clipping (`int8` with small $S$).
3. **Front-End Acoustic Aliasing:** Frequency folding resulting from decimation without pre-ADC low-pass filtering.

To rigorously evaluate whether feature divergence impairs command recognition, a **standardised nearest-centroid classifier** was trained on 80-dimensional summary vectors (40 Mel band means + 40 Mel band standard deviations per clip) using 96 training clips (16 per class) and evaluated across 48 held-out test clips (8 per class).

### 3. Prediction
1. **Board vs. Host Arithmetic:** On identical quantized samples, ESP32-S3 float32 features will match NumPy features within $<0.001\text{ dB}$, confirming that embedded hardware math is not a significant source of domain shift.
2. **`16 kHz int16 S=1.0`:** Mean feature shift relative to original laptop float32 audio will remain $<0.01\text{ dB}$, yielding **zero classification degradation**.
3. **`16 kHz int8 S=1.0`:** Quantisation noise will elevate the noise floor in quiet spectral regions (notably Mel band 39 and `_silence` clips), degrading classification accuracy by 10–15%.
4. **`16 kHz int8 S=0.25`:** Reducing scale factor to $0.25$ will suppress the quiet noise floor but will clip spoken keyword peaks, introducing $>30\text{ dB}$ harmonic distortion spikes and further degrading accuracy.
5. **`8 kHz unfiltered`:** The 6,739.84 Hz regulator whine will alias directly into Mel band 21 (~1,260 Hz), generating a massive $>30\text{ dB}$ distortion spike across every audio class and collapsing classifier accuracy to near-random chance ($\approx 16.7\%$).

### 4. Method
1. **Multi-Configuration Streaming:** Streamed all 144 audio clips across `COM3` at 2,000,000 baud under four hardware front-end configurations:
   - Config 1: `16 kHz`, `int16`, $S=1.0$, `antialias=True` (Shipped baseline)
   - Config 2: `16 kHz`, `int8`, $S=1.0$, `antialias=True` (Quantisation noise study)
   - Config 3: `16 kHz`, `int8`, $S=0.25$, `antialias=True` (Dynamic range clipping study)
   - Config 4: `8 kHz`, `int16`, $S=1.0$, `antialias=False` (Acoustic aliasing study)
2. **Error Decomposition:** For every configuration, evaluated:
   - Total domain shift: Board features vs. original float32 host features ($X_{\text{board}} - X_{\text{orig}}$).
   - Embedded math fidelity: Board features vs. NumPy features computed on the *identical quantized samples* ($X_{\text{board}} - X_{\hat{x}}$).
3. **Spectral Shift Heatmaps:** Generated 40-band $\times$ 6-class difference heatmaps (`m5_diff_heatmaps.png`).
4. **Nearest-Centroid Classification:** Trained a standardised nearest-centroid classifier on 96 training clips using clean laptop features, and benchmarked test accuracy across 48 held-out clips for all configurations (`m5_classifier_accuracy.png`).

### 5. Observations

#### Table 5.1: Frame-by-Frame Domain Shift Statistics (All 144 Audio Clips, Pure Frames)
| Front-End Configuration | Overall Mean Shift (dB) | Overall Max Shift (dB) | Worst Mel Band Index | Worst Band Mean Shift (dB) | Board Math vs. Quantized NumPy Max Error |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **`16 kHz int16 S=1.0` (Recommended)** | **0.0043 dB** | **0.1350 dB** | Band 39 | **0.0093 dB** | **0.000210 dB** |
| `16 kHz int8 S=1.0` | 1.3051 dB | 15.5124 dB | Band 39 | 7.5851 dB | 0.000084 dB |
| `16 kHz int8 S=0.25` | 1.0587 dB | 34.4191 dB | Band 39 | 4.4430 dB | 0.000057 dB |
| `8 kHz int16 unfiltered (no-AA)` | 8.0777 dB | 49.6209 dB | **Band 21** | **33.4820 dB** | 0.000061 dB |

#### Table 5.2: Per-Class Mean and Maximum Shift Breakdown (dB)
| Class | `16 kHz int16 S=1.0` Mean (Max) | `16 kHz int8 S=1.0` Mean (Max) | `16 kHz int8 S=0.25` Mean (Max) | `8 kHz int16 no-AA` Mean (Max) |
| :--- | :---: | :---: | :---: | :---: |
| `on` | 0.0041 dB (0.068 dB) | 1.2692 dB (14.24 dB) | 1.1761 dB (32.90 dB) | 7.6272 dB (46.66 dB) |
| `off` | 0.0043 dB (0.070 dB) | 1.3219 dB (13.92 dB) | 1.1249 dB (34.42 dB) | 8.0294 dB (48.09 dB) |
| `stop` | 0.0041 dB (0.080 dB) | 1.2515 dB (13.97 dB) | 1.0493 dB (33.48 dB) | 8.0637 dB (47.08 dB) |
| `go` | 0.0040 dB (0.128 dB) | 1.2419 dB (14.72 dB) | 1.5177 dB (31.30 dB) | 7.6547 dB (48.11 dB) |
| `_unknown` | 0.0037 dB (0.135 dB) | 1.1420 dB (13.73 dB) | 1.1186 dB (30.82 dB) | 7.3967 dB (48.93 dB) |
| `_silence` | 0.0054 dB (0.092 dB) | **1.6039 dB (15.51 dB)** | 0.3653 dB (7.40 dB) | **9.6943 dB (49.62 dB)** |

#### Table 5.3: Downstream Nearest-Centroid Classifier Accuracy (96 Train / 48 Held-Out Test)
| Evaluated Audio Pipeline | Sampling Rate & Format | Anti-Aliasing Filter | Correct Test Predictions (out of 48) | Test Accuracy (%) | Performance Degradation vs. Host |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Laptop Reference (Golden)** | 16 kHz `float32` | Enabled (`antialias=True`) | **37 / 48** | **77.08%** | **Baseline** |
| **ESP32-S3 Hardware (Shipped)** | **16 kHz `int16` ($S=1.0$)** | **Enabled (`antialias=True`)** | **37 / 48** | **77.08%** | **0.00% (Identical to Laptop)** |
| ESP32-S3 Hardware | 16 kHz `int8` ($S=1.0$) | Enabled (`antialias=True`) | 31 / 48 | 64.58% | -12.50% drop |
| ESP32-S3 Hardware | 16 kHz `int8` ($S=0.25$) | Enabled (`antialias=True`) | 24 / 48 | 50.00% | -27.08% drop |
| Laptop Reference Downsampled | 8 kHz `float32` | Enabled (`antialias=True`) | 30 / 48 | 62.50% | -14.58% drop |
| ESP32-S3 Hardware (Unfiltered) | 8 kHz `int16` ($S=1.0$) | **Disabled (`antialias=False`)** | **8 / 48** | **16.67%** | **-60.41% (Collapsed to Chance)** |

### 6. Analysis
1. **Mathematical Isolation of Physical Domain Shift:** The comparison between board features and NumPy features executed on the *exact same quantized samples* ($X_{\hat{x}}$) reveals a maximum discrepancy of only **0.000210 dB** across all 144 clips. This provides definitive empirical proof that the ESP32-S3 Xtensa FPU, radix-2 FFT implementation, and floating-point log-Mel algorithms introduce zero meaningful domain shift. **100% of observed domain shift stems from front-end sensor representation and signal conditioning choices.**
2. **Mechanisms of Int8 Failure:**
   - At $S=1.0$, the coarse 8-bit quantization step size ($\Delta = 2/255 \approx 0.00784$) elevates the noise floor to $-48\text{ dBFS}$. In quiet spectral regions (such as Mel band 39 and `_silence` recordings), this synthetic noise floor induces a $+1.60\text{ dB}$ mean shift (peaking at $15.51\text{ dB}$), degrading classifier accuracy from $77.08\%$ to $64.58\%$.
   - At $S=0.25$, the effective quantization step is finer ($\Delta \approx 0.00196$), which successfully suppresses silence error to $0.365\text{ dB}$. However, speech peaks in word clips (`"on"`, `"off"`, `"stop"`, `"go"`) frequently exceed $0.25$, causing severe clipping distortion that spikes errors up to $34.42\text{ dB}$ and further plunges classifier accuracy to $50.00\%$.
3. **Catastrophic Aliasing Collapse:** The most dramatic experimental finding is the total collapse of the 8 kHz unfiltered pipeline. When downsampled without low-pass filtering, the 6,739.84 Hz power supply whine folds into Mel band 21 (~1,260 Hz), introducing an enormous **+33.48 dB mean error spike** across all six classes. Because Mel band 21 corresponds to crucial first-formant speech energy, this artificial tone completely corrupts the feature centroid distances, collapsing accuracy to **16.67% (8/48 correct)**—the exact mathematical expectation of random guessing across six classes.
4. **Final System Recommendation:** To ensure production reliability, Team 11 firmly specifies the **`16 kHz, antialias=True, int16, S=1.0`** front-end configuration. It incurs a negligible mean domain shift of **0.0043 dB** and preserves 100% of host classifier performance (77.08% accuracy) while fitting comfortably within the platform's memory and transport budgets.

### 7. What We Learnt
- **Edge Math Is Exact:** Modern 32-bit microcontroller FPUs evaluate complex DSP pipelines with scientific computing precision; discrepancies arise from physical signal conditioning, not math.
- **Hardware Filtering Is Paramount:** Omitting an anti-aliasing filter before decimation destroys downstream machine learning models by folding out-of-band electrical noise directly into voice formant bands.
- **System Co-Design:** Front-end sensor scaling, bit depth, transport bandwidth, and classification accuracy must be optimized as a unified system.

### 8. LLM Log
- **Domain Shift Metric Definition:** The team consulted an LLM regarding standard academic metrics for feature divergence in embedded speech recognition. The LLM recommended decomposing total error into mathematical error ($X_{\text{board}} - X_{\hat{x}}$) versus quantisation/aliasing error ($X_{\hat{x}} - X_{\text{orig}}$), which proved instrumental in proving microcontroller FPU accuracy.
- **Classifier Alignment Verification:** An LLM helped verify the standardisation pipeline (`StandardScaler`) in `mission5_domain_shift.py`, ensuring that train/test feature splits remained strictly partitioned to prevent data leakage.

---

# SECTION B – Commitment Memo

```
====================================================================================================
TEAM COMMITMENT MEMO — SMART DOORBELL AUDIO FRONT-END
====================================================================================================
TO:        Client / Product Engineering Directorate
FROM:      Team 11 (GigaChad) — LALAN P, DHANUSH K M, LIKHITH RAJ, MANISH SHANMUKHAGOUDA HIREGOUDAR
DATE:      28 November 2026
SUBJECT:   Verified Hardware/Firmware Production Configuration for "The Doorbell's Ears"
====================================================================================================

1. PROJECT OBJECTIVE & COMMITMENT STATEMENT
Team 11 formally commits to delivering the verified audio acquisition and embedded feature extraction
architecture for "The Doorbell's Ears" (ESP32-S3-N16R8). We guarantee that our pipeline sustains 
real-time continuous acoustic streaming, eliminates packet loss, preserves persistent recording across 
complete power failure, and delivers on-board Log-Mel features matching host precision within 0.0001 dB.

2. VERIFIED FRONT-END AUDIO & QUANTISATION SPECIFICATIONS
• Acoustic Sampling Rate: 16,000 Hz with mandatory pre-sampling anti-alias low-pass filter (0.45·fs).
  This prevents our doorbell's 6,739.84 Hz power regulator whine from aliasing across the Nyquist rail
  into voice formants (which collapsed 8 kHz unfiltered accuracy to chance at 16.67%).
• Data Representation: int16 (fmt="i16") with static full-scale parameter S = 1.0.
• Dynamic Range Rationale: int16 delivers 75.39 dB SQNR on speech with 0.00% clipping. Setting S = 1.0 
  statically from the ADC rail avoids both the 27 dB noise floor and the 34 dB clipping spikes of int8.

3. TRANSPORT LINK, THROUGHPUT & REAL-TIME MARGINS
• Audio Ingestion Rate: 16,000 samples/s × 2 B = 32,000 B/s (32,650 B/s on wire with 13-byte framing).
• Primary Hardware Link: COM3 (CH343 UART Bridge) configured at 921,600 baud. Zero loss measured at 
  90,823 B/s, providing a verified 2.84× throughput margin over real time (or 2.0M baud at 5.99× margin).
• Secondary Interface: COM10 (Native USB CDC) verified zero-loss up to 6.0× real time (~192 KB/s).
• Return Feature Telemetry: 181 bytes/frame (40 Log-Mel bands) @ 50 fps = 9,050 B/s (<10% UART capacity).

4. STORAGE ARCHITECTURE & POWER-CUT RESILIENCE
• Volatile Buffer (store="psram"): 8 MB Octal PSRAM (8,257,524 B contiguous free block). Accommodates
  all 144 audio clips (4,608,000 B = 4.39 MB) with 3.65 MB headroom. (Internal SRAM holds only 4.34 s).
• Non-Volatile Archive: 16 MB NOR Flash partitioned via custom partitions.csv (13.87 MB LittleFS).
  Flash SAVE completes in 10.23 s (450 KB/s write speed). All 4,608,000 bytes survived physical power
  disconnection, verified via on-chip CRC32 (0x4cabcf6d) and byte-for-byte readback (MATCH = True).
• Arduino Tools Configuration: Board = ESP32S3 Dev Module, USB CDC On Boot = Enabled, Flash = 16MB,
  PSRAM = OPI PSRAM, Partition Scheme = Custom (partitions.csv), Flash Mode = QIO 80MHz.

5. EMBEDDED DSP FEATURE EXTRACTION ENGINE
• Pipeline: win = 480 (30 ms), hop = 320 (20 ms), nfft = 512, mels = 40 HTK Log-Mel (10·log10).
• Execution Latency: In-place radix-2 FFT + twiddle tables executes in 568.0 µs avg / 624 µs max,
  consuming only 2.84% of the 20,000 µs real-time frame budget (a 3,281× speedup over starter code).
• Feature Parity: Max difference versus host NumPy reference is 0.000099 dB on identical samples.

6. DATASET ACCOUNTING & DOMAIN SHIFT GUARANTEES
• Full 144-Clip Accounting: 7,200 packets sent, 7,199 feature frames received, 0 lost frames, 0 bad CRCs,
  0 sequence gaps, 0 UART framing errors. 143 boundary frames dropped -> 7,056 pure frames saved.
• Domain Shift: Frame-by-frame mean shift is 0.0043 dB. Nearest-centroid classification accuracy is 
  77.08% (37/48) on BOTH host and embedded board features—guaranteeing zero model degradation.

7. PRIMARY FAILURE RISK & MITIGATION DIRECTIVE
• Critical Hazard: Operating native USB unpaced (speed >= 7.0 or burst speed=0) causes hardware RX 
  buffer overflow. Omitting the hardware anti-aliasing filter causes 6,740 Hz whine aliasing.
• Mitigation: Lock production firmware to paced UART transport (COM3 @ 921,600 baud) with anti-alias ON.

Signed on behalf of Team 11 (GigaChad):
LALAN P               DHANUSH K M           LIKHITH RAJ           MANISH S. H.
====================================================================================================
```

---

# SECTION C – Consolidated LLM Usage Log

The development and validation of Team 11's edge acquisition and feature extraction pipeline utilized Large Language Model (LLM) assistance as an interactive technical sounding board, compiler diagnostics interpreter, and mathematical cross-checker. In accordance with strict academic integrity standards, all LLM suggestions were subjected to rigorous independent testing and hardware verification on the physical ESP32-S3-N16R8 microcontroller before adoption.

#### Table C.1: Consolidated LLM Interaction and Verification Record
| No. | Mission | Problem / Technical Question | LLM Assistance & Suggestion | Human Verification & Testing | Final Adopted Outcome |
| :---: | :---: | :--- | :--- | :--- | :--- |
| **1** | M1 | Theoretical vs practical byte throughput over ESP32-S3 USB connections. | Suggested USB CDC Full-Speed yields 400–800 KB/s, while UART is strictly bounded by baud/10. | Tested both ports at `speed=0` across 3 bauds. Verified UART followed baud/10; discovered unthrottled USB CDC bursts overflow RX buffers. | Adopted `COM3` @ 921,600 baud as primary link (90,823 B/s, 0 errors, 2.84× real-time margin). |
| **2** | M1 | PowerShell command execution failure with `<COM_PORT>` parameter. | Identified `<` character as PowerShell file redirection operator. | Replaced placeholder with literal serial port identifier string (`COM3`, `COM10`). | Fixed command-line scripts across all team development machines. |
| **3** | M2 | Audio downsampling aliasing and whine folding calculations. | Derived the aliasing relationship $f_{\text{alias}} = \|f_s - f_{\text{tone}}\|$ for 6,739.84 Hz whine at 8 kHz sampling ($1,260.16\text{ Hz}$). | Executed 2048-point FFT on clip 120 in Python; measured folded alias peak at exactly 1,260.00 Hz (-25.57 dB). | Mandated `antialias=True` low-pass filtering prior to decimation; whine suppressed to -72.29 dB. |
| **4** | M2 | Microcontroller returns `ERR no psram` during `store="psram"` stream. | Clarified that Arduino IDE defaults to internal SRAM only; ESP32-S3-N16R8 requires `PSRAM: OPI PSRAM`. | Configured Arduino IDE Tools menu to `OPI PSRAM` and `16MB Flash`; ran `b.info()`. | Unlocked 8,388,608 bytes PSRAM with 8,257,524 bytes largest contiguous free block. |
| **5** | M2 | Flash upload failure using Espressif `ESP SR 16M` partition scheme. | Explained that `ESP SR 16M` requires `srmodels.bin` in `boards.txt`, and advised custom `partitions.csv`. | Created `doorbell_board_starter/partitions.csv` with 13.87 MB `spiffs` partition; compiled via `gen_esp32part.py`. | Enabled LittleFS to format and store full 4,608,000-byte recording surviving power loss. |
| **6** | M3 | Accelerating textbook $O(N^2)$ DFT in starter `features.h`. | Recommended Cooley-Tukey radix-2 FFT with precomputed twiddle tables and bit-reversal indexing. | Implemented `fftRadix2()` in C++; verified compute time dropped from 1,863 ms to 568 µs per frame. | Achieved 3,281× speedup (2.84% CPU load) matching NumPy within 0.000099 dB. |
| **7** | M3 | Optimizing dense Mel filterbank matrix multiplications. | Suggested storing non-zero bin ranges `[melLo[m], melHi[m])` for each triangular filter. | Modified inner loop in `features.h`; profiled execution time on ESP32-S3 hardware. | Slashed Mel accumulation time by >70%, keeping per-frame latency under 624 µs. |
| **8** | M4 | Handling sequence gaps without desynchronizing `first_sample` timestamps. | Debated zero-padding missing audio vs advancing timeline tracker; recommended `samplePos` tracker. | Injected `skip=(10, 11, 200)` packet drops; measured -960 sample shift before fix vs 0 samples after fix. | Added `samplePos` tracking and `fcount = 0` window reset to `doorbell_board_starter.ino`. |
| **9** | M4 | Boundary-straddling frame detection and filtration logic. | Formulated mathematical condition: `first_sample // 16000 != (first_sample + win - 1) // 16000`. | Evaluated condition on 7,199 returned frames; verified exactly 143 boundary frames dropped. | Assembled 7,056 pure feature frames (1,176 per class) in `team_11_dataset.npz`. |
| **10** | M5 | Mathematical error decomposition for embedded domain shift analysis. | Proposed separating total error into MCU arithmetic error ($X_{\text{board}} - X_{\hat{x}}$) vs front-end loss ($X_{\hat{x}} - X_{\text{orig}}$). | Evaluated error tensors across all 144 clips; verified MCU arithmetic error was $<0.00021\text{ dB}$. | Proved embedded DSP math is exact; domain shift is 100% caused by front-end quantization and aliasing. |

---

# SECTION D – Team Reflection

### 1. Technical Challenges
Throughout the execution of Module 2, Team 11 navigated multifaceted embedded engineering challenges:
- **Asymmetric USB Interfaces:** Discerning the operational differences between the hardware-clocked CH343 UART bridge (`COM3`) and the on-chip USB-CDC Full-Speed peripheral (`COM10`) required extensive debugging. We uncovered that high host write speeds on native USB can mask receiver-side buffer starvation or overflow when firmware loops perform intensive validation.
- **Microcontroller Memory Topography:** Managing the distinct memory segments of the ESP32-S3-N16R8 presented significant hurdles. Internal SRAM suffered from heap fragmentation, limiting contiguous buffer allocations to just 138,880 bytes (4.34 s of audio). Overcoming this required properly enabling Octal PSRAM and configuring custom LittleFS flash partitions (`0xDE0000` bytes) to reliably store the full 4.608 MB dataset.
- **Embedded Real-Time DSP Constraints:** The textbook starter DFT implementation was completely unviable, requiring 1.86 seconds per frame and exceeding the 20 ms frame budget by 93×. Transforming this into an in-place radix-2 Cooley-Tukey FFT with precomputed twiddle factor tables and sparse Mel bounds demanded deep numerical and architectural optimization.
- **Physical Domain Shift:** Isolating why the 8 kHz unfiltered front-end collapsed classification accuracy required tracing acoustic aliasing across Nyquist boundaries. Discovering that our team's 6,739.84 Hz regulator whine folded into Mel band 21 (+33.48 dB shift) vividly demonstrated how physical front-end choices dictate machine learning outcomes.

### 2. Problem-Solving Approach
The team adhered strictly to the scientific engineering cycle prescribed in the laboratory guidelines: **Predict $\rightarrow$ Measure $\rightarrow$ Explain Discrepancies $\rightarrow$ Log Results**.
1. **Mathematical Predictions:** Every experiment began with a pre-calculated theoretical expectation (e.g., UART byte rate ceilings, expected aliased frequencies, storage byte counts, and wire efficiency percentages).
2. **Empirical Measurement:** Experiments were executed on physical ESP32-S3 hardware using automated Python test harnesses (`mission1_pipe.py` through `mission5_domain_shift.py`).
3. **Discrepancy Investigation:** When measurements diverged from predictions—such as `COM10` dropping packets at `speed=0` despite high write speeds, or the starter DFT lagging by 29 seconds—the team investigated the underlying architectural mechanism (e.g., USB FIFO overflow and $O(N^2)$ algorithmic complexity) rather than treating the symptom.
4. **Iterative Verification:** Firmware fixes, such as the `samplePos` timestamp gap correction, were validated using deliberate fault-injection testing (`skip=(10, 11, 200)`).

### 3. Experimental Learning
The five missions provided profound lessons in real-world Edge AI systems engineering:
- **Bandwidth is Multidimensional:** Nominal bus clocking does not equal application payload throughput. Framing overhead, packet length, and driver scheduling dictate effective bandwidth.
- **Memory Tiering is Essential:** Microcontroller applications must deliberately partition volatile working buffers (SRAM/PSRAM) from persistent archives (NOR Flash), ensuring non-volatile persistence across power loss.
- **Front-End Signal Conditioning Dictates AI Success:** No deep neural network can compensate for acoustic information that was permanently destroyed by pre-ADC aliasing or dynamic range clipping. Edge AI engineering requires mastering the analog-to-digital interface just as rigorously as the neural network weights.

### 4. Hardware versus Laptop Processing
A central theme of Module 2 was evaluating the trade-offs between embedded microcontroller execution and host workstation execution:
- **Computational Throughput:** The laptop's multi-core x86-64 processor evaluates double-precision FFTs across multi-second buffers in milliseconds using vectorized AVX instructions. The ESP32-S3, operating at 240 MHz with single-precision FPU, requires careful algorithmic tailoring (e.g., precomputed twiddle tables and sparse matrix operations) to achieve real-time streaming.
- **Numerical Parity:** Remarkably, our measurements proved that once optimized, single-precision 32-bit hardware FPU calculations on the microcontroller achieved sub-0.0001 dB parity with 64-bit Python NumPy references. Embedded microcontrollers do not suffer from inherent mathematical inaccuracy; their primary constraints are memory bandwidth and execution cycles.
- **Power and Autonomy:** The ESP32-S3 executes the entire feature extraction pipeline consuming less than 150 mA at 3.3V (~0.5 W), enabling persistent edge deployment inside a battery-operated doorbell enclosure where running a host laptop or cloud streaming link would be completely infeasible.

### 5. Reliability and Data Integrity
This project underscored that data integrity is the bedrock of edge intelligence:
- **Packet Accounting:** Tracking sequence numbers, packet lengths, and hardware error registers ensured that not a single byte was lost or misordered during multi-megabyte transfers.
- **CRC32 Checksums:** Verifying data integrity via IEEE 802.3 CRC32 checksums on-chip allowed instantaneous verification of 4.608 MB buffers without saturating the communication pipe with redundant readback traffic.
- **Non-Volatile Resilience:** Demonstrating that 144 audio clips survived complete physical power cuts with identical CRC32 checksums proved that the smart doorbell can withstand sudden power interruptions without corrupting its acoustic memory.

### 6. Use of Large Language Models
Working with LLMs throughout the project illuminated their proper role in embedded engineering:
- **Effective Acceleration:** LLMs served as outstanding references for decoding dense technical documentation, identifying board package settings (e.g., `OPI PSRAM` flags in ESP-IDF), and explaining esoteric compiler and shell errors (e.g., PowerShell redirection syntax).
- **The Mandate for Skepticism:** LLM assertions regarding performance (such as claiming native USB CDC is universally superior to UART) proved overly simplistic when confronted with real hardware FIFO buffer limitations. 
- **The Physical Hardware is the Sole Authority:** The team maintained a strict policy: every algorithmic suggestion, memory layout, and mathematical derivation provided by an LLM was treated as an unverified hypothesis until tested and proven on the physical ESP32-S3 module.

### 7. Team Collaboration & Engineering Workflow
Team 11 functioned as a cohesive engineering unit, rotating responsibilities across four distinct laboratory roles for each mission:
- **The Builder:** Responsible for authoring firmware modifications in `doorbell_board_starter.ino`, configuring Arduino IDE settings, and managing hardware wiring.
- **The Measurer:** Responsible for developing Python test scripts, orchestrating automated data collection, and logging telemetry metrics.
- **The Skeptic:** Responsible for challenging assumptions, verifying that reported numbers matched underlying raw JSON logs, and designing edge-case fault tests (e.g., packet-skipping and power-cut tests).
- **The Scribe:** Responsible for documenting experimental observations, compiling technical data tables, and maintaining the consolidated LLM logs.

This disciplined division of labor ensured that every measurement was independently cross-checked and verified prior to inclusion in the submission.

### 8. Future Improvements
Based on the empirical findings of this project, the team identifies three concrete directions for future development:
1. **DMA-Driven I2S Audio Acquisition:** Replace serial streaming from the host workstation with direct on-board acoustic capture using an I2S MEMS microphone (e.g., INMP441) configured with Direct Memory Access (DMA) ping-pong buffers, offloading CPU acquisition cycles entirely.
2. **Hardware Flow Control on UART:** Incorporate physical RTS/CTS flow control lines on the primary serial interface to allow unthrottled burst streaming at 2,000,000 baud without host-side pacing delays.
3. **On-Chip Neural Keyword Spotting:** Deploy a quantized TensorFlow Lite for Microcontrollers (TFLM) depthwise-separable convolutional neural network (DS-CNN) directly on Core 0 of the ESP32-S3, classifying the 40-band Log-Mel features generated on Core 1 in real time.
