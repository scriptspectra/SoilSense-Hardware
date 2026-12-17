#!/usr/bin/env python3
"""
SoilSense NIR (Rev 2.0 DIY) — Complete Single-Page System Circuit Diagram (A3 Landscape)
Renders the entire Mainboard + Optical Head schematic cleanly on ONE page:
  - 30-pin DOIT ESP32 DevKit V1 (USB-Only Power) + Field Button SW1 + Status LED D_STAT
  - MCP1700-3302E/TO Dedicated Analog 3.3V LDO (+3V3_ANA) + Decoupling
  - ADS1115 16-bit I2C ADC (0x48) Differential AIN0-AIN1 + AIN2 (LED_ISENSE) + AIN3 (NTC)
  - 5x AO3400A Low-Side LED Drivers + Shared 10R 1% 0.5W Sense Resistor
  - Optical Head: BPW34 + MCP6002 Dual-Range TIA (JP_GAIN 100k/470k) + 0.254V Ref Buffer
  - Optical Head: AS7341 Breakout (0x39), 10k NTC Thermistor, and 5 LEDs (740/850/890/940nm + 45d White)
"""

from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.pagesizes import A3, landscape
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas

ROOT = Path(__file__).resolve().parent.parent
OUT_PDF = ROOT / "SoilSense_NIR_Complete_Circuit_1Page.pdf"

# Color palette (high-contrast engineering print style)
C_WIRE_SIG  = colors.HexColor("#15803d")  # Signal green
C_WIRE_PWR5 = colors.HexColor("#b91c1c")  # +5V_USB red
C_WIRE_ANA  = colors.HexColor("#7c3aed")  # +3V3_ANA / analog purple
C_WIRE_DIG  = colors.HexColor("#0284c7")  # +3V3_DIG / I2C blue
C_WIRE_GND  = colors.HexColor("#1e293b")  # GND dark slate
C_WIRE_LED  = colors.HexColor("#c2410c")  # LED drive orange
C_SYM_FILL  = colors.HexColor("#fefce8")
C_SYM_LINE  = colors.HexColor("#7f1d1d")
C_IC_FILL   = colors.HexColor("#f8fafc")
C_TEXT      = colors.HexColor("#0f172a")
C_SUBTEXT   = colors.HexColor("#334155")
C_WARN_BG   = colors.HexColor("#fff7ed")
C_WARN_BD   = colors.HexColor("#ea580c")


def X(v): return v * mm
def Y(v): return v * mm


def wire(c, x1, y1, x2, y2, col=C_WIRE_SIG, lw=0.85):
    c.setStrokeColor(col)
    c.setLineWidth(lw)
    c.line(X(x1), Y(y1), X(x2), Y(y2))


def dot(c, x, y, col=C_WIRE_SIG, r=0.65):
    c.setFillColor(col)
    c.circle(X(x), Y(y), r * mm, fill=1, stroke=0)


def gnd_sym(c, x, y, drop=3.0):
    wire(c, x, y, x, y - drop, C_WIRE_GND, 0.8)
    c.setStrokeColor(C_WIRE_GND)
    c.setLineWidth(0.9)
    c.line(X(x - 2.2), Y(y - drop), X(x + 2.2), Y(y - drop))
    c.line(X(x - 1.4), Y(y - drop - 1.0), X(x + 1.4), Y(y - drop - 1.0))
    c.line(X(x - 0.6), Y(y - drop - 2.0), X(x + 0.6), Y(y - drop - 2.0))


def pwr_flag_sym(c, x, y, label, col=C_WIRE_PWR5):
    wire(c, x, y, x, y + 3.0, col, 0.85)
    c.setStrokeColor(col)
    c.setLineWidth(0.9)
    c.line(X(x - 1.8), Y(y + 3.0), X(x + 1.8), Y(y + 3.0))
    c.setFillColor(col)
    c.setFont("Helvetica-Bold", 6.2)
    c.drawCentredString(X(x), Y(y + 3.8), label)


def res_h(c, cx, cy, ref, val, col=C_WIRE_SIG):
    # Pins at (cx-5.5, cy) and (cx+5.5, cy)
    wire(c, cx - 5.5, cy, cx - 3.0, cy, col)
    wire(c, cx + 3.0, cy, cx + 5.5, cy, col)
    c.setStrokeColor(C_SYM_LINE)
    c.setFillColor(C_SYM_FILL)
    c.setLineWidth(0.7)
    c.rect(X(cx - 3.0), Y(cy - 1.2), 6.0 * mm, 2.4 * mm, fill=1, stroke=1)
    c.setFillColor(C_TEXT)
    c.setFont("Helvetica-Bold", 5.6)
    c.drawCentredString(X(cx), Y(cy + 1.8), ref)
    c.setFillColor(C_SUBTEXT)
    c.setFont("Helvetica", 5.2)
    c.drawCentredString(X(cx), Y(cy - 3.2), val)


def res_v(c, cx, cy, ref, val, col=C_WIRE_SIG, lx_off=2.2):
    # Pins at (cx, cy+5.5) and (cx, cy-5.5)
    wire(c, cx, cy + 5.5, cx, cy + 3.0, col)
    wire(c, cx, cy - 3.0, cx, cy - 5.5, col)
    c.setStrokeColor(C_SYM_LINE)
    c.setFillColor(C_SYM_FILL)
    c.setLineWidth(0.7)
    c.rect(X(cx - 1.2), Y(cy - 3.0), 2.4 * mm, 6.0 * mm, fill=1, stroke=1)
    c.setFillColor(C_TEXT)
    c.setFont("Helvetica-Bold", 5.6)
    c.drawString(X(cx + lx_off), Y(cy + 0.6), ref)
    c.setFillColor(C_SUBTEXT)
    c.setFont("Helvetica", 5.1)
    c.drawString(X(cx + lx_off), Y(cy - 1.6), val)


def cap_v(c, cx, cy, ref, val, col=C_WIRE_SIG, lx_off=2.5):
    # Pins at (cx, cy+4.0) and (cx, cy-4.0)
    wire(c, cx, cy + 4.0, cx, cy + 0.7, col)
    wire(c, cx, cy - 0.7, cx, cy - 4.0, col)
    c.setStrokeColor(C_SYM_LINE)
    c.setLineWidth(1.0)
    c.line(X(cx - 2.0), Y(cy + 0.7), X(cx + 2.0), Y(cy + 0.7))
    c.line(X(cx - 2.0), Y(cy - 0.7), X(cx + 2.0), Y(cy - 0.7))
    c.setFillColor(C_TEXT)
    c.setFont("Helvetica-Bold", 5.5)
    c.drawString(X(cx + lx_off), Y(cy + 0.5), ref)
    c.setFillColor(C_SUBTEXT)
    c.setFont("Helvetica", 5.0)
    c.drawString(X(cx + lx_off), Y(cy - 1.6), val)


