#!/usr/bin/env python3
"""
SoilSense NIR (Rev 2.0 DIY) — Complete Continuous Point-to-Point Wired DIY Diagram (A2 Landscape)
Designed specifically for easy perfboard soldering and clean wire bundling:
  - ZERO dangling net stubs: every wire is continuous from pin to pin!
  - Mainboard layout mirrors 30-pin ESP32 DevKit V1 header order to eliminate gate-wire crossings.
  - Real hookup-wire insulation colors + full Wire Color & Harness Cutting Table on the same page.
"""

from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.pagesizes import A2, landscape
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas

ROOT = Path(__file__).resolve().parent.parent
OUT_PDF = ROOT / "SoilSense_NIR_Complete_Wired_DIY_1Page.pdf"

# Standardized Hookup Wire Colors
W_RED    = colors.HexColor("#dc2626")  # +5V_USB & LED Anodes
W_ORANGE = colors.HexColor("#ea580c")  # +3V3_DIG (AS7341 only)
W_PURPLE = colors.HexColor("#7c3aed")  # +3V3_ANA (Quiet Analog)
W_BLACK  = colors.HexColor("#0f172a")  # GND (Star Return)
W_YELLOW = colors.HexColor("#ca8a04")  # I2C_SCL
W_BLUE   = colors.HexColor("#2563eb")  # I2C_SDA
W_GREEN  = colors.HexColor("#16a34a")  # TIA_OUT_FILT (ADS A0) & TIA_SUM
W_GREY   = colors.HexColor("#64748b")  # VREF_BIAS (ADS A1)
W_BROWN  = colors.HexColor("#78350f")  # LED_ISENSE (ADS A2)
W_NTC    = colors.HexColor("#0d9488")  # NTC_TEMP (ADS A3)
W_CYAN   = colors.HexColor("#0891b2")  # ESP32 Gate Control GPIOs
W_PINK   = colors.HexColor("#db2777")  # UI & Interrupts (SW1, STAT, INT, RDY)
W_AMBER  = colors.HexColor("#d97706")  # LED Cathode returns

C_IC_BG  = colors.HexColor("#f8fafc")
C_SYM_BG = colors.HexColor("#fefce8")
C_DARK   = colors.HexColor("#0f172a")
C_MUTED  = colors.HexColor("#475569")


def X(v): return v * mm
def Y(v): return v * mm


def wire(c, pts, col, lw=1.05, dash=None):
    c.saveState()
    c.setStrokeColor(col)
    c.setLineWidth(lw)
    if dash:
        c.setDash(dash[0], dash[1])
    p = c.beginPath()
    p.moveTo(X(pts[0][0]), Y(pts[0][1]))
    for x, y in pts[1:]:
        p.lineTo(X(x), Y(y))
    c.drawPath(p, stroke=1, fill=0)
    c.restoreState()


def jdot(c, x, y, col, r=0.72):
    c.setFillColor(col)
    c.circle(X(x), Y(y), r * mm, fill=1, stroke=0)


def gnd(c, x, y, drop=2.8):
    wire(c, [(x, y), (x, y - drop)], W_BLACK, 0.95)
    c.setStrokeColor(W_BLACK)
    c.setLineWidth(0.95)
    c.line(X(x - 2.2), Y(y - drop), X(x + 2.2), Y(y - drop))
    c.line(X(x - 1.4), Y(y - drop - 0.9), X(x + 1.4), Y(y - drop - 0.9))
    c.line(X(x - 0.6), Y(y - drop - 1.8), X(x + 0.6), Y(y - drop - 1.8))


def box(c, x, y, w, h, title, sub="", fill=C_IC_BG, bd=C_DARK, lw=1.0):
    c.setFillColor(fill)
    c.setStrokeColor(bd)
    c.setLineWidth(lw)
    c.rect(X(x), Y(y), X(w), Y(h), fill=1, stroke=1)
    c.setFillColor(C_DARK)
    c.setFont("Helvetica-Bold", 7.8)
    c.drawCentredString(X(x + w / 2), Y(y + h - 5.0), title)
    if sub:
        c.setFillColor(C_MUTED)
        c.setFont("Helvetica", 6.0)
        c.drawCentredString(X(x + w / 2), Y(y + h - 9.0), sub)


def lbl(c, x, y, text, col=C_DARK, size=5.5, align="left", bold=True):
    c.setFillColor(col)
    c.setFont("Helvetica-Bold" if bold else "Helvetica", size)
    if align == "right":
        c.drawRightString(X(x), Y(y), text)
    elif align == "center":
        c.drawCentredString(X(x), Y(y), text)
    else:
        c.drawString(X(x), Y(y), text)


def res_h(c, cx, cy, ref, val, col_l, col_r):
    wire(c, [(cx - 5.5, cy), (cx - 3.2, cy)], col_l, 0.95)
    wire(c, [(cx + 3.2, cy), (cx + 5.5, cy)], col_r, 0.95)
    c.setFillColor(C_SYM_BG)
    c.setStrokeColor(C_DARK)
    c.setLineWidth(0.7)
    c.rect(X(cx - 3.2), Y(cy - 1.2), X(6.4), Y(2.4), fill=1, stroke=1)
    lbl(c, cx, cy + 1.6, ref, C_DARK, 5.2, "center")
    lbl(c, cx, cy - 3.0, val, C_MUTED, 4.9, "center", False)


def res_v(c, cx, cy, ref, val, col_t, col_b, side_x=2.1):
    wire(c, [(cx, cy + 5.5), (cx, cy + 3.2)], col_t, 0.95)
    wire(c, [(cx, cy - 3.2), (cx, cy - 5.5)], col_b, 0.95)
    c.setFillColor(C_SYM_BG)
    c.setStrokeColor(C_DARK)
    c.setLineWidth(0.7)
    c.rect(X(cx - 1.2), Y(cy - 3.2), X(2.4), Y(6.4), fill=1, stroke=1)
    lbl(c, cx + side_x, cy + 0.5, ref, C_DARK, 5.3)
    lbl(c, cx + side_x, cy - 1.6, val, C_MUTED, 4.9, bold=False)


