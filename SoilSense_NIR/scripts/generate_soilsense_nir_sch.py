#!/usr/bin/env python3
"""
SoilSense NIR (Rev 2.0 DIY) — KiCad 8 Project & Hierarchical Schematic Generator
Fixes all Stage 1 audit defects (D1-D13):
  - USB power bank ONLY into 30-pin DOIT ESP32 DevKit V1 (+5V_USB from VIN pin)
  - 2-Board Split (Mainboard + Optical Head) with matched J_HEAD & J_LEDS hierarchical nets
  - BPW34 + MCP6002 dual-range TIA (JP_GAIN: 100k/100pF vs 470k/47pF) + VREF_BIAS buffer
  - ADS1115 16-bit I2C ADC (0x48): diff AIN0-AIN1, AIN2 LED_ISENSE (10R 0.5W), AIN3 NTC_TEMP
  - Field UI: SW1 scan/cal button (GPIO18) + D_STAT LED (GPIO19)
  - PWR_FLAG on all power rails, valid /<root>/<subsheet> instance paths, root sheet_instances
"""

import json
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROJ_NAME = "SoilSense_NIR"
UUID_NS = uuid.UUID("7b3c9e12-4a1d-4f08-9c31-202612170002")
ROOT_UUID = str(uuid.uuid5(UUID_NS, "root_sheet"))


def uid(tag: str) -> str:
    return str(uuid.uuid5(UUID_NS, tag))


def fmt(v: float) -> str:
    s = f"{v:.2f}"
    return s.rstrip("0").rstrip(".") if "." in s else s


def make_rect(x1, y1, x2, y2, fill="background"):
    return (
        f'      (rectangle (start {fmt(x1)} {fmt(y1)}) (end {fmt(x2)} {fmt(y2)})\n'
        f'        (stroke (width 0.254) (type default))\n'
        f'        (fill (type {fill}))\n'
        f'      )\n'
    )


def make_poly(pts, fill="none", width=0.254):
    pstr = " ".join(f"(xy {fmt(x)} {fmt(y)})" for x, y in pts)
    return (
        f'      (polyline (pts {pstr})\n'
        f'        (stroke (width {fmt(width)}) (type default))\n'
        f'        (fill (type {fill}))\n'
        f'      )\n'
    )


def make_pin(ptype, x, y, rot, length, name, num):
    return (
        f'      (pin {ptype} line (at {fmt(x)} {fmt(y)} {rot}) (length {fmt(length)})\n'
        f'        (name "{name}" (effects (font (size 1.016 1.016))))\n'
        f'        (number "{num}" (effects (font (size 1.016 1.016))))\n'
        f'      )\n'
    )


LIB_DEFS = {}
LIB_PINS = {}


def register_symbol(lib_id, body_str, pins_dict, ref_prefix="U", is_power=False, in_bom=True, on_board=True):
    pwr = "    (power)\n" if is_power else ""
    bom = "yes" if in_bom else "no"
    brd = "yes" if on_board else "no"
    s = (
        f'  (symbol "{lib_id}"\n'
        f'{pwr}'
        f'    (pin_names (offset 1.016))\n'
        f'    (exclude_from_sim no)\n'
        f'    (in_bom {bom})\n'
        f'    (on_board {brd})\n'
        f'    (property "Reference" "{ref_prefix}" (at 0 2.54 0) (effects (font (size 1.27 1.27))))\n'
        f'    (property "Value" "{lib_id}" (at 0 -2.54 0) (effects (font (size 1.27 1.27))))\n'
        f'    (property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))\n'
        f'    (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))\n'
        f'    (symbol "{lib_id}_0_1"\n{body_str}    )\n'
        f'    (symbol "{lib_id}_1_1"\n'
    )
    for pnum, (ptype, px, py, prot, plen, pname) in pins_dict.items():
        s += make_pin(ptype, px, py, prot, plen, pname, pnum)
    s += '    )\n  )\n'
    LIB_DEFS[lib_id] = s
    LIB_PINS[lib_id] = {pnum: (px, py) for pnum, (_, px, py, _, _, _) in pins_dict.items()}