def cap_h(c, cx, cy, ref, val, col=C_WIRE_SIG):
    # Pins at (cx-4.0, cy) and (cx+4.0, cy)
    wire(c, cx - 4.0, cy, cx - 0.7, cy, col)
    wire(c, cx + 0.7, cy, cx + 4.0, cy, col)
    c.setStrokeColor(C_SYM_LINE)
    c.setLineWidth(1.0)
    c.line(X(cx - 0.7), Y(cy - 2.0), X(cx - 0.7), Y(cy + 2.0))
    c.line(X(cx + 0.7), Y(cy - 2.0), X(cx + 0.7), Y(cy + 2.0))
    c.setFillColor(C_TEXT)
    c.setFont("Helvetica-Bold", 5.5)
    c.drawCentredString(X(cx), Y(cy + 2.4), ref)
    c.setFillColor(C_SUBTEXT)
    c.setFont("Helvetica", 5.0)
    c.drawCentredString(X(cx), Y(cy - 3.6), val)


def led_h(c, cx, cy, ref, val, col=C_WIRE_LED):
    # Anode left (cx-4.5, cy), Cathode right (cx+4.5, cy)
    wire(c, cx - 4.5, cy, cx - 1.6, cy, col)
    wire(c, cx + 1.6, cy, cx + 4.5, cy, col)
    c.setStrokeColor(C_SYM_LINE)
    c.setFillColor(C_SYM_FILL)
    c.setLineWidth(0.7)
    p = c.beginPath()
    p.moveTo(X(cx - 1.6), Y(cy - 1.6))
    p.lineTo(X(cx - 1.6), Y(cy + 1.6))
    p.lineTo(X(cx + 1.6), Y(cy))
    p.close()
    c.drawPath(p, stroke=1, fill=1)
    c.line(X(cx + 1.6), Y(cy - 1.6), X(cx + 1.6), Y(cy + 1.6))
    # Light arrows
    c.setLineWidth(0.5)
    for dx in (-0.3, 0.9):
        c.line(X(cx + dx), Y(cy + 2.0), X(cx + dx + 1.0), Y(cy + 3.2))
    c.setFillColor(C_TEXT)
    c.setFont("Helvetica-Bold", 5.4)
    c.drawCentredString(X(cx), Y(cy + 3.8), f"{ref} ({val})")


def mosfet_n(c, cx, cy, ref, val="AO3400A"):
    # Gate left (cx-5, cy), Drain top (cx, cy+5), Source bottom (cx, cy-5)
    c.setStrokeColor(C_SYM_LINE)
    c.setFillColor(C_SYM_FILL)
    c.setLineWidth(0.7)
    c.circle(X(cx), Y(cy), 3.4 * mm, fill=1, stroke=1)
    wire(c, cx - 5.0, cy, cx - 1.5, cy, C_WIRE_SIG)
    c.setStrokeColor(C_SYM_LINE)
    c.setLineWidth(1.0)
    c.line(X(cx - 1.5), Y(cy - 1.8), X(cx - 1.5), Y(cy + 1.8))
    c.line(X(cx - 0.5), Y(cy - 1.8), X(cx - 0.5), Y(cy + 1.8))
    c.setLineWidth(0.7)
    c.line(X(cx - 0.5), Y(cy + 1.3), X(cx + 1.4), Y(cy + 1.3))
    c.line(X(cx + 1.4), Y(cy + 1.3), X(cx + 1.4), Y(cy + 5.0))
    c.line(X(cx - 0.5), Y(cy - 1.3), X(cx + 1.4), Y(cy - 1.3))
    c.line(X(cx + 1.4), Y(cy - 1.3), X(cx + 1.4), Y(cy - 5.0))
    # Pin labels
    c.setFillColor(C_SUBTEXT)
    c.setFont("Helvetica", 4.6)
    c.drawString(X(cx - 4.8), Y(cy + 0.6), "1:G")
    c.drawString(X(cx + 1.8), Y(cy + 3.5), "3:D")
    c.drawString(X(cx + 1.8), Y(cy - 4.2), "2:S")
    c.setFillColor(C_TEXT)
    c.setFont("Helvetica-Bold", 5.5)
    c.drawString(X(cx + 3.8), Y(cy + 0.5), ref)
    c.setFont("Helvetica", 5.0)
    c.drawString(X(cx + 3.8), Y(cy - 1.4), val)
    return (cx - 5.0, cy), (cx + 1.4, cy + 5.0), (cx + 1.4, cy - 5.0)


def opamp_tri(c, cx, cy, unit_lbl, p_in_p, p_in_m, p_out, inv_top=True):
    # Triangle left at cx-8, tip right at cx+8, height +-7mm
    c.setStrokeColor(C_SYM_LINE)
    c.setFillColor(C_SYM_FILL)
    c.setLineWidth(0.8)
    p = c.beginPath()
    p.moveTo(X(cx - 8.0), Y(cy - 7.0))
    p.lineTo(X(cx - 8.0), Y(cy + 7.0))
    p.lineTo(X(cx + 8.0), Y(cy))
    p.close()
    c.drawPath(p, stroke=1, fill=1)
    y_top, y_bot = cy + 3.2, cy - 3.2
    c.setFillColor(C_TEXT)
    c.setFont("Helvetica-Bold", 7.0)
    c.drawString(X(cx - 7.0), Y(y_top - 0.8), "-" if inv_top else "+")
    c.drawString(X(cx - 7.0), Y(y_bot - 0.8), "+" if inv_top else "-")
    c.setFont("Helvetica-Bold", 5.5)
    c.drawString(X(cx - 3.5), Y(cy - 0.6), unit_lbl)
    c.setFont("Helvetica", 4.8)
    c.setFillColor(C_SUBTEXT)
    c.drawRightString(X(cx - 8.5), Y(y_top + 0.6), p_in_m if inv_top else p_in_p)
    c.drawRightString(X(cx - 8.5), Y(y_bot + 0.6), p_in_p if inv_top else p_in_m)
    c.drawString(X(cx + 8.5), Y(cy + 0.6), p_out)
    return (cx - 8.0, y_top), (cx - 8.0, y_bot), (cx + 8.0, cy)


