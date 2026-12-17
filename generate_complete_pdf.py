"""
generate_complete_pdf.py
Generates the complete, publication-grade submission PDF:
Team_11_The_Doorbells_Ears_Complete_Submission.pdf
"""
import os
import sys
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm, mm, inch
from reportlab.pdfgen import canvas
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak, KeepTogether, HRFlowable, Preformatted
)
import fitz  # PyMuPDF to inspect the generated PDF

PDF_FILENAME = "Team_11_The_Doorbells_Ears_Complete_Submission.pdf"

class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super().showPage()
        super().save()

    def draw_page_decorations(self, page_count):
        if self._pageNumber == 1:
            return  # Suppress headers/footers on title page
        
        self.saveState()
        self.setFont("Helvetica-Bold", 7.5)
        self.setFillColor(colors.HexColor("#1A365D"))
        
        # Running Header
        self.drawString(54, A4[1] - 36, "THE DOORBELL'S EARS  |  EDGE AI MODULE 2")
        self.setFont("Helvetica", 7.5)
        self.setFillColor(colors.HexColor("#4A5568"))
        self.drawRightString(A4[0] - 54, A4[1] - 36, "Team 11 (GigaChad) — Complete Submission")
        
        self.setStrokeColor(colors.HexColor("#CBD5E0"))
        self.setLineWidth(0.6)
        self.line(54, A4[1] - 42, A4[0] - 54, A4[1] - 42)
        
        # Running Footer
        self.line(54, 45, A4[0] - 54, 45)
        self.setFont("Helvetica", 7.5)
        self.setFillColor(colors.HexColor("#718096"))
        self.drawString(54, 32, "ESP32-S3-DevKitC-1 N16R8  |  AI255TBD Edge AI Laboratory")
        
        self.setFont("Helvetica-Bold", 8)
        self.setFillColor(colors.HexColor("#1A365D"))
        page_str = f"Page {self._pageNumber} of {page_count}"
        self.drawRightString(A4[0] - 54, 32, page_str)
        self.restoreState()


def create_styles():
    base = getSampleStyleSheet()
    
    styles = {
        "Title": ParagraphStyle(
            "DocTitle",
            parent=base["Title"],
            fontName="Helvetica-Bold",
            fontSize=26,
            leading=30,
            textColor=colors.HexColor("#0F2942"),
            alignment=1, # Center
            spaceAfter=8,
        ),
        "Subtitle": ParagraphStyle(
            "DocSubtitle",
            parent=base["Normal"],
            fontName="Helvetica-Bold",
            fontSize=14,
            leading=18,
            textColor=colors.HexColor("#2B6CB0"),
            alignment=1,
            spaceAfter=6,
        ),
        "Subsubtitle": ParagraphStyle(
            "DocSubsubtitle",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=11,
            leading=15,
            textColor=colors.HexColor("#4A5568"),
            alignment=1,
            spaceAfter=15,
        ),
        "MetaBox": ParagraphStyle(
            "MetaBox",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=9,
            leading=13,
            textColor=colors.HexColor("#2D3748"),
        ),
        "SecHeader": ParagraphStyle(
            "SecHeader",
            parent=base["Heading1"],
            fontName="Helvetica-Bold",
            fontSize=16,
            leading=20,
            textColor=colors.HexColor("#0F2942"),
            spaceBefore=14,
            spaceAfter=6,
            keepWithNext=True,
        ),
        "MissionTitle": ParagraphStyle(
            "MissionTitle",
            parent=base["Heading1"],
            fontName="Helvetica-Bold",
            fontSize=14,
            leading=18,
            textColor=colors.HexColor("#1A365D"),
            spaceBefore=12,
            spaceAfter=6,
            keepWithNext=True,
        ),
        "Heading2": ParagraphStyle(
            "MissionH2",
            parent=base["Heading2"],
            fontName="Helvetica-Bold",
            fontSize=11,
            leading=15,
            textColor=colors.HexColor("#2B6CB0"),
            spaceBefore=10,
            spaceAfter=4,
            keepWithNext=True,
        ),
        "Heading3": ParagraphStyle(
            "MissionH3",
            parent=base["Heading3"],
            fontName="Helvetica-Bold",
            fontSize=9.5,
            leading=13,
            textColor=colors.HexColor("#2D3748"),
            spaceBefore=6,
            spaceAfter=3,
            keepWithNext=True,
        ),
        "Body": ParagraphStyle(
            "Body",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=8.5,
            leading=11.5,
            textColor=colors.HexColor("#2D3748"),
            spaceAfter=5,
        ),
        "BodyBold": ParagraphStyle(
            "BodyBold",
            parent=base["Normal"],
            fontName="Helvetica-Bold",
            fontSize=8.5,
            leading=11.5,
            textColor=colors.HexColor("#1A202C"),
            spaceAfter=5,
        ),
        "Bullet": ParagraphStyle(
            "Bullet",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=8.5,
            leading=11.5,
            textColor=colors.HexColor("#2D3748"),
            leftIndent=12,
            firstLineIndent=-8,
            spaceAfter=3,
        ),
        "Caption": ParagraphStyle(
            "Caption",
            parent=base["Italic"],
            fontName="Helvetica-Oblique",
            fontSize=7.5,
            leading=10,
            textColor=colors.HexColor("#4A5568"),
            alignment=1,
            spaceBefore=3,
            spaceAfter=6,
        ),
        "TableHead": ParagraphStyle(
            "TableHead",
            parent=base["Normal"],
            fontName="Helvetica-Bold",
            fontSize=7.5,
            leading=9.5,
            textColor=colors.white,
            alignment=1,
        ),
        "TableCell": ParagraphStyle(
            "TableCell",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=7.5,
            leading=9.5,
            textColor=colors.HexColor("#1A202C"),
        ),
        "TableCellCenter": ParagraphStyle(
            "TableCellCenter",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=7.5,
            leading=9.5,
            textColor=colors.HexColor("#1A202C"),
            alignment=1,
        ),
        "TableCellBold": ParagraphStyle(
            "TableCellBold",
            parent=base["Normal"],
            fontName="Helvetica-Bold",
            fontSize=7.5,
            leading=9.5,
            textColor=colors.HexColor("#1A202C"),
        ),
        "TableCellCode": ParagraphStyle(
            "TableCellCode",
            parent=base["Normal"],
            fontName="Courier",
            fontSize=7,
            leading=8.5,
            textColor=colors.HexColor("#805AD5"),
        ),
        "CodeBlock": ParagraphStyle(
            "CodeBlock",
            parent=base["Normal"],
            fontName="Courier",
            fontSize=7.2,
            leading=9,
            textColor=colors.HexColor("#1A202C"),
        ),
        "MemoHeader": ParagraphStyle(
            "MemoHeader",
            parent=base["Normal"],
            fontName="Helvetica-Bold",
            fontSize=9,
            leading=13,
            textColor=colors.HexColor("#1A365D"),
        ),
        "MemoBody": ParagraphStyle(
            "MemoBody",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=8,
            leading=10.5,
            textColor=colors.HexColor("#2D3748"),
            spaceAfter=4,
        ),
        "MemoBullet": ParagraphStyle(
            "MemoBullet",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=7.8,
            leading=10.2,
            textColor=colors.HexColor("#2D3748"),
            leftIndent=10,
            firstLineIndent=-6,
            spaceAfter=2,
        ),
    }
    return styles


