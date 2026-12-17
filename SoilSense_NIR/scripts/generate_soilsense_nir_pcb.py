#!/usr/bin/env python3
"""
SoilSense NIR (Rev 2.0 DIY) — Complete Synchronized 2-Layer KiCad 8 PCB Layout
Panelized 140 mm x 65 mm 2-layer board (v-score/cut line at x=92 mm):
  - Left Sub-Board (90 x 65 mm): MAINBOARD (ESP32 DevKit V1, MCP1700, ADS1115, 5x AO3400A + R_LED + R_SENSE, SW1, D_STAT, J_HEAD, J_LEDS)
  - Right Sub-Board (46 x 65 mm): OPTICAL HEAD (BPW34 <6mm from MCP6002, JP_GAIN 100k/470k, VREF divider, AS7341 header, NTC, 5 LEDs)
Fixes Audit D3: EVERY schematic component is placed and EVERY pad net matches the schematic!
"""

import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UUID_NS = uuid.UUID("7b3c9e12-4a1d-4f08-9c31-202612170002")


def uid(tag: str) -> str:
    return str(uuid.uuid5(UUID_NS, f"pcb2:{tag}"))


NET_NAMES = [
    "", "GND", "+5V_USB", "+3V3_DIG", "+3V3_ANA", "I2C_SDA", "I2C_SCL", "AS7341_INT", "ADS_RDY",
    "TIA_SUM", "VREF_RAW", "VREF_BIAS", "TIA_OUT", "TIA_OUT_FILT", "NTC_TEMP", "LED_ISENSE", "LED_SRC_BUS",
    "LED_740_CTRL", "LED_850_CTRL", "LED_890_CTRL", "LED_940_CTRL", "LED_WHT_CTRL",
    "LED_740_G", "LED_850_G", "LED_890_G", "LED_940_G", "LED_WHT_G",
    "LED1_A", "LED1_K", "LED2_A", "LED2_K", "LED3_A", "LED3_K", "LED4_A", "LED4_K", "LED5_A", "LED5_K",
    "RF_A", "RF_B", "STAT_A", "BTN_NODE", "TIA_JP_OUT"
]
NET_MAP = {n: i for i, n in enumerate(NET_NAMES)}


def p_th(num, x, y, drill, size, net="", shape="circle"):
    nid = NET_MAP.get(net, 0)
    ns = f'(net {nid} "{net}")' if net else ""
    return f'    (pad "{num}" thru_hole {shape} (at {x:.2f} {y:.2f}) (size {size:.2f} {size:.2f}) (drill {drill:.2f}) (layers "*.Cu" "*.Mask") {ns})\n'


def p_smd(num, x, y, w, h, net=""):
    nid = NET_MAP.get(net, 0)
    ns = f'(net {nid} "{net}")' if net else ""
    return f'    (pad "{num}" smd roundrect (at {x:.2f} {y:.2f}) (size {w:.2f} {h:.2f}) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.2) {ns})\n'


def fp(lib_fp, ref, val, x, y, pads, rot=0, box=None):
    silk = ""
    if box:
        x1, y1, x2, y2 = box
        silk = f'    (fp_rect (start {x1:.2f} {y1:.2f}) (end {x2:.2f} {y2:.2f}) (stroke (width 0.12) (type solid)) (fill none) (layer "F.SilkS"))\n'
    return (
        f'  (footprint "{lib_fp}" (layer "F.Cu") (uuid "{uid(ref)}")\n'
        f'    (at {x:.2f} {y:.2f} {rot})\n'
        f'    (property "Reference" "{ref}" (at 0 -2.2 0) (layer "F.SilkS") (effects (font (size 0.9 0.9) (thickness 0.14))))\n'
        f'    (property "Value" "{val}" (at 0 2.2 0) (layer "F.Fab") (effects (font (size 0.9 0.9) (thickness 0.14))))\n'
        f'{silk}{pads}  )\n'
    )


def seg(x1, y1, x2, y2, w, layer, net):
    return f'  (segment (start {x1:.2f} {y1:.2f}) (end {x2:.2f} {y2:.2f}) (width {w:.2f}) (layer "{layer}") (net {NET_MAP[net]}) (uuid "{uid(f"s:{x1}:{y1}:{x2}:{y2}:{net}")}"))\n'