def net_tag(c, x, y, text, col=C_TEXT, align="left"):
    c.setFillColor(col)
    c.setFont("Helvetica-Bold", 5.5)
    if align == "right":
        c.drawRightString(X(x), Y(y), text)
    elif align == "center":
        c.drawCentredString(X(x), Y(y), text)
    else:
        c.drawString(X(x), Y(y), text)


def draw_complete():
    W, H = landscape(A3)  # 420 mm x 297 mm
    c = canvas.Canvas(str(OUT_PDF), pagesize=(W, H))
    c.setTitle("SoilSense NIR (Rev 2.0 DIY) — Complete One-Page Circuit Diagram")

    # Outer Border
    c.setStrokeColor(C_TEXT)
    c.setLineWidth(1.0)
    c.rect(X(6), Y(6), X(408), Y(285))

    # Top Title Banner
    c.setFillColor(colors.HexColor("#0f172a"))
    c.rect(X(6), Y(281), X(408), Y(10), fill=1, stroke=0)
    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 11.5)
    c.drawString(X(10), Y(285.5), "SOILSENSE NIR (REV 2.0 DIY) — COMPLETE SYSTEM CIRCUIT DIAGRAM (1-PAGE MASTER SCHEMATIC)")
    c.setFont("Helvetica", 8.0)
    c.drawRightString(X(410), Y(285.5), "30-Pin DOIT ESP32 DevKit V1 (USB Only)  |  ADS1115 (0x48)  |  BPW34 + MCP6002 Dual-Range TIA  |  AS7341 (0x39)  |  5x LEDs + 10R Sense")

    # =========================================================================
    # ZONE FRAMES (Mainboard Left/Center vs Optical Head Right)
    # =========================================================================
    c.saveState()
    c.setDash(4, 2)
    c.setStrokeColor(colors.HexColor("#1d4ed8"))
    c.setLineWidth(0.9)
    c.rect(X(9), Y(36), X(252), Y(242))
    c.setStrokeColor(colors.HexColor("#047857"))
    c.rect(X(266), Y(36), X(145), Y(242))
    c.restoreState()

    c.setFillColor(colors.HexColor("#1e3a8a"))
    c.setFont("Helvetica-Bold", 9.0)
    c.drawString(X(12), Y(273), "BOARD A: MAINBOARD (USB Power, ESP32 DevKit V1, MCP1700 Analog LDO, ADS1115 ADC, 5x LED Drivers + 10R Sense)")
    c.setFillColor(colors.HexColor("#065f46"))
    c.drawString(X(269), Y(273), "BOARD B: OPTICAL HEAD (Mounted on 45°/0° Chamber — BPW34, MCP6002 TIA, AS7341, NTC, 5x LEDs)")

    # =========================================================================
    # 1. ESP32 DEVKIT V1 (30-PIN) + UI BUTTON & STATUS LED
    # =========================================================================
    ex, ey, ew, eh = 24, 152, 54, 108
    c.setStrokeColor(C_SYM_LINE)
    c.setFillColor(C_IC_FILL)
    c.setLineWidth(1.0)
    c.rect(X(ex), Y(ey), X(ew), Y(eh), fill=1, stroke=1)
    c.setFillColor(C_TEXT)
    c.setFont("Helvetica-Bold", 8.0)
    c.drawCentredString(X(ex + ew / 2), Y(ey + eh - 6), "U1 / J1_L & J1_R")
    c.setFont("Helvetica-Bold", 7.2)
    c.drawCentredString(X(ex + ew / 2), Y(ey + eh - 11), "DOIT ESP32 DevKit V1")
    c.setFont("Helvetica", 6.2)
    c.drawCentredString(X(ex + ew / 2), Y(ey + eh - 15.5), "(30-Pin ESP32-WROOM-32)")

    # USB Power Bank Input at bottom of ESP32
    c.setFillColor(colors.HexColor("#fef2f2"))
    c.setStrokeColor(C_WIRE_PWR5)
    c.rect(X(ex + 10), Y(ey - 10), X(34), Y(10), fill=1, stroke=1)
    c.setFillColor(C_WIRE_PWR5)
    c.setFont("Helvetica-Bold", 6.2)
    c.drawCentredString(X(ex + 27), Y(ey - 4.5), "MICRO-USB PORT ONLY")
    c.setFont("Helvetica", 5.4)
    c.drawCentredString(X(ex + 27), Y(ey - 8.2), "5V USB Power Bank (No Ext 5V on VIN!)")

    # Left pins of ESP32 (J1_L)
    left_pins = [
        (246, "L-15: VIN (+5V Out)", "+5V_USB", C_WIRE_PWR5),
        (236, "L-14: GND", "GND", C_WIRE_GND),
        (222, "L-8: D25", "LED_740_CTRL", C_WIRE_SIG),
        (212, "L-9: D26", "LED_850_CTRL", C_WIRE_SIG),
        (202, "L-10: D27", "LED_890_CTRL", C_WIRE_SIG),
        (192, "L-6: D32", "LED_940_CTRL", C_WIRE_SIG),
        (182, "L-7: D33", "LED_WHT_CTRL", C_WIRE_SIG),
    ]
    for py, plbl, net, col in left_pins:
        wire(c, ex - 6, py, ex, py, col)
        c.setFillColor(C_TEXT)
        c.setFont("Helvetica", 5.6)
        c.drawString(X(ex + 1.5), Y(py - 0.8), plbl)
        if net not in ("+5V_USB", "GND"):
            net_tag(c, ex - 6.8, py - 0.7, net, col, align="right")

    # Right pins of ESP32 (J1_R)
    right_pins = [
        (246, "R-15: 3V3 (+3V3_DIG)", "+3V3_DIG", C_WIRE_DIG),
        (236, "R-14: GND", "GND", C_WIRE_GND),
        (222, "R-5: D21 (SDA)", "I2C_SDA", C_WIRE_DIG),
        (212, "R-2: D22 (SCL)", "I2C_SCL", C_WIRE_DIG),
        (202, "R-10: RX2 (D16)", "AS7341_INT", C_WIRE_DIG),
        (192, "R-9: TX2 (D17)", "ADS_RDY", C_WIRE_DIG),
        (176, "R-6: D19 (STAT)", "", C_WIRE_SIG),
        (164, "R-7: D18 (BTN)", "", C_WIRE_SIG),
    ]
    for py, plbl, net, col in right_pins:
        wire(c, ex + ew, py, ex + ew + 6, py, col)
        c.setFillColor(C_TEXT)
        c.setFont("Helvetica", 5.6)
        c.drawRightString(X(ex + ew - 1.5), Y(py - 0.8), plbl)
        if net not in ("", "+3V3_DIG", "GND"):
            net_tag(c, ex + ew + 6.8, py - 0.7, net, col, align="left")

    c.setFillColor(C_SUBTEXT)
    c.setFont("Helvetica-Oblique", 5.0)
    c.drawCentredString(X(ex + ew / 2), Y(ey + 4), "NC: EN,VP,VN,D34,D35,D14,D12,D13,D23,TX0,RX0,D5,D4,D2,D15")

    # ESP32 GND connections
    gnd_sym(c, ex - 6, 236, 3.0)
    gnd_sym(c, ex + ew + 6, 236, 3.0)

    # +3V3_DIG flag & decoupling note
    pwr_flag_sym(c, ex + ew + 6, 246, "+3V3_DIG (to AS7341 only)", C_WIRE_DIG)

    # Field UI: D_STAT on D19 (y=176) & SW1 on D18 (y=164)
    res_h(c, ex + ew + 12, 176, "R_STAT", "330R", C_WIRE_SIG)
    led_h(c, ex + ew + 22, 176, "D_STAT", "Green", C_WIRE_SIG)
    wire(c, ex + ew + 26.5, 176, ex + ew + 30, 176, C_WIRE_GND)
    gnd_sym(c, ex + ew + 30, 176, 3.0)

    # SW1 push button on D18
    wire(c, ex + ew + 6, 164, ex + ew + 10, 164, C_WIRE_SIG)
    c.setStrokeColor(C_SYM_LINE)
    c.rect(X(ex + ew + 10), Y(162.5), X(7), Y(3), fill=1, stroke=1)
    net_tag(c, ex + ew + 13.5, 166.2, "SW1 (BTN_SCAN)", C_TEXT, "center")
    wire(c, ex + ew + 17, 164, ex + ew + 24, 164, C_WIRE_GND)
    cap_v(c, ex + ew + 9.5, 158, "C_DEB", "100nF", C_WIRE_SIG, 2.2)
    wire(c, ex + ew + 9.5, 164, ex + ew + 9.5, 162, C_WIRE_SIG)
    dot(c, ex + ew + 9.5, 164, C_WIRE_SIG)
    gnd_sym(c, ex + ew + 9.5, 154, 2.5)
    gnd_sym(c, ex + ew + 24, 164, 3.0)

    # =========================================================================
    # 2. POWER DISTRIBUTION & MCP1700-3302E/TO QUIET ANALOG 3.3V LDO (Bottom Left)
    # =========================================================================
    # Connect +5V_USB from J1_L-15 (18, 246) down to power rail bus at y=126
    wire(c, 18, 246, 12, 246, C_WIRE_PWR5, 1.1)
    wire(c, 12, 246, 12, 126, C_WIRE_PWR5, 1.1)
    pwr_flag_sym(c, 12, 246, "+5V_USB (~4.70V)", C_WIRE_PWR5)
    wire(c, 12, 126, 86, 126, C_WIRE_PWR5, 1.1)
    net_tag(c, 14, 127.2, "+5V_USB BUS", C_WIRE_PWR5)

    cap_v(c, 22, 118, "C_BULK", "100uF", C_WIRE_PWR5, 2.3)
    wire(c, 22, 126, 22, 122, C_WIRE_PWR5)
    dot(c, 22, 126, C_WIRE_PWR5)
    gnd_sym(c, 22, 114, 2.5)

    cap_v(c, 36, 118, "C_BULK2", "100nF", C_WIRE_PWR5, 2.3)
    wire(c, 36, 126, 36, 122, C_WIRE_PWR5)
    dot(c, 36, 126, C_WIRE_PWR5)
    gnd_sym(c, 36, 114, 2.5)

    cap_v(c, 50, 118, "C_IN1", "1uF", C_WIRE_PWR5, 2.3)
    wire(c, 50, 126, 50, 122, C_WIRE_PWR5)
    dot(c, 50, 126, C_WIRE_PWR5)
    gnd_sym(c, 50, 114, 2.5)

    # U3 MCP1700-3302E/TO
    u3x, u3y = 66, 124
    c.setStrokeColor(C_SYM_LINE)
    c.setFillColor(C_IC_FILL)
    c.rect(X(u3x - 7), Y(u3y - 5), X(14), Y(10), fill=1, stroke=1)
    c.setFillColor(C_TEXT)
    c.setFont("Helvetica-Bold", 6.2)
    c.drawCentredString(X(u3x), Y(u3y + 1.5), "U3: MCP1700")
    c.setFont("Helvetica", 5.2)
    c.drawCentredString(X(u3x), Y(u3y - 1.5), "3302E/TO (3.3V)")
    c.drawString(X(u3x - 6.5), Y(u3y + 2.6), "2:VIN")
    c.drawRightString(X(u3x + 6.5), Y(u3y + 2.6), "3:VOUT")
    c.drawCentredString(X(u3x), Y(u3y - 4.3), "1:GND")

    wire(c, 50, 126, u3x - 7, 126, C_WIRE_PWR5, 1.0)
    gnd_sym(c, u3x, u3y - 5, 4.0)
    wire(c, u3x + 7, 126, 108, 126, C_WIRE_ANA, 1.1)
    pwr_flag_sym(c, 86, 126, "+3V3_ANA (Quiet)", C_WIRE_ANA)

    cap_v(c, 84, 118, "C_OUT1", "1uF", C_WIRE_ANA, 2.3)
    wire(c, 84, 126, 84, 122, C_WIRE_ANA)
    dot(c, 84, 126, C_WIRE_ANA)
    gnd_sym(c, 84, 114, 2.5)

    cap_v(c, 98, 118, "C_OUT2", "10uF", C_WIRE_ANA, 2.3)
    wire(c, 98, 126, 98, 122, C_WIRE_ANA)
    dot(c, 98, 126, C_WIRE_ANA)
    gnd_sym(c, 98, 114, 2.5)

    # =========================================================================
    # 3. ADS1115 16-BIT I2C ADC (0x48) — CENTER-LEFT BELOW ESP32
    # =========================================================================
    adx, ady, adw, adh = 114, 52, 46, 56
    c.setStrokeColor(C_SYM_LINE)
    c.setFillColor(C_IC_FILL)
    c.rect(X(adx), Y(ady), X(adw), Y(adh), fill=1, stroke=1)
    c.setFillColor(C_TEXT)
    c.setFont("Helvetica-Bold", 7.2)
    c.drawCentredString(X(adx + adw / 2), Y(ady + adh - 5.5), "U_ADS1115")
    c.setFont("Helvetica", 5.8)
    c.drawCentredString(X(adx + adw / 2), Y(ady + adh - 10.0), "16-Bit ADC (0x48)")

    ads_left = [
        (96, "1: VDD", "+3V3_ANA", C_WIRE_ANA),
        (88, "2: GND", "GND", C_WIRE_GND),
        (80, "5: ADDR (0x48)", "GND", C_WIRE_GND),
        (72, "3: SCL", "I2C_SCL", C_WIRE_DIG),
        (64, "4: SDA", "I2C_SDA", C_WIRE_DIG),
        (56, "6: ALRT", "ADS_RDY", C_WIRE_DIG),
    ]
    for py, lbl, net, col in ads_left:
        wire(c, adx - 7, py, adx, py, col)
        c.setFillColor(C_TEXT)
        c.setFont("Helvetica", 5.4)
        c.drawString(X(adx + 1.5), Y(py - 0.8), lbl)
        if net not in ("+3V3_ANA", "GND"):
            net_tag(c, adx - 7.8, py - 0.7, net, col, "right")
    net_tag(c, adx - 7.8, 95.3, "+3V3_ANA", C_WIRE_ANA, "right")
    cap_v(c, adx - 4, 102, "C_ADS1", "100nF", C_WIRE_ANA, -11.5)
    wire(c, adx - 4, 96, adx - 4, 98, C_WIRE_ANA)
    dot(c, adx - 4, 96, C_WIRE_ANA)
    wire(c, adx - 4, 106, adx - 4, 109, C_WIRE_GND)
    gnd_sym(c, adx - 4, 109, -2.5)
    wire(c, adx - 7, 88, adx - 10, 88, C_WIRE_GND)
    wire(c, adx - 7, 80, adx - 10, 80, C_WIRE_GND)
    wire(c, adx - 10, 88, adx - 10, 80, C_WIRE_GND)
    gnd_sym(c, adx - 10, 80, 3.0)

    ads_right = [
        (94, "7: A0 (Diff+)", "TIA_OUT_FILT", C_WIRE_ANA),
        (83, "8: A1 (Diff-)", "VREF_BIAS", C_WIRE_ANA),
        (72, "9: A2 (Isense)", "LED_ISENSE", C_WIRE_LED),
        (61, "10: A3 (Temp)", "NTC_TEMP", C_WIRE_SIG),
    ]
    for py, lbl, net, col in ads_right:
        wire(c, adx + adw, py, adx + adw + 7, py, col)
        c.setFillColor(C_TEXT)
        c.setFont("Helvetica", 5.4)
        c.drawRightString(X(adx + adw - 1.5), Y(py - 0.8), lbl)
        net_tag(c, adx + adw + 7.8, py - 0.7, net, col, "left")

    # =========================================================================
    # 4. FIVE LED DRIVERS (AO3400A) + SHARED 10R SENSE RESISTOR (MAINBOARD RIGHT)
    # =========================================================================
    drv_x0 = 176
    wire(c, 165, 258, 224, 258, C_WIRE_PWR5, 1.0)
    net_tag(c, 165, 259.2, "+5V_USB (LED Supply)", C_WIRE_PWR5)
    cap_v(c, 168, 250, "C_LED1", "10uF", C_WIRE_PWR5, 2.2)
    wire(c, 168, 258, 168, 254, C_WIRE_PWR5)
    gnd_sym(c, 168, 246, 2.5)
    cap_v(c, 180, 250, "C_LED2", "100nF", C_WIRE_PWR5, 2.2)
    wire(c, 180, 258, 180, 254, C_WIRE_PWR5)
    gnd_sym(c, 180, 246, 2.5)

    led_specs = [
        (1, "LED_740_CTRL", "130R 1/4W", "20.7mA", 232),
        (2, "LED_850_CTRL", "56R 1/2W",  "50.8mA", 206),
        (3, "LED_890_CTRL", "56R 1/2W",  "50.0mA", 180),
        (4, "LED_940_CTRL", "56R 1/2W",  "50.8mA", 154),
        (5, "LED_WHT_CTRL", "75R 1/4W",  "20.0mA", 128),
    ]
    # Shared LED_SRC_BUS at x=219
    bus_x = 219.0
    wire(c, bus_x, 123, bus_x, 227, C_WIRE_LED, 1.0)
    net_tag(c, bus_x + 1.5, 118, "LED_SRC_BUS", C_WIRE_LED)

    for idx, cnet, rval, imax, ry in led_specs:
        # R_LEDx from +5V_USB down/across to LEDx_A
        net_tag(c, 174, ry + 6.2, "+5V_USB", C_WIRE_PWR5, "right")
        wire(c, 175, ry + 7, 182, ry + 7, C_WIRE_PWR5)
        res_h(c, 187.5, ry + 7, f"R_LED{idx}", rval, C_WIRE_LED)
        wire(c, 193, ry + 7, 228, ry + 7, C_WIRE_LED)
        net_tag(c, 227, ry + 8.1, f"LED{idx}_A ({imax})", C_WIRE_LED, "right")

        # AO3400A MOSFET Qx
        g_pt, d_pt, s_pt = mosfet_n(c, 206, ry - 2, f"Q{idx}", "AO3400A")
        wire(c, d_pt[0], d_pt[1], 228, d_pt[1], C_WIRE_LED)
        net_tag(c, 227, d_pt[1] + 1.1, f"LED{idx}_K", C_WIRE_LED, "right")

        # Gate resistor + pulldown
        res_h(c, 192, ry - 2, f"R_G{idx}", "100R", C_WIRE_SIG)
        wire(c, 197.5, ry - 2, g_pt[0], g_pt[1], C_WIRE_SIG)
        wire(c, 182, ry - 2, 186.5, ry - 2, C_WIRE_SIG)
        net_tag(c, 181.2, ry - 2.6, cnet, C_WIRE_SIG, "right")
        res_v(c, 199, ry - 10, f"R_PD{idx}", "100k", C_WIRE_GND, 1.8)
        wire(c, 199, ry - 4.5, 199, ry - 2, C_WIRE_SIG)
        dot(c, 199, ry - 2, C_WIRE_SIG)
        gnd_sym(c, 199, ry - 15.5, 2.0)

        # Source -> shared LED_SRC_BUS
        wire(c, s_pt[0], s_pt[1], bus_x, s_pt[1], C_WIRE_LED)
        dot(c, bus_x, s_pt[1], C_WIRE_LED)

    # Shared R_SENSE (10R 1% 0.5W) + RC Filter -> LED_ISENSE
    wire(c, bus_x, 123, bus_x, 108, C_WIRE_LED, 1.0)
    res_v(c, bus_x, 102, "R_SENSE", "10R 1% 0.5W", C_WIRE_LED, 2.2)
    gnd_sym(c, bus_x, 96.5, 3.0)

    wire(c, bus_x, 108, 208, 108, C_WIRE_LED)
    dot(c, bus_x, 108, C_WIRE_LED)
    res_h(c, 202.5, 108, "R_IS_F", "1.0k", C_WIRE_LED)
    wire(c, 197, 108, 190, 108, C_WIRE_LED)
    cap_v(c, 192, 100, "C_IS_F", "100nF", C_WIRE_LED, 2.2)
    wire(c, 192, 108, 192, 104, C_WIRE_LED)
    dot(c, 192, 108, C_WIRE_LED)
    gnd_sym(c, 192, 96, 2.5)
    net_tag(c, 189, 107.3, "LED_ISENSE (-> ADS1115 A2)", C_WIRE_LED, "right")

    # =========================================================================
    # 5. MAINBOARD <-> OPTICAL HEAD INTERCONNECT CONNECTORS (J_HEAD & J_LEDS)
    # =========================================================================
    def draw_conn_box(cx, cy, title, pins_list, col):
        bh = len(pins_list) * 5.2 + 7
        c.setStrokeColor(C_SYM_LINE)
        c.setFillColor(C_IC_FILL)
        c.rect(X(cx), Y(cy), X(24), Y(bh), fill=1, stroke=1)
        c.setFillColor(C_TEXT)
        c.setFont("Helvetica-Bold", 6.2)
        c.drawCentredString(X(cx + 12), Y(cy + bh - 4.2), title)
        for i, pname in enumerate(pins_list):
            py = cy + bh - 9.0 - i * 5.2
            c.setFillColor(C_TEXT)
            c.setFont("Helvetica", 5.1)
            c.drawString(X(cx + 1.5), Y(py - 0.7), f"{i+1}: {pname}")
            wire(c, cx + 24, py, cx + 31, py, col, 0.65)
        return bh

    head_pins = ["+3V3_ANA", "+3V3_DIG", "GND", "I2C_SDA", "I2C_SCL", "AS7341_INT", "TIA_OUT_FILT", "VREF_BIAS", "NTC_TEMP", "GND"]
    led_pins  = ["LED1_A (740)", "LED1_K", "LED2_A (850)", "LED2_K", "LED3_A (890)", "LED3_K", "LED4_A (940)", "LED4_K", "LED5_A (WHT)", "LED5_K"]
    draw_conn_box(232, 42, "J_HEAD (2x5)", head_pins, C_WIRE_ANA)
    draw_conn_box(232, 114, "J_LEDS (2x5)", led_pins, C_WIRE_LED)

    # Dashed harness bridge arrows between Boards A and B
    c.saveState()
    c.setDash(2, 2)
    c.setStrokeColor(colors.HexColor("#475569"))
    c.line(X(260), Y(70), X(268), Y(70))
    c.line(X(260), Y(142), X(268), Y(142))
    c.restoreState()

    # =========================================================================
    # 6. BOARD B: OPTICAL HEAD — BPW34 + MCP6002 DUAL-RANGE TIA + REF BUFFER
    # =========================================================================
    # U2A TIA (top-right inside Optical Head)
    in_m_a, in_p_a, out_a = opamp_tri(c, 326, 224, "U2A (MCP6002)", "3", "2", "1", inv_top=True)
    # Power pins on U2A (Pin 8 VDD, Pin 4 VSS)
    wire(c, 326, 227.5, 326, 236, C_WIRE_ANA)
    net_tag(c, 326, 236.8, "8: +3V3_ANA", C_WIRE_ANA, "center")
    wire(c, 326, 220.5, 326, 214, C_WIRE_GND)
    net_tag(c, 327.2, 215, "4: GND", C_WIRE_GND)
    gnd_sym(c, 326, 214, 2.5)
    cap_v(c, 342, 230, "C_U2A", "100nF", C_WIRE_ANA, 2.0)
    wire(c, 342, 236, 342, 234, C_WIRE_ANA)
    wire(c, 326, 236, 354, 236, C_WIRE_ANA)
    gnd_sym(c, 342, 226, 2.0)
    cap_v(c, 354, 230, "C_U2B", "10uF", C_WIRE_ANA, 2.0)
    wire(c, 354, 236, 354, 234, C_WIRE_ANA)
    gnd_sym(c, 354, 226, 2.0)

    # BPW34 Photodiode (Anode 1 -> GND, Cathode 2 -> TIA_SUM Pin 2)
    pdx, pdy = 286, 227.2
    wire(c, pdx, pdy, in_m_a[0], in_m_a[1], C_WIRE_ANA, 1.0)
    net_tag(c, 302, pdy + 1.2, "TIA_SUM (<10mm!)", C_WIRE_ANA, "center")
    # Draw BPW34 diode symbol vertical at (286, 218)
    wire(c, pdx, pdy, pdx, 222, C_WIRE_ANA)
    c.setStrokeColor(C_SYM_LINE)
    c.setFillColor(C_SYM_FILL)
    p = c.beginPath()
    p.moveTo(X(pdx - 2.2), Y(216))
    p.lineTo(X(pdx + 2.2), Y(216))
    p.lineTo(X(pdx), Y(221))
    p.close()
    c.drawPath(p, stroke=1, fill=1)
    c.line(X(pdx - 2.2), Y(221), X(pdx + 2.2), Y(221))
    wire(c, pdx, 216, pdx, 212, C_WIRE_GND)
    gnd_sym(c, pdx, 212, 2.5)
    c.setFillColor(C_TEXT)
    c.setFont("Helvetica-Bold", 5.8)
    c.drawRightString(X(pdx - 2.8), Y(219), "D_PD1: BPW34")
    c.setFont("Helvetica", 5.0)
    c.drawRightString(X(pdx - 2.8), Y(217), "2:K (top) / 1:A (GND)")

    # Dual-range feedback network (Rf1A=100k/100pF vs Rf1B=470k/47pF) + JP_GAIN
    sum_x = 310
    dot(c, sum_x, in_m_a[1], C_WIRE_ANA)
    wire(c, sum_x, in_m_a[1], sum_x, 262, C_WIRE_ANA)
    res_h(c, 326, 244, "R_F1A", "100k 1%", C_WIRE_ANA)
    cap_h(c, 326, 251, "C_F1A", "100pF C0G", C_WIRE_ANA)
    res_h(c, 326, 257, "R_F1B", "470k 1%", C_WIRE_ANA)
    cap_h(c, 326, 263, "C_F1B", "47pF C0G", C_WIRE_ANA)
    for fy in (244, 251, 257, 263):
        wire(c, sum_x, fy, 320.5 if fy in (244, 257) else 322, fy, C_WIRE_ANA)
        wire(c, 331.5 if fy in (244, 257) else 330, fy, 344, fy, C_WIRE_ANA)
    wire(c, 344, 244, 344, 251, C_WIRE_ANA)
    wire(c, 344, 257, 344, 263, C_WIRE_ANA)

    # JP_GAIN 1x3 jumper box
    c.setStrokeColor(C_SYM_LINE)
    c.setFillColor(C_IC_FILL)
    c.rect(X(348), Y(246), X(14), Y(15), fill=1, stroke=1)
    c.setFillColor(C_TEXT)
    c.setFont("Helvetica-Bold", 5.5)
    c.drawCentredString(X(355), Y(258.5), "JP_GAIN")
    c.setFont("Helvetica", 4.9)
    c.drawString(X(349), Y(255.5), "1: 100k (Leaf)")
    c.drawString(X(349), Y(252.0), "2: OUTA")
    c.drawString(X(349), Y(248.5), "3: 470k (Dark)")
    wire(c, 344, 251, 348, 256, C_WIRE_ANA)
    wire(c, 344, 263, 348, 249, C_WIRE_ANA)
    wire(c, out_a[0], out_a[1], 366, out_a[1], C_WIRE_ANA)
    wire(c, 366, out_a[1], 366, 252.5, C_WIRE_ANA)
    wire(c, 362, 252.5, 366, 252.5, C_WIRE_ANA)

    # Output RC Filter -> TIA_OUT_FILT (to ADS1115 A0)
    res_h(c, 376, out_a[1], "R_OUT1", "1.0k 1%", C_WIRE_ANA)
    wire(c, 366, out_a[1], 370.5, out_a[1], C_WIRE_ANA)
    dot(c, 366, out_a[1], C_WIRE_ANA)
    wire(c, 381.5, out_a[1], 392, out_a[1], C_WIRE_ANA)
    cap_v(c, 388, out_a[1] - 8, "C_OUT3", "100nF", C_WIRE_ANA, 2.0)
    wire(c, 388, out_a[1], 388, out_a[1] - 4, C_WIRE_ANA)
    dot(c, 388, out_a[1], C_WIRE_ANA)
    gnd_sym(c, 388, out_a[1] - 12, 2.5)
    net_tag(c, 392.5, out_a[1] - 0.7, "TIA_OUT_FILT", C_WIRE_ANA)

    # U2B Buffered 0.254V Reference
    in_p_b, in_m_b, out_b = opamp_tri(c, 326, 184, "U2B (Buf)", "5", "6", "7", inv_top=False)
    wire(c, 286, 198, 286, 203, C_WIRE_ANA)
    net_tag(c, 286, 203.8, "+3V3_ANA", C_WIRE_ANA, "center")
    res_v(c, 286, 192.5, "R_REF1", "120k 1%", C_WIRE_ANA, 2.0)
    res_v(c, 286, 179.5, "R_REF2", "10k 1%", C_WIRE_GND, 2.0)
    wire(c, 286, 187, 286, 185, C_WIRE_ANA)
    gnd_sym(c, 286, 174, 2.5)
    cap_v(c, 302, 179.5, "C_REF", "100nF", C_WIRE_ANA, 2.0)
    wire(c, 286, 187.2, in_p_b[0], in_p_b[1], C_WIRE_ANA)
    dot(c, 302, 187.2, C_WIRE_ANA)
    wire(c, 302, 187.2, 302, 183.5, C_WIRE_ANA)
    gnd_sym(c, 302, 175.5, 2.0)

    # U2B Unity Feedback & connection to U2A INA+ & ADS1115 A1
    wire(c, out_b[0], out_b[1], 342, out_b[1], C_WIRE_ANA)
    wire(c, 342, out_b[1], 342, 174, C_WIRE_ANA)
    wire(c, 342, 174, 312, 174, C_WIRE_ANA)
    wire(c, 312, 174, 312, in_m_b[1], C_WIRE_ANA)
    wire(c, 312, in_m_b[1], in_m_b[0], in_m_b[1], C_WIRE_ANA)
    wire(c, 312, in_m_b[1], 312, in_p_a[1], C_WIRE_ANA)
    wire(c, 312, in_p_a[1], in_p_a[0], in_p_a[1], C_WIRE_ANA)
    net_tag(c, 343.5, out_b[1] - 0.7, "VREF_BIAS = 0.254V (-> A1)", C_WIRE_ANA)

    # =========================================================================
    # 7. OPTICAL HEAD: AS7341 BREAKOUT (0x39), 10K NTC, AND 5 CHAMBER LEDs
    # =========================================================================
    ax, ay, aw, ah = 276, 118, 46, 44
    c.setStrokeColor(C_SYM_LINE)
    c.setFillColor(C_IC_FILL)
    c.rect(X(ax), Y(ay), X(aw), Y(ah), fill=1, stroke=1)
    c.setFillColor(C_TEXT)
    c.setFont("Helvetica-Bold", 6.8)
    c.drawCentredString(X(ax + aw / 2), Y(ay + ah - 5), "J_AS7341 (0x39)")
    c.setFont("Helvetica", 5.5)
    c.drawCentredString(X(ax + aw / 2), Y(ay + ah - 9.2), "8 VIS + CLR + 910nm NIR")
    c.setFillColor(C_WARN_BD)
    c.setFont("Helvetica-Bold", 5.0)
    c.drawCentredString(X(ax + aw / 2), Y(ay + ah - 13.2), "CHECK 1.8V LDO & PINS ON LOCAL MOD!")

    as_pins = [
        (143, "1: VIN (+3V3_DIG)", C_WIRE_DIG),
        (137, "2: GND", C_WIRE_GND),
        (131, "3: SCL (I2C_SCL)", C_WIRE_DIG),
        (125, "4: SDA (I2C_SDA)", C_WIRE_DIG),
        (119, "5: INT (AS7341_INT)", C_WIRE_DIG),
    ]
    for py, lbl, col in as_pins:
        wire(c, ax + aw, py, ax + aw + 6, py, col)
        c.setFillColor(C_TEXT)
        c.setFont("Helvetica", 5.3)
        c.drawRightString(X(ax + aw - 1.5), Y(py - 0.7), lbl)
    cap_v(c, ax + aw + 8, 149, "C_AS1", "100nF", C_WIRE_DIG, 2.0)
    wire(c, ax + aw + 6, 143, ax + aw + 8, 143, C_WIRE_DIG)
    wire(c, ax + aw + 8, 143, ax + aw + 8, 145, C_WIRE_DIG)
    gnd_sym(c, ax + aw + 6, 137, 2.5)

    # NTC Thermistor Circuit (right of AS7341)
    nx = 368
    wire(c, nx, 152, nx, 156, C_WIRE_ANA)
    net_tag(c, nx, 156.8, "+3V3_ANA", C_WIRE_ANA, "center")
    res_v(c, nx, 146.5, "R_NTC_TOP", "10k 1%", C_WIRE_ANA, 2.0)
    res_v(c, nx, 132.5, "TH1 (NTC)", "10k @25C", C_WIRE_SIG, 2.0)
    wire(c, nx, 141, nx, 138, C_WIRE_SIG)
    gnd_sym(c, nx, 127, 2.5)
    wire(c, nx, 139.5, nx + 16, 139.5, C_WIRE_SIG)
    dot(c, nx, 139.5, C_WIRE_SIG)
    cap_v(c, nx + 10, 132, "C_NTC", "100nF", C_WIRE_SIG, 2.0)
    wire(c, nx + 10, 139.5, nx + 10, 136, C_WIRE_SIG)
    dot(c, nx + 10, 139.5, C_WIRE_SIG)
    gnd_sym(c, nx + 10, 128, 2.0)
    net_tag(c, nx + 16.5, 138.8, "NTC_TEMP (-> A3)", C_WIRE_SIG)

    # 5 Optical-Head LEDs mounted at 45 deg around chamber
    c.setStrokeColor(C_WIRE_LED)
    c.setFillColor(colors.HexColor("#fffbeb"))
    c.rect(X(276), Y(44), X(126), Y(64), fill=1, stroke=1)
    c.setFillColor(C_WIRE_LED)
    c.setFont("Helvetica-Bold", 6.8)
    c.drawString(X(279), Y(103), "45-DEGREE CHAMBER ILLUMINATION LED RING (Wired to J_LEDS Pins 1-10)")

    opt_leds = [
        ("D_LED1", "740nm MTE1074N1-R", 94, "LED1_A", "LED1_K"),
        ("D_LED2", "850nm TSHG6400",    83, "LED2_A", "LED2_K"),
        ("D_LED3", "890nm TSHF5410",    72, "LED3_A", "LED3_K"),
        ("D_LED4", "940nm TSAL6200",    61, "LED4_A", "LED4_K"),
        ("D_LED5", "White 45d 158563450", 50, "LED5_A", "LED5_K"),
    ]
    for ref, val, ly, anet, knet in opt_leds:
        wire(c, 298, ly, 326, ly, C_WIRE_LED)
        net_tag(c, 297, ly - 0.7, anet, C_WIRE_LED, "right")
        led_h(c, 330.5, ly, ref, val, C_WIRE_LED)
        wire(c, 335, ly, 366, ly, C_WIRE_LED)
        net_tag(c, 367, ly - 0.7, knet, C_WIRE_LED, "left")

    # =========================================================================
    # 8. CRITICAL BUILD & SAFETY CALLOUT + COLOR LEGEND + TITLE BLOCK (BOTTOM)
    # =========================================================================
    c.setFillColor(C_WARN_BG)
    c.setStrokeColor(C_WARN_BD)
    c.setLineWidth(0.9)
    c.rect(X(9), Y(10), X(252), Y(22), fill=1, stroke=1)
    c.setFillColor(colors.HexColor("#9a3412"))
    c.setFont("Helvetica-Bold", 6.8)
    c.drawString(X(12), Y(28), "CRITICAL DIY BUILD & SAFETY NOTES (READ BEFORE POWER-ON):")
    c.setFillColor(C_TEXT)
    c.setFont("Helvetica", 6.0)
    c.drawString(X(12), Y(23.5), "1. USB POWER ONLY: Plug USB power bank (or PC USB) into ESP32 micro-USB port. NEVER connect an external 5V supply to VIN while USB is attached.")
    c.drawString(X(12), Y(19.5), "2. MCP1700-3302E TO-92 PINOUT (flat face toward you, legs down): Left=1:GND, Middle=2:VIN (+5V_USB), Right=3:VOUT (+3V3_ANA). Opposite of 78Lxx!")
    c.drawString(X(12), Y(15.5), "3. PERFBOARD THT MOSFET SWAP: If replacing SMD AO3400A with TO-92 2N2222A NPN BJTs, change R_G1..5 from 100R to 1.0k (1=Emitter->LED_SRC_BUS, 2=Base, 3=Collector).")
    c.drawString(X(12), Y(11.5), "4. LOCAL AS7341 & ADS1115 CHECKS: Verify local AS7341 has 1.8V LDO + I2C level shifter before powering; firmware boot self-test verifies genuine 16-bit ADS1115.")

    # Bottom-Right Title Block & Net Color Key
    c.setFillColor(C_IC_FILL)
    c.setStrokeColor(C_TEXT)
    c.rect(X(266), Y(10), X(145), Y(22), fill=1, stroke=1)
    c.setFont("Helvetica-Bold", 6.6)
    c.setFillColor(C_TEXT)
    c.drawString(X(269), Y(27.5), "SoilSense NIR Rev 2.0 DIY  |  Sheet 1 of 1 (Complete A3 Diagram)")
    c.setFont("Helvetica", 5.8)
    c.drawString(X(269), Y(23.2), "Ref Docs: circuit_calculations.md, pin_mapping.csv, assembly_and_wiring_guide.md")
    c.drawString(X(269), Y(19.0), "Scientific Scope: 415-940nm reflectance proxy (NOT LIBS/XRF; requires lab calibration)")
    # Color swatches
    swatches = [(269, C_WIRE_PWR5, "+5V_USB"), (292, C_WIRE_ANA, "+3V3_ANA / TIA"), (324, C_WIRE_DIG, "+3V3_DIG / I2C"), (356, C_WIRE_LED, "LED Drive / Sense"), (390, C_WIRE_GND, "GND")]
    for sx, scol, slbl in swatches:
        c.setStrokeColor(scol)
        c.setLineWidth(2.0)
        c.line(X(sx), Y(13.5), X(sx + 4.5), Y(13.5))
        c.setFillColor(C_TEXT)
        c.setFont("Helvetica-Bold", 5.2)
        c.drawString(X(sx + 5.5), Y(12.8), slbl)

    c.showPage()
    c.save()
    print(f"Generated {OUT_PDF.name} ({OUT_PDF.stat().st_size} bytes, 1 page A3 landscape)")


if __name__ == "__main__":
    draw_complete()
