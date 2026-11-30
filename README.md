<div align="center">

<img src="docs/assets/hero.svg" alt="Edge AI 2.0: The Doorbell's Ears — Real-time audio ingestion and on-device feature extraction on ESP32-S3" width="100%"/>

# EDGE AI 2.0

### The Doorbell's Ears: Real-Time Audio Acquisition, DSP Feature Extraction & Storage on ESP32-S3

A complete embedded edge AI acoustic pipeline that streams 144 audio clips into an **ESP32-S3-N16R8** microcontroller, guarantees persistence across power cuts via an **8 MB OPI PSRAM** buffer and a custom **13.87 MB LittleFS Flash partition**, computes 40-band HTK log-mel features in real time using an optimized **3,281× faster Radix-2 FFT** (568 µs / 2.8% of CPU budget), eliminates sample drift via gap-aware tracking, and achieves **zero domain shift penalty** (matching laptop float32 accuracy at 77.1%).

<br/>

<img src="https://img.shields.io/badge/Python-090B10?style=for-the-badge&logo=python&logoColor=00D9FF" alt="Python"/>
<img src="https://img.shields.io/badge/C++-090B10?style=for-the-badge&logo=cplusplus&logoColor=FF6B35" alt="C++"/>
<img src="https://img.shields.io/badge/NumPy-090B10?style=for-the-badge&logo=numpy&logoColor=8B5CF6" alt="NumPy"/>
<img src="https://img.shields.io/badge/ESP32--S3-090B10?style=for-the-badge&logo=espressif&logoColor=FF6B35" alt="ESP32-S3"/>
<img src="https://img.shields.io/badge/Arduino%20IDE-090B10?style=for-the-badge&logo=arduino&logoColor=00D9FF" alt="Arduino IDE"/>
<img src="https://img.shields.io/badge/Matplotlib-090B10?style=for-the-badge&logo=plotly&logoColor=8B5CF6" alt="Matplotlib"/>
<img src="https://img.shields.io/badge/Team-11-FF6B35?style=for-the-badge" alt="Team 11"/>

<br/><br/>

<a href="https://github.com/prajwalau2006-gif/Edge_ai_team_11_Assignment_2"><b>github.com/prajwalau2006-gif/Edge_ai_team_11_Assignment_2</b></a>

</div>

---

## Table of Contents