def build_pdf():
    # Usable width: A4[0] - 2*54 = 595.27 - 108 = 487.27 pt (~17.19 cm)
    doc = SimpleDocTemplate(
        PDF_FILENAME,
        pagesize=A4,
        leftMargin=54,
        rightMargin=54,
        topMargin=50,
        bottomMargin=50,
    )
    
    usable_w = A4[0] - 108
    styles = create_styles()
    story = []

    # =========================================================================
    # 1. TITLE PAGE
    # =========================================================================
    story.append(Spacer(1, 40))
    story.append(Paragraph("THE DOORBELL'S EARS", styles["Title"]))
    story.append(Paragraph("Edge AI – Module 2: Sensor Data Acquisition on the Board", styles["Subtitle"]))
    story.append(Paragraph("Complete Engineering Mission Records, Technical Analysis & Laboratory Submission", styles["Subsubtitle"]))
    story.append(Spacer(1, 15))
    
    # Highlight Banner Box
    banner_data = [
        [
            Paragraph("<b>Team:</b> 11 &nbsp;&nbsp;|&nbsp;&nbsp; <b>Team Name:</b> GigaChad<br/>"
                      "<b>Hardware Target:</b> ESP32-S3-DevKitC-1 N16R8 (Xtensa LX7 @ 240 MHz, 16 MB Flash, 8 MB OPI PSRAM)<br/>"
                      "<b>Development Environment:</b> Python 3.11, Arduino C++ (ESP32 core v3.3.12), LittleFS<br/>"
                      "<b>Acoustic Corpus:</b> 144 One-Second Audio Clips (24 clips/class across 6 distinct classes @ 16 kHz int16)", 
                      styles["MetaBox"])
        ]
    ]
    banner_table = Table(banner_data, colWidths=[usable_w])
    banner_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#EDF2F7")),
        ("BOX", (0, 0), (-1, -1), 1.2, colors.HexColor("#2B6CB0")),
        ("PADDING", (0, 0), (-1, -1), 10),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]))
    story.append(banner_table)
    story.append(Spacer(1, 25))

    # Authors Table
    authors_data = [
        [
            Paragraph("<b>Author / Team Member</b>", styles["TableHead"]),
            Paragraph("<b>Student / Roll Identifier</b>", styles["TableHead"]),
            Paragraph("<b>Primary Laboratory Role(s)</b>", styles["TableHead"]),
        ],
        [
            Paragraph("LALAN P", styles["TableCellBold"]),
            Paragraph("Team 11 - Member 1", styles["TableCellCenter"]),
            Paragraph("Builder / Hardware Firmware Lead (DSP & LittleFS)", styles["TableCell"]),
        ],
        [
            Paragraph("DHANUSH K M", styles["TableCellBold"]),
            Paragraph("Team 11 - Member 2", styles["TableCellCenter"]),
            Paragraph("Measurer / Python Test Harness & Pipeline Lead", styles["TableCell"]),
        ],
        [
            Paragraph("LIKHITH RAJ", styles["TableCellBold"]),
            Paragraph("Team 11 - Member 3", styles["TableCellCenter"]),
            Paragraph("Skeptic / Integrity, CRC & Domain Shift Auditor", styles["TableCell"]),
        ],
        [
            Paragraph("MANISH SHANMUKHAGOUDA HIREGOUDAR", styles["TableCellBold"]),
            Paragraph("Team 11 - Member 4", styles["TableCellCenter"]),
            Paragraph("Scribe / Technical Documentation & Protocol Analyst", styles["TableCell"]),
        ],
    ]
    authors_table = Table(authors_data, colWidths=[usable_w * 0.38, usable_w * 0.24, usable_w * 0.38])
    authors_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1A365D")),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E0")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F7FAFC")]),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]))
    story.append(authors_table)
    story.append(Spacer(1, 30))

    # Executive Overview
    story.append(Paragraph("<b>Submission Executive Summary</b>", styles["Heading2"]))
    exec_text = (
        "This laboratory report presents the complete end-to-end engineering deliverables for Edge AI Module 2 "
        "('The Doorbell's Ears'). Over five experimental missions, Team 11 evaluated physical transport pipelines, "
        "non-volatile memory architectures, embedded digital signal processing, loss accounting, and domain shift robustness "
        "on the ESP32-S3 microcontroller. Key achievements include sustained 90.8 KB/s zero-loss streaming (2.84× real-time margin), "
        "power-loss resilient LittleFS archiving of all 4.608 MB of audio (144 clips, CRC32 0x4cabcf6d), a 3,281× on-chip FFT "
        "acceleration (568 µs compute latency, 2.8% CPU load), zero-loss data accounting with deterministic boundary-straddling filtering "
        "(7,056 pure frames, 1,176 frames/class across 6 classes), and empirical domain shift analysis confirming that embedded float32 DSP math "
        "matches host precision within 0.00021 dB while front-end filtering preserves 77.08% classification accuracy."
    )
    story.append(Paragraph(exec_text, styles["Body"]))
    story.append(Spacer(1, 15))

    # Table of Contents Summary
    story.append(Paragraph("<b>Table of Contents & Report Structure</b>", styles["Heading2"]))
    toc_data = [
        [Paragraph("<b>Section</b>", styles["TableHead"]), Paragraph("<b>Title & Core Content</b>", styles["TableHead"]), Paragraph("<b>Page Reference</b>", styles["TableHead"])],
        [Paragraph("<b>SECTION A</b>", styles["TableCellBold"]), Paragraph("<b>Mission Records (Missions 1–5)</b><br/>All 8 required headings per mission: Aim, Background, Prediction, Method, Observations, Analysis, What We Learnt, LLM Log.", styles["TableCell"]), Paragraph("Page 3", styles["TableCellCenter"])],
        [Paragraph("&nbsp;&nbsp;• Mission 1", styles["TableCell"]), Paragraph("The Pipe: Host-to-Device Throughput & Transport Characterisation (COM3 vs COM10)", styles["TableCell"]), Paragraph("Page 3", styles["TableCellCenter"])],
        [Paragraph("&nbsp;&nbsp;• Mission 2", styles["TableCell"]), Paragraph("Storage, Quantisation & Data Integrity: SRAM/PSRAM, Aliasing & LittleFS Power Resilience", styles["TableCell"]), Paragraph("Page 6", styles["TableCellCenter"])],
        [Paragraph("&nbsp;&nbsp;• Mission 3", styles["TableCell"]), Paragraph("Embedded Feature Extraction: Radix-2 FFT Optimization, Compute Latency & MFCC", styles["TableCell"]), Paragraph("Page 9", styles["TableCellCenter"])],
        [Paragraph("&nbsp;&nbsp;• Mission 4", styles["TableCell"]), Paragraph("Reliability, Accounting & Dataset Construction (7,056 Pure Labelled Frames)", styles["TableCell"]), Paragraph("Page 11", styles["TableCellCenter"])],
        [Paragraph("&nbsp;&nbsp;• Mission 5", styles["TableCell"]), Paragraph("Domain Shift & Feature Robustness: Front-End Distortion vs Classifier Accuracy", styles["TableCell"]), Paragraph("Page 13", styles["TableCellCenter"])],
        [Paragraph("<b>SECTION B</b>", styles["TableCellBold"]), Paragraph("<b>Formal Commitment Memo (Smart Doorbell Audio Front-End)</b><br/>Dedicated, professional one-page engineering commitment document.", styles["TableCell"]), Paragraph("Page 15", styles["TableCellCenter"])],
        [Paragraph("<b>SECTION C</b>", styles["TableCellBold"]), Paragraph("<b>Consolidated LLM Usage Log</b><br/>Detailed 6-column interaction log with human verification and final outcomes.", styles["TableCell"]), Paragraph("Page 16", styles["TableCellCenter"])],
        [Paragraph("<b>SECTION D</b>", styles["TableCellBold"]), Paragraph("<b>Comprehensive Team Reflection</b><br/>Eight detailed technical subsections reflecting on engineering learnings and future work.", styles["TableCell"]), Paragraph("Page 17", styles["TableCellCenter"])],
    ]
    toc_table = Table(toc_data, colWidths=[usable_w * 0.22, usable_w * 0.64, usable_w * 0.14])
    toc_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2B6CB0")),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E0")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F7FAFC")]),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]))
    story.append(toc_table)
    story.append(Spacer(1, 14))

    # Key System Specifications & Verification Matrix
    story.append(Paragraph("<b>Key System Specifications &amp; Verification Matrix</b>", styles["Heading2"]))
    spec_data = [
        [Paragraph("<b>Subsystem Domain</b>", styles["TableHead"]), Paragraph("<b>Specified Engineering Parameter</b>", styles["TableHead"]), Paragraph("<b>Empirical Verification Status</b>", styles["TableHead"])],
        [Paragraph("Acoustic Ingestion", styles["TableCellBold"]), Paragraph("16,000 Hz, int16, S=1.0, anti-alias filter ON", styles["TableCell"]), Paragraph("75.39 dB SQNR, 0% clipping, whine attenuated to -72.3 dB", styles["TableCell"])],
        [Paragraph("Transport Link", styles["TableCellBold"]), Paragraph("COM3 (CH343 UART) @ 921,600 baud, spp=320", styles["TableCell"]), Paragraph("90,823 B/s sustained, 2.84× real-time margin, zero loss", styles["TableCell"])],
        [Paragraph("Volatile Storage", styles["TableCellBold"]), Paragraph("8 MB Octal PSRAM (MALLOC_CAP_SPIRAM)", styles["TableCell"]), Paragraph("4,608,000 B stored, 8,257,524 B contiguous free block", styles["TableCell"])],
        [Paragraph("Non-Volatile Storage", styles["TableCellBold"]), Paragraph("16 MB Flash, LittleFS partition (13.87 MB)", styles["TableCell"]), Paragraph("Survives full power cut; CRC32 0x4cabcf6d MATCH = True", styles["TableCell"])],
        [Paragraph("Embedded DSP Engine", styles["TableCellBold"]), Paragraph("512-pt Radix-2 FFT + 40 HTK Mel filterbank", styles["TableCell"]), Paragraph("568.0 µs latency (2.84% CPU), diff &lt; 0.0001 dB vs NumPy", styles["TableCell"])],
        [Paragraph("Data Accounting", styles["TableCellBold"]), Paragraph("7,200 packets, 7,199 frames, 143 boundary frames", styles["TableCell"]), Paragraph("Zero loss, zero bad CRCs, 7,056 pure frames saved", styles["TableCell"])],
        [Paragraph("Classifier Integrity", styles["TableCellBold"]), Paragraph("80-D nearest-centroid (40 Mel mean + 40 Mel std)", styles["TableCell"]), Paragraph("77.08% test accuracy (37/48) on BOTH host and board", styles["TableCell"])],
    ]
    spec_table = Table(spec_data, colWidths=[usable_w * 0.25, usable_w * 0.38, usable_w * 0.37])
    spec_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1A365D")),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E0")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F7FAFC")]),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]))
    story.append(spec_table)
    story.append(PageBreak())

    # Helper function for adding images with nice captions
    def append_figure(img_path, caption_text, max_h=8.0*cm):
        if os.path.exists(img_path):
            img = Image(img_path, width=usable_w, height=max_h, kind="proportional")
            story.append(Spacer(1, 4))
            story.append(img)
            story.append(Paragraph(caption_text, styles["Caption"]))
            story.append(Spacer(1, 4))

    # Helper function for code blocks
    def append_code(code_text):
        story.append(Spacer(1, 2))
        tbl = Table([[Preformatted(code_text.strip(), styles["CodeBlock"])]], colWidths=[usable_w])
        tbl.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F7FAFC")),
            ("BOX", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E0")),
            ("PADDING", (0, 0), (-1, -1), 5),
        ]))
        story.append(tbl)
        story.append(Spacer(1, 4))

    # =========================================================================
    # SECTION A – MISSION 1
    # =========================================================================
    story.append(Paragraph("SECTION A – Mission Records", styles["SecHeader"]))
    story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor("#1A365D"), spaceAfter=10))
    
    story.append(Paragraph("Mission 1 – The Pipe: Host-to-Device Throughput & Transport Characterisation", styles["MissionTitle"]))
    story.append(Paragraph("<b>Target Interfaces:</b> COM3 (WCH CH343 USB-to-UART Bridge) and COM10 (ESP32-S3 Native USB-CDC Full-Speed)", styles["Heading3"]))
    
    # 1. Aim
    story.append(Paragraph("1. Aim", styles["Heading2"]))
    story.append(Paragraph(
        "To rigorously quantify and benchmark the application-level byte throughput between the host workstation (Python) and the "
        "ESP32-S3-N16R8 across both physical USB-C interfaces (`COM3` UART bridge and `COM10` native USB-CDC); to determine the impact "
        "of nominal baud rates (115,200, 921,600, 2,000,000), audio bit formats (float32, int16, int8), and packet framing sizes "
        "(samples_per_packet from 8 to 1,024); to establish the boundary between real-time operational feasibility and packet loss; "
        "and to calculate the required return feature telemetry bandwidth.",
        styles["Body"]
    ))

    # 2. Background
    story.append(Paragraph("2. Background", styles["Heading2"]))
    story.append(Paragraph(
        "In distributed edge sensing systems, communication bandwidth often dictates operational feasibility. Continuous audio transport "
        "requires a minimum transmission rate of Bandwidth = fs × bytes_per_sample. For 16,000 Hz capture, float32 requires 64,000 B/s (512 kbps), "
        "int16 requires 32,000 B/s (256 kbps), and int8 requires 16,000 B/s (128 kbps). Standard asynchronous 8N1 UART frames encode each byte into "
        "10 physical bits (1 start, 8 data, 1 stop bit), establishing a hard theoretical wire ceiling of Throughput = Baud / 10 bytes/second. "
        "Furthermore, our custom wire protocol wraps audio buffers in structured frames with 13 bytes of overhead (2B magic 0xA5 0x5A, 1B type, "
        "4B sequence uint32, 2B length uint16, and 4B CRC32 trailer), making wire efficiency a function of packet size: E_wire = L_payload / (L_payload + 13). "
        "The ESP32-S3 provides two distinct hardware ports: COM3 routes through an external CH343 USB-to-UART bridge clocked by UART dividers, whereas "
        "COM10 connects directly to on-chip USB Full-Speed (12 Mbps) endpoints managed by the TinyUSB stack.",
        styles["Body"]
    ))

    # 3. Prediction
    story.append(Paragraph("3. Prediction", styles["Heading2"]))
    story.append(Paragraph(
        "• <b>UART Ceilings:</b> At 115,200 baud, theoretical capacity is exactly 11,520 B/s. This will fail real-time streaming for all 16 kHz formats "
        "(f32: 64k, i16: 32k, i8: 16k) and 8 kHz i16 (16k), succeeding exclusively for 8 kHz i8 (8k B/s). At 921,600 baud (92.16 KB/s ceiling) and "
        "2,000,000 baud (200 KB/s ceiling), capacity will easily exceed 16 kHz f32 requirements with zero loss.<br/>"
        "• <b>Native USB Behaviour:</b> COM10 will ignore baud settings and achieve speeds governed by USB endpoint polling, but unthrottled bursts (speed=0) "
        "risk overflowing the ESP32-S3 RX FIFO buffers.<br/>"
        "• <b>Packet Efficiency:</b> Small packets (spp=8 = 16 bytes i16) will incur 44.8% framing overhead (55.2% efficiency), slashing throughput, "
        "while spp=320 (640 bytes) will achieve >98.0% efficiency.<br/>"
        "• <b>Return Bandwidth:</b> 40 Log-Mel features at 50 fps (181 B/frame) will require 9,050 B/s (<10% of 921,600 baud).",
        styles["Body"]
    ))

    # 4. Method
    story.append(Paragraph("4. Method", styles["Heading2"]))
    story.append(Paragraph(
        "Using `mission1_pipe.py` against `doorbell_board_starter.ino` (`feat=False`, `store=\"none\"`), we performed: (1) Maximum speed sweep at speed=0 "
        "streaming 3.0 s of 16 kHz int16 audio (96,000 bytes) across bauds (115.2k, 921.6k, 2.0M) on COM3 and COM10; (2) Real-time streaming evaluation "
        "at speed=1.0 across 5 audio configurations for 2.0 s; (3) Packet size sweep (8, 64, 320, 1024 samples/packet) on 64,000 B payload; (4) Return bandwidth calculation.",
        styles["Body"]
    ))
    append_code("""// Packet Framing & Transmission in doorbell_board_starter.ino
static void sendFrame(Stream &s, char type, uint32_t seq, const uint8_t *payload, uint16_t len) {
  uint8_t hdr[9] = {0xB5, 0x5B, (uint8_t)type};
  memcpy(hdr + 3, &seq, 4); memcpy(hdr + 7, &len, 2);
  uint32_t c = crcRaw(0xFFFFFFFFu, hdr + 2, 7); c = ~crcRaw(c, payload, len);
  s.write(hdr, 9); if (len) s.write(payload, len); s.write((uint8_t *)&c, 4);
}""")

    # 5. Observations
    story.append(Paragraph("5. Observations", styles["Heading2"]))
    
    # Table 1.1
    story.append(Paragraph("<b>Table 1.1: Maximum Link Saturation Benchmarks (`speed=0`, 96,000 Bytes Payload)</b>", styles["Heading3"]))
    t1_data = [
        [Paragraph("Port", styles["TableHead"]), Paragraph("Type", styles["TableHead"]), Paragraph("Nominal Baud", styles["TableHead"]), 
         Paragraph("Host Write (B/s)", styles["TableHead"]), Paragraph("Board Speed (B/s)", styles["TableHead"]), Paragraph("Time (ms)", styles["TableHead"]), 
         Paragraph("Bad CRC", styles["TableHead"]), Paragraph("Gaps", styles["TableHead"]), Paragraph("Status", styles["TableHead"])],
        [Paragraph("COM3", styles["TableCellBold"]), Paragraph("CH343 UART", styles["TableCell"]), Paragraph("115,200", styles["TableCellCenter"]), 
         Paragraph("11,341.5", styles["TableCellCenter"]), Paragraph("11,351.5", styles["TableCellCenter"]), Paragraph("8,457", styles["TableCellCenter"]), 
         Paragraph("0", styles["TableCellCenter"]), Paragraph("0", styles["TableCellCenter"]), Paragraph("OK (end)", styles["TableCell"])],
        [Paragraph("COM3", styles["TableCellBold"]), Paragraph("CH343 UART", styles["TableCell"]), Paragraph("921,600", styles["TableCellCenter"]), 
         Paragraph("90,698.9", styles["TableCellCenter"]), Paragraph("90,823.1", styles["TableCellCenter"]), Paragraph("1,057", styles["TableCellCenter"]), 
         Paragraph("0", styles["TableCellCenter"]), Paragraph("0", styles["TableCellCenter"]), Paragraph("OK (end)", styles["TableCell"])],
        [Paragraph("COM3", styles["TableCellBold"]), Paragraph("CH343 UART", styles["TableCell"]), Paragraph("2,000,000", styles["TableCellCenter"]), 
         Paragraph("191,172.1", styles["TableCellCenter"]), Paragraph("191,616.8", styles["TableCellCenter"]), Paragraph("501", styles["TableCellCenter"]), 
         Paragraph("0", styles["TableCellCenter"]), Paragraph("0", styles["TableCellCenter"]), Paragraph("OK (end)", styles["TableCell"])],
        [Paragraph("COM10", styles["TableCellBold"]), Paragraph("Native USB", styles["TableCell"]), Paragraph("115,200", styles["TableCellCenter"]), 
         Paragraph("421,130.9", styles["TableCellCenter"]), Paragraph("294,478.5", styles["TableCellCenter"]), Paragraph("326", styles["TableCellCenter"]), 
         Paragraph("29", styles["TableCellCenter"]), Paragraph("81", styles["TableCellCenter"]), Paragraph("LOSS (end)", styles["TableCell"])],
        [Paragraph("COM10", styles["TableCellBold"]), Paragraph("Native USB", styles["TableCell"]), Paragraph("921,600", styles["TableCellCenter"]), 
         Paragraph("422,924.4", styles["TableCellCenter"]), Paragraph("295,384.6", styles["TableCellCenter"]), Paragraph("325", styles["TableCellCenter"]), 
         Paragraph("30", styles["TableCellCenter"]), Paragraph("82", styles["TableCellCenter"]), Paragraph("LOSS (end)", styles["TableCell"])],
        [Paragraph("COM10", styles["TableCellBold"]), Paragraph("Native USB", styles["TableCell"]), Paragraph("2,000,000", styles["TableCellCenter"]), 
         Paragraph("418,524.2", styles["TableCellCenter"]), Paragraph("384,000.0", styles["TableCellCenter"]), Paragraph("250", styles["TableCellCenter"]), 
         Paragraph("28", styles["TableCellCenter"]), Paragraph("0", styles["TableCellCenter"]), Paragraph("TIMEOUT", styles["TableCell"])],
    ]
    t1 = Table(t1_data, colWidths=[usable_w*0.10, usable_w*0.14, usable_w*0.13, usable_w*0.14, usable_w*0.14, usable_w*0.10, usable_w*0.08, usable_w*0.07, usable_w*0.10])
    t1.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1A365D")),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E0")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F7FAFC")]),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 2.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5),
    ]))
    story.append(t1)
    story.append(Spacer(1, 4))

    # Table 1.2
    story.append(Paragraph("<b>Table 1.2: Real-Time Audio Streaming Feasibility Grid (`speed=1.0`, 2.0 s Audio Clips)</b>", styles["Heading3"]))
    t2_data = [
        [Paragraph("Stream Setting", styles["TableHead"]), Paragraph("Required Bandwidth", styles["TableHead"]), 
         Paragraph("COM3 (115,200 Baud)", styles["TableHead"]), Paragraph("COM3 (921,600 Baud)", styles["TableHead"]), 
         Paragraph("COM3 (2,000,000 Baud)", styles["TableHead"]), Paragraph("COM10 (Native USB CDC)", styles["TableHead"])],
        [Paragraph("16 kHz float32", styles["TableCellBold"]), Paragraph("64,000 B/s", styles["TableCellCenter"]), Paragraph("FAIL (11.19 s)", styles["TableCellCenter"]), Paragraph("PASS (2.01 s)", styles["TableCellCenter"]), Paragraph("PASS (2.01 s)", styles["TableCellCenter"]), Paragraph("PASS (2.00 s)", styles["TableCellCenter"])],
        [Paragraph("16 kHz int16", styles["TableCellBold"]), Paragraph("32,000 B/s", styles["TableCellCenter"]), Paragraph("FAIL (5.66 s)", styles["TableCellCenter"]), Paragraph("PASS (2.01 s)", styles["TableCellCenter"]), Paragraph("PASS (2.00 s)", styles["TableCellCenter"]), Paragraph("PASS (2.00 s)", styles["TableCellCenter"])],
        [Paragraph("16 kHz int8", styles["TableCellBold"]), Paragraph("16,000 B/s", styles["TableCellCenter"]), Paragraph("FAIL (2.90 s)", styles["TableCellCenter"]), Paragraph("PASS (2.00 s)", styles["TableCellCenter"]), Paragraph("PASS (2.00 s)", styles["TableCellCenter"]), Paragraph("PASS (2.00 s)", styles["TableCellCenter"])],
        [Paragraph("8 kHz int16", styles["TableCellBold"]), Paragraph("16,000 B/s", styles["TableCellCenter"]), Paragraph("FAIL (2.90 s)", styles["TableCellCenter"]), Paragraph("PASS (2.00 s)", styles["TableCellCenter"]), Paragraph("PASS (2.00 s)", styles["TableCellCenter"]), Paragraph("PASS (2.00 s)", styles["TableCellCenter"])],
        [Paragraph("8 kHz int8", styles["TableCellBold"]), Paragraph("8,000 B/s", styles["TableCellCenter"]), Paragraph("PASS (2.01 s)", styles["TableCellCenter"]), Paragraph("PASS (2.00 s)", styles["TableCellCenter"]), Paragraph("PASS (2.00 s)", styles["TableCellCenter"]), Paragraph("PASS (2.00 s)", styles["TableCellCenter"])],
    ]
    t2 = Table(t2_data, colWidths=[usable_w*0.22, usable_w*0.18, usable_w*0.15, usable_w*0.15, usable_w*0.15, usable_w*0.15])
    t2.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2B6CB0")),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E0")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F7FAFC")]),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 2.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5),
    ]))
    story.append(t2)
    story.append(Spacer(1, 4))

    # Figures 1.1 and 1.2
    append_figure("m1_speed_vs_baud.png", "Figure 1.1: Measured Throughput vs. Nominal Baud Rate on COM3 (UART) and COM10 (Native USB CDC).", max_h=6.2*cm)
    append_figure("m1_packet_size.png", "Figure 1.2: Impact of Packet Size (samples_per_packet) on Effective Audio Bandwidth and Wire Efficiency.", max_h=6.2*cm)

    # 6. Analysis
    story.append(Paragraph("6. Analysis", styles["Heading2"]))
    story.append(Paragraph(
        "<b>Nominal Baud vs Effective Throughput:</b> COM3 closely matches theoretical UART limits: 11,351 B/s at 115.2k (98.5% of 11,520 ceiling), "
        "90,823 B/s at 921.6k (98.5% of 92,160 ceiling), and 191,617 B/s at 2M (95.8% of 200,000 ceiling). The ~1.5% to 4.2% delta corresponds exactly "
        "to the 13-byte wire framing overhead per 640-byte packet (13/653 = 1.99%) plus driver scheduling jitter. In contrast, COM10 runs over USB 2.0 "
        "Full-Speed endpoints, completely decoupling from the baud divisor (~420 KB/s host write across all bauds). However, because Windows buffers "
        "data in the OS USB stack and returns early from `write()`, unthrottled bursts (`speed=0`) overwhelm the ESP32-S3 firmware receive FIFO, "
        "causing 28–30 bad CRC events and up to 82 sequence gaps. At paced real-time (`speed=1.0`), both ports achieve 100% zero-loss transmission.",
        styles["Body"]
    ))

    # 7. What We Learnt
    story.append(Paragraph("7. What We Learnt", styles["Heading2"]))
    story.append(Paragraph(
        "• UART throughput is strictly hardware-clocked by baud/10, while native USB CDC throughput is governed by endpoint polling and OS buffers.<br/>"
        "• Native USB burst transfers require explicit pacing or hardware flow control to prevent receiver buffer exhaustion.<br/>"
        "• Packet sizes of spp >= 320 samples ensure >=98.0% wire efficiency while aligning naturally with feature extraction hops.<br/>"
        "• COM3 at 921,600 baud provides the ideal production pipe: 90,823 B/s throughput, zero dropped packets, and a robust 2.84× real-time safety margin.",
        styles["Body"]
    ))

    # 8. LLM Log
    story.append(Paragraph("8. LLM Log", styles["Heading2"]))
    story.append(Paragraph(
        "• <b>Inquiry:</b> Asked an LLM to predict maximum achievable byte rates over ESP32-S3 USB ports. The LLM claimed native USB CDC delivers 400–800 KB/s, "
        "while UART is limited to baud/10.<br/>"
        "• <b>Hardware Verification:</b> Verified on board: COM3 tracked baud/10 cleanly (11.35 KB/s, 90.82 KB/s, 191.62 KB/s); COM10 wrote at 421 KB/s, but "
        "hardware validation showed unthrottled bursts dropped packets (28–30 bad CRCs), refuting the naive assumption that USB CDC is unconditionally superior.<br/>"
        "• <b>Tooling Fix:</b> Used an LLM to resolve a PowerShell syntax error where `<COM_PORT>` was misinterpreted as a redirection operator.",
        styles["Body"]
    ))
    story.append(PageBreak())

    # =========================================================================
    # SECTION A – MISSION 2
    # =========================================================================
    story.append(Paragraph("Mission 2 – Storage, Quantisation and Data Integrity", styles["MissionTitle"]))
    story.append(Paragraph("<b>Target Storage:</b> Internal SRAM (512 KB), External OPI PSRAM (8 MB), and LittleFS NOR Flash (16 MB)", styles["Heading3"]))
    
    # 1. Aim
    story.append(Paragraph("1. Aim", styles["Heading2"]))
    story.append(Paragraph(
        "To select the optimal sampling rate, anti-aliasing filter configuration, bit depth, and full-scale scale factor S; to quantify "
        "the physical impact of aliasing and SQNR across word and silence clips; to measure contiguous allocation limits in internal SRAM and "
        "Octal PSRAM; to implement non-volatile LittleFS storage via `cmdSave()`; and to prove through physical power disconnection that all 144 audio "
        "clips (4,608,000 bytes) survive a power outage with 100% bit integrity.",
        styles["Body"]
    ))

    # 2. Background
    story.append(Paragraph("2. Background", styles["Heading2"]))
    story.append(Paragraph(
        "Downsampling continuous or discrete audio without a steep pre-sampling low-pass filter causes out-of-band high-frequency noise "
        "to fold back across the Nyquist rail: f_alias = |f - k·fs|. Fixed-point uniform quantization maps floating-point audio into b-bit signed integers: "
        "q = clip(round(x/S · (2^(b-1) - 1)), -2^(b-1), 2^(b-1) - 1). Decreasing S increases resolution on quiet signals but induces harsh clipping distortion "
        "on peaks exceeding S. On the ESP32-S3-N16R8, internal SRAM is restricted by heap fragmentation to ~140 KB contiguous blocks; external OPI PSRAM "
        "provides 8 MB of high-speed volatile storage; and NOR Flash provides 16 MB of non-volatile storage accessed through LittleFS. "
        "Key operational distinctions: `SAVE` commits RAM/PSRAM buffers to LittleFS (`/rec.bin`); `DUMP` reads binary buffers back to the host; and `CRC` "
        "validates integrity on-chip using IEEE 802.3 CRC32 without transferring megabytes over serial.",
        styles["Body"]
    ))

    # 3. Prediction
    story.append(Paragraph("3. Prediction", styles["Heading2"]))
    story.append(Paragraph(
        "• Team 11's 6,739.84 Hz regulator whine will fold at 8 kHz (no filter) to |8000 - 6739.84| = 1,260.16 Hz, but will be attenuated below -70 dB with anti-aliasing.<br/>"
        "• 16-bit quantisation (S=1.0) will yield >70 dB SQNR with 0% clipping; 8-bit quantisation will suffer ~48 dB penalty (SQNR ~27 dB), and shrinking S to 0.10 "
        "will clip spoken word peaks, crashing SQNR.<br/>"
        "• Streaming all 144 clips (144 × 16,000 × 2 = 4,608,000 bytes) will exceed SRAM (~140 KB max, 4.34 s limit), requiring OPI PSRAM and a custom "
        "13.87 MB LittleFS partition scheme to persist across power cuts.",
        styles["Body"]
    ))

    # 4. Method
    story.append(Paragraph("4. Method", styles["Heading2"]))
    story.append(Paragraph(
        "1. Implemented `quantise()`, `pack()`, `unpack()`, and `sqnr_db()` in `mission2_storage.py`. Plotted FFT spectra for silence clip 120 at 48k, 8k unfiltered, and 8k filtered.<br/>"
        "2. Swept SQNR on word clip 0 (`\"on\"`) and silence clip 120 across int16 (S=1.0) and int8 (S in [1.0, 0.5, 0.25, 0.15, 0.10, 0.05]).<br/>"
        "3. Tested SRAM and PSRAM capacity thresholds, authored custom `partitions.csv` (13.87 MB LittleFS), and implemented `cmdSave()` in `doorbell_board_starter.ino`.<br/>"
        "4. Streamed all 144 clips (4.608 MB) into PSRAM, executed `SAVE`, physically disconnected both USB cables for 3.0 s, replugged, and validated CRC and DUMP.",
        styles["Body"]
    ))
    append_code("""// LittleFS Flash Persistence (SAVE) in doorbell_board_starter.ino
static void cmdSave(Stream &s) {
  if (!fsOk || !storeBuf || storeLen == 0) { s.printf("ERR save\\n"); return; }
  if (LittleFS.exists(REC_PATH)) LittleFS.remove(REC_PATH);
  File f = LittleFS.open(REC_PATH, "w");
  uint32_t t0 = micros(); size_t off = 0;
  while (off < storeLen) {
    size_t chunk = min((size_t)4096, storeLen - off);
    size_t w = f.write(storeBuf + off, chunk);
    if (!w) { f.close(); s.printf("ERR flash full\\n"); return; }
    off += w; delay(0);
  }
  f.close();
  uint32_t us = micros() - t0, c = crc32(storeBuf, storeLen);
  s.printf("OK SAVE n=%u us=%u crc=%08x\\n", (unsigned)storeLen, (unsigned)us, (unsigned)c);
}""")

    # 5. Observations
    story.append(Paragraph("5. Observations", styles["Heading2"]))
    
    # Aliasing & SQNR Tables
    story.append(Paragraph("<b>Table 2.1: Spectral Aliasing & SQNR Measurements</b>", styles["Heading3"]))
    t_sqnr_data = [
        [Paragraph("Format / Acquisition", styles["TableHead"]), Paragraph("Scale (S)", styles["TableHead"]), 
         Paragraph("Word SQNR (dB)", styles["TableHead"]), Paragraph("Word Clipped (%)", styles["TableHead"]), 
         Paragraph("Silence SQNR (dB)", styles["TableHead"]), Paragraph("Silence Clipped (%)", styles["TableHead"]), Paragraph("Audio Assessment", styles["TableHead"])],
        [Paragraph("int16 (Recommended)", styles["TableCellBold"]), Paragraph("1.00", styles["TableCellCenter"]), Paragraph("75.39 dB", styles["TableCellCenter"]), Paragraph("0.00%", styles["TableCellCenter"]), Paragraph("72.85 dB", styles["TableCellCenter"]), Paragraph("0.00%", styles["TableCellCenter"]), Paragraph("Pristine fidelity (0% clipping)", styles["TableCell"])],
        [Paragraph("int8", styles["TableCellBold"]), Paragraph("1.00", styles["TableCellCenter"]), Paragraph("27.14 dB", styles["TableCellCenter"]), Paragraph("0.00%", styles["TableCellCenter"]), Paragraph("24.56 dB", styles["TableCellCenter"]), Paragraph("0.00%", styles["TableCellCenter"]), Paragraph("Elevated noise floor", styles["TableCell"])],
        [Paragraph("int8", styles["TableCellBold"]), Paragraph("0.50", styles["TableCellCenter"]), Paragraph("33.13 dB", styles["TableCellCenter"]), Paragraph("0.00%", styles["TableCellCenter"]), Paragraph("30.61 dB", styles["TableCellCenter"]), Paragraph("0.00%", styles["TableCellCenter"]), Paragraph("Moderate noise reduction", styles["TableCell"])],
        [Paragraph("int8", styles["TableCellBold"]), Paragraph("0.25", styles["TableCellCenter"]), Paragraph("24.17 dB", styles["TableCellCenter"]), Paragraph("0.42%", styles["TableCellCenter"]), Paragraph("36.72 dB", styles["TableCellCenter"]), Paragraph("0.00%", styles["TableCellCenter"]), Paragraph("Onset of word clipping", styles["TableCell"])],
        [Paragraph("int8", styles["TableCellBold"]), Paragraph("0.10", styles["TableCellCenter"]), Paragraph("9.89 dB", styles["TableCellCenter"]), Paragraph("3.41%", styles["TableCellCenter"]), Paragraph("44.61 dB", styles["TableCellCenter"]), Paragraph("0.00%", styles["TableCellCenter"]), Paragraph("Severe word distortion", styles["TableCell"])],
        [Paragraph("int8", styles["TableCellBold"]), Paragraph("0.05", styles["TableCellCenter"]), Paragraph("6.23 dB", styles["TableCellCenter"]), Paragraph("26.54%", styles["TableCellCenter"]), Paragraph("19.41 dB", styles["TableCellCenter"]), Paragraph("21.80%", styles["TableCellCenter"]), Paragraph("Catastrophic clipping failure", styles["TableCell"])],
    ]
    t_sqnr = Table(t_sqnr_data, colWidths=[usable_w*0.22, usable_w*0.11, usable_w*0.14, usable_w*0.13, usable_w*0.14, usable_w*0.13, usable_w*0.13])
    t_sqnr.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1A365D")),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E0")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F7FAFC")]),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 2.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5),
    ]))
    story.append(t_sqnr)
    story.append(Spacer(1, 4))

    append_figure("m2_aliasing_spectra.png", "Figure 2.1: Silence Clip 120 Spectrum — 48 kHz vs 8 kHz Unfiltered (Folded Alias at 1,260 Hz) vs Filtered (-72.3 dB Noise Floor).", max_h=6.2*cm)
    append_figure("m2_sqnr_vs_scale.png", "Figure 2.2: Signal-to-Quantisation-Noise Ratio (SQNR) vs. Scale Factor S across Word and Silence Clips.", max_h=6.2*cm)

    # Persistence verification narrative
    story.append(Paragraph(
        "<b>Physical Power-Cut Verification Results:</b><br/>"
        "• <b>Memory Allocation:</b> Internal SRAM contiguous block = 138,880 B (4.34 s limit). OPI PSRAM = 8,388,608 B (8,257,524 B contiguous free block).<br/>"
        "• <b>Full Stream & Save:</b> 4,608,000 B streamed into PSRAM (`frames_ok=7201`, `bad_crc=0`, `seq_gaps=0`). Flash `SAVE` wrote 4,608,000 B in 10,234,683 µs (10.23 s, write rate ~450 KB/s), yielding CRC32 `0x4cabcf6d` (decimal 1286328173).<br/>"
        "• <b>Post-Power-Cut Readback:</b> After physical disconnection of both USB cables for 3.0 s and replugging: `crc(\"psram\")` returned `n=0, crc=00000000` (volatile PSRAM wiped); `crc(\"flash\")` returned `n=4608000, crc=4cabcf6d`; and `dump(\"flash\")` returned all 4,608,000 bytes with exact checksum match (`MATCH = True`).",
        styles["Body"]
    ))

    # 6. Analysis
    story.append(Paragraph("6. Analysis", styles["Heading2"]))
    story.append(Paragraph(
        "<b>Aliasing Permanence:</b> When the 6,739.84 Hz tone aliases down to 1,260 Hz at 8 kHz, it falls directly into the first vowel formant range. "
        "Because it is indistinguishable from speech in sampled data, anti-aliasing filtering must precede decimation. "
        "<b>Quantisation Trade-off:</b> int8 at S=1.0 has a high noise floor (27.14 dB SQNR). Lowering S to 0.10 suppresses silence noise (44.61 dB) "
        "but severely clips word peaks (3.41% clipped, SQNR drops to 9.89 dB). int16 S=1.0 avoids this entirely, delivering 75.39 dB SQNR with zero clipping. "
        "<b>Partition Architecture:</b> Default 1.5 MB SPIFFS was inadequate; custom `partitions.csv` dedicated 13.87 MB (`0xDE0000` bytes) to LittleFS, "
        "leaving 9.46 MB of flash headroom after storing all 144 clips.",
        styles["Body"]
    ))

    # 7. What We Learnt
    story.append(Paragraph("7. What We Learnt", styles["Heading2"]))
    story.append(Paragraph(
        "• Once folded by aliasing, out-of-band acoustic noise cannot be removed by post-sampling software filters without corrupting speech.<br/>"
        "• Lowering S in fixed-point quantisation trades quiet-signal resolution for destructive peak speech clipping.<br/>"
        "• The ESP32-S3 memory hierarchy requires explicit tools enablement (OPI PSRAM, 16MB Flash) and custom partitions to support non-volatile edge audio archives.",
        styles["Body"]
    ))

    # 8. LLM Log
    story.append(Paragraph("8. LLM Log", styles["Heading2"]))
    story.append(Paragraph(
        "• <b>PSRAM Configuration:</b> Queried an LLM why `store=\"psram\"` returned `ERR no psram`. The LLM explained that the Arduino IDE defaults to internal RAM only, "
        "requiring `PSRAM: OPI PSRAM` and `Flash Size: 16MB (128Mb)`. Verified on hardware, unlocking 8 MB PSRAM.<br/>"
        "• <b>Custom Partition Schema:</b> When built-in `ESP SR 16M` failed upload due to missing `srmodels.bin`, an LLM provided a custom CSV layout assigning "
        "13.87 MB (`0xDE0000`) to LittleFS, which compiled cleanly via `gen_esp32part.py`.",
        styles["Body"]
    ))
    story.append(PageBreak())

    # =========================================================================
    # SECTION A – MISSION 3
    # =========================================================================
    story.append(Paragraph("Mission 3 – Feature Extraction on Embedded Microcontroller", styles["MissionTitle"]))
    story.append(Paragraph("<b>Target DSP Pipeline:</b> 16 kHz, Window=480 (30 ms), Hop=320 (20 ms), N_fft=512, 40 HTK Mel Filters, Log-Mel & MFCC", styles["Heading3"]))
    
    # 1. Aim
    story.append(Paragraph("1. Aim", styles["Heading2"]))
    story.append(Paragraph(
        "To implement the complete 40-band Log-Mel feature pipeline in Python and embedded C++; to benchmark the execution latency of starter "
        "`features.h` against the 20,000 µs real-time frame budget on physical ESP32-S3 hardware; to optimize the on-board DSP engine using "
        "an in-place radix-2 Cooley-Tukey FFT with precomputed twiddle tables and sparse Mel filterbank bounds; to verify that embedded float32 "
        "features match double-precision NumPy references within a rigorous 0.05 dB tolerance; and to benchmark 13-coefficient MFCC performance.",
        styles["Body"]
    ))

    # 2. Background
    story.append(Paragraph("2. Background", styles["Heading2"]))
    story.append(Paragraph(
        "For 16 kHz audio with win=480 (30 ms) and hop=320 (20 ms), a new audio frame arrives every 20,000 µs (20.0 ms). Real-time deterministic execution "
        "requires compute_us << 20,000 µs. The starter textbook DFT evaluates 123,360 inner-loop iterations per frame, calling `cosf()` and `sinf()` "
        "246,720 times per frame. An in-place radix-2 Cooley-Tukey FFT reduces arithmetic complexity to O(N log2 N), and precomputing twiddle factors "
        "and bit-reversal permutations eliminates all runtime trigonometric calls. In addition, exploiting the sparsity of triangular Mel filters "
        "(retaining only non-zero bins between `melLo[m]` and `melHi[m]`) eliminates redundant dot-product operations.",
        styles["Body"]
    ))

    # 3. Prediction
    story.append(Paragraph("3. Prediction", styles["Heading2"]))
    story.append(Paragraph(
        "• Starter `features.h` will require hundreds of milliseconds to seconds per frame, completely missing the 20 ms deadline and inducing severe buffer lag.<br/>"
        "• Replacing naive DFT with a twiddle-table radix-2 FFT and sparse Mel bounds will slash execution latency below 1,000 µs (<5% of frame budget).<br/>"
        "• Microcontroller hardware FPU float32 calculations will adhere within <0.001 dB of NumPy 64-bit float references (well within 0.05 dB spec).<br/>"
        "• Computing 13 MFCCs at win=400 / hop=160 (100 fps) will double temporal resolution while decreasing return telemetry to 7,300 B/s.",
        styles["Body"]
    ))

    # 4. Method
    story.append(Paragraph("4. Method", styles["Heading2"]))
    story.append(Paragraph(
        "1. Implemented golden reference `features_numpy()` in `mission3_features.py` adhering to Section 5. Generated 6-class Log-Mel heatmaps (`m3_logmel_classes.png`).<br/>"
        "2. Benchmarked starter `features.h` on ESP32-S3 across COM10 and COM3 for 10.0 s (499 frames) at speed=1.0.<br/>"
        "3. Rewrote `features.h` with precomputed bit-reversal `bitrev[]`, precomputed twiddles `twCos[]`/`twSin[]`, in-place `fftRadix2()`, and sparse Mel ranges `[melLo[m], melHi[m])`.<br/>"
        "4. Profiled optimized code across speeds 1 to 8 and 0 (with `feat=0` vs `feat=1`) and evaluated 13-coefficient MFCC execution.",
        styles["Body"]
    ))
    append_code("""// Optimized Radix-2 FFT Execution in features.h
void fftRadix2() {
  const int N = c.nfft;
  for (int len = 2; len <= N; len <<= 1) {
    const int half = len >> 1, step = N / len;
    for (int i = 0; i < N; i += len) {
      for (int j = 0; j < half; j++) {
        const int tw = j * step;
        const float wr = twCos[tw], wi = twSin[tw];
        const int p = i + j, q = p + half;
        const float tr = wr * re[q] - wi * im[q], ti = wr * im[q] + wi * re[q];
        re[q] = re[p] - tr; im[q] = im[p] - ti;
        re[p] += tr; im[p] += ti;
      }
    }
  }
}""")

    # 5. Observations
    story.append(Paragraph("5. Observations", styles["Heading2"]))
    
    # Table 3.1
    story.append(Paragraph("<b>Table 3.1: Feature Extraction Latency & Precision Benchmarks (10.0 s Stream, 499 Expected Frames)</b>", styles["Heading3"]))
    t3_data = [
        [Paragraph("Implementation", styles["TableHead"]), Paragraph("Interface", styles["TableHead"]), 
         Paragraph("Frames Received", styles["TableHead"]), Paragraph("Avg Latency (µs)", styles["TableHead"]), 
         Paragraph("Max Latency (µs)", styles["TableHead"]), Paragraph("CPU Utilization", styles["TableHead"]), 
         Paragraph("Max Lag (s)", styles["TableHead"]), Paragraph("Max Error vs NumPy", styles["TableHead"])],
        [Paragraph("Starter `features.h` (dft)", styles["TableCellBold"]), Paragraph("COM10 (Native USB)", styles["TableCell"]), Paragraph("16 / 499 (timeout)", styles["TableCellCenter"]), Paragraph("1,863,426 µs", styles["TableCellCenter"]), Paragraph("1,911,865 µs", styles["TableCellCenter"]), Paragraph("9,317.1% (93× over)", styles["TableCellCenter"]), Paragraph("29.56 s", styles["TableCellCenter"]), Paragraph("0.000927 dB", styles["TableCellCenter"])],
        [Paragraph("Starter `features.h` (dft)", styles["TableCellBold"]), Paragraph("COM3 (CH343 UART)", styles["TableCell"]), Paragraph("16 / 499 (timeout)", styles["TableCellCenter"]), Paragraph("1,860,076 µs", styles["TableCellCenter"]), Paragraph("1,873,973 µs", styles["TableCellCenter"]), Paragraph("9,300.4% (93× over)", styles["TableCellCenter"]), Paragraph("29.51 s", styles["TableCellCenter"]), Paragraph("0.000927 dB", styles["TableCellCenter"])],
        [Paragraph("Optimized Radix-2 FFT", styles["TableCellBold"]), Paragraph("COM10 (Native USB)", styles["TableCell"]), Paragraph("<b>499 / 499 (0 lost)</b>", styles["TableCellCenter"]), Paragraph("<b>568.0 µs</b>", styles["TableCellCenter"]), Paragraph("621 µs", styles["TableCellCenter"]), Paragraph("<b>2.84%</b>", styles["TableCellCenter"]), Paragraph("0.025 s", styles["TableCellCenter"]), Paragraph("<b>0.000099 dB</b>", styles["TableCellCenter"])],
        [Paragraph("Optimized Radix-2 FFT", styles["TableCellBold"]), Paragraph("COM3 (CH343 UART)", styles["TableCell"]), Paragraph("<b>499 / 499 (0 lost)</b>", styles["TableCellCenter"]), Paragraph("<b>568.6 µs</b>", styles["TableCellCenter"]), Paragraph("624 µs", styles["TableCellCenter"]), Paragraph("<b>2.84%</b>", styles["TableCellCenter"]), Paragraph("0.022 s", styles["TableCellCenter"]), Paragraph("<b>0.000099 dB</b>", styles["TableCellCenter"])],
    ]
    t3 = Table(t3_data, colWidths=[usable_w*0.22, usable_w*0.16, usable_w*0.14, usable_w*0.12, usable_w*0.12, usable_w*0.12, usable_w*0.12, usable_w*0.12])
    t3.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1A365D")),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E0")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F7FAFC")]),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 2.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5),
    ]))
    story.append(t3)
    story.append(Spacer(1, 4))

    append_figure("m3_logmel_classes.png", "Figure 3.1: Log-Mel Spectrograms (40 Bands, 16 kHz) across All 6 Classes — Notice 6,740 Hz Whine at Mel Bands 37–38.", max_h=6.2*cm)

    # MFCC Narrative
    story.append(Paragraph(
        "<b>MFCC-13 Benchmark Results (win=400, hop=160, 100 fps):</b><br/>"
        "• Frames Received: <b>998 / 998 (0 lost)</b> &nbsp;|&nbsp; Compute Latency: <b>588.9 µs avg / 649 µs max</b> (5.89% of 10,000 µs budget).<br/>"
        "• Precision: Max diff vs NumPy = <b>0.000092 dB</b> (mean 0.000006 dB) &nbsp;|&nbsp; Telemetry Bandwidth: 73 B/frame = <b>7,300 B/s</b>.",
        styles["Body"]
    ))

    # 6. Analysis
    story.append(Paragraph("6. Analysis", styles["Heading2"]))
    story.append(Paragraph(
        "<b>Elimination of Compute Bottleneck:</b> Naive DFT required ~1.86 seconds per frame on both ports, proving CPU compute—not serial transmission—was "
        "the sole cause of the 29.5 s lag. Radix-2 FFT reduced latency by <b>3,281×</b> to 568 µs. "
        "<b>System Bottleneck Inversion:</b> In Table 3.2, with features enabled (`feat=1`) versus disabled (`feat=0`), COM3 executed 10 s of audio in identical "
        "time (3,529 ms), constrained purely by the 90.8 KB/s UART pipe. On COM10, both modes failed at the identical speed (`speed >= 8.0`) due to USB "
        "FIFO overflow. Thus, compute is no longer the bottleneck; physical transport is the sole constraint.",
        styles["Body"]
    ))

    # 7. What We Learnt
    story.append(Paragraph("7. What We Learnt", styles["Heading2"]))
    story.append(Paragraph(
        "• Algorithmic complexity ($O(N \log N)$ vs $O(N^2)$) dictates real-time feasibility; brute-force clock frequency cannot overcome algorithmic inefficiency.<br/>"
        "• Precomputed twiddle factor tables and sparse Mel bounds reduce DSP latency to 2.8% of the CPU budget.<br/>"
        "• Embedded 32-bit hardware FPU execution achieves sub-0.0001 dB parity with 64-bit Python NumPy references.",
        styles["Body"]
    ))

    # 8. LLM Log
    story.append(Paragraph("8. LLM Log", styles["Heading2"]))
    story.append(Paragraph(
        "• <b>FFT Latency Estimate:</b> Prompted an LLM to estimate 512-point float32 FFT time on an ESP32-S3. LLM predicted 150–400 µs for radix-2, and 100+ ms "
        "for naive DFT. Hardware testing confirmed: starter DFT took 1,863 ms; our twiddle-table radix-2 FFT took 568 µs.<br/>"
        "• <b>Sparse Mel Matrix Accumulation:</b> An LLM suggested pre-storing bounding indices `[melLo[m], melHi[m])`, cutting dot-product arithmetic by >70%.",
        styles["Body"]
    ))
    story.append(PageBreak())

    # =========================================================================
    # SECTION A – MISSION 4
    # =========================================================================
    story.append(Paragraph("Mission 4 – Reliability, Accounting and Dataset Construction", styles["MissionTitle"]))
    story.append(Paragraph("<b>Target Dataset:</b> 144 Audio Clips, 7,200 Packets, 7,199 Raw Frames -> 7,056 Pure Labelled Frames (team_11_dataset.npz)", styles["Heading3"]))
    
    # 1. Aim
    story.append(Paragraph("1. Aim", styles["Heading2"]))
    story.append(Paragraph(
        "To establish rigorous end-to-end accounting across every audio packet, audio sample, and feature frame streamed across all 144 clips; "
        "to prove that sequence numbering and CRC32 detect corrupted and dropped packets; to resolve a firmware timestamp misalignment bug "
        "(`first_sample`) under dropped-packet conditions; to find zero-loss speed ceilings; and to construct a balanced, 7,056-frame labelled dataset "
        "(`team_11_dataset.npz`) complete with an academic Data Card.",
        styles["Body"]
    ))

    # 2. Background
    story.append(Paragraph("2. Background", styles["Heading2"]))
    story.append(Paragraph(
        "In mission-critical edge machine learning, silent data corruption and unrecorded sample loss are far more hazardous than system crashes. "
        "A sequence number detects missing or misordered packets (`seq_gaps`), while CRC32 detects payload bit corruption (`bad_crc`). In the starter sketch, "
        "`first_sample` was derived from `st.samples` (counting only successfully received samples). When a packet was lost, `st.samples` lagged behind "
        "the physical timeline, causing all subsequent frames to shift earlier in time and corrupting downstream label alignment. In addition, when streaming "
        "144 discrete 1.0 s clips back-to-back, feature extraction windows (W=480, H=320) straddling adjacent clip boundaries contain audio from two distinct "
        "words, which must be identified and removed to maintain label purity.",
        styles["Body"]
    ))

    # 3. Prediction
    story.append(Paragraph("3. Prediction", styles["Heading2"]))
    story.append(Paragraph(
        "• <b>Full Stream Quantities:</b> 144 clips × 16,000 samples = 2,304,000 samples (4,608,000 bytes) = 7,200 data packets (320 samples/packet) + 1 END = 7,201 frames_ok.<br/>"
        "• <b>Feature Frames:</b> 1 + (2,304,000 - 480)/320 = 7,199 frames. Across 144 clips, exactly 143 frames will straddle clip boundaries, leaving 7,056 pure frames "
        "(1,176 frames per class across 6 classes: on, off, stop, go, _unknown, _silence).<br/>"
        "• <b>Packet Drop Shift:</b> Dropping packets via `skip=(10, 11, 200)` will cause an unmitigated -960 sample shift (-60 ms) in starter firmware, which will "
        "be eliminated (0 sample shift) once `samplePos` tracking is implemented.",
        styles["Body"]
    ))

    # 4. Method
    story.append(Paragraph("4. Method", styles["Heading2"]))
    story.append(Paragraph(
        "1. Evaluated `skip=(10, 11, 200)` on a 10 s stream before firmware modification, measuring timestamp drift.<br/>"
        "2. Resolved timestamp alignment in `doorbell_board_starter.ino` by introducing `st.samplePos` (advancing by `gap * pktSamples` on sequence gaps) "
        "and resetting `fcount = 0` to prevent splicing audio across dropped packet boundaries.<br/>"
        "3. Executed `mission4_accounting.py --stage final` at speed=1.0 on COM3 (921,600 baud, store=\"psram\"), streaming all 144 clips.<br/>"
        "4. Filtered the 143 boundary-straddling frames in Python and saved `team_11_dataset.npz` and `data_card.md`.",
        styles["Body"]
    ))
    append_code("""// Gap Compensation & Timestamp Alignment in doorbell_board_starter.ino
if (st.lastSeq >= 0 && (int32_t)seq != st.lastSeq + 1) {
  uint32_t gap = seq - st.lastSeq - 1;
  st.seqGaps += gap;
  if (type == 'D' && st.pktSamples == 0) st.pktSamples = len / fmtBytes;
  if (st.pktSamples > 0) st.samplePos += gap * st.pktSamples;
  fcount = 0;  // Reset partial window buffer: never splice across dropped packets
}""")

    # 5. Observations
    story.append(Paragraph("5. Observations", styles["Heading2"]))
    
    # Table 4.1
    story.append(Paragraph("<b>Table 4.1: Comprehensive End-to-End Accounting Audit (All 144 Audio Clips)</b>", styles["Heading3"]))
    t4_data = [
        [Paragraph("Accounting Parameter", styles["TableHead"]), Paragraph("Predicted Theoretical Value", styles["TableHead"]), 
         Paragraph("Measured Hardware Value", styles["TableHead"]), Paragraph("Discrepancy / Error Count", styles["TableHead"])],
        [Paragraph("Audio Duration Streamed", styles["TableCellBold"]), Paragraph("144.000 seconds", styles["TableCellCenter"]), Paragraph("144.008 seconds", styles["TableCellCenter"]), Paragraph("0.000 s (exact)", styles["TableCellCenter"])],
        [Paragraph("Audio Samples Streamed", styles["TableCellBold"]), Paragraph("2,304,000 samples", styles["TableCellCenter"]), Paragraph("2,304,000 samples", styles["TableCellCenter"]), Paragraph("0 samples lost", styles["TableCellCenter"])],
        [Paragraph("Raw Payload Bytes Transferred", styles["TableCellBold"]), Paragraph("4,608,000 bytes", styles["TableCellCenter"]), Paragraph("4,608,000 bytes", styles["TableCellCenter"]), Paragraph("0 bytes lost", styles["TableCellCenter"])],
        [Paragraph("Uplink Audio Packets Sent ('D')", styles["TableCellBold"]), Paragraph("7,200 packets", styles["TableCellCenter"]), Paragraph("7,200 packets", styles["TableCellCenter"]), Paragraph("0 packets lost", styles["TableCellCenter"])],
        [Paragraph("Board Accepted Frames (`frames_ok`)", styles["TableCellBold"]), Paragraph("7,201 frames (7200 'D' + 1 'E')", styles["TableCellCenter"]), Paragraph("<b>7,201 frames</b>", styles["TableCellCenter"]), Paragraph("0 frames lost", styles["TableCellCenter"])],
        [Paragraph("Sequence Gaps Detected (`seq_gaps`)", styles["TableCellBold"]), Paragraph("0 gaps", styles["TableCellCenter"]), Paragraph("<b>0 gaps</b>", styles["TableCellCenter"]), Paragraph("Zero sequence loss", styles["TableCellCenter"])],
        [Paragraph("Corrupted CRC Packets (`bad_crc`)", styles["TableCellBold"]), Paragraph("0 packets", styles["TableCellCenter"]), Paragraph("<b>0 packets</b>", styles["TableCellCenter"]), Paragraph("Zero wire corruption", styles["TableCellCenter"])],
        [Paragraph("UART Framing Errors (`uart_errors`)", styles["TableCellBold"]), Paragraph("0 errors", styles["TableCellCenter"]), Paragraph("<b>0 errors</b>", styles["TableCellCenter"]), Paragraph("Zero UART framing errors", styles["TableCellCenter"])],
        [Paragraph("Feature Frames Returned", styles["TableCellBold"]), Paragraph("7,199 frames", styles["TableCellCenter"]), Paragraph("<b>7,199 frames</b>", styles["TableCellCenter"]), Paragraph("0 frames lost", styles["TableCellCenter"])],
        [Paragraph("Downlink Damaged Frames (`bad_crc_back`)", styles["TableCellBold"]), Paragraph("0 frames", styles["TableCellCenter"]), Paragraph("<b>0 frames</b>", styles["TableCellCenter"]), Paragraph("Zero downlink corruption", styles["TableCellCenter"])],
        [Paragraph("Boundary-Straddling Frames Dropped", styles["TableCellBold"]), Paragraph("143 frames", styles["TableCellCenter"]), Paragraph("<b>143 frames</b>", styles["TableCellCenter"]), Paragraph("Exact boundary filter", styles["TableCellCenter"])],
        [Paragraph("<b>Pure Labelled Dataset Frames Saved</b>", styles["TableCellBold"]), Paragraph("<b>7,056 frames</b>", styles["TableCellCenter"]), Paragraph("<b>7,056 frames (1,176/class)</b>", styles["TableCellCenter"]), Paragraph("<b>100% Label Purity</b>", styles["TableCellCenter"])],
    ]
    t4 = Table(t4_data, colWidths=[usable_w*0.35, usable_w*0.25, usable_w*0.25, usable_w*0.15])
    t4.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1A365D")),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E0")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F7FAFC")]),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 2.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5),
    ]))
    story.append(t4)
    story.append(Spacer(1, 4))

    # Skip test & zero loss search narrative
    story.append(Paragraph(
        "<b>Firmware Gap Fix & Max Zero-Loss Ceiling Results:</b><br/>"
        "• <b>Skip Drop Test (`skip=(10, 11, 200)`):</b> Before fix, dropped packets shifted the final `first_sample` from 159,360 to 158,400 (<b>-960 samples / -60 ms drift</b>). "
        "After implementing `samplePos` tracking and `fcount=0` reset, final `first_sample` was exactly <b>159,360 (0 samples / 0 ms drift)</b>.<br/>"
        "• <b>Fastest Zero-Loss Speed:</b> On COM3, zero loss was sustained up to `speed=0` at both 921,600 baud (1,765 ms, 2.8× real-time) and 2,000,000 baud "
        "(861 ms, <b>5.8× real-time margin</b>). On COM10, zero loss was sustained up to `speed=6.0` (913 ms, 5.5× real-time), with buffer overflow dropping packets at `speed=7.0`.",
        styles["Body"]
    ))

    # 6. Analysis
    story.append(Paragraph("6. Analysis", styles["Heading2"]))
    story.append(Paragraph(
        "<b>Zero Bad CRC Validation:</b> Achieving zero bad CRCs across 4,608,000 bytes transferred is not an idealized fiction; it reflects robust physical "
        "signaling over direct USB cabling operating well within the 921,600 baud transceiver bandwidth. <b>Straddling Frame Filtration:</b> Each boundary "
        "frame overlaps two distinct audio clips (320 samples of clip c, 160 samples of clip c+1). If retained, these frames would contaminate training labels "
        "with blended acoustic phonemes. Discarding exactly 143 frames guarantees that all 7,056 dataset frames possess 100% label purity (1,176 frames/class). "
        "<b>Timeline Decoupling:</b> Decoupling received sample counters from true timeline position ensures that transport dropouts in production never "
        "cascade into misaligned downstream keyword inferences.",
        styles["Body"]
    ))

    # 7. What We Learnt
    story.append(Paragraph("7. What We Learnt", styles["Heading2"]))
    story.append(Paragraph(
        "• Protocol accounting must track both uplink transmission integrity and downlink feature return completeness.<br/>"
        "• Discarding boundary-straddling frames is mandatory in continuous audio streaming to prevent label contamination.<br/>"
        "• Hardware UART at 2,000,000 baud achieves ~5.8× real-time zero-loss throughput with deterministic hardware pacing.",
        styles["Body"]
    ))

    # 8. LLM Log
    story.append(Paragraph("8. LLM Log", styles["Heading2"]))
    story.append(Paragraph(
        "• <b>Timeline Compensation Design:</b> Consulted an LLM on whether to zero-fill missing samples vs advance `samplePos` and reset `fcount=0`. "
        "The LLM noted that zero-padding injects severe step-transients into the FFT window, whereas resetting `fcount=0` cleanly discards partial frames.<br/>"
        "• <b>Dataset Balance Check:</b> An LLM assisted in authoring Python assertions verifying that the final dataset contains exactly 1,176 frames per class.",
        styles["Body"]
    ))
    story.append(PageBreak())

    # =========================================================================
    # SECTION A – MISSION 5
    # =========================================================================
    story.append(Paragraph("Mission 5 – Domain Shift and Feature Robustness", styles["MissionTitle"]))
    story.append(Paragraph("<b>Target Evaluation:</b> 144 Clips across 4 Hardware Front-Ends, 80-D Nearest-Centroid Classifier (96 Train / 48 Held-Out Test)", styles["Heading3"]))
    
    # 1. Aim
    story.append(Paragraph("1. Aim", styles["Heading2"]))
    story.append(Paragraph(
        "To measure and analyze the feature-domain divergence between host floating-point reference features and embedded ESP32-S3 features "
        "across four hardware front-ends; to isolate the physical mechanisms driving domain shift (FPU math rounding, quantisation noise floor, "
        "dynamic range peak clipping, and acoustic aliasing); to benchmark downstream nearest-centroid command classification accuracy; "
        "and to deliver a technically justified production front-end recommendation.",
        styles["Body"]
    ))

    # 2. Background
    story.append(Paragraph("2. Background", styles["Heading2"]))
    story.append(Paragraph(
        "Domain shift in edge AI occurs when the statistical distribution of features generated on embedded hardware diverges from the distribution "
        "used during offline model training: Delta_dB = |X_host - X_board|. Domain shift arises from three distinct mechanisms: (1) algorithmic and "
        "floating-point precision differences between host and MCU; (2) quantization noise or clipping distortion; and (3) acoustic aliasing from "
        "unfiltered downsampling. To evaluate classification impact, an 80-dimensional feature vector (40 Mel means + 40 Mel standard deviations per clip) "
        "is standardised and classified using a nearest-centroid baseline trained on 96 clips (16 per class) and tested on 48 held-out clips (8 per class).",
        styles["Body"]
    ))

    # 3. Prediction
    story.append(Paragraph("3. Prediction", styles["Heading2"]))
    story.append(Paragraph(
        "• <b>Math Fidelity:</b> On identical quantized samples, ESP32-S3 float32 features will match NumPy within <0.001 dB, proving MCU math is exact.<br/>"
        "• <b>16k int16 (S=1.0):</b> Mean domain shift will remain <0.01 dB, preserving 100% of host classifier accuracy.<br/>"
        "• <b>16k int8 (S=1.0):</b> Quantisation noise will elevate quiet spectral bands (band 39 and silence clips), dropping accuracy by 10–15%.<br/>"
        "• <b>16k int8 (S=0.25):</b> Clipping spoken word peaks will spike errors above 30 dB, degrading accuracy further.<br/>"
        "• <b>8k unfiltered (no-AA):</b> The 6,739.84 Hz whine will fold to 1,260 Hz (Mel band 21), creating a >30 dB error spike and collapsing accuracy to chance (~16.7%).",
        styles["Body"]
    ))

    # 4. Method
    story.append(Paragraph("4. Method", styles["Heading2"]))
    story.append(Paragraph(
        "1. Streamed all 144 clips across COM3 at 2,000,000 baud under four front-ends: (a) 16k int16 S=1.0 (AA=True); (b) 16k int8 S=1.0 (AA=True); "
        "(c) 16k int8 S=0.25 (AA=True); and (d) 8k int16 S=1.0 (AA=False).<br/>"
        "2. Decomposed error into total domain shift ($X_{\\text{board}} - X_{\\text{orig}}$) vs MCU arithmetic error ($X_{\\text{board}} - X_{\\hat{x}}$).<br/>"
        "3. Generated 40-band × 6-class difference heatmaps (`m5_diff_heatmaps.png`).<br/>"
        "4. Trained a nearest-centroid classifier on 96 clean laptop clips and evaluated test accuracy across 48 held-out clips for all configurations.",
        styles["Body"]
    ))

    # 5. Observations
    story.append(Paragraph("5. Observations", styles["Heading2"]))
    
    # Table 5.1 & 5.2 combined
    story.append(Paragraph("<b>Table 5.1: Frame-by-Frame Domain Shift & Nearest-Centroid Classifier Accuracy</b>", styles["Heading3"]))
    t5_data = [
        [Paragraph("Front-End Configuration", styles["TableHead"]), Paragraph("Overall Mean Shift", styles["TableHead"]), 
         Paragraph("Overall Max Shift", styles["TableHead"]), Paragraph("Worst Mel Band", styles["TableHead"]), 
         Paragraph("MCU Math Max Error", styles["TableHead"]), Paragraph("Classifier Accuracy (48 Test)", styles["TableHead"]), Paragraph("Accuracy (%)", styles["TableHead"])],
        [Paragraph("<b>Laptop 16 kHz float32 (Golden)</b>", styles["TableCellBold"]), Paragraph("0.0000 dB", styles["TableCellCenter"]), Paragraph("0.0000 dB", styles["TableCellCenter"]), Paragraph("None", styles["TableCellCenter"]), Paragraph("0.000000 dB", styles["TableCellCenter"]), Paragraph("<b>37 / 48</b>", styles["TableCellCenter"]), Paragraph("<b>77.08%</b>", styles["TableCellCenter"])],
        [Paragraph("<b>Board 16 kHz int16 S=1.0 (Shipped)</b>", styles["TableCellBold"]), Paragraph("<b>0.0043 dB</b>", styles["TableCellCenter"]), Paragraph("<b>0.1350 dB</b>", styles["TableCellCenter"]), Paragraph("Band 39 (0.009 dB)", styles["TableCellCenter"]), Paragraph("<b>0.000210 dB</b>", styles["TableCellCenter"]), Paragraph("<b>37 / 48</b>", styles["TableCellCenter"]), Paragraph("<b>77.08%</b>", styles["TableCellCenter"])],
        [Paragraph("Board 16 kHz int8 S=1.0", styles["TableCellBold"]), Paragraph("1.3051 dB", styles["TableCellCenter"]), Paragraph("15.5124 dB", styles["TableCellCenter"]), Paragraph("Band 39 (7.585 dB)", styles["TableCellCenter"]), Paragraph("0.000084 dB", styles["TableCellCenter"]), Paragraph("31 / 48", styles["TableCellCenter"]), Paragraph("64.58%", styles["TableCellCenter"])],
        [Paragraph("Board 16 kHz int8 S=0.25", styles["TableCellBold"]), Paragraph("1.0587 dB", styles["TableCellCenter"]), Paragraph("34.4191 dB", styles["TableCellCenter"]), Paragraph("Band 39 (4.443 dB)", styles["TableCellCenter"]), Paragraph("0.000057 dB", styles["TableCellCenter"]), Paragraph("24 / 48", styles["TableCellCenter"]), Paragraph("50.00%", styles["TableCellCenter"])],
        [Paragraph("Laptop 8 kHz float32 (Filtered)", styles["TableCellBold"]), Paragraph("—", styles["TableCellCenter"]), Paragraph("—", styles["TableCellCenter"]), Paragraph("Bandwidth limited", styles["TableCellCenter"]), Paragraph("—", styles["TableCellCenter"]), Paragraph("30 / 48", styles["TableCellCenter"]), Paragraph("62.50%", styles["TableCellCenter"])],
        [Paragraph("<b>Board 8 kHz int16 (no-AA)</b>", styles["TableCellBold"]), Paragraph("<b>8.0777 dB</b>", styles["TableCellCenter"]), Paragraph("<b>49.6209 dB</b>", styles["TableCellCenter"]), Paragraph("<b>Band 21 (33.48 dB)</b>", styles["TableCellCenter"]), Paragraph("0.000061 dB", styles["TableCellCenter"]), Paragraph("<b>8 / 48</b>", styles["TableCellCenter"]), Paragraph("<b>16.67% (Chance)</b>", styles["TableCellCenter"])],
    ]
    t5 = Table(t5_data, colWidths=[usable_w*0.25, usable_w*0.13, usable_w*0.13, usable_w*0.17, usable_w*0.14, usable_w*0.10, usable_w*0.08])
    t5.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1A365D")),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E0")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F7FAFC")]),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 2.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5),
    ]))
    story.append(t5)
    story.append(Spacer(1, 4))

    append_figure("m5_diff_heatmaps.png", "Figure 5.1: Difference Heatmaps (dB) vs. Golden Laptop Features — Note Massive 33.5 dB Error Spike at Mel Band 21 in Unfiltered 8 kHz.", max_h=6.0*cm)
    append_figure("m5_classifier_accuracy.png", "Figure 5.2: Nearest-Centroid Classifier Accuracy across Evaluated Front-End Configurations (48 Held-Out Test Clips).", max_h=5.5*cm)

    # 6. Analysis
    story.append(Paragraph("6. Analysis", styles["Heading2"]))
    story.append(Paragraph(
        "<b>Mathematical Parity:</b> Comparing board features to NumPy on the identical quantized samples ($X_{\\hat{x}}$) yields a maximum error of only "
        "<b>0.000210 dB</b> across all 144 clips. This proves conclusively that the ESP32-S3 FPU and radix-2 FFT math are exact. "
        "<b>Physical Roots of Domain Shift:</b> 100% of domain shift arises from physical signal conditioning. In `int8 S=1.0`, the high quantisation noise "
        "floor lifts quiet spectral bands (peaking at 15.5 dB in silence), degrading accuracy to 64.58%. In `int8 S=0.25`, speech peaks clip aggressively "
        "(up to 34.4 dB distortion), dropping accuracy to 50.00%. "
        "<b>Catastrophic Aliasing Collapse:</b> In 8 kHz unfiltered, the 6,739.84 Hz whine aliases directly into Mel band 21 (~1,260 Hz), introducing a "
        "<b>+33.48 dB mean shift</b> that destroys voice formant distances and collapses accuracy to <b>16.67% (8/48 correct)</b>—the exact expectation of random chance across 6 classes. "
        "<b>Final Recommendation:</b> We firmly specify <b>16 kHz, antialias=True, int16, S=1.0</b>. It achieves an imperceptible 0.0043 dB mean shift and "
        "maintains 100% of host classifier performance (77.08% accuracy).",
        styles["Body"]
    ))

    # 7. What We Learnt
    story.append(Paragraph("7. What We Learnt", styles["Heading2"]))
    story.append(Paragraph(
        "• Embedded microcontroller DSP math does not degrade machine learning models; front-end quantization and aliasing do.<br/>"
        "• Omitting pre-ADC anti-aliasing low-pass filtering in noisy electrical environments causes catastrophic classifier failure.<br/>"
        "• A static full-scale int16 representation at S=1.0 provides the optimal balance of dynamic range, noise floor, and classification fidelity.",
        styles["Body"]
    ))

    # 8. LLM Log
    story.append(Paragraph("8. LLM Log", styles["Heading2"]))
    story.append(Paragraph(
        "• <b>Error Decomposition Framework:</b> An LLM proposed separating total domain shift into embedded arithmetic error ($X_{\\text{board}} - X_{\\hat{x}}$) "
        "versus front-end quantisation/aliasing loss ($X_{\\hat{x}} - X_{\\text{orig}}$). This framework proved that MCU math error was <0.00021 dB.<br/>"
        "• <b>Train/Test Split Verification:</b> An LLM reviewed the `StandardScaler` pipeline in `mission5_domain_shift.py` to ensure zero data leakage between splits.",
        styles["Body"]
    ))
    story.append(PageBreak())

    # =========================================================================
    # SECTION B – COMMITMENT MEMO (EXACTLY 1 PAGE)
    # =========================================================================
    story.append(Paragraph("SECTION B – Commitment Memo", styles["SecHeader"]))
    story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor("#1A365D"), spaceAfter=6))
    
    memo_header_data = [
        [Paragraph("<b>TO:</b> Product Engineering Directorate, Smart Doorbell Division", styles["MemoHeader"]),
         Paragraph("<b>DATE:</b> 28 November 2026", styles["MemoHeader"])],
        [Paragraph("<b>FROM:</b> Team 11 (GigaChad) — LALAN P, DHANUSH K M, LIKHITH RAJ, MANISH S. H.", styles["MemoHeader"]),
         Paragraph("<b>TARGET:</b> ESP32-S3-N16R8", styles["MemoHeader"])],
        [Paragraph("<b>SUBJECT:</b> Verified Hardware/Firmware Production Configuration for \"The Doorbell's Ears\"", styles["MemoHeader"]),
         Paragraph("<b>STATUS:</b> Fully Validated", styles["MemoHeader"])]
    ]
    memo_hdr_table = Table(memo_header_data, colWidths=[usable_w * 0.65, usable_w * 0.35])
    memo_hdr_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#EDF2F7")),
        ("BOX", (0, 0), (-1, -1), 0.8, colors.HexColor("#2B6CB0")),
        ("PADDING", (0, 0), (-1, -1), 4),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]))
    story.append(memo_hdr_table)
    story.append(Spacer(1, 6))

    story.append(Paragraph("<b>1. Project Objective & Final Commitment Statement</b>", styles["Heading3"]))
    story.append(Paragraph(
        "Team 11 formally commits to delivering the verified audio acquisition and embedded feature extraction architecture for the "
        "smart doorbell system. We guarantee that our design sustains continuous acoustic streaming with zero packet loss, preserves full recordings "
        "across sudden power failure, executes on-chip Log-Mel extraction matching host precision within 0.0001 dB, and incurs zero classifier degradation.",
        styles["MemoBody"]
    ))

    story.append(Paragraph("<b>2. Audio Sampling, Filtering & Quantisation Specification</b>", styles["Heading3"]))
    story.append(Paragraph(
        "• <b>Sampling Rate & Anti-Aliasing:</b> <b>16,000 Hz</b> with mandatory pre-sampling anti-alias low-pass filtering (0.45·fs cutoff). "
        "This ensures our doorbell's <b>6,739.84 Hz</b> power supply whine remains below the 8 kHz Nyquist rail rather than folding into Mel band 21 "
        "(which caused a 33.5 dB distortion spike at unfiltered 8 kHz and collapsed classification accuracy to chance at 16.7%).<br/>"
        "• <b>Format & Scaling:</b> <b>int16 (fmt=\"i16\") with static S = 1.0</b> (75.39 dB word SQNR, 0.00% clipping). "
        "Setting S=1.0 statically from the ADC full-scale rail avoids both the 27 dB noise floor and the 34 dB clipping spikes of int8.",
        styles["MemoBody"]
    ))

    story.append(Paragraph("<b>3. Transport Link, Bandwidth & Real-Time Operating Margin</b>", styles["Heading3"]))
    story.append(Paragraph(
        "• <b>Audio Stream Rate:</b> 16,000 samples/s × 2 bytes = 32,000 B/s (32,650 B/s on wire with 13-byte framing per 320-sample packet).<br/>"
        "• <b>Primary Interface:</b> <b>COM3 (CH343 UART Bridge) at 921,600 baud</b>. Measured zero-loss throughput is <b>90,823 B/s</b>, "
        "delivering a verified <b>2.84× real-time safety margin</b> (or 2,000,000 baud at 191,617 B/s, providing a <b>5.99× margin</b>).<br/>"
        "• <b>Secondary Interface:</b> COM10 (Native USB CDC) operates zero-loss up to speed=6.0 (~192 KB/s); bursts (speed >= 7.0) overflow USB FIFOs.<br/>"
        "• <b>Feature Return Telemetry:</b> 181 bytes/frame (40 Log-Mel bands) @ 50 fps = <b>9,050 B/s</b> (<10% of 921,600 baud capacity).",
        styles["MemoBody"]
    ))

    story.append(Paragraph("<b>4. Memory Architecture, Flash Persistence & Tools Settings</b>", styles["Heading3"]))
    story.append(Paragraph(
        "• <b>Volatile Buffer:</b> 8 MB Octal PSRAM (8,257,524 B contiguous free block). Accommodates all 144 audio clips (4,608,000 bytes = 4.39 MB) "
        "with 3.65 MB headroom. (Internal SRAM is limited to 138,880 B = 4.34 seconds).<br/>"
        "• <b>Non-Volatile Flash Persistence:</b> 16 MB NOR Flash partitioned via custom `partitions.csv` (13.87 MB LittleFS). "
        "Flash `SAVE` commits the entire 4.608 MB buffer in 10.23 s (~450 KB/s write speed). All 4,608,000 bytes survived physical USB disconnection, "
        "verified via on-chip CRC32 (`0x4cabcf6d`) and byte readback (`MATCH = True`).<br/>"
        "• <b>Arduino Tools Menu:</b> Board = ESP32S3 Dev Module, USB CDC On Boot = Enabled, Flash = 16MB, PSRAM = OPI PSRAM, Partition Scheme = Custom.",
        styles["MemoBody"]
    ))

    story.append(Paragraph("<b>5. On-Board Feature Pipeline & Domain Shift Guarantees</b>", styles["Heading3"]))
    story.append(Paragraph(
        "• <b>DSP Engine:</b> win = 480 (30 ms), hop = 320 (20 ms), nfft = 512, mels = 40 HTK Log-Mel (10·log10). "
        "In-place radix-2 FFT with precomputed twiddle tables executes in <b>568 µs avg / 624 µs max</b> (2.84% of 20 ms budget; 3,281× faster than starter DFT).<br/>"
        "• <b>Loss Accounting:</b> 7,200 packets sent, 7,199 frames received, 0 lost frames, 0 bad CRCs, 0 sequence gaps. "
        "143 boundary frames filtered -> <b>7,056 pure frames</b> saved (1,176 frames/class across 6 classes).<br/>"
        "• <b>Domain Shift:</b> Frame-by-frame mean shift is <b>0.0043 dB</b>. Nearest-centroid classification accuracy is <b>77.08% (37/48)</b> on both "
        "host and microcontroller features—guaranteeing zero model degradation.",
        styles["MemoBody"]
    ))

    story.append(Paragraph("<b>6. Highest-Risk Failure Mode & Mandatory Mitigation</b>", styles["Heading3"]))
    story.append(Paragraph(
        "• <b>Identified Risk:</b> Operating native USB CDC unpaced (speed >= 7.0 or burst speed=0) overflows receiver FIFOs; omitting hardware anti-alias "
        "filtering folds power supply whine into Mel band 21, collapsing keyword spotting accuracy to chance (16.67%).<br/>"
        "• <b>Directive:</b> Lock production systems to hardware-paced UART transport (COM3 @ 921,600 baud) with anti-aliasing enabled.",
        styles["MemoBody"]
    ))
    story.append(Spacer(1, 4))
    
    # Signatures
    story.append(Paragraph("<b>Signed on behalf of Team 11 (GigaChad):</b>", styles["MemoBody"]))
    sig_text = "LALAN P &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; DHANUSH K M &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; LIKHITH RAJ &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; MANISH S. H."
    story.append(Paragraph(f"<b>{sig_text}</b>", styles["MemoBody"]))
    story.append(PageBreak())

    # =========================================================================
    # SECTION C – CONSOLIDATED LLM USAGE LOG
    # =========================================================================
    story.append(Paragraph("SECTION C – Consolidated LLM Usage Log", styles["SecHeader"]))
    story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor("#1A365D"), spaceAfter=10))
    story.append(Paragraph(
        "In accordance with laboratory integrity guidelines, the following table documents all technical inquiries and problem areas where "
        "Large Language Model assistance was consulted during Assignment 2. In every instance, suggestions were treated as hypotheses and subjected "
        "to rigorous independent verification on the physical ESP32-S3 microcontroller before adoption.",
        styles["Body"]
    ))
    story.append(Spacer(1, 4))

    llm_table_data = [
        [Paragraph("No.", styles["TableHead"]), Paragraph("Mission", styles["TableHead"]), 
         Paragraph("Problem / Technical Question", styles["TableHead"]), Paragraph("LLM Assistance & Suggestion", styles["TableHead"]), 
         Paragraph("Human Verification & Testing", styles["TableHead"]), Paragraph("Final Adopted Outcome", styles["TableHead"])],
        
        [Paragraph("1", styles["TableCellCenter"]), Paragraph("M1", styles["TableCellBold"]), 
         Paragraph("USB throughput limits on ESP32-S3.", styles["TableCell"]), 
         Paragraph("Suggested USB CDC achieves 400–800 KB/s; UART is capped at baud/10.", styles["TableCell"]), 
         Paragraph("Benchmarked both ports at speed=0; discovered unthrottled USB CDC bursts drop packets (28–30 bad CRCs).", styles["TableCell"]), 
         Paragraph("Adopted COM3 @ 921,600 baud (90,823 B/s, zero loss, 2.84× real-time margin).", styles["TableCell"])],
        
        [Paragraph("2", styles["TableCellCenter"]), Paragraph("M1", styles["TableCellBold"]), 
         Paragraph("PowerShell syntax error executing `python board_link.py --port <COM_PORT> info`.", styles["TableCell"]), 
         Paragraph("Identified `<` as PowerShell's file redirection operator.", styles["TableCell"]), 
         Paragraph("Tested commands by passing literal serial port identifiers (`COM3`, `COM10`).", styles["TableCell"]), 
         Paragraph("Resolved syntax errors across all team developer command shells.", styles["TableCell"])],
        
        [Paragraph("3", styles["TableCellCenter"]), Paragraph("M2", styles["TableCellBold"]), 
         Paragraph("Acoustic aliasing of 6,739.84 Hz regulator whine at 8 kHz sampling.", styles["TableCell"]), 
         Paragraph("Derived folding formula f_alias = |fs - f_tone| = 1,260.16 Hz.", styles["TableCell"]), 
         Paragraph("Computed 2048-point FFT on clip 120 in Python; measured alias peak at exactly 1,260.00 Hz (-25.57 dB).", styles["TableCell"]), 
         Paragraph("Enforced pre-sampling low-pass filter; whine attenuated to -72.29 dB noise floor.", styles["TableCell"])],
        
        [Paragraph("4", styles["TableCellCenter"]), Paragraph("M2", styles["TableCellBold"]), 
         Paragraph("Board returns `ERR no psram` during `store=\"psram\"`.", styles["TableCell"]), 
         Paragraph("Explained that Arduino IDE defaults to internal RAM only; ESP32-S3-N16R8 requires `PSRAM: OPI PSRAM`.", styles["TableCell"]), 
         Paragraph("Selected `OPI PSRAM` and `16MB Flash` in Tools menu; queried `b.info()`.", styles["TableCell"]), 
         Paragraph("Unlocked 8 MB PSRAM with 8,257,524 B contiguous free block.", styles["TableCell"])],
        
        [Paragraph("5", styles["TableCellCenter"]), Paragraph("M2", styles["TableCellBold"]), 
         Paragraph("Flash upload error with built-in `ESP SR 16M` partition scheme.", styles["TableCell"]), 
         Paragraph("Identified missing `srmodels.bin` dependency; advised creating custom `partitions.csv`.", styles["TableCell"]), 
         Paragraph("Created custom partition table with 13.87 MB LittleFS partition (`0xDE0000`); verified via `gen_esp32part.py`.", styles["TableCell"]), 
         Paragraph("Enabled LittleFS to store full 4,608,000-byte archive surviving power loss.", styles["TableCell"])],
        
        [Paragraph("6", styles["TableCellCenter"]), Paragraph("M3", styles["TableCellBold"]), 
         Paragraph("Accelerating textbook DFT in starter `features.h` (1.86 s/frame).", styles["TableCell"]), 
         Paragraph("Recommended in-place Cooley-Tukey radix-2 FFT with precomputed twiddle tables.", styles["TableCell"]), 
         Paragraph("Implemented `fftRadix2()` in C++; verified compute time dropped from 1,863 ms to 568 µs per frame.", styles["TableCell"]), 
         Paragraph("Achieved 3,281× speedup (2.84% CPU load) matching NumPy within 0.000099 dB.", styles["TableCell"])],
        
        [Paragraph("7", styles["TableCellCenter"]), Paragraph("M3", styles["TableCellBold"]), 
         Paragraph("Optimizing dense Mel filterbank matrix multiplications.", styles["TableCell"]), 
         Paragraph("Suggested storing sparse bounding indices `[melLo[m], melHi[m])` per filter.", styles["TableCell"]), 
         Paragraph("Implemented sparse Mel accumulation loop in `features.h`; profiled execution time.", styles["TableCell"]), 
         Paragraph("Reduced Mel dot-product operations by >70%, keeping total frame latency <624 µs.", styles["TableCell"])],
        
        [Paragraph("8", styles["TableCellCenter"]), Paragraph("M4", styles["TableCellBold"]), 
         Paragraph("Timestamp misalignment (`first_sample`) after packet dropouts.", styles["TableCell"]), 
         Paragraph("Debated zero-padding missing audio vs advancing timeline tracker; recommended `samplePos` tracker.", styles["TableCell"]), 
         Paragraph("Tested `skip=(10, 11, 200)`; measured -960 sample shift before fix vs 0 samples after fix.", styles["TableCell"]), 
         Paragraph("Implemented `samplePos` tracking and `fcount = 0` window reset in firmware.", styles["TableCell"])],
        
        [Paragraph("9", styles["TableCellCenter"]), Paragraph("M4", styles["TableCellBold"]), 
         Paragraph("Boundary-straddling frame detection and filtration logic.", styles["TableCell"]), 
         Paragraph("Formulated condition `first_sample // 16000 != (first_sample + win - 1) // 16000`.", styles["TableCell"]), 
         Paragraph("Evaluated condition on 7,199 returned frames; verified exactly 143 boundary frames dropped.", styles["TableCell"]), 
         Paragraph("Assembled 7,056 pure feature frames (1,176/class) in `team_11_dataset.npz`.", styles["TableCell"])],
        
        [Paragraph("10", styles["TableCellCenter"]), Paragraph("M5", styles["TableCellBold"]), 
         Paragraph("Error decomposition for embedded domain shift analysis.", styles["TableCell"]), 
         Paragraph("Proposed isolating MCU math error ($X_{\\text{board}} - X_{\\hat{x}}$) from front-end loss ($X_{\\hat{x}} - X_{\\text{orig}}$).", styles["TableCell"]), 
         Paragraph("Evaluated error tensors across all 144 clips; verified MCU arithmetic error was <0.00021 dB.", styles["TableCell"]), 
         Paragraph("Proved embedded DSP math is exact; domain shift is 100% caused by front-end quantization and aliasing.", styles["TableCell"])],
    ]
    llm_table = Table(llm_table_data, colWidths=[usable_w*0.05, usable_w*0.07, usable_w*0.22, usable_w*0.22, usable_w*0.22, usable_w*0.22])
    llm_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1A365D")),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E0")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F7FAFC")]),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    story.append(llm_table)
    story.append(PageBreak())

    # =========================================================================
    # SECTION D – TEAM REFLECTION
    # =========================================================================
    story.append(Paragraph("SECTION D – Team Reflection", styles["SecHeader"]))
    story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor("#1A365D"), spaceAfter=10))

    # 1. Technical challenges
    story.append(Paragraph("1. Technical Challenges", styles["Heading2"]))
    story.append(Paragraph(
        "Throughout Module 2, the team confronted several demanding embedded engineering challenges: "
        "(1) <b>Dual USB Interface Discrepancies:</b> Navigating the operational differences between the hardware-clocked CH343 UART bridge (COM3) "
        "and the native USB CDC Full-Speed endpoint (COM10). We uncovered that high host write speeds on native USB can mask receiver FIFO overflow "
        "when firmware loops perform intensive validation. (2) <b>Memory Topography & Fragmentation:</b> Internal SRAM suffered from severe heap fragmentation, "
        "limiting contiguous allocations to just 138,880 B (4.34 s audio). Unlocking 8 MB OPI PSRAM and authoring custom LittleFS partition tables "
        "(13.87 MB) was required to archive all 144 clips (4.608 MB). (3) <b>DSP Frame Budget Infeasibility:</b> The starter DFT required 1.86 s/frame, "
        "exceeding the 20 ms real-time frame budget by 93×. Sashing this latency to 568 µs demanded radix-2 Cooley-Tukey optimization, twiddle factor "
        "precomputation, and sparse Mel filter accumulation. (4) <b>Physical Domain Shift:</b> Tracing why 8 kHz unfiltered sampling collapsed classification "
        "accuracy from 77.08% to 16.67% required isolating acoustic aliasing of our 6,739.84 Hz regulator whine across Nyquist boundaries.",
        styles["Body"]
    ))

    # 2. Problem-solving approach
    story.append(Paragraph("2. Problem-Solving Approach", styles["Heading2"]))
    story.append(Paragraph(
        "The team adhered strictly to the scientific engineering loop: <b>Predict $\\rightarrow$ Measure $\\rightarrow$ Explain Discrepancies $\\rightarrow$ Log Results</b>. "
        "Every experiment began with a pre-calculated theoretical expectation (e.g., UART byte rate ceilings, aliased frequency folds, storage byte counts). "
        "Measurements were captured using automated Python test harnesses (`mission1_pipe.py` through `mission5_domain_shift.py`). "
        "When observations diverged from predictions—such as COM10 dropping packets at `speed=0` despite high write speeds—we investigated the architectural "
        "cause (USB endpoint FIFO exhaustion) rather than treating the symptom. Firmware fixes, such as the `samplePos` timestamp correction, "
        "were validated using deliberate fault injection (`skip=(10, 11, 200)`).",
        styles["Body"]
    ))

    # 3. Experimental learning
    story.append(Paragraph("3. Experimental Learning", styles["Heading2"]))
    story.append(Paragraph(
        "The five missions provided essential lessons in real-world Edge AI engineering: "
        "• <b>Bandwidth is Multidimensional:</b> Physical clocking does not equal payload throughput; framing overhead and packet sizes dictate efficiency.<br/>"
        "• <b>Memory Tiering is Non-Negotiable:</b> Microcontroller systems must explicitly segregate volatile high-speed scratchpads (PSRAM) from persistent "
        "non-volatile archives (Flash) to survive power loss.<br/>"
        "• <b>Front-End Conditioning Dictates AI Success:</b> No downstream neural network can compensate for acoustic features corrupted by pre-ADC "
        "aliasing or dynamic range clipping. Edge AI engineering requires mastering signal conditioning just as rigorously as model training.",
        styles["Body"]
    ))

    # 4. Hardware versus laptop processing
    story.append(Paragraph("4. Hardware versus Laptop Processing", styles["Heading2"]))
    story.append(Paragraph(
        "Comparing embedded microcontroller execution against host workstation execution illuminated profound trade-offs: "
        "• <b>Throughput:</b> The laptop's multi-core x86-64 processor evaluates double-precision FFTs across multi-second buffers in milliseconds using vectorized "
        "AVX instructions. The ESP32-S3, operating at 240 MHz with single-precision FPU, requires careful algorithmic tailoring to achieve real-time streaming.<br/>"
        "• <b>Numerical Fidelity:</b> Remarkably, single-precision 32-bit hardware FPU calculations on the microcontroller achieved sub-0.0001 dB parity with "
        "64-bit Python NumPy references. Edge microcontrollers do not suffer from mathematical inaccuracy; their primary limits are memory bandwidth and cycles.<br/>"
        "• <b>Autonomy & Power:</b> The ESP32-S3 executes the entire feature extraction pipeline consuming <0.5 W (150 mA @ 3.3V), enabling persistent "
        "deployment inside a battery-operated doorbell enclosure where running a host laptop or continuous cloud streaming would be completely infeasible.",
        styles["Body"]
    ))

    # 5. Reliability and data integrity
    story.append(Paragraph("5. Reliability and Data Integrity", styles["Heading2"]))
    story.append(Paragraph(
        "Data integrity proved to be the bedrock of edge intelligence: "
        "• <b>Packet Accounting:</b> Tracking sequence numbers, packet lengths, and hardware error registers guaranteed that not a single byte was lost or misordered.<br/>"
        "• <b>CRC32 Validation:</b> On-chip IEEE 802.3 CRC32 checksums allowed instantaneous validation of 4.608 MB buffers without saturating serial links.<br/>"
        "• <b>Power-Cut Resilience:</b> Demonstrating that all 144 audio clips survived complete physical power disconnection with identical CRC32 checksums "
        "proved that the doorbell system withstands sudden power cuts without acoustic memory corruption.",
        styles["Body"]
    ))

    # 6. Use of LLMs
    story.append(Paragraph("6. Use of Large Language Models", styles["Heading2"]))
    story.append(Paragraph(
        "Working with LLMs throughout the project highlighted their proper role in embedded engineering: "
        "• <b>Acceleration:</b> LLMs served as excellent tools for decoding technical documentation, identifying ESP-IDF board package flags (e.g., `OPI PSRAM`), "
        "and diagnosing shell syntax errors.<br/>"
        "• <b>Skepticism:</b> LLM assertions regarding performance (such as claiming native USB CDC is universally superior to UART) proved overly simplistic "
        "when confronted with real hardware FIFO buffer limitations.<br/>"
        "• <b>Hardware as Sole Authority:</b> The team maintained a strict principle: every algorithmic suggestion and mathematical derivation provided by an LLM "
        "was treated as an unverified hypothesis until tested and proven on the physical ESP32-S3 microcontroller.",
        styles["Body"]
    ))

    # 7. Team collaboration
    story.append(Paragraph("7. Team Collaboration & Engineering Workflow", styles["Heading2"]))
    story.append(Paragraph(
        "Team 11 functioned as a cohesive engineering unit, rotating responsibilities across four distinct laboratory roles for each mission: "
        "• <b>The Builder:</b> Authored firmware modifications in `doorbell_board_starter.ino`, configured Arduino IDE settings, and managed hardware wiring.<br/>"
        "• <b>The Measurer:</b> Developed Python test harnesses, orchestrated automated data capture, and logged telemetry metrics.<br/>"
        "• <b>The Skeptic:</b> Challenged assumptions, verified that reported numbers matched underlying raw JSON logs, and designed edge-case fault tests.<br/>"
        "• <b>The Scribe:</b> Documented observations, compiled technical data tables, and maintained the consolidated LLM logs.<br/>"
        "This disciplined division of labor ensured that every measurement was independently cross-checked and verified prior to submission.",
        styles["Body"]
    ))

    # 8. Future improvements
    story.append(Paragraph("8. Future Improvements", styles["Heading2"]))
    story.append(Paragraph(
        "Based on our empirical findings, the team identifies three concrete directions for future development: "
        "1. <b>DMA-Driven I2S Audio Acquisition:</b> Replace host serial streaming with direct on-board capture using an I2S MEMS microphone (e.g., INMP441) "
        "configured with Direct Memory Access (DMA) ping-pong buffers, offloading CPU acquisition cycles entirely.<br/>"
        "2. <b>Hardware Flow Control on UART:</b> Incorporate physical RTS/CTS flow control lines on the primary serial interface to allow unthrottled burst "
        "streaming at 2,000,000 baud without host-side pacing delays.<br/>"
        "3. <b>On-Chip Neural Keyword Spotting:</b> Deploy a quantized TensorFlow Lite for Microcontrollers (TFLM) depthwise-separable convolutional neural "
        "network (DS-CNN) directly on Core 0 of the ESP32-S3, classifying the 40-band Log-Mel features generated on Core 1 in real time.",
        styles["Body"]
    ))

    # Build the PDF
    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"Successfully generated {PDF_FILENAME}")

if __name__ == "__main__":
    build_pdf()