def build_library():
    for pwr_name in ["+5V_USB", "+3V3_DIG", "+3V3_ANA"]:
        body = make_poly([(0, 0), (0, 1.27), (-1.27, 1.27), (0, 2.54), (1.27, 1.27), (0, 1.27)])
        register_symbol(
            f"power:{pwr_name}", body,
            {"1": ("power_in", 0, 0, 90, 0, pwr_name)},
            ref_prefix="#PWR", is_power=True, in_bom=False, on_board=False
        )
    gnd_body = make_poly([(0, 0), (0, -1.27), (1.27, -1.27), (0, -2.54), (-1.27, -1.27), (0, -1.27)])
    register_symbol(
        "power:GND", gnd_body,
        {"1": ("power_in", 0, 0, 270, 0, "GND")},
        ref_prefix="#PWR", is_power=True, in_bom=False, on_board=False
    )
    pf_body = make_poly([(0, 0), (0, 1.27), (-0.8, 2.0), (0, 2.8), (0.8, 2.0), (0, 1.27)])
    register_symbol(
        "power:PWR_FLAG", pf_body,
        {"1": ("power_out", 0, 0, 90, 0, "pwr")},
        ref_prefix="#FLG", is_power=True, in_bom=False, on_board=False
    )

    register_symbol(
        "Device:R_H", make_rect(-2.54, 1.016, 2.54, -1.016),
        {"1": ("passive", -5.08, 0, 0, 2.54, "~"), "2": ("passive", 5.08, 0, 180, 2.54, "~")},
        ref_prefix="R"
    )
    register_symbol(
        "Device:R_V", make_rect(-1.016, 2.54, 1.016, -2.54),
        {"1": ("passive", 0, 5.08, 270, 2.54, "~"), "2": ("passive", 0, -5.08, 90, 2.54, "~")},
        ref_prefix="R"
    )
    register_symbol(
        "Device:Thermistor_NTC", make_rect(-1.016, 2.54, 1.016, -2.54) + make_poly([(-1.7, -1.7), (1.7, 1.7)]),
        {"1": ("passive", 0, 5.08, 270, 2.54, "~"), "2": ("passive", 0, -5.08, 90, 2.54, "~")},
        ref_prefix="TH"
    )
    c_body = make_poly([(-2.032, 0.762), (2.032, 0.762)], width=0.508) + make_poly([(-2.032, -0.762), (2.032, -0.762)], width=0.508)
    register_symbol(
        "Device:C_V", c_body,
        {"1": ("passive", 0, 3.81, 270, 3.048, "~"), "2": ("passive", 0, -3.81, 90, 3.048, "~")},
        ref_prefix="C"
    )
    ch_body = make_poly([(-0.762, 2.032), (-0.762, -2.032)], width=0.508) + make_poly([(0.762, 2.032), (0.762, -2.032)], width=0.508)
    register_symbol(
        "Device:C_H", ch_body,
        {"1": ("passive", -3.81, 0, 0, 3.048, "~"), "2": ("passive", 3.81, 0, 180, 3.048, "~")},
        ref_prefix="C"
    )
    led_body = make_poly([(-1.27, 1.27), (1.27, 1.27), (0, -1.27), (-1.27, 1.27)], fill="outline") + make_poly([(-1.27, -1.27), (1.27, -1.27)])
    register_symbol(
        "Device:LED_V", led_body,
        {"1": ("passive", 0, 3.81, 270, 2.54, "A"), "2": ("passive", 0, -3.81, 90, 2.54, "K")},
        ref_prefix="D"
    )
    pd_body = make_poly([(-1.27, -1.27), (1.27, -1.27), (0, 1.27), (-1.27, -1.27)], fill="outline") + make_poly([(-1.27, 1.27), (1.27, 1.27)])
    register_symbol(
        "Device:BPW34", pd_body,
        {"2": ("passive", 0, 3.81, 270, 2.54, "K"), "1": ("passive", 0, -3.81, 90, 2.54, "A")},
        ref_prefix="D"
    )
    sw_body = make_rect(-2.54, 1.27, 2.54, -1.27) + make_poly([(-1.5, 0), (1.5, 0.8)])
    register_symbol(
        "Switch:SW_Push", sw_body,
        {"1": ("passive", -5.08, 0, 0, 2.54, "1"), "2": ("passive", 5.08, 0, 180, 2.54, "2")},
        ref_prefix="SW"
    )
    mos_body = (
        make_rect(-2.54, 2.54, 2.54, -2.54)
        + make_poly([(-1.27, 1.524), (-1.27, -1.524)], width=0.4)
        + make_poly([(-0.508, 1.524), (-0.508, -1.524)], width=0.254)
        + make_poly([(-0.508, 1.27), (0, 1.27), (0, 2.54)])
        + make_poly([(-0.508, -1.27), (0, -1.27), (0, -2.54)])
    )
    register_symbol(
        "Transistor_FET:AO3400A", mos_body,
        {"1": ("input", -5.08, 0, 0, 2.54, "G"), "3": ("passive", 0, 5.08, 270, 2.54, "D"), "2": ("passive", 0, -5.08, 90, 2.54, "S")},
        ref_prefix="Q"
    )
    ldo_body = make_rect(-5.08, 3.81, 5.08, -3.81)
    register_symbol(
        "Regulator_Linear:MCP1700-3302E_TO92", ldo_body,
        {"2": ("power_in", -7.62, 1.27, 0, 2.54, "VI"), "3": ("power_out", 7.62, 1.27, 180, 2.54, "VO"), "1": ("power_in", 0, -6.35, 90, 2.54, "GND")},
        ref_prefix="U"
    )
    op_body = make_rect(-7.62, 10.16, 7.62, -10.16)
    register_symbol(
        "Amplifier_Operational:MCP6002_PDIP8", op_body,
        {
            "2": ("input", -10.16, 5.08, 0, 2.54, "INA-"), "3": ("input", -10.16, 2.54, 0, 2.54, "INA+"),
            "1": ("output", 10.16, 5.08, 180, 2.54, "OUTA"), "5": ("input", -10.16, -2.54, 0, 2.54, "INB+"),
            "6": ("input", -10.16, -5.08, 0, 2.54, "INB-"), "7": ("output", 10.16, -2.54, 180, 2.54, "OUTB"),
            "8": ("power_in", 0, 12.70, 270, 2.54, "VDD"), "4": ("power_in", 0, -12.70, 90, 2.54, "VSS"),
        },
        ref_prefix="U"
    )
    tp_body = make_rect(-1.016, 1.016, 1.016, -1.016)
    register_symbol("Connector:TestPoint", tp_body, {"1": ("passive", 0, -3.556, 90, 2.54, "1")}, ref_prefix="TP")
    mh_body = make_rect(-1.27, 1.27, 1.27, -1.27)
    register_symbol("Mechanical:MountingHole", mh_body, {}, ref_prefix="H", in_bom=False, on_board=True)

    def make_conn(lib_id, n_pins, side="right", names=None):
        h = (n_pins * 2.54) / 2.0 + 1.27
        body = make_rect(-3.81, h, 3.81, -h)
        pins = {}
        top_y = ((n_pins - 1) / 2.0) * 2.54
        for i in range(n_pins):
            y = round(top_y - i * 2.54, 2)
            pname = names[i] if names else f"Pin_{i+1}"
            pins[str(i + 1)] = ("passive", 6.35, y, 180, 2.54, pname) if side == "right" else ("passive", -6.35, y, 0, 2.54, pname)
        register_symbol(lib_id, body, pins, ref_prefix="J")

    make_conn("Connector:Conn_01x03_JP", 3, "left", ["100k_A", "TIA_OUT", "470k_B"])
    make_conn("Connector:Conn_AS7341_1x06", 6, "left", ["VIN", "GND", "SCL", "SDA", "INT", "GPIO"])
    make_conn("Connector:Conn_ADS1115_1x10", 10, "left", ["VDD", "GND", "SCL", "SDA", "ADDR", "ALRT", "A0", "A1", "A2", "A3"])
    make_conn("Connector:Conn_Head_2x05", 10, "left", ["+3V3_ANA", "+3V3_DIG", "GND1", "I2C_SDA", "I2C_SCL", "AS7341_INT", "TIA_FILT", "VREF_BIAS", "NTC_TEMP", "GND2"])
    make_conn("Connector:Conn_LEDs_2x05", 10, "left", ["LED1_A", "LED1_K", "LED2_A", "LED2_K", "LED3_A", "LED3_K", "LED4_A", "LED4_K", "LED5_A", "LED5_K"])
    make_conn("Connector:ESP32_DevKitV1_J1L", 15, "right", ["EN", "VP_36", "VN_39", "D34", "D35", "D32", "D33", "D25", "D26", "D27", "D14", "D12", "D13", "GND", "VIN"])
    make_conn("Connector:ESP32_DevKitV1_J1R", 15, "left", ["D23", "D22_SCL", "TX0", "RX0", "D21_SDA", "D19", "D18", "D5", "TX2_17", "RX2_16", "D4", "D2", "D15", "GND", "3V3"])