def cap_v(c, cx, cy, ref, val, col_t, col_b, side_x=2.3):
    wire(c, [(cx, cy + 4.0), (cx, cy + 0.8)], col_t, 0.95)
    wire(c, [(cx, cy - 0.8), (cx, cy - 4.0)], col_b, 0.95)
    c.setStrokeColor(C_DARK)
    c.setLineWidth(1.05)
    c.line(X(cx - 2.0), Y(cy + 0.8), X(cx + 2.0), Y(cy + 0.8))
    c.line(X(cx - 2.0), Y(cy - 0.8), X(cx + 2.0), Y(cy - 0.8))
    lbl(c, cx + side_x, cy + 0.5, ref, C_DARK, 5.2)
    lbl(c, cx + side_x, cy - 1.6, val, C_MUTED, 4.8, bold=False)


def cap_h(c, cx, cy, ref, val, col_l, col_r):
    wire(c, [(cx - 4.0, cy), (cx - 0.8, cy)], col_l, 0.95)
    wire(c, [(cx + 0.8, cy), (cx + 4.0, cy)], col_r, 0.95)
    c.setStrokeColor(C_DARK)
    c.setLineWidth(1.05)
    c.line(X(cx - 0.8), Y(cy - 1.9), X(cx - 0.8), Y(cy + 1.9))
    c.line(X(cx + 0.8), Y(cy - 1.9), X(cx + 0.8), Y(cy + 1.9))
    lbl(c, cx, cy + 2.3, ref, C_DARK, 5.2, "center")
    lbl(c, cx, cy - 3.3, val, C_MUTED, 4.8, "center", False)


def draw_led_h(c, cx, cy, ref, val, col_a, col_k):
    wire(c, [(cx - 5.0, cy), (cx - 1.8, cy)], col_a, 1.05)
    wire(c, [(cx + 1.8, cy), (cx + 5.0, cy)], col_k, 1.05)
    c.setFillColor(C_SYM_BG)
    c.setStrokeColor(C_DARK)
    c.setLineWidth(0.75)
    p = c.beginPath()
    p.moveTo(X(cx - 1.8), Y(cy - 1.8))
    p.lineTo(X(cx - 1.8), Y(cy + 1.8))
    p.lineTo(X(cx + 1.8), Y(cy))
    p.close()
    c.drawPath(p, stroke=1, fill=1)
    c.line(X(cx + 1.8), Y(cy - 1.8), X(cx + 1.8), Y(cy + 1.8))
    lbl(c, cx, cy + 2.3, f"{ref}: {val}", C_DARK, 5.4, "center")
    lbl(c, cx - 4.8, cy - 3.0, "A(+)", C_MUTED, 4.6, bold=False)
    lbl(c, cx + 4.8, cy - 3.0, "K(-)", C_MUTED, 4.6, "right", False)


def draw_mosfet(c, cx, cy, ref):
    c.setFillColor(C_SYM_BG)
    c.setStrokeColor(C_DARK)
    c.setLineWidth(0.8)
    c.rect(X(cx - 4.5), Y(cy - 3.2), X(9.0), Y(6.4), fill=1, stroke=1)
    lbl(c, cx, cy + 0.6, ref, C_DARK, 5.6, "center")
    lbl(c, cx, cy - 1.5, "AO3400A", C_MUTED, 4.6, "center", False)
    lbl(c, cx + 4.1, cy - 0.5, "1:G", C_MUTED, 4.4, "right", False)
    lbl(c, cx - 4.1, cy + 1.0, "3:D", C_MUTED, 4.4, bold=False)
    lbl(c, cx, cy - 2.9, "2:S", C_MUTED, 4.4, "center", False)
    return (cx + 4.5, cy), (cx - 4.5, cy + 1.2), (cx, cy - 3.2)