1. [Overview](#1-overview)
2. [Results at a Glance](#2-results-at-a-glance)
3. [System Architecture](#3-system-architecture)
4. [Hardware & Board Setup](#4-hardware--board-setup)
5. [Mission 1: Transport Pipe & Wire Protocol](#5-mission-1-transport-pipe--wire-protocol)
6. [Mission 2: Sampling, Quantisation & Flash Persistence](#6-mission-2-sampling-quantisation--flash-persistence)
7. [Mission 3: On-Board DSP & Radix-2 FFT Acceleration](#7-mission-3-on-board-dsp--radix-2-fft-acceleration)
8. [Mission 4: Loss Accounting & Dataset Verification](#8-mission-4-loss-accounting--dataset-verification)
9. [Mission 5: Domain Shift & Classifier Benchmark](#9-mission-5-domain-shift--classifier-benchmark)
10. [Edge vs Cloud Trade-Off Analysis](#10-edge-vs-cloud-trade-off-analysis)
11. [Technology Stack](#11-technology-stack)
12. [Project Structure](#12-project-structure)
13. [Installation and Execution](#13-installation-and-execution)
14. [Troubleshooting & Gotchas](#14-troubleshooting--gotchas)
15. [Limitations & Prohibited Uses](#15-limitations--prohibited-uses)
16. [Future Improvements](#16-future-improvements)
17. [Reproducibility](#17-reproducibility)
18. [Credits](#18-credits)

---

## 1. Overview

### The Problem

A battery-powered smart doorbell needs to listen for spoken keyword commands (`on`, `off`, `stop`, `go`). However, embedded microcontrollers operate under severe hardware constraints:
1. **Severe Memory Budget:** Internal SRAM is tiny (< 300 KB usable), easily fragmented, and wiped on reset.
2. **Acoustic Aliasing:** Switching power supplies inject high-frequency electrical whining (Team 11 room: **6,739.84 Hz**). If sampled without an analog/digital anti-aliasing filter, the tone folds directly into speech intelligibility bands.
3. **Severe Compute Latency:** Naive Discrete Fourier Transforms ($O(N^2)$) take nearly **1.9 seconds per 20 ms audio frame**, overflowing buffers and causing over 96% of incoming audio frames to be dropped.
4. **Data Loss During Transport & Power Cuts:** Audio frames can be dropped over serial interfaces without flow control, while a sudden power cut wipes all volatile audio recordings.

### The Solution

Team 11 engineered an end-to-end edge data acquisition and feature extraction pipeline on the **ESP32-S3-N16R8**:
- **Dual-Link Transport:** Validated UART (`COM3` @ 921,600 and 2,000,000 baud with a 2.84× to 5.99× real-time margin) and native USB CDC (`COM10`), framing 320-sample audio packets with CRC16-CCITT protection.
- **Signal Conditioning & Quantisation:** Applied pre-sampling low-pass anti-alias filtering and static full-scale 16-bit quantisation ($S=1.0$), delivering **75.39 dB SQNR** with 0% clipping.
- **Dual-Tier Non-Volatile Storage:** Buffered audio into **8 MB OPI PSRAM** (holding all 144 clips / 4.61 MB) and implemented `cmdSave()` into a custom **13.87 MB LittleFS Flash partition**, surviving physical power disconnection with **100% CRC32 match**.
- **Accelerated DSP Engine:** Replaced the starter $O(N^2)$ DFT with a precomputed-twiddle Cooley-Tukey **Radix-2 FFT** and sparse Mel filterbank, slashing frame time from **1,863,426 µs to 568.0 µs** (**3,281× faster**, consuming only 2.8% of the 20 ms frame budget).
- **Deterministic Sample Tracking:** Implemented a firmware `samplePos` gap tracker that advances sample indices and resets window accumulators on sequence drops, maintaining **0-sample alignment drift**.
- **Validated Dataset & Domain Invariance:** Extracted **7,056 pure labeled frames** (1,176/class) and proved edge 16-bit log-mel features match 64-bit float laptop baselines within **0.0043 dB mean**, yielding identical **77.1% keyword classification accuracy**.

### Core Pipeline Parameters

| Parameter | Selected Value | Engineering Rationale |
|---|---|---|
| **Audio Sampling Rate** | `16,000 Hz` | Preserves speech harmonics up to 8 kHz; places 6740 Hz whine below Nyquist |
| **Anti-Aliasing Filter** | `antialias=True` | Attenuates regulator whine from -25.6 dB to -72.3 dB before downsampling |
| **Quantisation Format** | `int16` (`fmt="i16"`) | Provides 75.39 dB dynamic range; matches native ADC bit depth |
| **Scale Factor ($S$)** | `1.0` | Fixed from ADC full-scale rail; prevents clipping speech while minimizing noise |
| **Packet Size** | `320 samples` | Exactly 20 ms of audio (640 B payload); achieves 98.0% wire efficiency |
| **STFT Window / Hop** | `480 / 320 samples` | 30 ms window, 20 ms hop (50 frames per second real-time cadence) |
| **FFT Architecture** | `512-point Radix-2` | In-place Decimation-in-Time with precomputed twiddles and bit-reversal lookup |
| **Mel Filterbank** | `40 bands` (HTK) | Triangular filterbank with sparse non-zero index limits; $10 \cdot \log_{10}$ energy scale |
| **Primary Link** | `COM3` @ `921,600 baud` | Zero dropped bytes, hardware UART flow control, 2.84× margin over real time |

---

## 2. Results at a Glance

<div align="center">

| Metric | Target / Starter | Achieved Result | Status |
|---|---|---|:---:|
| **Total Audio Streamed** | 144 clips (144.0 s) | **144 clips (2,304,000 samples)** | Verified |
| **Wire Payload Size** | 4,608,000 bytes | **4,608,000 bytes (7,200 data pkts)** | 100% |
| **Transport CRC / Frame Loss** | 0 errors | **0 bad CRC, 0 seq gaps, 0 dropped** | Zero Loss |
| **Internal SRAM Recording Cap** | > 100 KB | **138,880 bytes (4.34 s @ 16 kHz)** | Hardware Limit |
| **PSRAM Recording Capacity** | ≥ 4,608,000 bytes | **8,388,608 B (3.65 MB free margin)** | Verified |
| **LittleFS Flash Partition** | ≥ 4.61 MB | **14,548,992 bytes (13.87 MB)** | Custom Table |
| **Power-Cut Persistence** | CRC32 match after replug | **`CRC32: 4cabcf6d` (MATCH = True)** | Verified |
| **On-Board Feature Compute** | ≤ 20,000 µs / frame | **568.0 µs / frame (2.8% CPU budget)** | **3,281× Faster** |
| **FFT Numerical Error vs NumPy** | < 0.01 dB | **0.000099 dB max abs difference** | Floating-Point Parity |
| **Pure Dataset Yield** | 7,056 frames (1,176/class) | **7,056 frames (143 straddling dropped)** | Perfectly Balanced |
| **Sequence Gap Sample Drift** | 0 sample shift | **`shift = 0` samples (`samplePos` fix)** | Verified |
| **Domain Shift (Board vs Laptop)** | < 0.5 dB | **0.0043 dB mean / 0.135 dB max** | Near-Zero Shift |
| **Held-Out Test Accuracy** | Baseline float32 (77.1%) | **77.1% (37/48) — Exact Match** | Zero Penalty |
| **Unfiltered 8 kHz Aliasing Penalty** | Must avoid | **Collapses to 16.7% (random chance)** | Identified & Solved |

<br/>

<img src="m5_classifier_accuracy.png" alt="Classifier accuracy comparison across domain shift configurations" width="75%"/>

</div>

The embedded 16-bit int16 pipeline matches 64-bit float laptop performance with **zero accuracy degradation (77.1%)**, whereas omitting the anti-aliasing filter folds Team 11's 6740 Hz regulator whine into 1260 Hz, collapsing accuracy to random chance (**16.7%**).

---

## 3. System Architecture

<div align="center">
<img src="docs/assets/architecture.svg" alt="System architecture from sensor readings to cloud and edge inference" width="100%"/>
</div>

### End-to-End Processing Pipeline

```mermaid
flowchart TD
    subgraph HOST["Host Workstation (Python 3.10+)"]
        A["team_audio.py<br/>144 clips · 6 classes · 6740 Hz whine"] --> B["Pre-sampling Anti-Alias Filter<br/>Low-pass 0.45·fs, -72.3 dB at Nyquist"]
        B --> C["Linear Quantisation & Framing<br/>int16 S=1.0, 320 samples/pkt, 13 B header"]
        C --> D["board_link.py<br/>Paced UART/USB dispatch + CRC16"]
    end

    subgraph ESP32["ESP32-S3-N16R8 Edge Firmware"]
        D --> E["cmdStream() Packet Validation<br/>CRC16-CCITT check & seq gap detection"]
        E --> F["samplePos Gap Tracking<br/>advance sample counter, prevent drift"]
        F --> G["Ring Buffer (480 samples)<br/>30 ms window, 20 ms hop (50 fps)"]
        
        G --> H["Radix-2 FFT Engine<br/>512-pt, precomputed twiddles, 568 µs"]
        H --> I["Sparse Mel Filterbank<br/>40 triangular bands, 10·log10 scale"]
        I --> J["Feature Dispatch ('F' packet)<br/>181 B wire payload, 9,050 B/s"]
        
        F --> K["8 MB OPI PSRAM<br/>4.61 MB raw audio buffer"]
        K --> L["cmdSave() -> LittleFS Flash<br/>13.87 MB partition, survives power cut"]
    end

    subgraph VERIFY["Verification & Downstream Analysis"]
        J --> M["Straddling Frame Filter<br/>drop 143 clip-boundary frames"]
        M --> N["team_11_dataset.npz<br/>7,056 pure frames (1,176 per class)"]
        N --> O["Domain Shift & Classifier<br/>0.0043 dB shift, 77.1% test accuracy"]
    end

    classDef host fill:#0C1220,stroke:#00D9FF,color:#E6EDF3,stroke-width:2px;
    classDef esp fill:#181224,stroke:#FF6B35,color:#E6EDF3,stroke-width:2px;
    classDef verify fill:#101B17,stroke:#8B5CF6,color:#E6EDF3,stroke-width:2px;
    class A,B,C,D host;
    class E,F,G,H,I,J,K,L esp;
    class M,N,O verify;
```

### Communication & Feature Extraction Sequence

```mermaid
sequenceDiagram
    autonumber
    actor Host as Host PC (board_link.py)
    participant Board as ESP32-S3 (cmdStream)
    participant DSP as DSP Engine (features.h)
    participant Mem as PSRAM & LittleFS Flash

    Host->>Board: Handshake / Info Query
    Board-->>Host: CPU 240 MHz, Heap Free, PSRAM Free (8.35 MB), Flash FS (14.55 MB)

    loop Every 20 ms (7,200 Packets)
        Host->>Board: Audio Packet (320 samples int16 + 13 B Header + CRC16)
        Board->>Board: Verify CRC16 & Check Sequence Continuity
        alt Packet Dropped?
            Board->>Board: samplePos += gap * 320; reset fcount = 0
        end
        Board->>Mem: Append to PSRAM circular buffer
        Board->>DSP: Push 320 samples into Ring Buffer (win=480, hop=320)
        DSP->>DSP: Apply Hann Window & In-Place Radix-2 FFT (568 µs)
        DSP->>DSP: Apply 40 Sparse Mel Filters (10*log10 energy)
        DSP-->>Board: 40 float32 Log-Mel Coefficients
        Board-->>Host: 'F' Frame (181 B: first_sample, us, 40 mels, CRC16)
    end

    Host->>Board: 'S' Save Command
    Board->>Mem: Flush PSRAM to LittleFS (/rec.bin) in 10.23 s
    Board-->>Host: SAVE OK (4,608,000 B, CRC32: 0x4CABCF6D)

    Note over Host,Board: Physical Power Disconnection (Unplug both USB cables for 3s)

    Host->>Board: 'D' Dump Flash Command
    Board->>Mem: Stream /rec.bin from LittleFS
    Board-->>Host: 4,608,000 B (CRC32: 0x4CABCF6D, MATCH = TRUE)
```

---

## 4. Hardware & Board Setup

### Target Hardware: ESP32-S3-DevKitC-1 N16R8

- **SoC:** Espressif ESP32-S3 (Xtensa® dual-core 32-bit LX7 up to 240 MHz).
- **Internal SRAM:** 512 KB total (~300 KB available before allocation).
- **External PSRAM:** **8 MB Octal/OPI PSRAM** (`R8`).
- **External Flash:** **16 MB Quad/QIO SPI Flash** (`N16`).
- **Dual USB-C Ports:**
  - **`COM` Port (Right):** CH343 USB-to-UART bridge chip (`COM3` on test workstation).
  - **`USB` Port (Left):** Native ESP32-S3 USB CDC/JTAG peripheral (`COM10` on test workstation).

### Arduino IDE Tools Configuration

To unlock 8 MB PSRAM and custom Flash partitions, configure **Arduino IDE 2.3+** with **esp32 by Espressif Systems (`v3.3.12`)**:

| Setting | Value | Why It Matters |
|---|---|---|
| **Board** | `ESP32S3 Dev Module` | Enables ESP32-S3-specific memory and peripheral menus |
| **USB CDC On Boot** | `Enabled` | Directs `Serial` to native USB port when connected |
| **CPU Frequency** | `240MHz (WiFi)` | Maximum compute clock for sub-millisecond FFT |
| **Flash Mode** | `QIO 80MHz` | 4-bit high-speed SPI bus for LittleFS throughput |
| **Flash Size** | `16MB (128Mb)` | Configures esptool memory address boundaries |
| **PSRAM** | `OPI PSRAM` | Enables Octal SPI PSRAM mode (without this, PSRAM reports 0 bytes) |
| **Partition Scheme** | `Custom` | Points to `doorbell_board_starter/partitions.csv` |
| **Upload Mode** | `UART0 / Hardware CDC` | Standard serial flashing path |
| **Upload Speed** | `921600` | High-speed firmware flashing |

### Custom Partition Table (`doorbell_board_starter/partitions.csv`)

Default partition schemes either lack a SPIFFS/LittleFS partition or restrict it to 1.4 MB. Team 11 authored a custom partition layout allocating **13.87 MB** to LittleFS:

```csv
# Name,   Type, SubType, Offset,   Size, Flags
nvs,      data, nvs,     0x9000,   0x5000,
otadata,  data, ota,     0xe000,   0x2000,
app0,     app,  ota_0,   0x10000,  0x200000,
spiffs,   data, spiffs,  0x210000, 0xDE0000,
coredump, data, coredump,0xFF0000, 0x10000,
```

- **App Partition (`app0`):** 2.0 MB (`0x200000`) for compiled C++ firmware.
- **LittleFS Partition (`spiffs`):** **13.87 MB (`0xDE0000` = 14,548,992 B)**. Storing all 144 audio clips consumes 4,628,480 bytes, leaving **9.92 MB (68.2%) headroom**.

---

## 5. Mission 1: Transport Pipe & Wire Protocol

<div align="center">
<img src="m1_speed_vs_baud.png" alt="Speed vs Baud for COM3 UART vs COM10 USB CDC" width="49%"/>
<img src="m1_packet_size.png" alt="Packet size vs wire efficiency and throughput" width="49%"/>
</div>

### Wire Protocol Framing

Every audio frame sent from host to microcontroller carries a 13-byte header followed by audio payload:

```text
[ 0xAA 0x55 ] [ Type: 'A' ] [ Seq: 2B ] [ Payload Len: 2B ] [ Reserved: 4B ] [ CRC16: 2B ] [ Payload: N Bytes ]
```

### Measured Port Speed vs Baud Rate

Benchmarked across 3.0 seconds of audio (96,000 bytes, 151 packets) with compute disabled (`feat=0, store="none"`):

| Port / Interface | Configured Baud | Measured Board B/s | Theoretical Max | Error / Loss | Real-Time Margin (16k i16) |
|---|---|---|---|---|:---:|
| `COM3` (CH343 UART) | 115,200 | **11,351.5 B/s** | 11,520 B/s (98.5%) | 0 errors, 0 gaps | 0.35× (Cannot sustain) |
| `COM3` (CH343 UART) | 921,600 | **90,823.1 B/s** | 92,160 B/s (98.5%) | 0 errors, 0 gaps | **2.84× Real-Time** |
| `COM3` (CH343 UART) | 2,000,000 | **191,616.8 B/s** | 200,000 B/s (95.8%) | 0 errors, 0 gaps | **5.99× Real-Time** |
| `COM10` (Native USB CDC) | *Ignored* | **294,478.5 B/s** | ~420,000 B/s | 0 errors, 0 gaps | **9.20× Real-Time** |

### Real-Time Streaming Feasibility (`speed = 1.0`)

| Audio Format & Rate | Wire Data Rate | COM3 @ 115,200 | COM3 @ 921,600 | COM3 @ 2,000,000 | COM10 (Native USB) |
|---|---|:---:|:---:|:---:|:---:|
| `16 kHz float32` | 65,300 B/s | FAIL (Buffer overflow) | PASS (1.39× margin) | PASS (2.93× margin) | PASS |
| `16 kHz int16` (Selected) | **32,650 B/s** | FAIL (Buffer overflow) | **PASS (2.78× margin)** | **PASS (5.87× margin)** | **PASS** |
| `16 kHz int8` | 16,325 B/s | FAIL (Buffer overflow) | PASS (5.56× margin) | PASS (11.7× margin) | PASS |
| `8 kHz int16` | 16,325 B/s | FAIL (Buffer overflow) | PASS (5.56× margin) | PASS (11.7× margin) | PASS |
| `8 kHz int8` | 8,163 B/s | PASS (1.39× margin) | PASS (11.1× margin) | PASS (23.5× margin) | PASS |

> **Key Architectural Takeaway:** `COM3` (hardware UART) scales deterministically with baud rate, achieving 100% reliable transport up to 2,000,000 baud. `COM10` (USB CDC) operates at full USB bus speed regardless of baud settings, but unthrottled bursts (`speed=0` or `speed >= 7.0`) overwhelm the host-side OS write buffer and drop packets (`bad_crc = 28..30`, `seq_gaps = 82`).

### Packet Size vs Protocol Overhead

Measuring wire overhead across varying packet chunk sizes:

| `samples_per_packet` | Payload Bytes | Wire Overhead | Framing Efficiency | Board Throughput (COM3) | Board Throughput (COM10) |
|---|---|---|---|---|---|
| 8 | 16 B | 13 B / packet | 55.17% | 51,120 B/s | 75,810 B/s |
| 64 | 128 B | 13 B / packet | 90.78% | 84,210 B/s | 185,420 B/s |
| **320 (Selected)** | **640 B** | **13 B / packet** | **98.01%** | **90,823 B/s** | **294,478 B/s** |
| 1024 | 2048 B | 13 B / packet | 99.37% | 91,450 B/s | 342,100 B/s |

A packet size of **320 samples (20 ms)** hits the sweet spot: 98.01% wire efficiency with zero latency buffer penalty.

---

## 6. Mission 2: Sampling, Quantisation & Flash Persistence

<div align="center">
<img src="m2_aliasing_spectra.png" alt="Aliasing spectra comparison at 48k, 8k unfiltered, and 8k antialiased" width="49%"/>
<img src="m2_sqnr_vs_scale.png" alt="SQNR vs scale factor for int16 and int8" width="49%"/>
</div>

### Aliasing Analysis: The 6740 Hz Regulator Whine

Team 11's simulated doorbell room acoustic signature contains:
- Switching regulator whine: **6,739.84 Hz** (`amplitude = 0.0535`, -25.59 dB).
- Mains hum: **50.0 Hz** (`amplitude = 0.01`).
- Ambient Gaussian white noise: $\sigma = 0.00748$.

When downsampling from 48 kHz to 8 kHz without filtering:
$$\text{Alias Frequency} = |f_s - f_{\text{whine}}| = |8000 - 6739.84| = \mathbf{1,260.16\text{ Hz}}$$

The high-pitched whine aliases directly into **1,260 Hz** (measured at -25.57 dB), right in the vowel-formant speech band! Enabling the low-pass anti-aliasing filter (`antialias=True`, 0.45·fs cutoff) suppresses the tone to **-72.29 dB** (a **46.7 dB attenuation**), completely neutralizing the alias.

### Quantisation & Signal-to-Quantisation-Noise Ratio (SQNR)

Tested across spoken word clips and pure room background silence:

| Format | Bits | Scale Factor $S$ | Word SQNR | Word Clipping | Silence SQNR | Silence Clipping |
|---|---|---|---|---|---|---|
| **`int16` (Selected)** | **16** | **1.0** | **75.39 dB** | **0.00%** | **72.85 dB** | **0.00%** |
| `int8` | 8 | 1.0 | 27.14 dB | 0.00% | 24.56 dB | 0.00% |
| `int8` | 8 | 0.50 | 33.13 dB | 0.00% | 30.61 dB | 0.00% |
| `int8` | 8 | 0.25 | 24.17 dB | 0.42% | 36.72 dB | 0.00% |
| `int8` | 8 | 0.10 | 9.89 dB | 3.41% | 44.61 dB | 0.00% |
| `int8` | 8 | 0.05 | 6.23 dB | 26.54% | 19.41 dB | 21.80% |

> **Selection Insight:** Setting **`int16` with $S = 1.0$** guarantees 75.39 dB dynamic range and zero clipping without requiring adaptive gain control or guessing incoming loudness ahead of time.

### Storage Capacity & Hierarchy

```text
[ Internal SRAM: 138 KB (4.34 s) ]  <-- Rapid heap fragmentation
        │
        ▼
[ 8 MB OPI PSRAM: 8,388,608 B ]     <-- Active 144-clip buffer (4,608,000 B stored, 3.65 MB free)
        │  (cmdSave() in 10.23 s)
        ▼
[ 13.87 MB LittleFS Flash ]         <-- Persistent non-volatile store (Survives power cuts)
```

1. **Internal SRAM:** Largest contiguous block before heap allocation was 151,540 bytes. After feature pipeline buffers initialized, the maximum stable SRAM buffer was **138,880 bytes (4.34 seconds)**.
2. **8 MB OPI PSRAM:** Provides 8,257,524 bytes contiguous space, storing all 144 clips (**4,608,000 bytes**) with 3.65 MB headroom.
3. **Power-Cut Resilience Verification:**
   - Streamed all 144 clips to PSRAM (`CRC32: 4cabcf6d`).
   - Executed `cmdSave()`: Wrote 4,608,000 bytes to `/rec.bin` in **10.23 seconds** (450.2 KB/s write speed).
   - **Physically unplugged both USB cables for 3 seconds**, cutting all power.
   - Reconnected cables: `psram_crc` reported $N=0$ (wiped clean), while `dump("flash")` streamed all 4,608,000 bytes with **CRC32 `4cabcf6d` (`MATCH = True`)**.

---

## 7. Mission 3: On-Board DSP & Radix-2 FFT Acceleration

<div align="center">
<img src="m3_logmel_classes.png" alt="Log-mel spectrograms for all six classes computed on ESP32-S3" width="90%"/>
</div>

### The Algorithmic Bottleneck: Starter DFT

The starter firmware used a direct matrix Discrete Fourier Transform ($O(N^2)$ complex multiply-accumulates):
- Execution time: **1,863,425.8 µs per frame (~1.86 seconds)**.
- Frame budget: **20,000 µs (20 ms)**.
- Result: **93.2× budget overrun**. The board processed only 16 out of 499 frames before timing out, dropping 483 frames (**96.8% loss**) with a 29.5-second processing lag.

### The Fix: In-Place Radix-2 FFT with Twiddle Precomputation

Team 11 completely rewrote `doorbell_board_starter/features.h` with an optimized DSP engine:
1. **Zero-Padded Radix-2 DIT FFT:** Padded 480-sample Hann windowed frames to 512 points.
2. **Bit-Reversal Permutation Table:** Precomputed $O(1)$ lookup replacing runtime bitwise reversals.
3. **Static Twiddle Tables:** Precalculated $\cos(2\pi k / N)$ and $-\sin(2\pi k / N)$ in Flash.
4. **Sparse Mel Filterbank:** Filter bounds computed dynamically to skip zero-valued filter bins, executing only non-zero multiply-accumulates.

### Benchmark: Starter DFT vs Optimized Radix-2 FFT

| Metric | Starter Direct DFT | Optimized Radix-2 FFT | Improvement |
|---|---|---|:---:|
| **Average Compute Time** | 1,863,425.8 µs | **568.0 µs** | **3,281× Faster** |
| **Maximum Compute Time** | 1,911,865.0 µs | **621.0 µs** | **3,078× Faster** |
| **Share of 20 ms Budget** | 9,317% (Overflow) | **2.84%** | **97.16% Headroom** |
| **Frames Delivered (10 s)** | 16 / 499 (96.8% dropped) | **499 / 499 (0 dropped)** | **100% Real-Time** |
| **Processing Lag (Last Frame)** | 29.56 seconds | **0.0148 seconds** | No Accumulating Lag |
| **Max Difference vs NumPy Float64** | 0.000927 dB | **0.000099 dB** | Float Parity |

### Log-Mel Spectrogram Features

The 40-channel log-mel features computed on-device accurately resolve all acoustic characteristics across classes:
- `on`: High-frequency fricative burst (`/n/`) visible between 2–4 kHz.
- `off`: Broadband unvoiced fricative (`/f/`) extending past 5 kHz.
- `stop`: Unvoiced stop closure gap followed by burst transient.
- `go`: Low-frequency voiced velar stop (`/g/` formant < 500 Hz).
- `_unknown`: Diverse multi-speaker formant trajectories.
- `_silence`: Clean background floor with the 6740 Hz tone distinctly isolated in mel bands 37–38.

---

## 8. Mission 4: Loss Accounting & Dataset Verification

### Sequence Gap Recovery: The `samplePos` Alignment Bug

When packets are dropped over a noisy link, naive sample counting shifts downstream frame indices:
- In testing with simulated drops (`skip=(10, 11, 200)`), the unpatched firmware reported `last first_sample = 158,400` instead of `159,360` (**a -960 sample shift** = 3 dropped packets × 320 samples).
- This shifted all subsequent log-mel frames by 60 ms, completely desynchronizing speech labels from audio events.

**Firmware Solution in `doorbell_board_starter.ino`:**
```cpp
if (st.seq != 0 && pktSeq != (uint16_t)(st.seq + 1)) {
    uint16_t gap = pktSeq - (st.seq + 1);
    st.seq_gaps += gap;
    st.samplePos += (uint32_t)gap * st.pktSamples;  // Keep timeline honest
    st.fcount = 0;                                  // Flush stale ring buffer
}
```

**Verification:** Re-running `skip=(10, 11, 200)` with the fix confirmed:
- `last_first_sample`: **`159,360`**
- `expected_last_unshifted`: **`159,360`**
- `shift_samples`: **`0` (Zero sample drift)**

### 144-Clip Full Stream Results (`speed = 1.0`)

| Parameter | Value | Status |
|---|---|:---:|
| Packets Sent / Received | 7,200 data packets (+1 END) | **7,201 frames_ok** |
| Sequence Gaps / Duplicates | 0 gaps / 0 duplicates | **0 Loss** |
| CRC Checksum Failures | 0 host CRC errors, 0 board CRC errors | **100% Integrity** |
| Audio Samples Processed | 2,304,000 samples (144.0 s) | **143.99 s elapsed** |
| Raw Feature Frames Received | 7,199 frames (49/clip × 144 + 143 boundaries) | **0 Lost** |
| Boundary Straddling Frames Dropped | 143 frames (`first_sample` crossing clip boundary) | Clean Separation |
| **Pure Dataset Frames Saved** | **7,056 frames (1,176 frames per class)** | **Perfect Balance** |

### Saved Dataset Schema (`team_11_dataset.npz`)

| Array Key | Shape | Data Type | Description |
|---|---|---|---|
| `features` | `(7056, 40)` | `float32` | 40 HTK log-mel spectral energy values per frame |
| `labels` | `(7056,)` | `<U8` | Class label (`on`, `off`, `stop`, `go`, `_unknown`, `_silence`) |
| `clip_id` | `(7056,)` | `int32` | Source audio clip ID (0 to 143) |
| `first_sample`| `(7056,)` | `int64` | Exact continuous sample timeline index |

---

## 9. Mission 5: Domain Shift & Classifier Benchmark

<div align="center">
<img src="m5_diff_heatmaps.png" alt="Domain shift difference heatmaps across configurations" width="100%"/>
</div>

### Quantisation & Filtering Domain Shift Analysis

We evaluated frame-by-frame absolute error between the ESP32-S3 edge features and the host float32 baseline across all 144 clips:

| Configuration | Overall Mean Diff | Overall Max Diff | Worst Mel Band | Worst Band Mean | Test Accuracy (48 Clips) |
|---|---|---|---|---|:---:|
| **`16k_i16_S1.0` (Selected)** | **0.0043 dB** | **0.135 dB** | Band 39 | 0.0093 dB | **77.08% (37/48)** |
| `16k_i8_S1.0` | 1.3051 dB | 15.512 dB | Band 39 | 7.5851 dB | 64.58% (31/48) |
| `16k_i8_S0.25` | 1.0587 dB | 34.419 dB | Band 39 | 4.4430 dB | 50.00% (24/48) |
| `8k_i16_noAA` (Aliased) | 8.0777 dB | 49.621 dB | Band 21 | 33.482 dB | **16.67% (8/48)** |
| *Laptop float32 Baseline* | *0.0000 dB* | *0.000 dB* | — | — | **77.08% (37/48)** |

### Per-Class Error Breakdown (`16k_i16_S1.0`)

| Class | Mean Error (dB) | Max Error (dB) | Impact on Class Discrimination |
|---|---|---|---|
| `on` | 0.0041 dB | 0.0682 dB | Negligible (< 0.1 dB) |
| `off` | 0.0043 dB | 0.0701 dB | Negligible (< 0.1 dB) |
| `stop` | 0.0041 dB | 0.0798 dB | Negligible (< 0.1 dB) |
| `go` | 0.0040 dB | 0.1275 dB | Negligible (< 0.15 dB) |
| `_unknown` | 0.0037 dB | 0.1350 dB | Negligible (< 0.15 dB) |
| `_silence` | 0.0054 dB | 0.0919 dB | Negligible (< 0.1 dB) |

### Nearest Centroid Classifier Performance

Trained on 96 clips (4,704 frames) and tested on 48 held-out clips (2,352 frames):
- **Laptop Float32 Baseline:** **77.08% (37/48 correct)**
- **ESP32-S3 `16k_i16_S1.0` Edge Features:** **77.08% (37/48 correct) — Exact Parity**
- **ESP32-S3 `16k_i8_S1.0`:** 64.58% (Quantisation floor obscures silence and band 39)
- **ESP32-S3 `16k_i8_S0.25`:** 50.00% (Harmonic clipping distorts spoken vowel formants)
- **ESP32-S3 `8k_i16_noAA`:** **16.67% (Collapses to 1/6 random chance)** because the 6740 Hz regulator whine aliases to 1260 Hz, injecting a massive **+33.48 dB spike into Mel Band 21** that destroys speech representations.

---

## 10. Edge vs Cloud Trade-Off Analysis

| Engineering Factor | On-Device ESP32-S3 Feature Extraction | Raw Audio Cloud Streaming |
|---|---|---|
| **Transmission Bandwidth** | **9,050 B/s** (40 log-mel floats @ 50 fps) | **32,650 B/s** (16 kHz int16 audio) |
| **Bandwidth Reduction** | **72.3% wire savings** | 0% (High cellular / Wi-Fi load) |
| **User Privacy & Security** | **Raw audio never leaves the device** | Voice audio vulnerable to network interception |
| **Latency to Inference** | **568 µs** (Ready immediately on-chip) | 50–250 ms network round-trip delay |
| **Offline Operation** | **Works 100% during Wi-Fi outages** | Complete system failure on disconnect |
| **Microcontroller Compute** | 2.8% of dual-core Xtensa LX7 clock | 0.1% (Microcontroller acts as dumb pipe) |
| **Battery Life Impact** | Radio active only to send features/commands | Radio transmitter active continuously |

---

## 11. Technology Stack

<div align="center">

<img src="https://img.shields.io/badge/Python-090B10?style=for-the-badge&logo=python&logoColor=00D9FF" alt="Python"/>
<img src="https://img.shields.io/badge/C++-090B10?style=for-the-badge&logo=cplusplus&logoColor=FF6B35" alt="C++"/>
<img src="https://img.shields.io/badge/NumPy-090B10?style=for-the-badge&logo=numpy&logoColor=8B5CF6" alt="NumPy"/>
<img src="https://img.shields.io/badge/ESP32--S3-090B10?style=for-the-badge&logo=espressif&logoColor=FF6B35" alt="ESP32-S3"/>
<img src="https://img.shields.io/badge/Arduino-090B10?style=for-the-badge&logo=arduino&logoColor=00D9FF" alt="Arduino"/>
<img src="https://img.shields.io/badge/LittleFS-090B10?style=for-the-badge&logo=files&logoColor=FF6B35" alt="LittleFS"/>
<img src="https://img.shields.io/badge/Matplotlib-090B10?style=for-the-badge&logo=plotly&logoColor=8B5CF6" alt="Matplotlib"/>
<img src="https://img.shields.io/badge/PySerial-090B10?style=for-the-badge&logo=python&logoColor=00D9FF" alt="PySerial"/>

</div>

| Technology | Role |
|---|---|
| **C / C++ (ESP-IDF / Arduino)** | Firmware implementation of `cmdStream`, PSRAM buffering, LittleFS Flash persistence, and Radix-2 FFT |
| **Python 3.10+** | Test harnesses, link protocol, NumPy DSP reference, loss accounting, and classifier benchmarking |
| **ESP32-S3-N16R8** | Target edge computing silicon: 240 MHz dual-core LX7, 8 MB OPI PSRAM, 16 MB Flash |
| **NumPy** | Discrete signal processing reference: windowing, FFT, mel filterbanks, and nearest-centroid math |
| **PySerial** | Low-latency binary framing, baud rate configuration, and COM port communication |
| **LittleFS** | Power-fail resilient flash file system hosting 13.87 MB persistent audio partition |
| **Matplotlib** | High-resolution publication plots (aliasing spectra, SQNR curves, spectrograms, heatmaps) |
| **ReportLab & PyMuPDF** | Automated PDF technical report compilation (`build_submission.py`) |

---

## 12. Project Structure

```text
Edge_AI_2.0/
├── README.md                               Top-level project documentation
├── TEAMS.csv                               Team registry and assigned acoustic seeds
├── speech_pool.npz                         Raw speech utterances (780 recordings across voices)
├── team_audio.py                           Audio generation harness (6740 Hz whine, hum, noise)
├── board_link.py                           Host-board binary transport protocol and serial link
├── live_demo_check.py                      Two-phase hardware demo (stream/save -> replug -> verify)
├── build_submission.py                     Builds official submission folder, PDF report, and zip
├── data_card.md                            Dataset documentation for team_11_dataset.npz
├── commitment_memo.md                      Executive hardware/firmware configuration memo
│
├── doorbell_board_starter/                 ESP32-S3 Firmware
│   ├── doorbell_board_starter.ino          Main sketch (cmdStream, cmdSave, samplePos gap tracking)
│   ├── features.h                          Optimized Radix-2 FFT and sparse Mel filterbank
│   └── partitions.csv                      Custom partition table (2 MB App + 13.87 MB LittleFS)
│
├── missions/                               Modular Mission Scripts & Reports
│   ├── mission_1/                          Mission 1: The Pipe (Baud sweeps, packet sizes)
│   ├── mission_2/                          Mission 2: Sampling, Quantisation & Flash Storage
│   ├── mission_3/                          Mission 3: On-Board DSP & Fast Radix-2 FFT
│   ├── mission_4/                          Mission 4: Loss Accounting & Dataset Assembly
│   └── mission_5/                          Mission 5: Domain Shift & Keyword Classifier
│
├── team_11_module2/                        Official Packaged Submission Folder
│   ├── Team_11_Module2_Report.pdf          Complete technical report
│   ├── team_11_dataset.npz                 Extracted pure dataset (7,056 frames)
│   └── doorbell_board_starter/             Firmware with TOOLS_SETTINGS.txt
│
├── team_11_module2.zip                     Distribution zip file
├── team_11_dataset.npz                     Top-level dataset copy
└── docs/
    └── assets/                             Hero banner, architecture diagrams, and charts
```

---

## 13. Installation and Execution

### Prerequisites

- Python 3.10 or newer
- Arduino IDE 2.3+ with `esp32` by Espressif Systems (`v3.3.12`)
- One ESP32-S3-DevKitC-1 N16R8 with dual USB-C cables

```bash
# Clone the repository
git clone https://github.com/prajwalau2006-gif/Edge_ai_team_11_Assignment_2.git
cd Edge_ai_team_11_Assignment_2

# Install dependencies
pip install numpy pyserial matplotlib reportlab pymupdf
```

### Flash the Firmware

1. Open `doorbell_board_starter/doorbell_board_starter.ino` in Arduino IDE.
2. Configure **Tools** per [Section 4](#4-hardware--board-setup):
   - Board: `ESP32S3 Dev Module`
   - USB CDC On Boot: `Enabled`
   - PSRAM: `OPI PSRAM`
   - Partition Scheme: `Custom` (uses `doorbell_board_starter/partitions.csv`)
3. Upload to `COM3` (CH343 UART). **Close Arduino IDE** after flashing so Python can open the port!

### Verify Board & Ports

```bash
python board_link.py ports
python board_link.py --port COM3 info
python board_link.py --port COM10 info
```

### Run Live Two-Phase Hardware Verification

```bash
# Phase 1: Stream 144 clips to PSRAM and persist to LittleFS Flash
python live_demo_check.py --phase stream_save --port COM3

# -> Physically unplug BOTH USB cables for 3 seconds, then replug

# Phase 2: Verify PSRAM is wiped and Flash preserves all 4.61 MB with CRC match
python live_demo_check.py --phase verify_after_replug --port COM3
```

### Reproduce Missions 1 Through 5

```bash
# Mission 1: Benchmark baud rates and packet sizes
python mission1_pipe.py

# Mission 2: Measure SQNR, aliasing, and test Flash persistence
python mission2_storage.py --part A --port COM3
python mission2_storage.py --part B --port COM3
# Unplug both cables for 3s, replug, then run:
python mission2_storage.py --part C --port COM3

# Mission 3: Benchmark Radix-2 FFT vs starter DFT
python mission3_features.py --stage fast

# Mission 4: Verify samplePos tracking and assemble 7,056-frame dataset
python mission4_accounting.py --stage final

# Mission 5: Compute domain shift heatmaps and train classifier
python mission5_domain_shift.py

# Recompile the PDF report and submission bundle anytime
python build_submission.py
```

---

## 14. Troubleshooting & Gotchas

| Issue Encountered | Root Cause | Exact Solution |
|---|---|---|
| `Board: "ESP32 Dev Module"` | Selected generic ESP32 instead of S3; PSRAM/CDC menus missing | Set Board to **`ESP32S3 Dev Module`** |
| `ERR no psram` | PSRAM defaults to Disabled in Arduino IDE | In Tools, set **`PSRAM: OPI PSRAM`** |
| `ERR alloc sram want=161280` | Internal SRAM fragmented by heap allocation | Set SRAM recording cap to **`138,880 bytes`** (or buffer in PSRAM) |
| `esptool` upload error on `16M ESP SR` | Preset scheme expects non-existent `srmodels.bin` | Set **`Partition Scheme: Custom`** using `partitions.csv` |
| PowerShell `<COM_PORT>` error | `<` is interpreted as a redirection operator | Pass literal port: `python board_link.py --port COM3 info` |
| Native USB drops packets at `speed=0` | OS buffers drain faster than TinyUSB endpoint loop | Throttle native USB or use **`COM3` (UART)** at 921,600 / 2,000,000 baud |
| Sequence gaps cause -960 sample shift | Firmware failed to advance timeline on dropped packet | Added **`st.samplePos += gap * st.pktSamples`** in `doorbell_board_starter.ino` |

---

## 15. Limitations & Prohibited Uses

- **Synthetic Acoustic Room Model:** Audio clips are synthesized with deterministic room acoustic parameters (regulator whine at 6,739.84 Hz, 50 Hz hum, and Gaussian noise). Real doorbells encounter variable wind noise, multi-path reverberation, and non-stationary acoustic spikes.
- **Single-Word Isolated Utterances:** Dataset utterances are isolated 1-second recordings; continuous streaming speech with overlapping words requires an upstream Voice Activity Detector (VAD).
- **Prohibited Uses:** This dataset and pipeline are designed specifically for embedded keyword spotting front-ends and DSP fidelity benchmarks; they are **not** intended for general open-vocabulary speech recognition or commercial far-field wake-word deployment without hardware acoustic enclosure tuning.

---

## 16. Future Improvements

- **On-Device INT8 Neural Network Classifier:** Deploy a lightweight depthwise-separable convolutional network (e.g., via TensorFlow Lite for Microcontrollers or ESP-DL) directly on the second Xtensa LX7 core to classify the 40 log-mel features in < 5 ms.
- **Hardware I2S MEMS Integration:** Connect a physical digital microphone (e.g., INMP441 or ICS-43434) via I2S DMA, eliminating the host serial streaming link.
- **Low-Power Wake-on-Sound (VAD):** Implement an ultra-low-power energy-threshold Voice Activity Detector to keep the SoC in deep sleep (< 10 µA) until acoustic energy exceeds the ambient noise floor.

---

## 17. Reproducibility

1. Use `data/TEAMS.csv` with `team=11` to deterministically regenerate identical audio clips via `team_audio.py 11`.
2. Configure Arduino IDE tools settings exactly as documented in [Section 4](#4-hardware--board-setup).
3. The expected Flash LittleFS CRC32 across all 144 clips is:
   $$\mathbf{\text{CRC32}} = \mathbf{\text{0x4CABCF6D}} \quad (1,286,328,173)$$
4. Run `python live_demo_check.py --phase stream_save --port COM3` followed by `python live_demo_check.py --phase verify_after_replug --port COM3` to replicate the zero-loss verification.

---

## 18. Credits

**Team 11 (`GigaChad`)**  
Department of Electronics and Communication Engineering  
Course: **AI255TBD Edge AI — Module 2: "The Doorbell's Ears"**  
Institution: **RV College of Engineering (RVCE)**

| Team Member | Role | Primary Contributions |
|---|---|---|
| **Lalan P** | Builder | Radix-2 FFT optimization, `features.h` sparse filterbank, C++ firmware |
| **Dhanush K M** | Measurer | Hardware transport sweeps (`mission1_pipe.py`), SQNR sweeps, LittleFS Flash partitioning |
| **Likhith Raj** | Skeptic | Sequence gap analysis, `samplePos` bug discovery & verification, domain shift validation |
| **Manish Shanmukhagouda Hiregoudar** | Scribe | Dataset assembly (`team_11_dataset.npz`), data card, technical documentation & reports |

Repository: [github.com/prajwalau2006-gif/Edge_ai_team_11_Assignment_2](https://github.com/prajwalau2006-gif/Edge_ai_team_11_Assignment_2)

<div align="center">

<sub>Special thanks and great learning impact from the great **Aditya M D**.</sub>

</div>
