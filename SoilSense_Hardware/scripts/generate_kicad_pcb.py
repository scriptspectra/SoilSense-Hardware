#!/usr/bin/env python3
"""
SoilSense Hardware — Editable 2-Layer KiCad 8 PCB Proposal Generator
Board: 85 mm x 65 mm, 2-layer FR-4 (1.6 mm), 4x M3 corner mounting holes.
Spatial partitioning:
  - Top-Left: Quiet Analog Zone (BPW34, MCP6002, Rf/Cf, MCP1700-3302E)
  - Bottom-Left: Power Input & Protection (J_PWR, F1, D1, C_BULK)
  - Center: ESP32-DevKitC V4 (J2/J3 1x19 headers, 25.4 mm row spacing)
  - Right: AS7341 Header + 5x AO3400A Low-Side LED Drivers + J_OPT_LED
NOTE: Native KiCad DRC must be executed in KiCad 8+ before PCB fabrication.
"""

import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UUID_NS = uuid.UUID("64129b81-0c28-4bfc-aa4d-24415dc22c6d")


def uid(tag: str) -> str:
    return str(uuid.uuid5(UUID_NS, f"pcb:{tag}"))


NETS = [
    (0, ""),
    (1, "GND"),
    (2, "+5V_IN"),
    (3, "+5V_PROT"),
    (4, "+3V3_DIG"),
    (5, "+3V3_ANA"),
    (6, "I2C_SDA"),
    (7, "I2C_SCL"),
    (8, "AS7341_INT"),
    (9, "TIA_SUM"),
    (10, "VREF_RAW"),
    (11, "VREF_BIAS"),
    (12, "TIA_OUT"),
    (13, "TIA_ADC_IN"),
    (14, "LED_740_CTRL"),
    (15, "LED_850_CTRL"),
    (16, "LED_890_CTRL"),
    (17, "LED_940_CTRL"),
    (18, "LED_WHT_CTRL"),
]
NET_MAP = {name: idx for idx, name in NETS}


def pad_th(num, x, y, drill, size, net_name="", shape="circle"):
    nid = NET_MAP.get(net_name, 0)
    net_s = f'(net {nid} "{net_name}")' if net_name else ""
    return f'    (pad "{num}" thru_hole {shape} (at {x:.2f} {y:.2f}) (size {size:.2f} {size:.2f}) (drill {drill:.2f}) (layers "*.Cu" "*.Mask") {net_s})\n'


def pad_smd(num, x, y, w, h, net_name=""):
    nid = NET_MAP.get(net_name, 0)
    net_s = f'(net {nid} "{net_name}")' if net_name else ""
    return f'    (pad "{num}" smd roundrect (at {x:.2f} {y:.2f}) (size {w:.2f} {h:.2f}) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.25) {net_s})\n'


def fp_block(lib_fp, ref, val, x, y, pads_str, rot=0, silk_box=None):
    silk = ""
    if silk_box:
        x1, y1, x2, y2 = silk_box
        silk = (
            f'    (fp_rect (start {x1:.2f} {y1:.2f}) (end {x2:.2f} {y2:.2f})\n'
            f'      (stroke (width 0.12) (type solid)) (fill none) (layer "F.SilkS"))\n'
        )
    return (
        f'  (footprint "{lib_fp}" (layer "F.Cu") (uuid "{uid(ref)}")\n'
        f'    (at {x:.2f} {y:.2f} {rot})\n'
        f'    (property "Reference" "{ref}" (at 0 -2.5 0) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))\n'
        f'    (property "Value" "{val}" (at 0 2.5 0) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))\n'
        f'{silk}'
        f'{pads_str}'
        f'  )\n'
    )


def seg(x1, y1, x2, y2, w, layer, net_name):
    nid = NET_MAP[net_name]
    return f'  (segment (start {x1:.2f} {y1:.2f}) (end {x2:.2f} {y2:.2f}) (width {w:.2f}) (layer "{layer}") (net {nid}) (uuid "{uid(f"seg:{x1}:{y1}:{x2}:{y2}:{layer}")}"))\n'