class SheetBuilder:
    def __init__(self, filename, title, block_uuid=None, is_root=False):
        self.filename = filename
        self.title = title
        self.is_root = is_root
        self.uuid = ROOT_UUID if is_root else (block_uuid or uid(f"sheet:{filename}"))
        self.inst_path = "/" if is_root else f"/{ROOT_UUID}/{self.uuid}"
        self.used_libs = set()
        self.symbols = []
        self.wires = []
        self.labels = []
        self.hlabels = []
        self.no_connects = []
        self.texts = []
        self.subsheets = []
        self.sheet_instances = [(ROOT_UUID, "/")]
        self._seq = 0

    def _nid(self, p):
        self._seq += 1
        return uid(f"{self.filename}:{p}:{self._seq}")

    def add_sym(self, lib_id, ref, val, x, y, footprint="", datasheet="", dnp=False):
        self.used_libs.add(lib_id)
        su = self._nid(f"sym:{ref}")
        pins_blk = "".join(f'    (pin "{p}" (uuid "{self._nid(f"pin:{ref}:{p}")}"))\n' for p in LIB_PINS[lib_id])
        ref_vis = " hide" if ref.startswith("#") else ""
        val_vis = " hide" if ref.startswith("#FLG") else ""
        self.symbols.append(
            f'  (symbol (lib_id "{lib_id}") (at {fmt(x)} {fmt(y)} 0) (unit 1)\n'
            f'    (exclude_from_sim no) (in_bom {"no" if ref.startswith("#") or dnp else "yes"}) '
            f'(on_board {"no" if ref.startswith("#") else "yes"}) (dnp {"yes" if dnp else "no"})\n'
            f'    (uuid "{su}")\n'
            f'    (property "Reference" "{ref}" (at {fmt(x)} {fmt(y - 3.81)} 0) (effects (font (size 1.27 1.27)){ref_vis}))\n'
            f'    (property "Value" "{val}" (at {fmt(x)} {fmt(y + 3.81)} 0) (effects (font (size 1.27 1.27)){val_vis}))\n'
            f'    (property "Footprint" "{footprint}" (at {fmt(x)} {fmt(y)} 0) (effects (font (size 1.27 1.27)) hide))\n'
            f'    (property "Datasheet" "{datasheet}" (at {fmt(x)} {fmt(y)} 0) (effects (font (size 1.27 1.27)) hide))\n'
            f'{pins_blk}'
            f'    (instances (project "{PROJ_NAME}" (path "{self.inst_path}" (reference "{ref}") (unit 1))))\n'
            f'  )\n'
        )
        return {p: (round(x + px, 2), round(y - py, 2)) for p, (px, py) in LIB_PINS[lib_id].items()}

    def wire(self, p1, p2):
        if p1 != p2:
            self.wires.append(
                f'  (wire (pts (xy {fmt(p1[0])} {fmt(p1[1])}) (xy {fmt(p2[0])} {fmt(p2[1])}))\n'
                f'    (stroke (width 0) (type default)) (uuid "{self._nid("w")}"))\n'
            )

    def wire_ortho(self, p1, p2, horiz_first=True):
        if p1[0] == p2[0] or p1[1] == p2[1]:
            self.wire(p1, p2)
        else:
            mid = (p2[0], p1[1]) if horiz_first else (p1[0], p2[1])
            self.wire(p1, mid)
            self.wire(mid, p2)

    def label(self, name, p, rot=0):
        self.labels.append(
            f'  (label "{name}" (at {fmt(p[0])} {fmt(p[1])} {rot}) (fields_autoplaced yes)\n'
            f'    (effects (font (size 1.27 1.27)) (justify left bottom)) (uuid "{self._nid("lbl")}"))\n'
        )

    def hlabel(self, name, shape, p, rot=0):
        self.hlabels.append(
            f'  (hierarchical_label "{name}" (shape {shape}) (at {fmt(p[0])} {fmt(p[1])} {rot}) (fields_autoplaced yes)\n'
            f'    (effects (font (size 1.27 1.27)) (justify left)) (uuid "{self._nid("hlbl")}"))\n'
        )

    def nc(self, p):
        self.no_connects.append(f'  (no_connect (at {fmt(p[0])} {fmt(p[1])}) (uuid "{self._nid("nc")}"))\n')

    def text(self, msg, x, y, size=1.4):
        safe = msg.replace('"', '\\"')
        self.texts.append(
            f'  (text "{safe}" (exclude_from_sim no) (at {fmt(x)} {fmt(y)} 0)\n'
            f'    (effects (font (size {fmt(size)} {fmt(size)})) (justify left)) (uuid "{self._nid("txt")}"))\n'
        )

    def add_subsheet(self, name, filename, block_uuid, page_num, x, y, w, h, pins):
        pblk = ""
        coords = {}
        for pname, shape, side, oy in pins:
            px = x if side == "left" else x + w
            py = round(y + oy, 2)
            rot = 180 if side == "left" else 0
            pblk += (
                f'    (pin "{pname}" {shape} (at {fmt(px)} {fmt(py)} {rot})\n'
                f'      (effects (font (size 1.27 1.27)) (justify {"left" if side == "left" else "right"}))\n'
                f'      (uuid "{self._nid(f"sp:{pname}")}")\n'
                f'    )\n'
            )
            coords[pname] = (px, py)
        self.subsheets.append(
            f'  (sheet (at {fmt(x)} {fmt(y)}) (size {fmt(w)} {fmt(h)})\n'
            f'    (fields_autoplaced yes) (stroke (width 0.1524) (type solid)) (fill (color 245 248 255 0.5))\n'
            f'    (uuid "{block_uuid}")\n'
            f'    (property "Sheetname" "{name}" (at {fmt(x)} {fmt(y - 1.5)} 0) (effects (font (size 1.524 1.524)) (justify left bottom)))\n'
            f'    (property "Sheetfile" "{filename}" (at {fmt(x)} {fmt(y + h + 1.5)} 0) (effects (font (size 1.27 1.27)) (justify left top)))\n'
            f'{pblk}  )\n'
        )
        self.sheet_instances.append((block_uuid, str(page_num)))
        return coords

    def render(self):
        libs = "".join(LIB_DEFS[k] for k in sorted(self.used_libs))
        si_blk = ""
        if self.is_root:
            si_lines = '    (path "/" (page "1"))\n' + "".join(
                f'    (path "/{bu}" (page "{pg}"))\n' for bu, pg in self.sheet_instances[1:]
            )
            si_blk = f'  (sheet_instances\n{si_lines}  )\n'
        return (
            f'(kicad_sch\n  (version 20231120)\n  (generator "soilsense_nir_gen")\n  (generator_version "8.0")\n'
            f'  (uuid "{self.uuid}")\n  (paper "A4")\n'
            f'  (title_block\n    (title "SoilSense NIR - {self.title}")\n    (date "2026-12-17")\n'
            f'    (rev "2.0-DIY")\n    (company "SoilSense Open Agricultural Instrumentation")\n'
            f'    (comment 1 "30-Pin DevKit V1 + USB Power Only + ADS1115 + Dual-Range BPW34 TIA + 10R Sense + 2-Board Split")\n'
            f'  )\n'
            f'  (lib_symbols\n{libs}  )\n'
            + "".join(self.texts) + "".join(self.wires) + "".join(self.no_connects)
            + "".join(self.labels) + "".join(self.hlabels) + "".join(self.symbols)
            + "".join(self.subsheets) + si_blk + ')\n'
        )


SUB_UUIDS = {
    "power.kicad_sch": uid("blk:power"),
    "esp32_controller.kicad_sch": uid("blk:esp32"),
    "as7341_sensor.kicad_sch": uid("blk:as7341"),
    "bpw34_tia_adc.kicad_sch": uid("blk:afe"),
    "nir_led_drivers.kicad_sch": uid("blk:leds"),
    "connectors_tp.kicad_sch": uid("blk:conn"),
}


def build_power_sheet():
    s = SheetBuilder("power.kicad_sch", "Sheet 1: USB Power Distribution & Analog 3.3V LDO", SUB_UUIDS["power.kicad_sch"])
    s.text("SHEET 1: POWER MANAGEMENT (USB POWER BANK ONLY — FIXES AUDIT D1 & D4)\n"
           "Power enters ONLY via ESP32 DevKit V1 USB port. DevKit VIN outputs +5V_USB (~4.70V nom).\n"
           "U3 (MCP1700-3302E/TO) creates quiet +3V3_ANA for MCP6002, ADS1115, VREF & NTC.\n"
           "CAUTION: MCP1700 TO-92 pinout: 1=GND, 2=VIN, 3=VOUT (opposite of 78Lxx!).", 18, 20)

    cb = s.add_sym("Device:C_V", "C_BULK", "100uF_16V", 70, 82, footprint="Capacitor_THT:CP_Radial_D6.3mm_P2.50mm")
    cb2 = s.add_sym("Device:C_V", "C_BULK2", "100nF_X7R", 86, 82, footprint="Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P2.50mm")
    cin = s.add_sym("Device:C_V", "C_IN1", "1uF_X7R", 104, 82, footprint="Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P2.50mm")
    u3 = s.add_sym("Regulator_Linear:MCP1700-3302E_TO92", "U3", "MCP1700-3302E/TO", 128, 72,
                   footprint="Package_TO_SOT_THT:TO-92_Inline", datasheet="https://www.microchip.com/en-us/product/mcp1700")
    co1 = s.add_sym("Device:C_V", "C_OUT1", "1uF_X7R", 150, 82, footprint="Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P2.50mm")
    co2 = s.add_sym("Device:C_V", "C_OUT2", "10uF_X5R", 164, 82, footprint="Capacitor_THT:CP_Radial_D5.0mm_P2.00mm")

    p5 = s.add_sym("power:+5V_USB", "#PWR01", "+5V_USB", 70, 62)
    pf5 = s.add_sym("power:PWR_FLAG", "#FLG01", "PWR_FLAG", 70, 56)
    p3a = s.add_sym("power:+3V3_ANA", "#PWR02", "+3V3_ANA", 150, 62)
    pfa = s.add_sym("power:PWR_FLAG", "#FLG02", "PWR_FLAG", 150, 56)
    g1 = s.add_sym("power:GND", "#PWR03", "GND", 70, 96)
    pfg = s.add_sym("power:PWR_FLAG", "#FLG03", "PWR_FLAG", 60, 96)
    g2 = s.add_sym("power:GND", "#PWR04", "GND", 128, 96)
    g3 = s.add_sym("power:GND", "#PWR05", "GND", 150, 96)

    tp1 = s.add_sym("Connector:TestPoint", "TP1", "TP_5V_USB", 86, 67, footprint="TestPoint:TestPoint_Pad_D1.5mm")
    tp2 = s.add_sym("Connector:TestPoint", "TP2", "TP_3V3_ANA", 164, 67, footprint="TestPoint:TestPoint_Pad_D1.5mm")
    tp3 = s.add_sym("Connector:TestPoint", "TP3", "TP_GND", 164, 96, footprint="TestPoint:TestPoint_Pad_D1.5mm")

    # +5V_USB trunk
    s.wire((45, 70.73), (104, 70.73))
    s.hlabel("+5V_USB", "input", (45, 70.73), rot=180)
    s.wire((70, 70.73), p5["1"])
    s.wire(p5["1"], pf5["1"])
    s.wire((70, 70.73), cb["1"])
    s.wire((86, 70.73), cb2["1"])
    s.wire((86, 70.73), tp1["1"])
    s.wire((104, 70.73), cin["1"])
    s.wire((104, 70.73), u3["2"])

    # +3V3_ANA output
    s.wire(u3["3"], (185, 70.73))
    s.wire((150, 70.73), p3a["1"])
    s.wire(p3a["1"], pfa["1"])
    s.wire((150, 70.73), co1["1"])
    s.wire((164, 70.73), co2["1"])
    s.wire((164, 70.73), tp2["1"])
    s.hlabel("+3V3_ANA", "output", (185, 70.73))

    # GND
    s.wire((45, 96), (185, 96))
    s.hlabel("GND", "passive", (45, 96), rot=180)
    s.hlabel("GND", "passive", (185, 96))
    s.wire((60, 96), pfg["1"])
    s.wire(cb["2"], g1["1"])
    s.wire_ortho(cb2["2"], g1["1"], horiz_first=False)
    s.wire_ortho(cin["2"], g2["1"], horiz_first=False)
    s.wire(u3["1"], g2["1"])
    s.wire(co1["2"], g3["1"])
    s.wire_ortho(co2["2"], g3["1"], horiz_first=False)
    s.wire((164, 96), tp3["1"])
    return s