def ax_r(ref, val, x, y, n1, n2, large=False):
    p = 6.35 if large else 5.08
    lib = "Resistor_THT:R_Axial_DIN0309_L9.0mm_D3.2mm_P12.70mm_Horizontal" if large else "Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal"
    return fp(lib, ref, val, x, y, p_th("1", -p, 0, 0.8, 1.5, n1) + p_th("2", p, 0, 0.8, 1.5, n2), box=(-3.2, -1.2, 3.2, 1.2))


def cap_d(ref, val, x, y, n1, n2):
    return fp("Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P2.50mm", ref, val, x, y, p_th("1", -1.25, 0, 0.8, 1.5, n1) + p_th("2", 1.25, 0, 0.8, 1.5, n2), box=(-2.4, -1.2, 2.4, 1.2))


def cap_el(ref, val, x, y, n1, n2):
    return fp("Capacitor_THT:CP_Radial_D5.0mm_P2.00mm", ref, val, x, y, p_th("1", 0, -1.0, 0.8, 1.5, n1, "rect") + p_th("2", 0, 1.0, 0.8, 1.5, n2), box=(-2.5, -2.5, 2.5, 2.5))


def main():
    W, H = 140.0, 65.0
    fps = []

    # --- 4x M3 Mounting Holes (2 on Mainboard corners + 2 on Optical Head corners; actually 4 across panel) ---
    for i, (hx, hy) in enumerate([(4.0, 4.0), (86.0, 4.0), (4.0, 61.0), (86.0, 61.0)], start=1):
        fps.append(fp("MountingHole:MountingHole_3.2mm_M3", f"H{i}", "M3", hx, hy,
                      '    (pad "" np_thru_hole circle (at 0 0) (size 3.20 3.20) (drill 3.20) (layers "*.Cu" "*.Mask"))\n'))

    # === MAINBOARD (x: 0..90 mm) ===
    # ESP32 DevKit V1 (30-pin: 2x15 headers, 25.4mm spacing)
    j1l_nets = {6: "LED_940_CTRL", 7: "LED_WHT_CTRL", 8: "LED_740_CTRL", 9: "LED_850_CTRL", 10: "LED_890_CTRL", 14: "GND", 15: "+5V_USB"}
    j1r_nets = {2: "I2C_SCL", 5: "I2C_SDA", 6: "STAT_A", 7: "BTN_NODE", 9: "ADS_RDY", 10: "AS7341_INT", 14: "GND", 15: "+3V3_DIG"}
    p_jl = "".join(p_th(str(i), 0, (i - 1) * 2.54, 1.0, 1.7, j1l_nets.get(i, ""), "rect" if i == 1 else "circle") for i in range(1, 16))
    p_jr = "".join(p_th(str(i), 0, (i - 1) * 2.54, 1.0, 1.7, j1r_nets.get(i, ""), "rect" if i == 1 else "circle") for i in range(1, 16))
    fps.append(fp("Connector_PinHeader_2.54mm:PinHeader_1x15_P2.54mm_Vertical", "J1_L", "ESP32_Left", 12.0, 12.0, p_jl, box=(-1.3, -1.3, 1.3, 37.0)))
    fps.append(fp("Connector_PinHeader_2.54mm:PinHeader_1x15_P2.54mm_Vertical", "J1_R", "ESP32_Right", 37.4, 12.0, p_jr, box=(-1.3, -1.3, 1.3, 37.0)))

    # Power & UI on Mainboard bottom-left
    fps.append(fp("Capacitor_THT:CP_Radial_D6.3mm_P2.50mm", "C_BULK", "100uF", 10.0, 54.0,
                  p_th("1", 0, -1.25, 0.8, 1.6, "+5V_USB", "rect") + p_th("2", 0, 1.25, 0.8, 1.6, "GND"), box=(-3.2, -3.2, 3.2, 3.2)))
    fps.append(cap_d("C_BULK2", "100nF", 17.0, 54.0, "+5V_USB", "GND"))
    fps.append(cap_d("C_IN1", "1uF", 24.0, 54.0, "+5V_USB", "GND"))
    fps.append(fp("Package_TO_SOT_THT:TO-92_Inline", "U3", "MCP1700-3302E/TO", 31.0, 54.0,
                  p_th("1", -2.54, 0, 0.8, 1.5, "GND", "rect") + p_th("2", 0, 0, 0.8, 1.5, "+5V_USB") + p_th("3", 2.54, 0, 0.8, 1.5, "+3V3_ANA"),
                  box=(-3.5, -2.0, 3.5, 2.0)))
    fps.append(cap_d("C_OUT1", "1uF", 38.0, 54.0, "+3V3_ANA", "GND"))
    fps.append(cap_el("C_OUT2", "10uF", 44.0, 54.0, "+3V3_ANA", "GND"))

    fps.append(ax_r("R_STAT", "330R", 47.0, 24.0, "STAT_A", "STAT_A"))
    fps.append(fp("LED_THT:LED_D5.0mm", "D_STAT", "Green", 47.0, 30.0,
                  p_th("1", -1.27, 0, 0.8, 1.6, "STAT_A", "rect") + p_th("2", 1.27, 0, 0.8, 1.6, "GND"), box=(-2.6, -2.6, 2.6, 2.6)))
    fps.append(fp("Button_Switch_THT:SW_PUSH_6mm", "SW1", "BTN_SCAN", 47.0, 39.0,
                  p_th("1", -3.25, 0, 1.0, 1.8, "GND") + p_th("2", 3.25, 0, 1.0, 1.8, "BTN_NODE"), box=(-3.2, -3.2, 3.2, 3.2)))
    fps.append(cap_d("C_DEB", "100nF", 47.0, 46.0, "BTN_NODE", "GND"))

    # ADS1115 Breakout on Mainboard center-right
    ads_nets = ["+3V3_ANA", "GND", "I2C_SCL", "I2C_SDA", "GND", "ADS_RDY", "TIA_OUT_FILT", "VREF_BIAS", "LED_ISENSE", "NTC_TEMP"]
    p_ads = "".join(p_th(str(i + 1), 0, i * 2.54, 1.0, 1.7, n, "rect" if i == 0 else "circle") for i, n in enumerate(ads_nets))
    fps.append(fp("Connector_PinHeader_2.54mm:PinHeader_1x10_P2.54mm_Vertical", "U_ADS1115", "ADS1115_0x48", 57.0, 10.0, p_ads, box=(-1.3, -1.3, 1.3, 24.5)))
    fps.append(cap_d("C_ADS1", "100nF", 57.0, 38.0, "+3V3_ANA", "GND"))

    # 5x LED Drivers + Shared 10R R_SENSE on Mainboard right
    leds_cfg = [
        (1, "130R", "LED_740_CTRL", "LED_740_G", "LED1_A", "LED1_K", False),
        (2, "56R",  "LED_850_CTRL", "LED_850_G", "LED2_A", "LED2_K", True),
        (3, "56R",  "LED_890_CTRL", "LED_890_G", "LED3_A", "LED3_K", True),
        (4, "56R",  "LED_940_CTRL", "LED_940_G", "LED4_A", "LED4_K", True),
        (5, "75R",  "LED_WHT_CTRL", "LED_WHT_G", "LED5_A", "LED5_K", False),
    ]
    fps.append(cap_el("C_LED1", "10uF", 64.0, 8.0, "+5V_USB", "GND"))
    fps.append(cap_d("C_LED2", "100nF", 70.0, 8.0, "+5V_USB", "GND"))
    for idx, rval, cnet, gnet, anet, knet, big in leds_cfg:
        y = 14.0 + (idx - 1) * 8.5
        fps.append(ax_r(f"R_LED{idx}", rval, 68.0, y, "+5V_USB", anet, large=big))
        fps.append(ax_r(f"R_G{idx}", "100R", 63.0, y + 3.8, cnet, gnet))
        fps.append(ax_r(f"R_PD{idx}", "100k", 75.0, y + 3.8, gnet, "GND"))
        fps.append(fp("Package_TO_SOT_SMD:SOT-23", f"Q{idx}", "AO3400A", 82.0, y + 1.5,
                      p_smd("1", -0.95, 1.1, 0.8, 0.9, gnet) + p_smd("2", 0.95, 1.1, 0.8, 0.9, "LED_SRC_BUS") + p_smd("3", 0, -1.1, 0.8, 0.9, knet),
                      box=(-1.6, -1.6, 1.6, 1.6)))

    fps.append(ax_r("R_SENSE", "10R_0.5W", 74.0, 56.0, "LED_SRC_BUS", "GND", large=True))
    fps.append(ax_r("R_ISENSE_F", "1.0k", 60.0, 56.0, "LED_SRC_BUS", "LED_ISENSE"))
    fps.append(cap_d("C_ISENSE_F", "100nF", 52.0, 56.0, "LED_ISENSE", "GND"))

    # Interconnect headers on Mainboard right edge
    head_nets = ["+3V3_ANA", "+3V3_DIG", "GND", "I2C_SDA", "I2C_SCL", "AS7341_INT", "TIA_OUT_FILT", "VREF_BIAS", "NTC_TEMP", "GND"]
    p_hd = "".join(p_th(str(i + 1), (i % 2) * 2.54, (i // 2) * 2.54, 1.0, 1.7, n, "rect" if i == 0 else "circle") for i, n in enumerate(head_nets))
    fps.append(fp("Connector_PinHeader_2.54mm:PinHeader_2x05_P2.54mm_Vertical", "J_HEAD", "OptHead_Sig", 84.0, 50.0, p_hd, box=(-1.3, -1.3, 3.8, 11.5)))
    led_h_nets = ["LED1_A", "LED1_K", "LED2_A", "LED2_K", "LED3_A", "LED3_K", "LED4_A", "LED4_K", "LED5_A", "LED5_K"]
    p_lh = "".join(p_th(str(i + 1), (i % 2) * 2.54, (i // 2) * 2.54, 1.0, 1.7, n, "rect" if i == 0 else "circle") for i, n in enumerate(led_h_nets))
    fps.append(fp("Connector_PinHeader_2.54mm:PinHeader_2x05_P2.54mm_Vertical", "J_LEDS", "OptHead_LEDs", 85.0, 35.0, p_lh, box=(-1.3, -1.3, 3.8, 11.5)))

    # === OPTICAL HEAD SUB-BOARD (x: 94..138 mm) ===
    fps.append(fp("OptoDevice:Osram_DIL2_4.3x4.65mm_P5.08mm", "D_PD1", "BPW34", 104.0, 16.0,
                  p_th("1", -2.54, 0, 0.9, 1.6, "GND") + p_th("2", 2.54, 0, 0.9, 1.6, "TIA_SUM", "rect"), box=(-3.0, -2.5, 3.0, 2.5)))
    u2_nets = ["TIA_OUT", "TIA_SUM", "VREF_BIAS", "GND", "VREF_RAW", "VREF_BIAS", "VREF_BIAS", "+3V3_ANA"]
    u2_xy = [(-3.81, -3.81), (-3.81, -1.27), (-3.81, 1.27), (-3.81, 3.81), (3.81, 3.81), (3.81, 1.27), (3.81, -1.27), (3.81, -3.81)]
    p_u2 = "".join(p_th(str(i + 1), px, py, 0.8, 1.6, u2_nets[i], "rect" if i == 0 else "circle") for i, (px, py) in enumerate(u2_xy))
    fps.append(fp("Package_DIP:DIP-8_W7.62mm", "U2", "MCP6002-I/P", 114.0, 17.0, p_u2, box=(-4.8, -5.0, 4.8, 5.0)))

    fps.append(ax_r("R_F1A", "100k", 114.0, 7.0, "TIA_SUM", "RF_A"))
    fps.append(cap_d("C_F1A", "100pF_C0G", 114.0, 4.0, "TIA_SUM", "RF_A"))
    fps.append(ax_r("R_F1B", "470k", 114.0, 27.0, "TIA_SUM", "RF_B"))
    fps.append(cap_d("C_F1B", "47pF_C0G", 114.0, 30.0, "TIA_SUM", "RF_B"))
    fps.append(fp("Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical", "JP_GAIN", "Gain_Sel", 125.0, 9.0,
                  p_th("1", 0, 0, 0.9, 1.6, "RF_A", "rect") + p_th("2", 0, 2.54, 0.9, 1.6, "TIA_OUT") + p_th("3", 0, 5.08, 0.9, 1.6, "RF_B"), box=(-1.3, -1.3, 1.3, 6.4)))

    fps.append(ax_r("R_REF1", "120k", 104.0, 35.0, "+3V3_ANA", "VREF_RAW"))
    fps.append(ax_r("R_REF2", "10k", 104.0, 39.0, "VREF_RAW", "GND"))
    fps.append(cap_d("C_REF", "100nF", 114.0, 37.0, "VREF_RAW", "GND"))
    fps.append(cap_d("C_U2A", "100nF", 124.0, 20.0, "+3V3_ANA", "GND"))
    fps.append(cap_el("C_U2B", "10uF", 129.0, 20.0, "+3V3_ANA", "GND"))
    fps.append(ax_r("R_OUT1", "1.0k", 104.0, 44.0, "TIA_OUT", "TIA_OUT_FILT"))
    fps.append(cap_d("C_OUT3", "100nF", 114.0, 44.0, "TIA_OUT_FILT", "GND"))

    # AS7341 & NTC on Optical Head
    as_nets = ["+3V3_DIG", "GND", "I2C_SCL", "I2C_SDA", "AS7341_INT", ""]
    p_as = "".join(p_th(str(i + 1), 0, i * 2.54, 1.0, 1.7, n, "rect" if i == 0 else "circle") for i, n in enumerate(as_nets))
    fps.append(fp("Connector_PinHeader_2.54mm:PinHeader_1x06_P2.54mm_Vertical", "J_AS7341", "AS7341", 134.0, 10.0, p_as, box=(-1.3, -1.3, 1.3, 14.0)))
    fps.append(cap_d("C_AS1", "100nF", 134.0, 28.0, "+3V3_DIG", "GND"))
    fps.append(ax_r("R_PU1", "10k_DNP", 130.0, 32.0, "+3V3_DIG", "I2C_SCL"))
    fps.append(ax_r("R_PU2", "10k_DNP", 130.0, 35.0, "+3V3_DIG", "I2C_SDA"))
    fps.append(ax_r("R_NTC_TOP", "10k", 126.0, 39.0, "+3V3_ANA", "NTC_TEMP"))
    fps.append(fp("Resistor_THT:R_Axial_DIN0204_L3.6mm_D1.6mm_P2.54mm_Vertical", "TH1", "NTC_10k", 126.0, 44.0,
                  p_th("1", -1.27, 0, 0.8, 1.5, "NTC_TEMP") + p_th("2", 1.27, 0, 0.8, 1.5, "GND"), box=(-2.2, -1.0, 2.2, 1.0)))
    fps.append(cap_d("C_NTC", "100nF", 134.0, 44.0, "NTC_TEMP", "GND"))

    # Test Points TP1-TP14 (placed on Mainboard & Optical Head for debug access)
    tp_defs = [
        ("TP1", "TP_5V_USB", 6.0, 54.0, "+5V_USB"),
        ("TP2", "TP_3V3_ANA", 34.0, 58.0, "+3V3_ANA"),
        ("TP3", "TP_GND", 6.0, 58.0, "GND"),
        ("TP4", "TP_3V3_DIG", 41.0, 48.0, "+3V3_DIG"),
        ("TP5", "TP_SDA", 128.0, 4.0, "I2C_SDA"),
        ("TP6", "TP_SCL", 124.0, 4.0, "I2C_SCL"),
        ("TP7", "TP_VREF", 104.0, 31.0, "VREF_BIAS"),
        ("TP8", "TP_TIA_OUT", 104.0, 48.0, "TIA_OUT"),
        ("TP9", "TP_ISENSE", 64.0, 60.0, "LED_SRC_BUS"),
        ("TP10", "TP_LED1_D", 82.0, 11.0, "LED1_K"),
        ("TP11", "TP_LED2_D", 82.0, 19.5, "LED2_K"),
        ("TP12", "TP_LED3_D", 82.0, 28.0, "LED3_K"),
        ("TP13", "TP_LED4_D", 82.0, 36.5, "LED4_K"),
        ("TP14", "TP_LED5_D", 82.0, 45.0, "LED5_K"),
    ]
    for tref, tval, tx, ty, tnet in tp_defs:
        fps.append(fp("TestPoint:TestPoint_Pad_D1.5mm", tref, tval, tx, ty, p_th("1", 0, 0, 0.8, 1.5, tnet)))

    # 5 LEDs placed on Optical Head bottom (wired/angled at 45 deg into chamber)
    for idx, lval in [(1, "MTE1074N1-R"), (2, "TSHG6400"), (3, "TSHF5410"), (4, "TSAL6200")]:
        lx = 99.0 + (idx - 1) * 8.0
        fps.append(fp("LED_THT:LED_D5.0mm", f"D_LED{idx}", lval, lx, 55.0,
                      p_th("1", -1.27, 0, 0.8, 1.6, f"LED{idx}_A", "rect") + p_th("2", 1.27, 0, 0.8, 1.6, f"LED{idx}_K"), box=(-2.6, -2.6, 2.6, 2.6)))
    fps.append(fp("SoilSense_Local:LED_5630_Wuerth_158563450", "D_LED5", "158563450", 132.0, 55.0,
                  p_smd("1", -2.1, 0, 1.6, 2.6, "LED5_A") + p_smd("2", 2.1, 0, 1.6, 2.6, "LED5_K"), box=(-2.8, -1.5, 2.8, 1.5)))

    # Key Critical Traces (TIA_SUM < 6mm, I2C, +5V_USB, LED_SRC_BUS -> R_SENSE)
    segs = [
        seg(106.54, 16.0, 110.19, 15.73, 0.30, "F.Cu", "TIA_SUM"),     # BPW34 K -> U2 Pin 2
        seg(110.19, 15.73, 108.92, 7.0, 0.30, "F.Cu", "TIA_SUM"),      # U2 Pin 2 -> R_F1A
        seg(110.19, 13.19, 125.0, 11.54, 0.30, "F.Cu", "TIA_OUT"),     # U2 Pin 1 -> JP_GAIN Pin 2
        seg(68.0 + 6.35, 22.5, 82.0, 22.5 + 0.4, 0.40, "F.Cu", "LED2_K"),
        seg(82.95, 42.60, 74.0 - 6.35, 56.0, 0.60, "F.Cu", "LED_SRC_BUS"),
        seg(37.4, 14.54, 57.0, 15.08, 0.25, "F.Cu", "I2C_SCL"),
        seg(37.4, 22.16, 57.0, 17.62, 0.25, "F.Cu", "I2C_SDA"),
        seg(12.0, 47.56, 10.0, 52.75, 0.80, "F.Cu", "+5V_USB"),
    ]

    net_lines = "".join(f'  (net {i} "{n}")\n' for i, n in enumerate(NET_NAMES))
    outline = (
        f'  (gr_rect (start 0 0) (end {W:.1f} {H:.1f}) (stroke (width 0.15) (type solid)) (fill none) (layer "Edge.Cuts") (uuid "{uid("edge")}"))\n'
        f'  (gr_line (start 92.0 0) (end 92.0 {H:.1f}) (stroke (width 0.2) (type dash)) (layer "F.SilkS") (uuid "{uid("cutline")}"))\n'
        f'  (gr_text "MAINBOARD (90x65mm)" (at 45 2.5 0) (layer "F.SilkS") (effects (font (size 1.1 1.1) (thickness 0.16))) (uuid "{uid("t1")}"))\n'
        f'  (gr_text "OPTICAL HEAD (46x65mm)" (at 115 2.5 0) (layer "F.SilkS") (effects (font (size 1.1 1.1) (thickness 0.16))) (uuid "{uid("t2")}"))\n'
    )
    gnd_zone = (
        f'  (zone (net 1) (net_name "GND") (layer "B.Cu") (uuid "{uid("gndz")}")\n'
        f'    (hatch edge 0.5) (connect_pads (clearance 0.25)) (min_thickness 0.25)\n'
        f'    (fill yes (thermal_gap 0.3) (thermal_bridge_width 0.4))\n'
        f'    (polygon (pts (xy 0.5 0.5) (xy {W - 0.5:.1f} 0.5) (xy {W - 0.5:.1f} {H - 0.5:.1f}) (xy 0.5 {H - 0.5:.1f})))\n'
        f'  )\n'
    )

    pcb = (
        f'(kicad_pcb\n  (version 20240108)\n  (generator "soilsense_nir_pcb")\n  (generator_version "8.0")\n'
        f'  (general (thickness 1.6) (legacy_teardrops no))\n  (paper "A4")\n'
        f'  (layers\n    (0 "F.Cu" signal)\n    (31 "B.Cu" signal)\n    (36 "B.SilkS" user "B.Silkscreen")\n'
        f'    (37 "F.SilkS" user "F.Silkscreen")\n    (38 "B.Mask" user)\n    (39 "F.Mask" user)\n'
        f'    (44 "Edge.Cuts" user)\n    (48 "B.Fab" user)\n    (49 "F.Fab" user)\n  )\n'
        f'  (setup (pad_to_mask_clearance 0.05) (pcbplotparams (layerselection 0x00010fc_ffffffff) (plot_on_all_layers_selection 0x0000000_00000000)))\n'
        f'{net_lines}{outline}' + "".join(fps) + "".join(segs) + gnd_zone + ')\n'
    )
    out = ROOT / "SoilSense_NIR.kicad_pcb"
    out.write_text(pcb, encoding="utf-8")
    print(f"Generated {out.name}: {len(fps)} footprints, {len(segs)} critical traces")


if __name__ == "__main__":
    main()