def build_pcb():
    W, H = 85.0, 65.0
    fps = []

    # 4x M3 Mounting Holes
    for i, (hx, hy) in enumerate([(4.0, 4.0), (81.0, 4.0), (4.0, 61.0), (81.0, 61.0)], start=1):
        p = f'    (pad "" np_thru_hole circle (at 0 0) (size 3.20 3.20) (drill 3.20) (layers "*.Cu" "*.Mask"))\n'
        fps.append(fp_block("MountingHole:MountingHole_3.2mm_M3", f"H{i}", "M3", hx, hy, p))

    # Power Input Zone (Bottom-Left)
    fps.append(fp_block(
        "TerminalBlock:TerminalBlock_bornier-2_P5.08mm", "J_PWR", "5V_EXT_IN", 10.0, 52.0,
        pad_th("1", 0, -2.54, 1.3, 2.4, "+5V_IN", "rect") + pad_th("2", 0, 2.54, 1.3, 2.4, "GND"),
        silk_box=(-3.5, -5.0, 3.5, 5.0)
    ))
    fps.append(fp_block(
        "Fuse:Fuse_1206_3216Metric", "F1", "500mA_PTC", 18.0, 49.46,
        pad_smd("1", -1.5, 0, 1.2, 1.7, "+5V_IN") + pad_smd("2", 1.5, 0, 1.2, 1.7, "+5V_PROT"),
        silk_box=(-2.3, -1.1, 2.3, 1.1)
    ))
    fps.append(fp_block(
        "Diode_THT:D_DO-41_SOD81_P10.16mm_Horizontal", "D1", "1N5819", 18.0, 42.0,
        pad_th("2", -5.08, 0, 1.0, 1.8, "+5V_IN") + pad_th("1", 5.08, 0, 1.0, 1.8, "+5V_PROT", "rect"),
        silk_box=(-2.6, -1.4, 2.6, 1.4)
    ))
    fps.append(fp_block(
        "Capacitor_THT:CP_Radial_D6.3mm_P2.50mm", "C_BULK", "100uF", 26.0, 52.0,
        pad_th("1", 0, -1.25, 0.8, 1.6, "+5V_PROT", "rect") + pad_th("2", 0, 1.25, 0.8, 1.6, "GND"),
        silk_box=(-3.2, -3.2, 3.2, 3.2)
    ))

    # Quiet Analog Zone (Top-Left)
    # U3: MCP1700-3302E/TO (TO-92: 1=GND, 2=VIN, 3=VOUT)
    fps.append(fp_block(
        "Package_TO_SOT_THT:TO-92_Inline", "U3", "MCP1700-3302E/TO", 12.0, 31.0,
        pad_th("1", -2.54, 0, 0.8, 1.5, "GND", "rect")
        + pad_th("2", 0, 0, 0.8, 1.5, "+5V_PROT")
        + pad_th("3", 2.54, 0, 0.8, 1.5, "+3V3_ANA"),
        silk_box=(-3.5, -2.0, 3.5, 2.0)
    ))
    # D_PD1: BPW34 placed directly adjacent to U2 Pin 2 (TIA_SUM < 6 mm!)
    fps.append(fp_block(
        "OptoDevice:Vishay_BPW34", "D_PD1", "BPW34", 12.0, 14.0,
        pad_th("1", -2.54, 0, 0.9, 1.6, "GND") + pad_th("2", 2.54, 0, 0.9, 1.6, "TIA_SUM", "rect"),
        silk_box=(-3.0, -2.5, 3.0, 2.5)
    ))
    # U2: MCP6002-I/P (PDIP-8)
    u2_pads = (
        pad_th("1", -3.81, -3.81, 0.8, 1.6, "TIA_OUT", "rect")
        + pad_th("2", -3.81, -1.27, 0.8, 1.6, "TIA_SUM")
        + pad_th("3", -3.81, 1.27, 0.8, 1.6, "VREF_BIAS")
        + pad_th("4", -3.81, 3.81, 0.8, 1.6, "GND")
        + pad_th("5", 3.81, 3.81, 0.8, 1.6, "VREF_RAW")
        + pad_th("6", 3.81, 1.27, 0.8, 1.6, "VREF_BIAS")
        + pad_th("7", 3.81, -1.27, 0.8, 1.6, "VREF_BIAS")
        + pad_th("8", 3.81, -3.81, 0.8, 1.6, "+3V3_ANA")
    )
    fps.append(fp_block("Package_DIP:DIP-8_W7.62mm", "U2", "MCP6002-I/P", 22.0, 15.0, u2_pads, silk_box=(-4.8, -5.0, 4.8, 5.0)))

    # TIA feedback Rf & Cf placed immediately above U2
    fps.append(fp_block(
        "Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal", "R_F1", "100k_1%_PROV", 22.0, 7.0,
        pad_th("1", -5.08, 0, 0.8, 1.5, "TIA_SUM") + pad_th("2", 5.08, 0, 0.8, 1.5, "TIA_OUT"),
        silk_box=(-3.2, -1.3, 3.2, 1.3)
    ))
    fps.append(fp_block(
        "Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P2.50mm", "C_F1", "100pF_C0G", 22.0, 4.0,
        pad_th("1", -1.25, 0, 0.8, 1.5, "TIA_SUM") + pad_th("2", 1.25, 0, 0.8, 1.5, "TIA_OUT"),
        silk_box=(-2.5, -1.2, 2.5, 1.2)
    ))
    fps.append(fp_block(
        "Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal", "R_OUT1", "1.0k_1%", 31.0, 24.0,
        pad_th("1", -5.08, 0, 0.8, 1.5, "TIA_OUT") + pad_th("2", 5.08, 0, 0.8, 1.5, "TIA_ADC_IN"),
        silk_box=(-3.2, -1.3, 3.2, 1.3)
    ))

    # Center: ESP32-DevKitC V4 Headers J2 (Left) & J3 (Right), exact 25.4 mm spacing
    j2_nets = {1: "+3V3_DIG", 5: "TIA_ADC_IN", 7: "LED_940_CTRL", 8: "LED_WHT_CTRL", 9: "LED_740_CTRL",
               10: "LED_850_CTRL", 11: "LED_890_CTRL", 14: "GND", 19: "+5V_PROT"}
    j3_nets = {1: "GND", 3: "I2C_SCL", 6: "I2C_SDA", 7: "GND", 8: "AS7341_INT"}
    j2_pads = "".join(pad_th(str(i), 0, (i - 1) * 2.54, 1.0, 1.7, j2_nets.get(i, ""), "rect" if i == 1 else "circle") for i in range(1, 20))
    j3_pads = "".join(pad_th(str(i), 0, (i - 1) * 2.54, 1.0, 1.7, j3_nets.get(i, ""), "rect" if i == 1 else "circle") for i in range(1, 20))
    fps.append(fp_block("Connector_PinHeader_2.54mm:PinHeader_1x19_P2.54mm_Vertical", "J2", "ESP32_DevKitC_J2", 40.0, 9.5, j2_pads, silk_box=(-1.3, -1.3, 1.3, 47.0)))
    fps.append(fp_block("Connector_PinHeader_2.54mm:PinHeader_1x19_P2.54mm_Vertical", "J3", "ESP32_DevKitC_J3", 65.4, 9.5, j3_pads, silk_box=(-1.3, -1.3, 1.3, 47.0)))

    # Top-Right: Adafruit AS7341 1x6 Header
    as_nets = {1: "+3V3_DIG", 2: "GND", 3: "I2C_SCL", 4: "I2C_SDA", 5: "AS7341_INT", 6: ""}
    as_pads = "".join(pad_th(str(i), 0, (i - 1) * 2.54, 1.0, 1.7, as_nets[i], "rect" if i == 1 else "circle") for i in range(1, 7))
    fps.append(fp_block("Connector_PinHeader_2.54mm:PinHeader_1x06_P2.54mm_Vertical", "J_AS7341", "Adafruit_AS7341", 77.0, 10.0, as_pads, silk_box=(-1.3, -1.3, 1.3, 14.0)))

    # Bottom-Right: 5x AO3400A Low-Side MOSFETs + Optical Head Harness Connector J_OPT_LED
    ctrl_nets = ["LED_740_CTRL", "LED_850_CTRL", "LED_890_CTRL", "LED_940_CTRL", "LED_WHT_CTRL"]
    for idx, cnet in enumerate(ctrl_nets, start=1):
        qy = 28.0 + (idx - 1) * 6.5
        qp = (
            pad_smd("1", -0.95, 1.1, 0.8, 0.9, cnet)
            + pad_smd("2", 0.95, 1.1, 0.8, 0.9, "GND")
            + pad_smd("3", 0.0, -1.1, 0.8, 0.9, "")
        )
        fps.append(fp_block("Package_TO_SOT_SMD:SOT-23", f"Q{idx}", "AO3400A", 73.0, qy, qp, silk_box=(-1.6, -1.6, 1.6, 1.6)))

    opt_pads = ""
    for i in range(5):
        opt_pads += pad_th(str(2 * i + 1), 0, i * 2.54, 1.0, 1.7, "+5V_PROT", "rect" if i == 0 else "circle")
        opt_pads += pad_th(str(2 * i + 2), 2.54, i * 2.54, 1.0, 1.7, "")
    fps.append(fp_block("Connector_PinHeader_2.54mm:PinHeader_2x05_P2.54mm_Vertical", "J_OPT_LED", "Optical_Head_LEDs", 79.0, 32.0, opt_pads, silk_box=(-1.3, -1.3, 3.8, 11.5)))

    # Key Critical Traces (demonstrating short TIA_SUM & clean power/I2C routing)
    segs = [
        # Ultra-short TIA_SUM trace: BPW34 Pin 2 (14.54, 14.0) -> U2 Pin 2 (18.19, 13.73)
        seg(14.54, 14.0, 18.19, 13.73, 0.30, "F.Cu", "TIA_SUM"),
        # TIA_SUM -> R_F1 Pin 1 (16.92, 7.0)
        seg(18.19, 13.73, 16.92, 7.0, 0.30, "F.Cu", "TIA_SUM"),
        # TIA_OUT -> R_OUT1 -> ESP32 J2 Pin 5 (40.0, 19.66)
        seg(18.19, 11.19, 25.92, 24.0, 0.30, "F.Cu", "TIA_OUT"),
        seg(36.08, 24.0, 40.0, 19.66, 0.30, "F.Cu", "TIA_ADC_IN"),
        # +3V3_ANA: U3 Pin 3 (14.54, 31.0) -> U2 Pin 8 (25.81, 11.19)
        seg(14.54, 31.0, 25.81, 11.19, 0.50, "F.Cu", "+3V3_ANA"),
        # I2C SCL & SDA: J3 Pin 3 (65.4, 14.58) & Pin 6 (65.4, 22.2) -> J_AS7341
        seg(65.4, 14.58, 77.0, 15.08, 0.25, "F.Cu", "I2C_SCL"),
        seg(65.4, 22.20, 77.0, 17.62, 0.25, "F.Cu", "I2C_SDA"),
        # +5V_PROT power trunk
        seg(23.08, 42.0, 26.0, 50.75, 0.80, "F.Cu", "+5V_PROT"),
        seg(26.0, 50.75, 40.0, 55.22, 0.80, "F.Cu", "+5V_PROT"),
    ]

    # Bottom-layer solid GND copper zone
    gnd_zone = (
        f'  (zone (net 1) (net_name "GND") (layer "B.Cu") (uuid "{uid("zone:gnd")}")\n'
        f'    (hatch edge 0.5)\n'
        f'    (connect_pads (clearance 0.25))\n'
        f'    (min_thickness 0.25)\n'
        f'    (fill yes (thermal_gap 0.3) (thermal_bridge_width 0.4))\n'
        f'    (polygon (pts (xy 0.5 0.5) (xy {W - 0.5:.1f} 0.5) (xy {W - 0.5:.1f} {H - 0.5:.1f}) (xy 0.5 {H - 0.5:.1f})))\n'
        f'  )\n'
    )

    net_lines = "".join(f'  (net {idx} "{name}")\n' for idx, name in NETS)
    board_outline = (
        f'  (gr_rect (start 0 0) (end {W:.1f} {H:.1f})\n'
        f'    (stroke (width 0.15) (type solid)) (fill none) (layer "Edge.Cuts") (uuid "{uid("outline")}"))\n'
        f'  (gr_text "SoilSense Rev 1.0 (Option 3) - 85x65mm" (at 42.5 3.0 0) (layer "F.SilkS")\n'
        f'    (effects (font (size 1.2 1.2) (thickness 0.18))) (uuid "{uid("title")}"))\n'
    )

    pcb = (
        f'(kicad_pcb\n'
        f'  (version 20240108)\n'
        f'  (generator "soilsense_pcb_gen")\n'
        f'  (generator_version "8.0")\n'
        f'  (general (thickness 1.6) (legacy_teardrops no))\n'
        f'  (paper "A4")\n'
        f'  (layers\n'
        f'    (0 "F.Cu" signal)\n'
        f'    (31 "B.Cu" signal)\n'
        f'    (36 "B.SilkS" user "B.Silkscreen")\n'
        f'    (37 "F.SilkS" user "F.Silkscreen")\n'
        f'    (38 "B.Mask" user)\n'
        f'    (39 "F.Mask" user)\n'
        f'    (44 "Edge.Cuts" user)\n'
        f'    (48 "B.Fab" user)\n'
        f'    (49 "F.Fab" user)\n'
        f'  )\n'
        f'  (setup\n'
        f'    (pad_to_mask_clearance 0.05)\n'
        f'    (pcbplotparams (layerselection 0x00010fc_ffffffff) (plot_on_all_layers_selection 0x0000000_00000000))\n'
        f'  )\n'
        f'{net_lines}'
        f'{board_outline}'
        + "".join(fps)
        + "".join(segs)
        + gnd_zone
        + ')\n'
    )
    out = ROOT / "SoilSense_Hardware.kicad_pcb"
    out.write_text(pcb, encoding="utf-8")
    print(f"Generated {out.name} ({len(fps)} footprints, {len(segs)} critical traces, 85x65 mm 2-layer proposal)")


if __name__ == "__main__":
    build_pcb()