def build_esp32_sheet():
    s = SheetBuilder("esp32_controller.kicad_sch", "Sheet 2: 30-Pin DOIT ESP32 DevKit V1 + UI", SUB_UUIDS["esp32_controller.kicad_sch"])
    s.text("SHEET 2: DOIT ESP32 DEVKIT V1 (30-PIN) + FIELD BUTTON & STATUS LED\n"
           "USB-only power -> VIN outputs +5V_USB; 3V3 outputs +3V3_DIG (AS7341 only).\n"
           "Clean GPIOs 25,26,27,32,33 drive LEDs; 18=BTN_SCAN; 19=STAT_LED; 16/17=INT/RDY.", 18, 16)

    jl = s.add_sym("Connector:ESP32_DevKitV1_J1L", "J1_L", "ESP32_DevKitV1_Left", 70, 95,
                   footprint="Connector_PinHeader_2.54mm:PinHeader_1x15_P2.54mm_Vertical")
    jr = s.add_sym("Connector:ESP32_DevKitV1_J1R", "J1_R", "ESP32_DevKitV1_Right", 185, 95,
                   footprint="Connector_PinHeader_2.54mm:PinHeader_1x15_P2.54mm_Vertical")

    jl_map = {
        "6": ("LED_940_CTRL", "output"),
        "7": ("LED_WHT_CTRL", "output"),
        "8": ("LED_740_CTRL", "output"),
        "9": ("LED_850_CTRL", "output"),
        "10": ("LED_890_CTRL", "output"),
        "14": ("GND", "passive"),
        "15": ("+5V_USB", "output"),
    }
    for pnum in [str(i) for i in range(1, 16)]:
        pt = jl[pnum]
        if pnum in jl_map:
            name, shp = jl_map[pnum]
            ep = (pt[0] + 25.4, pt[1])
            s.wire(pt, ep)
            if name == "GND":
                g = s.add_sym("power:GND", "#PWR10", "GND", ep[0] - 10.16, ep[1] + 5.08)
                s.wire((ep[0] - 10.16, ep[1]), g["1"])
            elif name == "+5V_USB":
                p5 = s.add_sym("power:+5V_USB", "#PWR11", "+5V_USB", ep[0] - 10.16, ep[1] - 5.08)
                s.wire((ep[0] - 10.16, ep[1]), p5["1"])
            s.hlabel(name, shp, ep)
        else:
            s.nc(pt)

    # Field Button SW1 on D18 (J1_R Pin 7) & Status LED D_STAT on D19 (J1_R Pin 6)
    rstat = s.add_sym("Device:R_H", "R_STAT", "330R", 142, 87.38,
                      footprint="Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal")
    dstat = s.add_sym("Device:LED_V", "D_STAT", "Green_5mm", 125, 92, footprint="LED_THT:LED_D5.0mm")
    sw1 = s.add_sym("Switch:SW_Push", "SW1", "BTN_SCAN", 142, 99.92, footprint="Button_Switch_THT:SW_PUSH_6mm")
    cdeb = s.add_sym("Device:C_V", "C_DEB", "100nF_X7R", 156, 108, footprint="Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P2.50mm")
    g_ui = s.add_sym("power:GND", "#PWR12", "GND", 125, 118)

    jr_map = {
        "2": ("I2C_SCL", "bidirectional"),
        "5": ("I2C_SDA", "bidirectional"),
        "9": ("ADS_RDY", "input"),
        "10": ("AS7341_INT", "input"),
        "14": ("GND", "passive"),
        "15": ("+3V3_DIG", "output"),
    }
    for pnum in [str(i) for i in range(1, 16)]:
        pt = jr[pnum]
        if pnum in jr_map:
            name, shp = jr_map[pnum]
            ep = (pt[0] - 25.4, pt[1])
            s.wire(pt, ep)
            if name == "GND":
                g = s.add_sym("power:GND", "#PWR13", "GND", ep[0] + 10.16, ep[1] + 5.08)
                s.wire((ep[0] + 10.16, ep[1]), g["1"])
            elif name == "+3V3_DIG":
                p3 = s.add_sym("power:+3V3_DIG", "#PWR14", "+3V3_DIG", ep[0] + 10.16, ep[1] - 5.08)
                pf = s.add_sym("power:PWR_FLAG", "#FLG14", "PWR_FLAG", ep[0] + 10.16, ep[1] - 11.0)
                tp4 = s.add_sym("Connector:TestPoint", "TP4", "TP_3V3_DIG", ep[0] + 5.08, ep[1] - 3.81, footprint="TestPoint:TestPoint_Pad_D1.5mm")
                s.wire((ep[0] + 10.16, ep[1]), p3["1"])
                s.wire(p3["1"], pf["1"])
                s.wire((ep[0] + 5.08, ep[1]), tp4["1"])
            s.hlabel(name, shp, ep, rot=180)
        elif pnum == "6":  # D19 STAT_LED
            s.wire_ortho(pt, rstat["2"], horiz_first=True)
            s.wire_ortho(rstat["1"], dstat["1"], horiz_first=True)
            s.wire(dstat["2"], g_ui["1"])
        elif pnum == "7":  # D18 BTN_SCAN
            s.wire_ortho(pt, sw1["2"], horiz_first=True)
            s.wire_ortho((156, pt[1]), cdeb["1"], horiz_first=False)
            s.wire_ortho(sw1["1"], g_ui["1"], horiz_first=False)
            s.wire_ortho(cdeb["2"], g_ui["1"], horiz_first=False)
        else:
            s.nc(pt)

    return s