def draw_all():
    W, H = landscape(A2)  # 594 x 420 mm
    c = canvas.Canvas(str(OUT_PDF), pagesize=(W, H))
    c.setTitle("SoilSense NIR (Rev 2.0 DIY) — Complete Wired DIY Soldering & Color Harness Diagram")

    # Frame & Banner
    c.setStrokeColor(C_DARK)
    c.setLineWidth(1.1)
    c.rect(X(6), Y(6), X(582), Y(408))
    c.setFillColor(C_DARK)
    c.rect(X(6), Y(402), X(582), Y(12), fill=1, stroke=0)
    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 12.8)
    c.drawString(X(12), Y(406.5), "SOILSENSE NIR (REV 2.0 DIY) — COMPLETE 100% WIRED-UP SOLDERING & COLOR HARNESS DIAGRAM (A2 1-PAGE)")
    c.setFont("Helvetica", 8.3)
    c.drawRightString(X(582), Y(406.5), "Every Wire Continuous Pin-to-Pin  |  Zero Gate Crossings  |  Color-Coded Ribbon Bundles")

    # Two Board Zones
    c.saveState()
    c.setDash(5, 3)
    c.setStrokeColor(colors.HexColor("#1d4ed8"))
    c.setLineWidth(1.0)
    c.rect(X(10), Y(100), X(346), Y(298))
    c.setStrokeColor(colors.HexColor("#047857"))
    c.rect(X(374), Y(100), X(210), Y(298))
    c.restoreState()

    lbl(c, 14, 391.5, "BOARD A: MAINBOARD PERFBOARD (90 x 65 mm) — Arranged by ESP32 Pin Order for Clean Soldering", colors.HexColor("#1e3a8a"), 9.2)
    lbl(c, 378, 391.5, "BOARD B: OPTICAL HEAD PERFBOARD (46 x 65 mm) — Mounts on 45°/0° Optical Chamber", colors.HexColor("#065f46"), 9.2)

    # =========================================================================
    # 1. ESP32 DEVKIT V1 (30-PIN) CENTER OF MAINBOARD (x=190..248, y=214..380)
    # =========================================================================
    ex, ey, ew, eh = 190, 214, 58, 166
    box(c, ex, ey, ew, eh, "ESP32 DEVKIT V1 (30-PIN)", "DOIT ESP32-WROOM-32  (Power via USB ONLY!)")
    box(c, ex + 9, ey - 13, 40, 13, "MICRO-USB PORT", "5V USB Power Bank ONLY (No Ext 5V on VIN)", fill=colors.HexColor("#fef2f2"), bd=W_RED, lw=0.9)

    def py(pin): return 366 - (pin - 1) * 10.0  # Pin 1=366, Pin 15=226

    l_lbls = {
        1: "1: EN (NC)", 2: "2: VP/36 (NC)", 3: "3: VN/39 (NC)", 4: "4: D34 (NC)", 5: "5: D35 (NC)",
        6: "6: D32 -> 940nm", 7: "7: D33 -> White", 8: "8: D25 -> 740nm", 9: "9: D26 -> 850nm", 10: "10: D27 -> 890nm",
        11: "11: D14 (NC)", 12: "12: D12 (NC)", 13: "13: D13 (NC)", 14: "14: GND (Star)", 15: "15: VIN (+5V Out)"
    }
    r_lbls = {
        1: "1: D23 (NC)", 2: "2: D22 (I2C SCL)", 3: "3: TX0 (USB)", 4: "4: RX0 (USB)", 5: "5: D21 (I2C SDA)",
        6: "6: D19 (STAT LED)", 7: "7: D18 (BTN SCAN)", 8: "8: D5 (NC)", 9: "9: TX2/17 (ADS RDY)", 10: "10: RX2/16 (AS INT)",
        11: "11: D4 (NC)", 12: "12: D2 (NC)", 13: "13: D15 (NC)", 14: "14: GND", 15: "15: 3V3 (+3V3_DIG)"
    }
    for p in range(1, 16):
        c.setFillColor(C_DARK if p in (6, 7, 8, 9, 10, 14, 15) else C_MUTED)
        c.setFont("Helvetica-Bold" if p in (6, 7, 8, 9, 10, 14, 15) else "Helvetica", 5.6)
        c.drawString(X(ex + 2), Y(py(p) - 0.8), l_lbls[p])
        c.setFillColor(C_DARK if p in (2, 5, 6, 7, 9, 10, 14, 15) else C_MUTED)
        c.setFont("Helvetica-Bold" if p in (2, 5, 6, 7, 9, 10, 14, 15) else "Helvetica", 5.6)
        c.drawRightString(X(ex + ew - 2), Y(py(p) - 0.8), r_lbls[p])

    # =========================================================================
    # 2. STAR GROUND & USB 5V -> MCP1700-3302E/TO QUIET ANALOG LDO
    # =========================================================================
    star_x, star_y = 176, 186
    wire(c, [(ex, py(14)), (star_x, py(14)), (star_x, star_y)], W_BLACK, 1.4)
    wire(c, [(ex + ew, py(14)), (258, py(14)), (258, star_y), (star_x, star_y)], W_BLACK, 1.4)
    jdot(c, star_x, star_y, W_BLACK, 1.2)
    lbl(c, star_x, star_y - 4.2, "STAR GND", W_BLACK, 5.8, "center")
    gnd(c, star_x, star_y - 5.5, 2.2)

    # +5V_USB RED rail from VIN (190, 226) -> left to x=92 and down to MCP1700 (x=132)
    vin_y = py(15)  # 226
    wire(c, [(ex, vin_y), (92, vin_y)], W_RED, 1.45)
    jdot(c, 160, vin_y, W_RED)
    jdot(c, 146, vin_y, W_RED)
    jdot(c, 132, vin_y, W_RED)
    lbl(c, 174, vin_y + 1.8, "+5V_USB (RED)", W_RED, 5.8, "center")

    cap_v(c, 160, 214, "C_BULK", "100uF", W_RED, W_BLACK, 2.0)
    wire(c, [(160, vin_y), (160, 218)], W_RED)
    wire(c, [(160, 210), (160, star_y)], W_BLACK)
    jdot(c, 160, star_y, W_BLACK)

    cap_v(c, 146, 214, "C_IN1", "1uF", W_RED, W_BLACK, 2.0)
    wire(c, [(146, vin_y), (146, 218)], W_RED)
    wire(c, [(146, 210), (146, star_y)], W_BLACK)
    jdot(c, 146, star_y, W_BLACK)

    u3x, u3y = 132, 200
    box(c, u3x - 8, u3y - 6, 16, 12, "U3 MCP1700", "3302E (TO-92)", fill=C_SYM_BG)
    lbl(c, u3x, u3y + 3.5, "2:VIN", W_RED, 4.7, "center")
    lbl(c, u3x + 7.2, u3y - 0.5, "3:VO", W_PURPLE, 4.7, "right")
    lbl(c, u3x, u3y - 5.2, "1:GND", W_BLACK, 4.7, "center")
    wire(c, [(132, vin_y), (132, u3y + 6)], W_RED, 1.2)
    wire(c, [(u3x, u3y - 6), (u3x, star_y)], W_BLACK, 1.1)
    jdot(c, u3x, star_y, W_BLACK)

    # +3V3_ANA PURPLE wire from U3 Pin 3 -> y=172 -> C_OUT1/2 -> ADS1115 VDD & J_HEAD Pin 1
    wire(c, [(u3x + 8, u3y), (142, u3y), (142, 172), (332, 172)], W_PURPLE, 1.35)
    lbl(c, 224, 173.4, "+3V3_ANA QUIET BUS (PURPLE)", W_PURPLE, 5.8, "center")
    cap_v(c, 154, 163, "C_OUT1", "1uF", W_PURPLE, W_BLACK, 2.0)
    wire(c, [(154, 172), (154, 167)], W_PURPLE)
    jdot(c, 154, 172, W_PURPLE)
    gnd(c, 154, 159, 2.0)
    cap_v(c, 168, 163, "C_OUT2", "10uF", W_PURPLE, W_BLACK, 2.0)
    wire(c, [(168, 172), (168, 167)], W_PURPLE)
    jdot(c, 168, 172, W_PURPLE)
    gnd(c, 168, 159, 2.0)

    # =========================================================================
    # 3. FIVE LED DRIVERS LEFT OF ESP32 (MATCHING EXACT PIN ORDER y=316..276)
    # =========================================================================
    # Vertical +5V_USB LED bus at x=94, up to y=326
    wire(c, [(94, vin_y), (94, 326)], W_RED, 1.45)
    jdot(c, 94, vin_y, W_RED)
    cap_v(c, 82, 232, "C_LED1", "10uF", W_RED, W_BLACK, -10.0)
    wire(c, [(94, 236), (82, 236)], W_RED)
    jdot(c, 94, 236, W_RED)
    gnd(c, 82, 228, 2.0)
    cap_v(c, 82, 246, "C_LED2", "100nF", W_RED, W_BLACK, -10.0)
    wire(c, [(94, 250), (82, 250)], W_RED)
    jdot(c, 94, 250, W_RED)
    gnd(c, 82, 242, 2.0)

    # GND rail for 100k pulldowns at x=154
    wire(c, [(154, 266), (154, 318)], W_BLACK, 0.95)
    wire(c, [(154, 266), (176, 266), (176, py(14))], W_BLACK, 0.95)

    # Shared LED_SRC_BUS at x=116
    src_bus_x = 116
    wire(c, [(src_bus_x, 252), (src_bus_x, 313)], W_AMBER, 1.35)
    lbl(c, src_bus_x, 254, "LED_SRC_BUS", W_AMBER, 4.9, "center")

    # J_LEDS Connector (2x5) at left (x=14..36, y=262..324)
    box(c, 14, 262, 22, 62, "J_LEDS (2x5)", "Harness B", fill=C_IC_BG)
    jleds_y = {}
    for ch_i in range(1, 6):
        ya = 313 - (ch_i - 1) * 10.5
        yk = ya - 4.5
        jleds_y[ch_i] = (ya, yk)
        lbl(c, 15.5, ya - 0.7, f"{2*ch_i-1}: LED{ch_i}_A", W_RED, 4.7)
        lbl(c, 15.5, yk - 0.7, f"{2*ch_i}: LED{ch_i}_K", W_AMBER, 4.7)

    # Rows aligned 1-for-1 with ESP32 J1_L Pins 6..10 (y=316, 306, 296, 286, 276)
    drv_rows = [
        (4, "56R 1/2W",  "R_LED4", "Q4", py(6)),   # D32 -> 940nm (y=316)
        (5, "75R 1/4W",  "R_LED5", "Q5", py(7)),   # D33 -> White (y=306)
        (1, "130R 1/4W", "R_LED1", "Q1", py(8)),   # D25 -> 740nm (y=296)
        (2, "56R 1/2W",  "R_LED2", "Q2", py(9)),   # D26 -> 850nm (y=286)
        (3, "56R 1/2W",  "R_LED3", "Q3", py(10)),  # D27 -> 890nm (y=276)
    ]

    for idx, rval, rref, qref, ry in drv_rows:
        # Straight CYAN wire from ESP32 Gate pin -> R_G -> Q Gate
        res_h(c, 170, ry, f"R_G{idx}", "100R", W_CYAN, W_CYAN)
        wire(c, [(ex, ry), (175.5, ry)], W_CYAN, 1.05)
        g_pt, d_pt, s_pt = draw_mosfet(c, 130, ry, qref)
        wire(c, [(164.5, ry), g_pt], W_CYAN, 1.05)

        # 100k Pulldown below gate wire -> x=154 GND
        wire(c, [(144, ry), (144, ry - 4.0), (154, ry - 4.0)], W_BLACK, 0.8)
        jdot(c, 144, ry, W_CYAN)
        jdot(c, 154, ry - 4.0, W_BLACK)
        lbl(c, 148.5, ry - 3.3, "100k", C_MUTED, 4.4, "center", False)

        # R_LEDx from +5V_USB (x=94) -> J_LEDS Pin A
        res_h(c, 74, ry + 3.2, rref, rval, W_RED, W_RED)
        wire(c, [(94, ry + 3.2), (79.5, ry + 3.2)], W_RED, 1.05)
        jdot(c, 94, ry + 3.2, W_RED)
        ya, yk = jleds_y[idx]
        lane_a = 52 + idx * 2.2
        wire(c, [(68.5, ry + 3.2), (lane_a, ry + 3.2), (lane_a, ya), (36, ya)], W_RED, 0.95)

        # MOSFET Drain -> J_LEDS Pin K
        lane_k = 40 + idx * 2.2
        wire(c, [d_pt, (108, d_pt[1]), (108, ry - 1.2), (lane_k, ry - 1.2), (lane_k, yk), (36, yk)], W_AMBER, 0.95)

        # MOSFET Source -> LED_SRC_BUS (x=116)
        wire(c, [s_pt, (s_pt[0], ry - 4.5), (src_bus_x, ry - 4.5)], W_AMBER, 1.0)
        jdot(c, src_bus_x, ry - 4.5, W_AMBER)

    # Shared R_SENSE (10R 1% 0.5W) + RC Filter -> BROWN LED_ISENSE wire -> ADS1115 A2!
    wire(c, [(src_bus_x, 252), (src_bus_x, 240)], W_AMBER, 1.3)
    res_v(c, src_bus_x, 230, "R_SENSE", "10R 1% 0.5W", W_AMBER, W_BLACK, 2.2)
    wire(c, [(src_bus_x, 224), (src_bus_x, 186), (132, 186)], W_BLACK, 1.1)
    jdot(c, 132, 186, W_BLACK)

    wire(c, [(src_bus_x, 238), (102, 238)], W_BROWN, 1.1)
    jdot(c, src_bus_x, 238, W_BROWN)
    res_h(c, 96, 238, "R_IS_F", "1.0k", W_BROWN, W_BROWN)
    cap_v(c, 102, 226, "C_IS_F", "100nF", W_BROWN, W_BLACK, 2.0)
    wire(c, [(102, 238), (102, 230)], W_BROWN)
    jdot(c, 102, 238, W_BROWN)
    gnd(c, 102, 222, 2.0)
    # Continuous BROWN LED_ISENSE wire routed cleanly at y=148 right into ADS1115 A2!
    wire(c, [(90.5, 238), (88, 238), (88, 148), (284, 148), (284, 180), (294, 180)], W_BROWN, 1.2)
    lbl(c, 195, 149.4, "LED_ISENSE (BROWN) -> ADS1115 A2", W_BROWN, 5.6, "center")

    # =========================================================================
    # 4. RIGHT OF ESP32: UI + ADS1115 (0x48) + HARNESS A (J_HEAD 2x5)
    # =========================================================================
    # Status LED on D19 (y=316) & Button SW1 on D18 (y=306)
    res_h(c, 260, py(6), "R_STAT", "330R", W_PINK, W_PINK)
    wire(c, [(ex + ew, py(6)), (254.5, py(6))], W_PINK, 1.0)
    draw_led_h(c, 274, py(6), "D_STAT", "Green", W_PINK, W_BLACK)
    wire(c, [(265.5, py(6)), (269, py(6))], W_PINK, 1.0)
    gnd(c, 280, py(6), 2.5)
    wire(c, [(279, py(6)), (280, py(6))], W_BLACK)

    wire(c, [(ex + ew, py(7)), (260, py(7))], W_PINK, 1.0)
    box(c, 260, py(7) - 2.5, 12, 5, "SW1", "", fill=C_SYM_BG)
    lbl(c, 266, py(7) + 3.2, "SW1 (BTN_SCAN)", C_DARK, 4.8, "center")
    cap_v(c, 256, py(7) - 7, "C_DEB", "100nF", W_PINK, W_BLACK, 2.0)
    wire(c, [(256, py(7)), (256, py(7) - 3)], W_PINK)
    jdot(c, 256, py(7), W_PINK)
    gnd(c, 256, py(7) - 11, 1.8)
    gnd(c, 275, py(7), 2.5)
    wire(c, [(272, py(7)), (275, py(7))], W_BLACK)

    # ADS1115 Breakout (x=294..332, y=176..256)
    adx, ady, adw, adh = 294, 176, 38, 82
    box(c, adx, ady, adw, adh, "U_ADS1115", "16-Bit ADC (0x48)")
    ads_l = [
        (246, "1: VDD (+3V3_A)", W_PURPLE),
        (238, "2: GND", W_BLACK),
        (230, "5: ADDR (0x48)", W_BLACK),
        (220, "3: SCL", W_YELLOW),
        (210, "4: SDA", W_BLUE),
        (200, "6: ALRT (RDY)", W_PINK),
        (190, "7: A0 (Diff+)", W_GREEN),
        (185, "8: A1 (Diff-)", W_GREY),
        (180, "9: A2 (Isense)", W_BROWN),
    ]
    # Wait: let's put A0, A1, A3 on the RIGHT of ADS1115 so they flow straight into J_HEAD -> Optical Head, and keep VDD/GND/SCL/SDA/ALRT/A2 on the LEFT!
    # Let's redraw ADS1115 cleanly with left/right split:
    box(c, adx, ady, adw, adh, "U_ADS1115", "16-Bit ADC (0x48)")
    ads_left_pins = [
        (244, "1: VDD", W_PURPLE),
        (234, "2: GND", W_BLACK),
        (224, "5: ADDR", W_BLACK),
        (214, "3: SCL", W_YELLOW),
        (204, "4: SDA", W_BLUE),
        (194, "6: ALRT", W_PINK),
        (180, "9: A2 (Isense)", W_BROWN),
    ]
    for apy, albl, acol in ads_left_pins:
        lbl(c, adx + 1.5, apy - 0.7, albl, C_DARK, 5.1)

    ads_right_pins = [
        (236, "7: A0 (TIA+)", W_GREEN),
        (220, "8: A1 (VREF-)", W_GREY),
        (204, "10: A3 (NTC)", W_NTC),
    ]
    for apy, albl, acol in ads_right_pins:
        lbl(c, adx + adw - 1.5, apy - 0.7, albl, C_DARK, 5.1, "right")

    # Wire ADS1115 Left Pins continuously!
    # VDD (244) -> down to +3V3_ANA bus (y=172)
    wire(c, [(288, 172), (288, 244), (adx, 244)], W_PURPLE, 1.1)
    jdot(c, 288, 172, W_PURPLE)
    cap_v(c, 282, 244 - 5, "C_ADS1", "100nF", W_PURPLE, W_BLACK, -10.5)
    wire(c, [(288, 244), (282, 244), (282, 243)], W_PURPLE)
    jdot(c, 288, 244, W_PURPLE)
    gnd(c, 282, 235, 2.0)

    # GND & ADDR -> Star GND bus
    wire(c, [(adx, 234), (274, 234), (274, 186), (258, 186)], W_BLACK, 1.0)
    wire(c, [(adx, 224), (274, 224)], W_BLACK, 1.0)
    jdot(c, 274, 224, W_BLACK)

    # Continuous I2C_SCL (YELLOW) from ESP32 R-2 (248, 356) -> ADS1115 SCL (294, 214) AND onward to J_HEAD Pin 5!
    wire(c, [(ex + ew, py(2)), (266, py(2)), (266, 214), (adx, 214)], W_YELLOW, 1.2)
    jdot(c, 266, py(2), W_YELLOW)

    # Continuous I2C_SDA (BLUE) from ESP32 R-5 (248, 326) -> ADS1115 SDA (294, 204) AND onward to J_HEAD Pin 4!
    wire(c, [(ex + ew, py(5)), (262, py(5)), (262, 204), (adx, 204)], W_BLUE, 1.2)
    jdot(c, 262, py(5), W_BLUE)

    # ADS_RDY (PINK) from ESP32 R-9 (248, 286) -> ADS1115 ALRT (294, 194)
    wire(c, [(ex + ew, py(9)), (254, py(9)), (254, 194), (adx, 194)], W_PINK, 1.05)

    # =========================================================================
    # 5. HARNESS A (J_HEAD 2x5) -> CONTINUOUS 10-WIRE BUNDLE TO OPTICAL HEAD!
    # =========================================================================
    jhx, jhy = 342, 240
    box(c, jhx, jhy, 14, 108, "J_HEAD", "Harness A", fill=C_IC_BG)
    jhead_rows = [
        (1, "+3V3_ANA",    W_PURPLE),
        (2, "+3V3_DIG",    W_ORANGE),
        (3, "GND (Ana)",   W_BLACK),
        (4, "I2C_SDA",     W_BLUE),
        (5, "I2C_SCL",     W_YELLOW),
        (6, "AS7341_INT",  W_PINK),
        (7, "TIA_FILT",    W_GREEN),
        (8, "VREF_BIAS",   W_GREY),
        (9, "NTC_TEMP",    W_NTC),
        (10, "GND (Dig)",  W_BLACK),
    ]
    jh_y = {}
    for idx, name, col in jhead_rows:
        yrow = 336 - (idx - 1) * 10.0
        jh_y[idx] = yrow
        lbl(c, jhx + 1.2, yrow - 0.7, f"{idx}:{name}", col, 4.4)

    # Connect Mainboard side into J_HEAD (Pins 1..10) continuously
    wire(c, [(332, 172), (336, 172), (336, jh_y[1]), (jhx, jh_y[1])], W_PURPLE, 1.2)
    wire(c, [(ex + ew, py(15)), (339, py(15)), (339, jh_y[2]), (jhx, jh_y[2])], W_ORANGE, 1.2)
    wire(c, [(274, 186), (334, 186), (334, jh_y[3]), (jhx, jh_y[3])], W_BLACK, 1.1)
    wire(c, [(262, py(5)), (330, py(5)), (330, jh_y[4]), (jhx, jh_y[4])], W_BLUE, 1.2)
    wire(c, [(266, py(2)), (326, py(2)), (326, jh_y[5]), (jhx, jh_y[5])], W_YELLOW, 1.2)
    wire(c, [(ex + ew, py(10)), (322, py(10)), (322, jh_y[6]), (jhx, jh_y[6])], W_PINK, 1.05)
    wire(c, [(adx + adw, 236), (337, 236), (337, jh_y[7]), (jhx, jh_y[7])], W_GREEN, 1.2)
    wire(c, [(adx + adw, 220), (338, 220), (338, jh_y[8]), (jhx, jh_y[8])], W_GREY, 1.1)
    wire(c, [(adx + adw, 204), (340, 204), (340, jh_y[9]), (jhx, jh_y[9])], W_NTC, 1.1)
    wire(c, [(334, 246), (jhx, jh_y[10])], W_BLACK, 1.1)
    jdot(c, 334, 246, W_BLACK)

    # =========================================================================
    # 6. BOARD B: OPTICAL HEAD — CONTINUOUS WIRES FROM J_HEAD & J_LEDS!
    # =========================================================================
    # Optical Head J_HEAD receiving terminal at x=378..392 (matching y = jh_y[1..10])
    box(c, 378, jhy, 14, 108, "HEAD_IN", "From J_HEAD", fill=C_IC_BG)
    for idx, name, col in jhead_rows:
        yrow = jh_y[idx]
        lbl(c, 379.2, yrow - 0.7, f"{idx}:{name}", col, 4.4)
        # Continuous wire across gap x=356 -> 378!
        wire(c, [(jhx + 14, yrow), (378, yrow)], col, 1.35)
    lbl(c, 367, 344, "HARNESS A", C_DARK, 5.5, "center")
    lbl(c, 367, 340, "(10-Wire", C_MUTED, 4.8, "center", False)
    lbl(c, 367, 336.5, "Ribbon)", C_MUTED, 4.8, "center", False)

    # --- 6A. AS7341 Breakout (Top-Right of Optical Head, x=412..460, y=318..374) ---
    asx, asy, asw, ash = 412, 318, 50, 56
    box(c, asx, asy, asw, ash, "AS7341 BREAKOUT", "I2C 0x39 (Verify 1.8V LDO & Pins!)")
    as_pins = [
        (356, "1: VIN (+3V3_DIG)", W_ORANGE, jh_y[2]),
        (348, "2: GND",            W_BLACK,  jh_y[10]),
        (340, "3: SCL",            W_YELLOW, jh_y[5]),
        (332, "4: SDA",            W_BLUE,   jh_y[4]),
        (324, "5: INT",            W_PINK,   jh_y[6]),
    ]
    for k, (apy, albl, acol, src_y) in enumerate(as_pins):
        lbl(c, asx + 1.5, apy - 0.7, albl, C_DARK, 5.2)
        lx = 396 + k * 2.8
        wire(c, [(392, src_y), (lx, src_y), (lx, apy), (asx, apy)], acol, 1.1)
    wire(c, [(asx + asw, 356), (asx + asw + 6, 356)], W_ORANGE, 1.0)
    cap_v(c, asx + asw + 6, 350, "C_AS1", "100nF", W_ORANGE, W_BLACK, 2.0)
    wire(c, [(asx + asw + 6, 356), (asx + asw + 6, 354)], W_ORANGE)
    gnd(c, asx + asw + 6, 346, 2.0)

    # --- 6B. Optical Head Analog Front End: BPW34 + MCP6002 (PDIP-8 Physical Pinout!) + JP_GAIN ---
    ux, uy, uw, uh = 456, 222, 34, 62
    box(c, ux, uy, uw, uh, "U2: MCP6002-I/P", "PDIP-8 (Notch Top)", fill=C_SYM_BG)
    # Physical DIP-8 pins (1-4 left top->bottom, 8-5 right top->bottom)
    u2_l = [(266, "1: OUTA", W_GREEN), (254, "2: INA-", W_GREEN), (242, "3: INA+", W_GREY), (230, "4: VSS (GND)", W_BLACK)]
    u2_r = [(266, "8: VDD (+3V3_A)", W_PURPLE), (254, "7: OUTB", W_GREY), (242, "6: INB-", W_GREY), (230, "5: INB+", W_GREY)]
    for pyu, ul, _ in u2_l:
        lbl(c, ux + 1.5, pyu - 0.7, ul, C_DARK, 5.0)
    for pyu, ul, _ in u2_r:
        lbl(c, ux + uw - 1.5, pyu - 0.7, ul, C_DARK, 5.0, "right")

    # BPW34 mounted <10mm left of U2 Pin 2!
    pdx, pdy = 422, 254
    box(c, pdx - 10, pdy - 10, 20, 18, "D_PD1: BPW34", "Flat=K(2)", fill=C_SYM_BG)
    lbl(c, pdx + 9, pdy - 0.7, "2:K", W_GREEN, 4.8, "right")
    lbl(c, pdx - 9, pdy - 0.7, "1:A", W_BLACK, 4.8)
    wire(c, [(pdx + 10, pdy), (ux, 254)], W_GREEN, 1.35)
    lbl(c, 444, 255.8, "TIA_SUM <10mm!", W_GREEN, 5.0, "center")
    wire(c, [(pdx - 10, pdy), (406, pdy), (406, jh_y[3])], W_BLACK, 1.1)
    wire(c, [(392, jh_y[3]), (406, jh_y[3]), (406, 230), (ux, 230)], W_BLACK, 1.1)
    jdot(c, 406, jh_y[3], W_BLACK)

    # +3V3_ANA into U2 Pin 8, R_REF1, and R_NTC_TOP
    wire(c, [(392, jh_y[1]), (402, jh_y[1]), (402, 298), (506, 298), (506, 266), (ux + uw, 266)], W_PURPLE, 1.15)
    cap_v(c, 498, 258, "C_U2A", "100nF", W_PURPLE, W_BLACK, 1.8)
    wire(c, [(498, 266), (498, 262)], W_PURPLE)
    jdot(c, 498, 266, W_PURPLE)
    gnd(c, 498, 254, 1.8)

    # Dual-Range Feedback R_F1A/C_F1A (100k/100pF) & R_F1B/C_F1B (470k/47pF) + JP_GAIN above U2!
    wire(c, [(444, 254), (444, 292)], W_GREEN, 1.0)
    jdot(c, 444, 254, W_GREEN)
    res_h(c, 464, 288, "R_F1A", "100k 1%", W_GREEN, W_GREEN)
    cap_h(c, 464, 293, "C_F1A", "100pF C0G", W_GREEN, W_GREEN)
    res_h(c, 464, 278, "R_F1B", "470k 1%", W_GREEN, W_GREEN)
    cap_h(c, 464, 283, "C_F1B", "47pF C0G", W_GREEN, W_GREEN)
    for fy in (278, 283, 288, 293):
        wire(c, [(444, fy), (460 if fy in (283, 293) else 458.5, fy)], W_GREEN, 0.9)
        wire(c, [(468 if fy in (283, 293) else 469.5, fy), (480, fy)], W_GREEN, 0.9)
    wire(c, [(480, 288), (480, 293)], W_GREEN)
    wire(c, [(480, 278), (480, 283)], W_GREEN)

    box(c, 488, 276, 16, 18, "JP_GAIN", "Range Sel", fill=C_IC_BG)
    lbl(c, 489, 288, "1:100k", C_DARK, 4.5)
    lbl(c, 489, 283.5, "2:OUTA", C_DARK, 4.5)
    lbl(c, 489, 279, "3:470k", C_DARK, 4.5)
    wire(c, [(480, 290), (488, 289)], W_GREEN)
    wire(c, [(480, 280), (488, 280)], W_GREEN)

    # U2 Pin 1 (OUTA) -> JP_GAIN Pin 2 AND R_OUT1 -> C_OUT3 -> HEAD_IN Pin 7 (TIA_OUT_FILT)!
    wire(c, [(ux, 266), (450, 266), (450, 272), (512, 272), (512, 284), (504, 284)], W_GREEN, 1.15)
    res_h(c, 524, 272, "R_OUT1", "1.0k 1%", W_GREEN, W_GREEN)
    wire(c, [(512, 272), (518.5, 272)], W_GREEN, 1.1)
    jdot(c, 512, 272, W_GREEN)
    cap_v(c, 534, 262, "C_OUT3", "100nF", W_GREEN, W_BLACK, 1.8)
    wire(c, [(529.5, 272), (534, 272), (534, 266)], W_GREEN, 1.1)
    gnd(c, 534, 258, 1.8)
    # Continuous GREEN TIA_OUT_FILT wire back to HEAD_IN Pin 7!
    wire(c, [(534, 272), (546, 272), (546, 210), (400, 210), (400, jh_y[7]), (392, jh_y[7])], W_GREEN, 1.2)
    lbl(c, 470, 211.4, "TIA_OUT_FILT (GREEN) -> J_HEAD Pin 7", W_GREEN, 5.1, "center")

    # VREF Divider + U2B Buffer -> Pin 3 (INA+) & HEAD_IN Pin 8 (VREF_BIAS)!
    res_v(c, 524, 240, "R_REF1", "120k 1%", W_PURPLE, W_GREY, 2.0)
    wire(c, [(506, 266), (524, 266), (524, 245.5)], W_PURPLE, 1.0)
    res_v(c, 524, 224, "R_REF2", "10k 1%", W_GREY, W_BLACK, 2.0)
    wire(c, [(524, 234.5), (524, 229.5)], W_GREY, 1.0)
    gnd(c, 524, 218.5, 1.8)
    wire(c, [(524, 232), (ux + uw, 232), (ux + uw, 230)], W_GREY, 1.0)  # Pin 5 INB+
    cap_v(c, 512, 226, "C_REF", "100nF", W_GREY, W_BLACK, -10.5)
    wire(c, [(524, 232), (512, 232), (512, 230)], W_GREY)
    jdot(c, 524, 232, W_GREY)
    gnd(c, 512, 222, 1.8)

    # U2 Pin 7 (OUTB) -> Pin 6 (INB-), Pin 3 (INA+), AND continuous GREY wire to HEAD_IN Pin 8!
    wire(c, [(ux + uw, 254), (496, 254), (496, 242), (ux + uw, 242)], W_GREY, 1.1)
    wire(c, [(496, 242), (496, 216), (448, 216), (448, 242), (ux, 242)], W_GREY, 1.1)
    jdot(c, 496, 242, W_GREY)
    wire(c, [(448, 216), (404, 216), (404, jh_y[8]), (392, jh_y[8])], W_GREY, 1.1)
    jdot(c, 448, 216, W_GREY)

    # --- 6C. NTC Thermistor (Right-Middle of Optical Head, x=562) ---
    nx = 562
    wire(c, [(506, 298), (nx, 298), (nx, 272)], W_PURPLE, 1.0)
    res_v(c, nx, 266, "R_NTC_TOP", "10k 1%", W_PURPLE, W_NTC, -13.0)
    res_v(c, nx, 248, "TH1 (NTC)", "10k @25C", W_NTC, W_BLACK, -13.0)
    wire(c, [(nx, 260.5), (nx, 253.5)], W_NTC, 1.0)
    gnd(c, nx, 242.5, 2.0)
    cap_v(c, nx + 10, 250, "C_NTC", "100nF", W_NTC, W_BLACK, 2.0)
    wire(c, [(nx, 257), (nx + 10, 257), (nx + 10, 254)], W_NTC, 1.0)
    jdot(c, nx, 257, W_NTC)
    gnd(c, nx + 10, 246, 1.8)
    # Continuous TEAL/NTC wire -> HEAD_IN Pin 9
    wire(c, [(nx, 257), (576, 257), (576, 202), (396, 202), (396, jh_y[9]), (392, jh_y[9])], W_NTC, 1.15)
    lbl(c, 536, 203.3, "NTC_TEMP -> J_HEAD Pin 9", W_NTC, 5.0, "center")

    # =========================================================================
    # 7. CONTINUOUS HARNESS B (J_LEDS 10 WIRES -> 5 OPTICAL-HEAD 45° LEDs)
    # =========================================================================
    box(c, 396, 108, 178, 84, "45-DEGREE CHAMBER LED RING (Continuous Wires from Mainboard J_LEDS)", "", fill=colors.HexColor("#fffbeb"), bd=W_AMBER)
    head_leds = [
        (1, "D_LED1", "740nm MTE1074N1-R (20.7mA)", 176),
        (2, "D_LED2", "850nm TSHG6400 (50.8mA)",    161),
        (3, "D_LED3", "890nm TSHF5410 (50.0mA)",    146),
        (4, "D_LED4", "940nm TSAL6200 (50.8mA)",    131),
        (5, "D_LED5", "White 45d 158563450 (20mA)", 116),
    ]
    for idx, lref, lval, ly in head_leds:
        ya, yk = jleds_y[idx]
        # Route Red Anode wire down left edge of Mainboard -> bottom cable channel -> Optical Head LED Anode!
        xa_lane = 12.0 - idx * 0.9
        ya_bus  = 114.0 + idx * 3.0
        wire(c, [(14, ya), (xa_lane, ya), (xa_lane, ya_bus), (460, ya_bus), (460, ly), (480, ly)], W_RED, 0.95)
        draw_led_h(c, 485, ly, lref, lval, W_RED, W_AMBER)
        # Route Amber Cathode wire back to J_LEDS Pin K
        wire(c, [(490, ly), (558, ly), (558, 106.5 - idx * 1.1), (6.5 + idx * 0.7, 106.5 - idx * 1.1), (6.5 + idx * 0.7, yk), (14, yk)], W_AMBER, 0.85, dash=(4, 1.5))

    lbl(c, 220, 129, "HARNESS B: 5 TWISTED PAIRS (Solid RED = LED1..5 Anode, Dashed AMBER = LED1..5 Cathode)", W_AMBER, 6.2, "center")

    # =========================================================================
    # 8. BOTTOM PANEL: WIRE COLOR & HARNESS CUTTING TABLE + SOLDERING CHECKLIST
    # =========================================================================
    box(c, 10, 10, 384, 84, "COMPLETE WIRE COLOR & HARNESS CUTTING TABLE (USE THESE COLORS FOR EASY ASSEMBLY & DEBUGGING)", "", fill=colors.white, bd=C_DARK)
    rows_tbl = [
        ("Wire Color", "Signal / Net Name", "Gauge", "Mainboard Connection (From)", "Optical Head / Destination (To)"),
        ("RED (Solid)", "+5V_USB & LED1..5 Anodes", "22 AWG", "ESP32 VIN (L-15) -> C_BULK -> U3 VIN -> R_LED1..5", "J_LEDS Odd Pins (1,3,5,7,9) -> LED1..5 Anode (+)"),
        ("AMBER (Dash)", "LED1..5 Cathodes & SRC Bus", "22 AWG", "Q1..Q5 Drain (3:D) -> J_LEDS Even Pins; Q1..5 Src -> R_SENSE", "LED1..5 Cathode (-) -> J_LEDS Even Pins (2,4,6,8,10)"),
        ("BLACK", "GND (Star Return)", "22 / 24 AWG", "ESP32 L-14 / R-14 -> Star GND -> U3(1), R_SENSE, ADS(2,5)", "J_HEAD(3,10) -> BPW34(1:A), U2(4), AS7341(2), TH1(2)"),
        ("ORANGE", "+3V3_DIG (Digital Only)", "24 AWG", "ESP32 3V3 (R-15) -> J_HEAD Pin 2", "J_HEAD Pin 2 -> AS7341 Pin 1 (VIN) + C_AS1 (100nF)"),
        ("PURPLE", "+3V3_ANA (Quiet Analog)", "24 AWG", "U3 MCP1700 (3:VOUT) -> ADS1115(1) -> J_HEAD Pin 1", "J_HEAD Pin 1 -> U2(8), R_REF1, R_NTC_TOP"),
        ("YELLOW / BLUE", "I2C_SCL / I2C_SDA", "24 AWG", "ESP32 D22(SCL)/D21(SDA) -> ADS1115(3,4) -> J_HEAD(5,4)", "J_HEAD(5,4) -> AS7341(3:SCL, 4:SDA)"),
        ("GREEN / GREY", "TIA_OUT_FILT / VREF_BIAS", "24 AWG", "J_HEAD(7,8) -> ADS1115 A0 (Diff+) / A1 (Diff-)", "BPW34(2:K)->U2(2)->R_OUT1->J_HEAD(7); U2(7)->J_HEAD(8)"),
        ("BROWN / TEAL", "LED_ISENSE / NTC_TEMP", "24 AWG", "R_SENSE(1k/100nF) -> ADS1115 A2; J_HEAD(9) -> ADS1115 A3", "TH1/R_NTC_TOP midpoint -> C_NTC -> J_HEAD Pin 9"),
        ("CYAN / PINK", "Gate Ctrl / UI & Ints", "26 AWG", "D32,33,25,26,27->100R->Q1..5(G); D18=SW1, D19=STAT, D17=RDY", "D16 (AS7341_INT) <-> J_HEAD Pin 6 <-> AS7341 Pin 5"),
    ]
    ty = 82.0
    col_x = [14, 60, 128, 152, 266]
    for r_i, row in enumerate(rows_tbl):
        if r_i == 0:
            c.setFillColor(colors.HexColor("#e2e8f0"))
            c.rect(X(11), Y(ty - 1.5), X(382), Y(6.5), fill=1, stroke=0)
        for c_i, cell in enumerate(row):
            lbl(c, col_x[c_i], ty, cell, C_DARK, 5.5 if r_i == 0 else 5.2, bold=(r_i == 0 or c_i == 0))
        ty -= 7.2

    box(c, 400, 10, 184, 84, "SOLDERING & POLARITY QUICK-CHECK (DO NOT SKIP!)", "", fill=colors.HexColor("#fff7ed"), bd=W_ORANGE)
    notes = [
        "1. USB-ONLY POWER: Plug USB power bank into ESP32 micro-USB ONLY. NEVER put 5V on VIN!",
        "2. MCP1700-3302E/TO (flat face front, legs down): 1=GND (left), 2=VIN (mid), 3=VOUT (right).",
        "3. BPW34 (D_PD1): Pin 1 Anode -> GND; Pin 2 Cathode (flat edge) -> U2 Pin 2 (<10 mm!).",
        "4. MCP6002-I/P (DIP-8): Notch at top. Left 1-4: OUTA, INA-, INA+, VSS. Right 8-5: VDD, OUTB, INB-, INB+.",
        "5. AO3400A vs 2N2222A: SOT-23 (1:G, 2:S, 3:D). Or swap to TO-92 2N2222A + 1.0k base resistors.",
        "6. JP_GAIN Shunt: 1-2 (100k/100pF) for Leaves/Bright; 2-3 (470k/47pF) for Dark Soil/Cuvette.",
        "7. LOCAL AS7341 & ADS1115: Confirm AS7341 has 1.8V LDO + level shifter & pin order before 3.3V!",
        "8. POWER-UP TEST: Power ESP32 via USB with Head unplugged -> verify +5V_USB, +3V3_ANA (3.30V).",
        "   Then plug Head -> verify VREF=0.254V, dark TIA_OUT=0.254V, and light response -> 3.25V.",
    ]
    ny = 81.5
    for nt in notes:
        lbl(c, 404, ny, nt, C_DARK, 5.4, bold=nt.startswith(("1.", "2.", "7.")))
        ny -= 7.6

    c.showPage()
    c.save()
    print(f"Generated {OUT_PDF.name} ({OUT_PDF.stat().st_size} bytes, 1 page A2 landscape)")


if __name__ == "__main__":
    draw_all()