def build_as7341_sheet():
    s = SheetBuilder("as7341_sensor.kicad_sch", "Sheet 3: AS7341 Multispectral Sensor Breakout", SUB_UUIDS["as7341_sensor.kicad_sch"])
    s.text("SHEET 3: AS7341 BREAKOUT (I2C 0x39, MOUNTED ON OPTICAL HEAD)\n"
           "CAUTION FOR LOCAL MODULES: Inspect physical board for 1.8V LDO, I2C level shifter & pin order before applying 3.3V!\n"
           "Onboard white LED disabled in software; use 45-deg high-CRI white LED.", 18, 20)

    ja = s.add_sym("Connector:Conn_AS7341_1x06", "J_AS7341", "AS7341_Breakout", 160, 80,
                   footprint="Connector_PinHeader_2.54mm:PinHeader_1x06_P2.54mm_Vertical")
    cas = s.add_sym("Device:C_V", "C_AS1", "100nF_X7R", 130, 82, footprint="Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P2.50mm")
    rpu1 = s.add_sym("Device:R_V", "R_PU1", "10k_DNP", 98, 66, footprint="Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal", dnp=True)
    rpu2 = s.add_sym("Device:R_V", "R_PU2", "10k_DNP", 112, 66, footprint="Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal", dnp=True)

    p3d = s.add_sym("power:+3V3_DIG", "#PWR20", "+3V3_DIG", 112, 54)
    gnd = s.add_sym("power:GND", "#PWR21", "GND", 130, 96)
    tp5 = s.add_sym("Connector:TestPoint", "TP5", "TP_SDA", 82, 76, footprint="TestPoint:TestPoint_Pad_D1.5mm")
    tp6 = s.add_sym("Connector:TestPoint", "TP6", "TP_SCL", 70, 76, footprint="TestPoint:TestPoint_Pad_D1.5mm")

    s.wire_ortho(ja["1"], (130, 73.65), horiz_first=True)
    s.wire((130, 73.65), cas["1"])
    s.wire_ortho((130, 73.65), (112, 58), horiz_first=False)
    s.wire((112, 58), p3d["1"])
    s.wire((98, 58), (112, 58))
    s.wire((98, 58), rpu1["1"])
    s.wire((112, 58), rpu2["1"])
    s.wire((98, 58), (55, 58))
    s.hlabel("+3V3_DIG", "input", (55, 58), rot=180)

    s.wire_ortho(ja["2"], (130, 92), horiz_first=False)
    s.wire(cas["2"], (130, 92))
    s.wire((130, 92), gnd["1"])
    s.wire((130, 92), (55, 92))
    s.hlabel("GND", "passive", (55, 92), rot=180)

    s.wire(ja["3"], (55, ja["3"][1]))
    s.wire_ortho(rpu1["2"], (98, ja["3"][1]), horiz_first=False)
    s.wire((70, ja["3"][1]), tp6["1"])
    s.hlabel("I2C_SCL", "bidirectional", (55, ja["3"][1]), rot=180)

    s.wire(ja["4"], (55, ja["4"][1]))
    s.wire_ortho(rpu2["2"], (112, ja["4"][1]), horiz_first=False)
    s.wire((82, ja["4"][1]), tp5["1"])
    s.hlabel("I2C_SDA", "bidirectional", (55, ja["4"][1]), rot=180)

    s.wire(ja["5"], (55, ja["5"][1]))
    s.hlabel("AS7341_INT", "output", (55, ja["5"][1]), rot=180)
    s.nc(ja["6"])
    return s


def build_afe_adc_sheet():
    s = SheetBuilder("bpw34_tia_adc.kicad_sch", "Sheet 4: BPW34 Dual-Range TIA + ADS1115 16-Bit ADC + NTC", SUB_UUIDS["bpw34_tia_adc.kicad_sch"])
    s.text("SHEET 4: OPTICAL HEAD AFE (BPW34 + MCP6002 DUAL-RANGE TIA) + MAINBOARD ADS1115 (0x48)\n"
           "JP_GAIN Pos A (1-2): 100k/100pF (Leaves/Bright) | Pos B (2-3): 470k/47pF (Dark Soil/Cuvette).\n"
           "ADS1115 reads Diff(A0-A1)=V_TIA-VREF, A2=LED_ISENSE (10R), A3=NTC_TEMP (10k NTC).", 18, 16)

    # VREF divider + U2B buffer
    rref1 = s.add_sym("Device:R_V", "R_REF1", "120k_1%", 36, 118, footprint="Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal")
    rref2 = s.add_sym("Device:R_V", "R_REF2", "10k_1%", 36, 136, footprint="Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal")
    cref = s.add_sym("Device:C_V", "C_REF", "100nF_X7R", 50, 136, footprint="Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P2.50mm")

    pd = s.add_sym("Device:BPW34", "D_PD1", "BPW34", 66, 84, footprint="OptoDevice:Osram_DIL2_4.3x4.65mm_P5.08mm")
    u2 = s.add_sym("Amplifier_Operational:MCP6002_PDIP8", "U2", "MCP6002-I/P", 104, 86, footprint="Package_DIP:DIP-8_W7.62mm")

    # Dual-range feedback + JP_GAIN
    rfa = s.add_sym("Device:R_H", "R_F1A", "100k_1%", 104, 58, footprint="Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal")
    cfa = s.add_sym("Device:C_H", "C_F1A", "100pF_C0G", 104, 48, footprint="Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P2.50mm")
    rfb = s.add_sym("Device:R_H", "R_F1B", "470k_1%", 104, 38, footprint="Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal")
    cfb = s.add_sym("Device:C_H", "C_F1B", "47pF_C0G", 104, 28, footprint="Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P2.50mm")
    jpg = s.add_sym("Connector:Conn_01x03_JP", "JP_GAIN", "Range_100k_470k", 132, 48, footprint="Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical")

    cu2a = s.add_sym("Device:C_V", "C_U2A", "100nF_X7R", 132, 68, footprint="Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P2.50mm")
    cu2b = s.add_sym("Device:C_V", "C_U2B", "10uF_X5R", 144, 68, footprint="Capacitor_THT:CP_Radial_D5.0mm_P2.00mm")
    rout = s.add_sym("Device:R_H", "R_OUT1", "1.0k_1%", 152, 80.92, footprint="Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal")
    cout = s.add_sym("Device:C_V", "C_OUT3", "100nF_X7R", 168, 92, footprint="Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P2.50mm")

    # NTC Thermistor divider
    rntc = s.add_sym("Device:R_V", "R_NTC_TOP", "10k_1%", 168, 126, footprint="Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal")
    th1 = s.add_sym("Device:Thermistor_NTC", "TH1", "NTC_10k_3950K", 168, 144, footprint="Resistor_THT:R_Axial_DIN0204_L3.6mm_D1.6mm_P2.54mm_Vertical")
    cntc = s.add_sym("Device:C_V", "C_NTC", "100nF_X7R", 182, 144, footprint="Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P2.50mm")

    # ADS1115 Breakout (1x10)
    ads = s.add_sym("Connector:Conn_ADS1115_1x10", "U_ADS1115", "ADS1115_0x48", 235, 96, footprint="Connector_PinHeader_2.54mm:PinHeader_1x10_P2.54mm_Vertical")
    cads = s.add_sym("Device:C_V", "C_ADS1", "100nF_X7R", 204, 72, footprint="Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P2.50mm")

    # Power symbols
    p3a1 = s.add_sym("power:+3V3_ANA", "#PWR30", "+3V3_ANA", 36, 108)
    p3a2 = s.add_sym("power:+3V3_ANA", "#PWR31", "+3V3_ANA", 132, 60)
    p3a3 = s.add_sym("power:+3V3_ANA", "#PWR32", "+3V3_ANA", 168, 116)
    p3a4 = s.add_sym("power:+3V3_ANA", "#PWR33", "+3V3_ANA", 204, 60)
    g1 = s.add_sym("power:GND", "#PWR34", "GND", 36, 154)
    g2 = s.add_sym("power:GND", "#PWR35", "GND", 66, 98)
    g3 = s.add_sym("power:GND", "#PWR36", "GND", 104, 108)
    g4 = s.add_sym("power:GND", "#PWR37", "GND", 168, 154)
    g5 = s.add_sym("power:GND", "#PWR38", "GND", 204, 86)

    tp7 = s.add_sym("Connector:TestPoint", "TP7", "TP_VREF", 132, 102, footprint="TestPoint:TestPoint_Pad_D1.5mm")
    tp8 = s.add_sym("Connector:TestPoint", "TP8", "TP_TIA_OUT", 138, 86, footprint="TestPoint:TestPoint_Pad_D1.5mm")

    # +3V3_ANA wiring
    s.wire((20, 108), p3a1["1"])
    s.hlabel("+3V3_ANA", "input", (20, 108), rot=180)
    s.wire(p3a1["1"], rref1["1"])
    s.wire(p3a2["1"], (132, 63))
    s.wire_ortho((132, 63), u2["8"], horiz_first=True)
    s.wire((132, 63), cu2a["1"])
    s.wire((132, 63), (144, 63))
    s.wire((144, 63), cu2b["1"])
    s.wire(p3a3["1"], rntc["1"])
    s.wire(p3a4["1"], (204, 64))
    s.wire((204, 64), cads["1"])
    s.wire_ortho((204, 64), ads["1"], horiz_first=True)

    # VREF divider + buffer U2B
    s.wire(rref1["2"], (36, 127))
    s.wire((36, 127), rref2["1"])
    s.wire((36, 127), (50, 127))
    s.wire((50, 127), cref["1"])
    s.wire_ortho((50, 127), u2["5"], horiz_first=True)
    s.label("VREF_RAW", (52, 127))

    s.wire(u2["7"], (124, u2["7"][1]))
    s.wire((124, u2["7"][1]), (124, 96))
    s.wire((124, 96), (86, 96))
    s.wire_ortho((86, 96), u2["6"], horiz_first=False)
    s.wire((86, 96), (86, u2["3"][1]))
    s.wire((86, u2["3"][1]), u2["3"])
    s.wire_ortho((124, 96), tp7["1"], horiz_first=True)
    s.wire_ortho((124, 96), ads["8"], horiz_first=False)
    s.label("VREF_BIAS", (126, 96))

    # BPW34 -> TIA_SUM & feedback networks
    s.wire(pd["2"], (66, u2["2"][1]))
    s.wire((66, u2["2"][1]), u2["2"])
    s.wire((84, u2["2"][1]), (84, 28))
    s.wire((84, 58), rfa["1"])
    s.wire((84, 48), cfa["1"])
    s.wire((84, 38), rfb["1"])
    s.wire((84, 28), cfb["1"])
    s.label("TIA_SUM", (68, u2["2"][1]))

    # Range A right -> JP_GAIN Pin 1; Range B right -> JP_GAIN Pin 3
    s.wire(rfa["2"], (118, 58))
    s.wire(cfa["2"], (118, 48))
    s.wire((118, 58), (118, 48))
    s.wire_ortho((118, 48), jpg["1"], horiz_first=False)

    s.wire(rfb["2"], (118, 38))
    s.wire(cfb["2"], (118, 28))
    s.wire((118, 38), (118, 28))
    s.wire_ortho((118, 28), (122, 50.54), horiz_first=True)
    s.wire((122, 50.54), jpg["3"])

    # JP_GAIN Pin 2 -> U2A OUTA -> R_OUT1 -> ADS1115 A0
    s.wire(jpg["2"], (120, 48))
    s.wire(u2["1"], (140, u2["1"][1]))
    s.wire((140, u2["1"][1]), (140, 44))
    s.wire((140, 44), (120, 44))
    s.wire((120, 44), (120, 48))
    s.wire((140, u2["1"][1]), rout["1"])
    s.wire((138, u2["1"][1]), tp8["1"])
    s.label("TIA_OUT", (130, u2["1"][1]))

    s.wire(rout["2"], (168, rout["2"][1]))
    s.wire((168, rout["2"][1]), cout["1"])
    s.wire_ortho((168, rout["2"][1]), ads["7"], horiz_first=True)
    s.label("TIA_OUT_FILT", (170, rout["2"][1]))

    # NTC -> ADS1115 A3
    s.wire(rntc["2"], (168, 135))
    s.wire((168, 135), th1["1"])
    s.wire((168, 135), (182, 135))
    s.wire((182, 135), cntc["1"])
    s.wire_ortho((182, 135), ads["10"], horiz_first=True)
    s.label("NTC_TEMP", (185, 135))

    # ADS1115 I2C, ALRT, ADDR, A2 (LED_ISENSE), GND
    s.wire(ads["2"], (204, ads["2"][1]))
    s.wire((204, ads["2"][1]), g5["1"])
    s.wire(cads["2"], g5["1"])
    s.wire_ortho(ads["5"], g5["1"], horiz_first=True)

    for pnum, hname, shp in [("3", "I2C_SCL", "bidirectional"), ("4", "I2C_SDA", "bidirectional"), ("6", "ADS_RDY", "output"), ("9", "LED_ISENSE", "input")]:
        ep = (195, ads[pnum][1])
        s.wire(ads[pnum], ep)
        s.hlabel(hname, shp, ep, rot=180)

    # Grounds
    s.wire(rref2["2"], (36, 154))
    s.wire_ortho(cref["2"], (36, 154), horiz_first=False)
    s.wire(pd["1"], g2["1"])
    s.wire(u2["4"], g3["1"])
    s.wire_ortho(cu2a["2"], g3["1"], horiz_first=False)
    s.wire_ortho(cu2b["2"], g3["1"], horiz_first=False)
    s.wire_ortho(cout["2"], g3["1"], horiz_first=False)
    s.wire(th1["2"], g4["1"])
    s.wire_ortho(cntc["2"], g4["1"], horiz_first=False)
    s.wire((20, 154), (36, 154))
    s.hlabel("GND", "passive", (20, 154), rot=180)

    # Expose TIA_OUT_FILT, VREF_BIAS, NTC_TEMP for Optical Head harness mapping
    s.wire((168, rout["2"][1]), (168, 76))
    s.hlabel("TIA_OUT_FILT", "output", (168, 76))
    s.wire((124, 96), (124, 114))
    s.hlabel("VREF_BIAS", "output", (124, 114))
    s.wire((182, 135), (182, 120))
    s.hlabel("NTC_TEMP", "output", (182, 120))
    return s


def build_led_drivers_sheet():
    s = SheetBuilder("nir_led_drivers.kicad_sch", "Sheet 5: 5x Switched LED Drivers + Shared 10R Sense", SUB_UUIDS["nir_led_drivers.kicad_sch"])
    s.text("SHEET 5: FIVE LOW-SIDE MOSFET LED DRIVERS + SHARED 10.0 OHM 1% 0.5W CURRENT SENSE\n"
           "+5V_USB (~4.70V) -> R_LEDx -> Optical Head LEDx -> AO3400A Drain -> Source Bus -> R_SENSE (10R) -> GND.\n"
           "R_SENSE feeds LED_ISENSE (filtered 1k/100n) to ADS1115 AIN2 (3.125 uA/LSB @ PGA +-1.024V).\n"
           "CH1:740nm(130R,21mA) | CH2:850nm(56R,51mA) | CH3:890nm(56R,50mA) | CH4:940nm(56R,51mA) | CH5:White(75R,20mA)",
           14, 14, 1.3)

    channels = [
        (1, "LED_740_CTRL", "130R_1%_1/4W", "MTE1074N1-R_740nm", "Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal", "LED_THT:LED_D5.0mm"),
        (2, "LED_850_CTRL", "56R_1%_1/2W",  "TSHG6400_850nm",    "Resistor_THT:R_Axial_DIN0309_L9.0mm_D3.2mm_P12.70mm_Horizontal", "LED_THT:LED_D5.0mm"),
        (3, "LED_890_CTRL", "56R_1%_1/2W",  "TSHF5410_890nm",    "Resistor_THT:R_Axial_DIN0309_L9.0mm_D3.2mm_P12.70mm_Horizontal", "LED_THT:LED_D5.0mm"),
        (4, "LED_940_CTRL", "56R_1%_1/2W",  "TSAL6200_940nm",    "Resistor_THT:R_Axial_DIN0309_L9.0mm_D3.2mm_P12.70mm_Horizontal", "LED_THT:LED_D5.0mm"),
        (5, "LED_WHT_CTRL", "75R_1%_1/4W",  "158563450_White",   "Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal", "SoilSense_Local:LED_5630_Wuerth_158563450"),
    ]

    p5 = s.add_sym("power:+5V_USB", "#PWR40", "+5V_USB", 28, 36)
    cl1 = s.add_sym("Device:C_V", "C_LED1", "10uF_X5R", 22, 54, footprint="Capacitor_THT:CP_Radial_D5.0mm_P2.00mm")
    cl2 = s.add_sym("Device:C_V", "C_LED2", "100nF_X7R", 34, 54, footprint="Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P2.50mm")
    g0 = s.add_sym("power:GND", "#PWR41", "GND", 22, 66)

    s.wire((28, 36), (28, 42))
    s.wire((14, 42), (34, 42))
    s.hlabel("+5V_USB", "input", (14, 42), rot=180)
    s.wire((22, 42), cl1["1"])
    s.wire((34, 42), cl2["1"])
    s.wire(cl1["2"], g0["1"])
    s.wire_ortho(cl2["2"], g0["1"], horiz_first=False)
    s.wire((14, 66), (22, 66))
    s.hlabel("GND", "passive", (14, 66), rot=180)

    # Shared LED_SRC_BUS at y = 136 -> R_SENSE (10R 1% 0.5W) -> GND
    rsense = s.add_sym("Device:R_V", "R_SENSE", "10R_1%_0.5W", 256, 146, footprint="Resistor_THT:R_Axial_DIN0309_L9.0mm_D3.2mm_P12.70mm_Horizontal")
    ris_f = s.add_sym("Device:R_H", "R_ISENSE_F", "1.0k_1%", 270, 136, footprint="Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal")
    cis_f = s.add_sym("Device:C_V", "C_ISENSE_F", "100nF_X7R", 280, 146, footprint="Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P2.50mm")
    gs = s.add_sym("power:GND", "#PWR43", "GND", 256, 158)
    tp_is = s.add_sym("Connector:TestPoint", "TP9", "TP_ISENSE", 270, 130, footprint="TestPoint:TestPoint_Pad_D1.5mm")

    s.wire((256, 136), rsense["1"])
    s.wire(rsense["2"], gs["1"])
    s.wire((256, 136), ris_f["1"])
    s.wire(ris_f["2"], (280, 136))
    s.wire((280, 136), cis_f["1"])
    s.wire_ortho(cis_f["2"], gs["1"], horiz_first=False)
    s.wire_ortho(tp_is["1"], (264.92, 136), horiz_first=False)
    s.wire((280, 136), (288, 136))
    s.hlabel("LED_ISENSE", "output", (288, 136))

    for idx, ctrl_net, rval, ledval, rfp, lfp in channels:
        cx = 60 + (idx - 1) * 44
        rled = s.add_sym("Device:R_V", f"R_LED{idx}", rval, cx, 54, footprint=rfp)
        dled = s.add_sym("Device:LED_V", f"D_LED{idx}", ledval, cx, 80, footprint=lfp)
        q = s.add_sym("Transistor_FET:AO3400A", f"Q{idx}", "AO3400A", cx, 112, footprint="Package_TO_SOT_SMD:SOT-23")
        rg = s.add_sym("Device:R_H", f"R_G{idx}", "100R", cx - 14, 112, footprint="Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal")
        rpd = s.add_sym("Device:R_V", f"R_PD{idx}", "100k", cx - 8, 126, footprint="Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal")
        tp = s.add_sym("Connector:TestPoint", f"TP{9 + idx}", f"TP_LED{idx}_D", cx + 8, 96, footprint="TestPoint:TestPoint_Pad_D1.5mm")
        gq = s.add_sym("power:GND", f"#PWR42_{idx}", "GND", cx - 8, 142)

        s.wire((34, 42), (cx, 42))
        s.wire((cx, 42), rled["1"])

        # R_LED -> LEDx_A port + D_LEDx Anode
        s.wire(rled["2"], dled["1"])
        s.wire((cx, 66), (cx + 12, 66))
        s.hlabel(f"LED{idx}_A", "output", (cx + 12, 66))

        # D_LEDx Cathode -> Qx Drain + LEDx_K port + TP
        s.wire(dled["2"], q["3"])
        s.wire((cx, 94), (cx + 12, 94))
        s.hlabel(f"LED{idx}_K", "bidirectional", (cx + 12, 94))
        s.wire_ortho((cx, 99.56), tp["1"], horiz_first=True)

        # Gate + pulldown
        s.wire(q["1"], rg["2"])
        s.wire((cx - 8, 112), rpd["1"])
        s.wire(rg["1"], (cx - 22, 112))
        s.hlabel(ctrl_net, "input", (cx - 22, 112), rot=180)
        s.wire(rpd["2"], gq["1"])

        # Source -> shared LED_SRC_BUS -> R_SENSE
        s.wire_ortho(q["2"], (256, 136), horiz_first=False)

    s.label("LED_SRC_BUS", (245, 136))
    return s


def build_connectors_sheet():
    s = SheetBuilder("connectors_tp.kicad_sch", "Sheet 6: Mainboard <-> Optical Head Harnesses & M3 Mounts", SUB_UUIDS["connectors_tp.kicad_sch"])
    s.text("SHEET 6: OPTICAL HEAD INTERCONNECT HARNESSES (J_HEAD & J_LEDS) + M3 MOUNTING HOLES\n"
           "Fixes Audit D2: Every pin maps cleanly via hierarchical labels to Sheets 1-5 (zero floating nets!).\n"
           "J_HEAD carries analog/I2C/power between Mainboard and Optical Head; J_LEDS carries 5 switched LED pairs.", 18, 20)

    jh = s.add_sym("Connector:Conn_Head_2x05", "J_HEAD", "OptHead_Signals_2x5", 95, 76, footprint="Connector_PinHeader_2.54mm:PinHeader_2x05_P2.54mm_Vertical")
    jl = s.add_sym("Connector:Conn_LEDs_2x05", "J_LEDS", "OptHead_LEDs_2x5", 185, 76, footprint="Connector_PinHeader_2.54mm:PinHeader_2x05_P2.54mm_Vertical")

    head_nets = [
        ("1", "+3V3_ANA", "input"), ("2", "+3V3_DIG", "input"), ("3", "GND", "passive"),
        ("4", "I2C_SDA", "bidirectional"), ("5", "I2C_SCL", "bidirectional"), ("6", "AS7341_INT", "output"),
        ("7", "TIA_OUT_FILT", "output"), ("8", "VREF_BIAS", "output"), ("9", "NTC_TEMP", "output"), ("10", "GND", "passive"),
    ]
    g_h = s.add_sym("power:GND", "#PWR50", "GND", 62, 108)
    for pnum, hname, shp in head_nets:
        pt = jh[pnum]
        ep = (pt[0] - 25.4, pt[1])
        s.wire(pt, ep)
        if hname == "GND":
            s.wire_ortho(ep, g_h["1"], horiz_first=False)
        else:
            s.hlabel(hname, shp, ep, rot=180)
    s.wire((48, 108), g_h["1"])
    s.hlabel("GND", "passive", (48, 108), rot=180)

    for idx in range(1, 6):
        pa = jl[str(2 * idx - 1)]
        pk = jl[str(2 * idx)]
        epa = (pa[0] - 25.4, pa[1])
        epk = (pk[0] - 25.4, pk[1])
        s.wire(pa, epa)
        s.hlabel(f"LED{idx}_A", "input", epa, rot=180)
        s.wire(pk, epk)
        s.hlabel(f"LED{idx}_K", "bidirectional", epk, rot=180)

    for i, (hx, hy) in enumerate([(75, 130), (105, 130), (135, 130), (165, 130)], start=1):
        s.add_sym("Mechanical:MountingHole", f"H{i}", "M3_Mount", hx, hy, footprint="MountingHole:MountingHole_3.2mm_M3")

    return s


def build_root_sheet():
    s = SheetBuilder(f"{PROJ_NAME}.kicad_sch", "Top-Level Hierarchical Schematic (Rev 2.0 DIY)", is_root=True)
    s.text("SOILSENSE NIR (REV 2.0 DIY) — HANDHELD MULTISPECTRAL SOIL + LEAF REFLECTANCE INSTRUMENT\n"
           "30-Pin DOIT ESP32 DevKit V1 (USB Power Bank ONLY) + ADS1115 (16-Bit Diff) + BPW34/MCP6002 Dual-Range TIA + AS7341\n"
           "4 NIR Bands (740/850/890/940 nm) + 45-deg High-CRI White + 10R Shared Sense + NTC Temp | 2-Board Split (Mainboard + Optical Head)", 14, 14, 1.35)

    p_pwr = s.add_subsheet("Power_USB_LDO", "power.kicad_sch", SUB_UUIDS["power.kicad_sch"], 2, 22, 34, 48, 32, [
        ("+5V_USB", "input", "right", 8),
        ("+3V3_ANA", "output", "right", 16),
        ("GND", "passive", "right", 24),
    ])
    p_esp = s.add_subsheet("ESP32_DevKitV1_UI", "esp32_controller.kicad_sch", SUB_UUIDS["esp32_controller.kicad_sch"], 3, 102, 34, 62, 74, [
        ("+5V_USB", "output", "left", 8),
        ("GND", "passive", "left", 16),
        ("+3V3_DIG", "output", "right", 8),
        ("I2C_SDA", "bidirectional", "right", 15),
        ("I2C_SCL", "bidirectional", "right", 22),
        ("AS7341_INT", "input", "right", 29),
        ("ADS_RDY", "input", "right", 36),
        ("LED_740_CTRL", "output", "right", 43),
        ("LED_850_CTRL", "output", "right", 49),
        ("LED_890_CTRL", "output", "right", 55),
        ("LED_940_CTRL", "output", "right", 61),
        ("LED_WHT_CTRL", "output", "right", 67),
    ])
    p_as = s.add_subsheet("AS7341_Sensor", "as7341_sensor.kicad_sch", SUB_UUIDS["as7341_sensor.kicad_sch"], 4, 206, 34, 56, 36, [
        ("+3V3_DIG", "input", "left", 8),
        ("I2C_SDA", "bidirectional", "left", 15),
        ("I2C_SCL", "bidirectional", "left", 22),
        ("AS7341_INT", "output", "left", 29),
        ("GND", "passive", "right", 18),
    ])
    p_afe = s.add_subsheet("BPW34_TIA_ADS1115", "bpw34_tia_adc.kicad_sch", SUB_UUIDS["bpw34_tia_adc.kicad_sch"], 5, 22, 82, 52, 54, [
        ("+3V3_ANA", "input", "right", 8),
        ("I2C_SDA", "bidirectional", "right", 14),
        ("I2C_SCL", "bidirectional", "right", 20),
        ("ADS_RDY", "output", "right", 26),
        ("LED_ISENSE", "input", "right", 32),
        ("TIA_OUT_FILT", "output", "right", 38),
        ("VREF_BIAS", "output", "right", 44),
        ("NTC_TEMP", "output", "right", 49),
        ("GND", "passive", "left", 26),
    ])
    p_led = s.add_subsheet("LED_Drivers_Sense", "nir_led_drivers.kicad_sch", SUB_UUIDS["nir_led_drivers.kicad_sch"], 6, 206, 78, 56, 108, [
        ("+5V_USB", "input", "left", 6),
        ("LED_740_CTRL", "input", "left", 14),
        ("LED_850_CTRL", "input", "left", 20),
        ("LED_890_CTRL", "input", "left", 26),
        ("LED_940_CTRL", "input", "left", 32),
        ("LED_WHT_CTRL", "input", "left", 38),
        ("LED_ISENSE", "output", "left", 46),
        ("LED1_A", "output", "left", 54), ("LED1_K", "bidirectional", "left", 59),
        ("LED2_A", "output", "left", 64), ("LED2_K", "bidirectional", "left", 69),
        ("LED3_A", "output", "left", 74), ("LED3_K", "bidirectional", "left", 79),
        ("LED4_A", "output", "left", 84), ("LED4_K", "bidirectional", "left", 89),
        ("LED5_A", "output", "left", 94), ("LED5_K", "bidirectional", "left", 99),
        ("GND", "passive", "left", 104),
    ])
    p_con = s.add_subsheet("Harnesses_Mechanical", "connectors_tp.kicad_sch", SUB_UUIDS["connectors_tp.kicad_sch"], 7, 102, 120, 62, 74, [
        ("+3V3_ANA", "input", "left", 8),
        ("+3V3_DIG", "input", "left", 14),
        ("I2C_SDA", "bidirectional", "left", 20),
        ("I2C_SCL", "bidirectional", "left", 26),
        ("AS7341_INT", "output", "left", 32),
        ("TIA_OUT_FILT", "output", "left", 38),
        ("VREF_BIAS", "output", "left", 44),
        ("NTC_TEMP", "output", "left", 50),
        ("GND", "passive", "left", 58),
        ("LED1_A", "input", "right", 10), ("LED1_K", "bidirectional", "right", 16),
        ("LED2_A", "input", "right", 22), ("LED2_K", "bidirectional", "right", 28),
        ("LED3_A", "input", "right", 34), ("LED3_K", "bidirectional", "right", 40),
        ("LED4_A", "input", "right", 46), ("LED4_K", "bidirectional", "right", 52),
        ("LED5_A", "input", "right", 58), ("LED5_K", "bidirectional", "right", 64),
    ])

    def stub(pt, net, dx):
        ep = (round(pt[0] + dx, 2), pt[1])
        s.wire(pt, ep)
        s.label(net, ep if dx > 0 else pt)

    # Direct bus wires + labeled stubs (KiCad connects identical net labels cleanly on root)
    s.wire(p_pwr["+5V_USB"], p_esp["+5V_USB"])
    s.label("+5V_USB", (82, p_pwr["+5V_USB"][1]))
    stub(p_pwr["+3V3_ANA"], "+3V3_ANA", 12)
    stub(p_pwr["GND"], "GND", 12)
    stub(p_esp["GND"], "GND", -12)

    for net in ["+3V3_DIG", "I2C_SDA", "I2C_SCL", "AS7341_INT"]:
        s.wire(p_esp[net], p_as[net])
        s.label(net, (180, p_esp[net][1]))
    stub(p_as["GND"], "GND", 10)

    for net in ["ADS_RDY", "LED_740_CTRL", "LED_850_CTRL", "LED_890_CTRL", "LED_940_CTRL", "LED_WHT_CTRL"]:
        stub(p_esp[net], net, 14)

    for net in ["+3V3_ANA", "I2C_SDA", "I2C_SCL", "ADS_RDY", "LED_ISENSE", "TIA_OUT_FILT", "VREF_BIAS", "NTC_TEMP"]:
        stub(p_afe[net], net, 12)
    stub(p_afe["GND"], "GND", -10)

    for net in ["+5V_USB", "LED_740_CTRL", "LED_850_CTRL", "LED_890_CTRL", "LED_940_CTRL", "LED_WHT_CTRL", "LED_ISENSE", "GND"]:
        stub(p_led[net], net, -14)

    for net in ["+3V3_ANA", "+3V3_DIG", "I2C_SDA", "I2C_SCL", "AS7341_INT", "TIA_OUT_FILT", "VREF_BIAS", "NTC_TEMP", "GND"]:
        stub(p_con[net], net, -12)

    for idx in range(1, 6):
        for suffix in ["A", "K"]:
            net = f"LED{idx}_{suffix}"
            stub(p_con[net], net, 14)
            stub(p_led[net], net, -14)

    return s


def write_kicad_pro():
    pro = {
        "board": {"design_settings": {"defaults": {"board_outline_line_width": 0.1}, "rules": {"min_track_width": 0.2, "min_via_diameter": 0.6, "min_via_annular_width": 0.15}}},
        "boards": [], "cvpcb": {"equivalence_files": []},
        "libraries": {"pinned_footprint_libs": ["SoilSense_Local"], "pinned_symbol_libs": []},
        "meta": {"filename": f"{PROJ_NAME}.kicad_pro", "version": 1},
        "net_settings": {
            "classes": [
                {"name": "Default", "clearance": 0.2, "track_width": 0.25, "via_diameter": 0.6, "via_drill": 0.3},
                {"name": "Power", "clearance": 0.25, "track_width": 0.6, "via_diameter": 0.8, "via_drill": 0.4},
                {"name": "Analog", "clearance": 0.3, "track_width": 0.3, "via_diameter": 0.6, "via_drill": 0.3},
            ],
            "meta": {"version": 3},
            "netclass_assignments": {
                "+5V_USB": "Power", "+3V3_DIG": "Power", "+3V3_ANA": "Analog", "GND": "Power",
                "LED_SRC_BUS": "Power", "TIA_SUM": "Analog", "VREF_BIAS": "Analog", "TIA_OUT": "Analog", "TIA_OUT_FILT": "Analog"
            },
        },
        "pcbnew": {"last_paths": {"gencad": "", "idf": "", "netlist": "", "specctra_dsn": "", "step": "", "vrml": ""}},
        "schematic": {"legacy_lib_dir": "", "legacy_lib_list": [], "meta": {"version": 1}, "ngspice": {"fix_include_paths": True, "fix_passive_vals": False, "meta": {"version": 0}}},
        "sheets": [[ROOT_UUID, ""]] + [[u, f] for f, u in SUB_UUIDS.items()],
        "text_variables": {},
    }
    (ROOT / f"{PROJ_NAME}.kicad_pro").write_text(json.dumps(pro, indent=2), encoding="utf-8")


def main():
    build_library()
    write_kicad_pro()
    sheets = [
        build_root_sheet(),
        build_power_sheet(),
        build_esp32_sheet(),
        build_as7341_sheet(),
        build_afe_adc_sheet(),
        build_led_drivers_sheet(),
        build_connectors_sheet(),
    ]
    for sh in sheets:
        p = ROOT / sh.filename
        p.write_text(sh.render(), encoding="utf-8")
        print(f"Generated {p.name}: {len(sh.symbols)} symbols, {len(sh.wires)} wires")


if __name__ == "__main__":
    main()
