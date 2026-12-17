#!/usr/bin/env python3
"""
SoilSense Hardware — Native KiCad 8 Project & Hierarchical Schematic Generator
Generates genuine, editable KiCad 8 S-expression files (.kicad_pro, .kicad_sch)
with mathematically exact pin-to-wire snapping, verified footprints, and
hierarchical sheet port matching.
"""

import json
import math
import os
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROJ_NAME = "SoilSense_Hardware"
UUID_NS = uuid.UUID("64129b81-0c28-4bfc-aa4d-24415dc22c6d")


def uid(tag: str) -> str:
    return str(uuid.uuid5(UUID_NS, tag))


def fmt(v: float) -> str:
    return f"{v:.2f}".rstrip("0").rstrip(".") if "." in f"{v:.2f}" else f"{v:.2f}"


# ---------------------------------------------------------------------------
# Library Symbol Definitions (Embedded in each .kicad_sch)
# Coordinates in KiCad schematic mm (1.27 mm = 50 mil grid, 2.54 mm = 100 mil)
# ---------------------------------------------------------------------------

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


def sym_header(name, ref_prefix="U", is_power=False, in_bom=True, on_board=True):
    pwr = "    (power)\n" if is_power else ""
    bom = "yes" if in_bom else "no"
    brd = "yes" if on_board else "no"
    return (
        f'  (symbol "{name}"\n'
        f'{pwr}'
        f'    (pin_names (offset 1.016))\n'
        f'    (exclude_from_sim no)\n'
        f'    (in_bom {bom})\n'
        f'    (on_board {brd})\n'
        f'    (property "Reference" "{ref_prefix}" (at 0 2.54 0) (effects (font (size 1.27 1.27))))\n'
        f'    (property "Value" "{name}" (at 0 -2.54 0) (effects (font (size 1.27 1.27))))\n'
        f'    (property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))\n'
        f'    (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))\n'
    )


# Pin offset catalog: lib_id -> {pin_num: (dx, dy)} in KiCad symbol coords (Y-up in lib, Y-down on sheet!)
# NOTE: In KiCad .kicad_sch, symbol library coordinates have +Y UP, while sheet coordinates have +Y DOWN!
# So a pin at lib (px, py) placed on a sheet at (sx, sy) with rot=0 sits at sheet (sx + px, sy - py).
# For rot=90 (CCW in sheet? In KiCad: x' = x*cos(a) + y*sin(a), y' = -x*sin(a) + y*cos(a) on lib coords -> sheet (sx + x', sy - y')).
# To keep 100% certainty, we place ALL symbols at rot=0 and design horizontal/vertical symbols directly!

LIB_DEFS = {}
LIB_PINS = {}


def register_symbol(lib_id, body_str, pins_dict, ref_prefix="U", is_power=False, in_bom=True, on_board=True):
    s = sym_header(lib_id, ref_prefix, is_power, in_bom, on_board)
    s += f'    (symbol "{lib_id}_0_1"\n' + body_str + '    )\n'
    s += f'    (symbol "{lib_id}_1_1"\n'
    for pnum, (ptype, px, py, prot, plen, pname) in pins_dict.items():
        s += make_pin(ptype, px, py, prot, plen, pname, pnum)
    s += '    )\n  )\n'
    LIB_DEFS[lib_id] = s
    LIB_PINS[lib_id] = {pnum: (px, py) for pnum, (_, px, py, _, _, _) in pins_dict.items()}


def build_library():
    # Power symbols
    for pwr_name in ["+5V_IN", "+5V_PROT", "+3V3_DIG", "+3V3_ANA"]:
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

    # Resistor Horizontal (Pin 1 Left -5.08, Pin 2 Right +5.08)
    register_symbol(
        "Device:R_H", make_rect(-2.54, 1.016, 2.54, -1.016),
        {"1": ("passive", -5.08, 0, 0, 2.54, "~"), "2": ("passive", 5.08, 0, 180, 2.54, "~")},
        ref_prefix="R"
    )
    # Resistor Vertical (Pin 1 Top +5.08, Pin 2 Bottom -5.08)
    register_symbol(
        "Device:R_V", make_rect(-1.016, 2.54, 1.016, -2.54),
        {"1": ("passive", 0, 5.08, 270, 2.54, "~"), "2": ("passive", 0, -5.08, 90, 2.54, "~")},
        ref_prefix="R"
    )
    # Capacitor Vertical (Pin 1 Top +3.81, Pin 2 Bottom -3.81)
    c_body = make_poly([(-2.032, 0.762), (2.032, 0.762)], width=0.508) + make_poly([(-2.032, -0.762), (2.032, -0.762)], width=0.508)
    register_symbol(
        "Device:C_V", c_body,
        {"1": ("passive", 0, 3.81, 270, 3.048, "~"), "2": ("passive", 0, -3.81, 90, 3.048, "~")},
        ref_prefix="C"
    )
    # Capacitor Horizontal (Pin 1 Left -3.81, Pin 2 Right +3.81)
    ch_body = make_poly([(-0.762, 2.032), (-0.762, -2.032)], width=0.508) + make_poly([(0.762, 2.032), (0.762, -2.032)], width=0.508)
    register_symbol(
        "Device:C_H", ch_body,
        {"1": ("passive", -3.81, 0, 0, 3.048, "~"), "2": ("passive", 3.81, 0, 180, 3.048, "~")},
        ref_prefix="C"
    )
    # Fuse PTC Horizontal (Pin 1 Left -5.08, Pin 2 Right +5.08)
    f_body = make_rect(-2.54, 1.016, 2.54, -1.016) + make_poly([(-2.54, 0), (2.54, 0)])
    register_symbol(
        "Device:Polyfuse", f_body,
        {"1": ("passive", -5.08, 0, 0, 2.54, "~"), "2": ("passive", 5.08, 0, 180, 2.54, "~")},
        ref_prefix="F"
    )
    # Schottky Diode Horizontal (Pin 2 Anode Left -3.81, Pin 1 Cathode Right +3.81)
    d_body = make_poly([(-1.27, 1.27), (-1.27, -1.27), (1.27, 0), (-1.27, 1.27)], fill="outline") + make_poly([(1.27, 1.27), (1.27, -1.27)])
    register_symbol(
        "Device:D_Schottky", d_body,
        {"2": ("passive", -3.81, 0, 0, 2.54, "A"), "1": ("passive", 3.81, 0, 180, 2.54, "K")},
        ref_prefix="D"
    )
    # LED Vertical (Pin 1 Anode Top +3.81, Pin 2 Cathode Bottom -3.81)
    led_body = make_poly([(-1.27, 1.27), (1.27, 1.27), (0, -1.27), (-1.27, 1.27)], fill="outline") + make_poly([(-1.27, -1.27), (1.27, -1.27)])
    register_symbol(
        "Device:LED_V", led_body,
        {"1": ("passive", 0, 3.81, 270, 2.54, "A"), "2": ("passive", 0, -3.81, 90, 2.54, "K")},
        ref_prefix="D"
    )
    # Photodiode BPW34 Vertical (Pin 2 Cathode Top +3.81, Pin 1 Anode Bottom -3.81)
    pd_body = make_poly([(-1.27, -1.27), (1.27, -1.27), (0, 1.27), (-1.27, -1.27)], fill="outline") + make_poly([(-1.27, 1.27), (1.27, 1.27)])
    register_symbol(
        "Device:BPW34", pd_body,
        {"2": ("passive", 0, 3.81, 270, 2.54, "K"), "1": ("passive", 0, -3.81, 90, 2.54, "A")},
        ref_prefix="D"
    )
    # AO3400A N-MOSFET (SOT-23: 1=Gate Left, 2=Source Bottom, 3=Drain Top)
    mos_body = (
        make_rect(-2.54, 2.54, 2.54, -2.54)
        + make_poly([(-1.27, 1.524), (-1.27, -1.524)], width=0.4)
        + make_poly([(-0.508, 1.524), (-0.508, -1.524)], width=0.254)
        + make_poly([(-0.508, 1.27), (0, 1.27), (0, 2.54)])
        + make_poly([(-0.508, -1.27), (0, -1.27), (0, -2.54)])
    )
    register_symbol(
        "Transistor_FET:AO3400A", mos_body,
        {
            "1": ("input", -5.08, 0, 0, 2.54, "G"),
            "3": ("passive", 0, 5.08, 270, 2.54, "D"),
            "2": ("passive", 0, -5.08, 90, 2.54, "S"),
        },
        ref_prefix="Q"
    )
    # MCP1700-3302E/TO (TO-92: 1=GND Bottom, 2=VIN Left, 3=VOUT Right)
    ldo_body = make_rect(-5.08, 3.81, 5.08, -3.81)
    register_symbol(
        "Regulator_Linear:MCP1700-3302E_TO92", ldo_body,
        {
            "2": ("power_in", -7.62, 1.27, 0, 2.54, "VI"),
            "3": ("power_out", 7.62, 1.27, 180, 2.54, "VO"),
            "1": ("power_in", 0, -6.35, 90, 2.54, "GND"),
        },
        ref_prefix="U"
    )
    # MCP6002 Dual Op-Amp (Single 8-pin block for clean schematic clarity)
    # Pins: 1=OUTA, 2=INA-, 3=INA+, 4=VSS, 5=INB+, 6=INB-, 7=OUTB, 8=VDD
    op_body = make_rect(-7.62, 10.16, 7.62, -10.16)
    register_symbol(
        "Amplifier_Operational:MCP6002_PDIP8", op_body,
        {
            "2": ("input", -10.16, 5.08, 0, 2.54, "INA-"),
            "3": ("input", -10.16, 2.54, 0, 2.54, "INA+"),
            "1": ("output", 10.16, 5.08, 180, 2.54, "OUTA"),
            "5": ("input", -10.16, -2.54, 0, 2.54, "INB+"),
            "6": ("input", -10.16, -5.08, 0, 2.54, "INB-"),
            "7": ("output", 10.16, -2.54, 180, 2.54, "OUTB"),
            "8": ("power_in", 0, 12.70, 270, 2.54, "VDD"),
            "4": ("power_in", 0, -12.70, 90, 2.54, "VSS"),
        },
        ref_prefix="U"
    )
    # Test Point (1-pin)
    tp_body = make_rect(-1.016, 1.016, 1.016, -1.016)
    register_symbol(
        "Connector:TestPoint", tp_body,
        {"1": ("passive", 0, -3.556, 90, 2.54, "1")},
        ref_prefix="TP"
    )
    # Mounting Hole (no electrical pins)
    mh_body = make_rect(-1.27, 1.27, 1.27, -1.27)
    register_symbol(
        "Mechanical:MountingHole", mh_body, {},
        ref_prefix="H", in_bom=False, on_board=True
    )

    # Generic Connectors
    def make_conn(lib_id, n_pins, side="right", names=None):
        h = (n_pins * 2.54) / 2.0 + 1.27
        body = make_rect(-3.81, h, 3.81, -h)
        pins = {}
        top_y = ((n_pins - 1) / 2.0) * 2.54
        for i in range(n_pins):
            y = round(top_y - i * 2.54, 2)
            pname = names[i] if names else f"Pin_{i+1}"
            if side == "right":
                pins[str(i + 1)] = ("passive", 6.35, y, 180, 2.54, pname)
            else:
                pins[str(i + 1)] = ("passive", -6.35, y, 0, 2.54, pname)
        register_symbol(lib_id, body, pins, ref_prefix="J")

    make_conn("Connector:Conn_01x02", 2, "right", ["+5V_IN", "GND"])
    make_conn("Connector:Conn_AS7341_1x06", 6, "left", ["VIN", "GND", "SCL", "SDA", "INT", "GPIO"])
    make_conn(
        "Connector:Conn_OptHead_1x10", 10, "left",
        ["LED1_A", "LED1_K", "LED2_A", "LED2_K", "LED3_A", "LED3_K", "LED4_A", "LED4_K", "LED5_A", "LED5_K"]
    )
    make_conn(
        "Connector:ESP32_DevKitC_J2", 19, "right",
        ["3V3", "EN", "VP_36", "VN_39", "IO34", "IO35", "IO32", "IO33", "IO25", "IO26",
         "IO27", "IO14", "IO12", "GND", "IO13", "IO9_FL", "IO10_FL", "IO11_FL", "5V"]
    )
    make_conn(
        "Connector:ESP32_DevKitC_J3", 19, "left",
        ["GND", "IO23", "IO22_SCL", "TX_IO1", "RX_IO3", "IO21_SDA", "GND", "IO19", "IO18", "IO5",
         "IO17", "IO16", "IO4", "IO0", "IO2", "IO15", "IO8_FL", "IO7_FL", "IO6_FL"]
    )


class SheetBuilder:
    def __init__(self, filename, title, sheet_uuid=None):
        self.filename = filename
        self.title = title
        self.uuid = sheet_uuid or uid(f"sheet:{filename}")
        self.used_libs = set()
        self.symbols = []
        self.wires = []
        self.labels = []
        self.hlabels = []
        self.no_connects = []
        self.texts = []
        self.subsheets = []
        self._seq = 0

    def _next_id(self, prefix):
        self._seq += 1
        return uid(f"{self.filename}:{prefix}:{self._seq}")

    def add_sym(self, lib_id, ref, val, x, y, footprint="", datasheet="", dnp=False):
        self.used_libs.add(lib_id)
        su = self._next_id(f"sym:{ref}")
        dnp_str = "yes" if dnp else "no"
        pins_block = ""
        for pnum in LIB_PINS[lib_id]:
            pins_block += f'    (pin "{pnum}" (uuid "{self._next_id(f"pin:{ref}:{pnum}")}"))\n'
        ref_vis = " hide" if ref.startswith("#") else ""
        val_vis = " hide" if ref.startswith("#FLG") else ""
        sym_s = (
            f'  (symbol (lib_id "{lib_id}") (at {fmt(x)} {fmt(y)} 0) (unit 1)\n'
            f'    (exclude_from_sim no) (in_bom {"no" if ref.startswith("#") or dnp else "yes"}) '
            f'(on_board {"no" if ref.startswith("#") else "yes"}) (dnp {dnp_str})\n'
            f'    (uuid "{su}")\n'
            f'    (property "Reference" "{ref}" (at {fmt(x)} {fmt(y - 3.81)} 0) (effects (font (size 1.27 1.27)){ref_vis}))\n'
            f'    (property "Value" "{val}" (at {fmt(x)} {fmt(y + 3.81)} 0) (effects (font (size 1.27 1.27)){val_vis}))\n'
            f'    (property "Footprint" "{footprint}" (at {fmt(x)} {fmt(y)} 0) (effects (font (size 1.27 1.27)) hide))\n'
            f'    (property "Datasheet" "{datasheet}" (at {fmt(x)} {fmt(y)} 0) (effects (font (size 1.27 1.27)) hide))\n'
            f'{pins_block}'
            f'    (instances (project "{PROJ_NAME}" (path "/{self.uuid}" (reference "{ref}") (unit 1))))\n'
            f'  )\n'
        )
        self.symbols.append(sym_s)
        # Return exact world coordinates of every pin on sheet (Y inverted from lib!)
        return {pnum: (round(x + px, 2), round(y - py, 2)) for pnum, (px, py) in LIB_PINS[lib_id].items()}

    def wire(self, p1, p2):
        if p1 == p2:
            return
        self.wires.append(
            f'  (wire (pts (xy {fmt(p1[0])} {fmt(p1[1])}) (xy {fmt(p2[0])} {fmt(p2[1])}))\n'
            f'    (stroke (width 0) (type default))\n'
            f'    (uuid "{self._next_id("w")}")\n'
            f'  )\n'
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
            f'    (effects (font (size 1.27 1.27)) (justify left bottom))\n'
            f'    (uuid "{self._next_id("lbl")}")\n'
            f'  )\n'
        )

    def hlabel(self, name, shape, p, rot=0):
        self.hlabels.append(
            f'  (hierarchical_label "{name}" (shape {shape}) (at {fmt(p[0])} {fmt(p[1])} {rot}) (fields_autoplaced yes)\n'
            f'    (effects (font (size 1.27 1.27)) (justify left))\n'
            f'    (uuid "{self._next_id("hlbl")}")\n'
            f'  )\n'
        )

    def nc(self, p):
        self.no_connects.append(f'  (no_connect (at {fmt(p[0])} {fmt(p[1])}) (uuid "{self._next_id("nc")}"))\n')

    def text(self, msg, x, y, size=1.524):
        safe = msg.replace('"', '\\"')
        self.texts.append(
            f'  (text "{safe}" (exclude_from_sim no) (at {fmt(x)} {fmt(y)} 0)\n'
            f'    (effects (font (size {fmt(size)} {fmt(size)})) (justify left))\n'
            f'    (uuid "{self._next_id("txt")}")\n'
            f'  )\n'
        )

    def add_subsheet(self, name, filename, x, y, w, h, pins):
        """pins: list of (pin_name, shape, side, offset_y)"""
        su = uid(f"sheet:{filename}")
        pblk = ""
        pin_coords = {}
        for pname, shape, side, oy in pins:
            px = x if side == "left" else x + w
            py = round(y + oy, 2)
            rot = 180 if side == "left" else 0
            pblk += (
                f'    (pin "{pname}" {shape} (at {fmt(px)} {fmt(py)} {rot})\n'
                f'      (effects (font (size 1.27 1.27)) (justify {"left" if side == "left" else "right"}))\n'
                f'      (uuid "{self._next_id(f"sp:{pname}")}")\n'
                f'    )\n'
            )
            pin_coords[pname] = (px, py)
        s = (
            f'  (sheet (at {fmt(x)} {fmt(y)}) (size {fmt(w)} {fmt(h)})\n'
            f'    (fields_autoplaced yes)\n'
            f'    (stroke (width 0.1524) (type solid))\n'
            f'    (fill (color 245 248 255 0.5))\n'
            f'    (uuid "{su}")\n'
            f'    (property "Sheetname" "{name}" (at {fmt(x)} {fmt(y - 1.5)} 0) (effects (font (size 1.524 1.524)) (justify left bottom)))\n'
            f'    (property "Sheetfile" "{filename}" (at {fmt(x)} {fmt(y + h + 1.5)} 0) (effects (font (size 1.27 1.27)) (justify left top)))\n'
            f'{pblk}'
            f'  )\n'
        )
        self.subsheets.append(s)
        return pin_coords

    def render(self):
        libs = "".join(LIB_DEFS[k] for k in sorted(self.used_libs))
        out = (
            f'(kicad_sch\n'
            f'  (version 20231120)\n'
            f'  (generator "soilsense_gen")\n'
            f'  (generator_version "8.0")\n'
            f'  (uuid "{self.uuid}")\n'
            f'  (paper "A4")\n'
            f'  (title_block\n'
            f'    (title "SoilSense Hardware - {self.title}")\n'
            f'    (date "2026-12-17")\n'
            f'    (rev "1.0-Option3")\n'
            f'    (company "SoilSense Open Agricultural Instrumentation")\n'
            f'    (comment 1 "Option 3: 4-Band NIR (740/850/890/940nm) + 45-deg High-CRI White + BPW34/MCP6002 + AS7341")\n'
            f'  )\n'
            f'  (lib_symbols\n{libs}  )\n'
            + "".join(self.texts)
            + "".join(self.wires)
            + "".join(self.no_connects)
            + "".join(self.labels)
            + "".join(self.hlabels)
            + "".join(self.symbols)
            + "".join(self.subsheets)
            + ')\n'
        )
        return out


# ---------------------------------------------------------------------------
# Build All 6 Hierarchical Sub-Sheets + Root Sheet
# ---------------------------------------------------------------------------

def build_power_sheet():
    s = SheetBuilder("power.kicad_sch", "Sheet 1: Power Input, Protection & Dedicated Analog 3.3V LDO")
    s.text("SHEET 1: POWER INPUT, REVERSE-POLARITY PROTECTION & DEDICATED ANALOG 3.3V LDO\n"
           "External Regulated +5V (>=1A) -> F1 (500mA PTC) -> D1 (1N5819 Schottky) -> +5V_PROT (~4.70V)\n"
           "U3 (MCP1700-3302E/TO) generates quiet +3V3_ANA exclusively for BPW34/MCP6002 AFE.\n"
           "CAUTION: MCP1700 TO-92 pinout is 1=GND, 2=VIN, 3=VOUT (non-standard!).", 20, 22, 1.4)

    jp = s.add_sym("Connector:Conn_01x02", "J_PWR", "5V_EXT_IN", 35, 75,
                   footprint="TerminalBlock:TerminalBlock_bornier-2_P5.08mm")
    f1 = s.add_sym("Device:Polyfuse", "F1", "500mA_PTC", 60, 73.73,
                   footprint="Fuse:Fuse_1206_3216Metric")
    d1 = s.add_sym("Device:D_Schottky", "D1", "1N5819", 80, 73.73,
                   footprint="Diode_THT:D_DO-41_SOD81_P10.16mm_Horizontal",
                   datasheet="https://www.vishay.com/en/product/88525/")
    cb = s.add_sym("Device:C_V", "C_BULK", "100uF_16V", 98, 86,
                   footprint="Capacitor_THT:CP_Radial_D6.3mm_P2.50mm")
    cin = s.add_sym("Device:C_V", "C_IN1", "1uF_X7R", 115, 86,
                    footprint="Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P2.50mm")
    u3 = s.add_sym("Regulator_Linear:MCP1700-3302E_TO92", "U3", "MCP1700-3302E/TO", 138, 75,
                   footprint="Package_TO_SOT_THT:TO-92_Inline",
                   datasheet="https://www.microchip.com/en-us/product/mcp1700")
    co1 = s.add_sym("Device:C_V", "C_OUT1", "1uF_X7R", 160, 86,
                    footprint="Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P2.50mm")
    co2 = s.add_sym("Device:C_V", "C_OUT2", "10uF_X5R", 174, 86,
                    footprint="Capacitor_THT:CP_Radial_D5.0mm_P2.00mm")

    # Power flags & rails
    p5in = s.add_sym("power:+5V_IN", "#PWR01", "+5V_IN", 48, 66)
    pf1 = s.add_sym("power:PWR_FLAG", "#FLG01", "PWR_FLAG", 48, 60)
    p5p = s.add_sym("power:+5V_PROT", "#PWR02", "+5V_PROT", 98, 64)
    p3a = s.add_sym("power:+3V3_ANA", "#PWR03", "+3V3_ANA", 160, 64)
    gnd_j = s.add_sym("power:GND", "#PWR04", "GND", 48, 98)
    pf_g = s.add_sym("power:PWR_FLAG", "#FLG02", "PWR_FLAG", 38, 98)
    gnd_c = s.add_sym("power:GND", "#PWR05", "GND", 98, 98)
    gnd_u = s.add_sym("power:GND", "#PWR06", "GND", 138, 98)
    gnd_o = s.add_sym("power:GND", "#PWR07", "GND", 160, 98)

    # Test points
    tp1 = s.add_sym("Connector:TestPoint", "TP1", "TP_5V_IN", 48, 70, footprint="TestPoint:TestPoint_Pad_D1.5mm")
    tp2 = s.add_sym("Connector:TestPoint", "TP2", "TP_5V_PROT", 106, 70, footprint="TestPoint:TestPoint_Pad_D1.5mm")
    tp3 = s.add_sym("Connector:TestPoint", "TP3", "TP_3V3_ANA", 174, 70, footprint="TestPoint:TestPoint_Pad_D1.5mm")
    tp4 = s.add_sym("Connector:TestPoint", "TP4", "TP_GND", 174, 98, footprint="TestPoint:TestPoint_Pad_D1.5mm")

    # Wiring +5V_IN -> F1 -> D1 -> +5V_PROT -> U3 VIN
    s.wire(jp["1"], (48, 73.73))
    s.wire((48, 73.73), f1["1"])
    s.wire((48, 73.73), p5in["1"])
    s.wire(p5in["1"], pf1["1"])
    s.wire((48, 73.73), tp1["1"])

    s.wire(f1["2"], d1["2"])
    s.wire(d1["1"], (98, 73.73))
    s.wire((98, 73.73), p5p["1"])
    s.wire((98, 73.73), cb["1"])
    s.wire((98, 73.73), (106, 73.73))
    s.wire((106, 73.73), tp2["1"])
    s.wire((106, 73.73), (115, 73.73))
    s.wire((115, 73.73), cin["1"])
    s.wire((115, 73.73), u3["2"])

    # U3 VOUT -> +3V3_ANA
    s.wire(u3["3"], (160, 73.73))
    s.wire((160, 73.73), p3a["1"])
    s.wire((160, 73.73), co1["1"])
    s.wire((160, 73.73), (174, 73.73))
    s.wire((174, 73.73), co2["1"])
    s.wire((174, 73.73), tp3["1"])

    # Grounds
    s.wire_ortho(jp["2"], (48, 98), horiz_first=True)
    s.wire((38, 98), (48, 98))
    s.wire(cb["2"], (98, 98))
    s.wire_ortho(cin["2"], (98, 98), horiz_first=False)
    s.wire(u3["1"], (138, 98))
    s.wire(co1["2"], (160, 98))
    s.wire_ortho(co2["2"], (160, 98), horiz_first=False)
    s.wire((160, 98), (174, 98))
    s.wire((174, 98), tp4["1"])

    # Hierarchical output ports
    s.wire((106, 73.73), (106, 54))
    s.hlabel("+5V_PROT", "output", (106, 54))
    s.wire((174, 73.73), (195, 73.73))
    s.hlabel("+3V3_ANA", "output", (195, 73.73))
    s.wire((174, 98), (195, 98))
    s.hlabel("GND", "passive", (195, 98))

    return s


def build_esp32_sheet():
    s = SheetBuilder("esp32_controller.kicad_sch", "Sheet 2: Official ESP32-DevKitC-32E (38-Pin V4)")
    s.text("SHEET 2: OFFICIAL ESPRESSIF ESP32-DEVKITC-32E (38-PIN V4 HEADERS J2 & J3)\n"
           "Verified Pinout: GPIO34 = Input-Only ADC1_CH6 (TIA_ADC_IN). GPIO21/22 = I2C.\n"
           "Clean GPIOs 25,26,27,32,33 drive 5 LED MOSFETs (avoiding GPIO14 boot glitch & strapping pins).\n"
           "KEEP WI-FI / BLE OFF DURING OPTICAL ADC SCANS TO MINIMIZE RAIL NOISE.", 20, 16, 1.4)

    j2 = s.add_sym("Connector:ESP32_DevKitC_J2", "J2", "ESP32_DevKitC_J2", 75, 110,
                   footprint="Connector_PinHeader_2.54mm:PinHeader_1x19_P2.54mm_Vertical",
                   datasheet="https://docs.espressif.com/projects/esp-idf/en/latest/esp32/hw-reference/esp32/get-started-devkitc.html")
    j3 = s.add_sym("Connector:ESP32_DevKitC_J3", "J3", "ESP32_DevKitC_J3", 195, 110,
                   footprint="Connector_PinHeader_2.54mm:PinHeader_1x19_P2.54mm_Vertical",
                   datasheet="https://docs.espressif.com/projects/esp-idf/en/latest/esp32/hw-reference/esp32/get-started-devkitc.html")

    # J2 Connections
    j2_map = {
        "1": ("+3V3_DIG", "output"),
        "5": ("TIA_ADC_IN", "input"),
        "7": ("LED_940_CTRL", "output"),
        "8": ("LED_WHT_CTRL", "output"),
        "9": ("LED_740_CTRL", "output"),
        "10": ("LED_850_CTRL", "output"),
        "11": ("LED_890_CTRL", "output"),
        "14": ("GND", "passive"),
        "19": ("+5V_PROT", "input"),
    }
    for pin_num in [str(i) for i in range(1, 20)]:
        p = j2[pin_num]
        if pin_num in j2_map:
            name, shape = j2_map[pin_num]
            endp = (p[0] + 25.4, p[1])
            s.wire(p, endp)
            if name == "+3V3_DIG":
                p3d = s.add_sym("power:+3V3_DIG", "#PWR10", "+3V3_DIG", endp[0] - 10.16, endp[1] - 7.62)
                pf = s.add_sym("power:PWR_FLAG", "#FLG10", "PWR_FLAG", endp[0] - 10.16, endp[1] - 12.7)
                tp5 = s.add_sym("Connector:TestPoint", "TP5", "TP_3V3_DIG", endp[0] - 5.08, endp[1] - 3.81,
                                footprint="TestPoint:TestPoint_Pad_D1.5mm")
                s.wire((endp[0] - 10.16, endp[1]), p3d["1"])
                s.wire(p3d["1"], pf["1"])
                s.wire((endp[0] - 5.08, endp[1]), tp5["1"])
            elif name == "+5V_PROT":
                p5 = s.add_sym("power:+5V_PROT", "#PWR11", "+5V_PROT", endp[0] - 10.16, endp[1] - 5.08)
                s.wire((endp[0] - 10.16, endp[1]), p5["1"])
            elif name == "GND":
                g = s.add_sym("power:GND", "#PWR12", "GND", endp[0] - 10.16, endp[1] + 5.08)
                s.wire((endp[0] - 10.16, endp[1]), g["1"])
            elif name == "TIA_ADC_IN":
                tp6 = s.add_sym("Connector:TestPoint", "TP6", "TP_ADC_IN", endp[0] - 10.16, endp[1] - 3.81,
                                footprint="TestPoint:TestPoint_Pad_D1.5mm")
                s.wire((endp[0] - 10.16, endp[1]), tp6["1"])
            s.hlabel(name, shape, endp)
        else:
            s.nc(p)

    # J3 Connections
    j3_map = {
        "1": ("GND", "passive"),
        "3": ("I2C_SCL", "bidirectional"),
        "6": ("I2C_SDA", "bidirectional"),
        "7": ("GND", "passive"),
        "8": ("AS7341_INT", "input"),
    }
    for pin_num in [str(i) for i in range(1, 20)]:
        p = j3[pin_num]
        if pin_num in j3_map:
            name, shape = j3_map[pin_num]
            endp = (p[0] - 25.4, p[1])
            s.wire(p, endp)
            if name == "GND":
                g = s.add_sym("power:GND", f"#PWR13_{pin_num}", "GND", endp[0] + 10.16, endp[1] + 5.08)
                s.wire((endp[0] + 10.16, endp[1]), g["1"])
            else:
                s.hlabel(name, shape, endp, rot=180)
        else:
            s.nc(p)

    return s


def build_as7341_sheet():
    s = SheetBuilder("as7341_sensor.kicad_sch", "Sheet 3: Adafruit AS7341 Breakout (PID 4698) & I2C Bus")
    s.text("SHEET 3: ADAFRUIT AS7341 MULTISPECTRAL BREAKOUT (PID 4698, I2C 0x39)\n"
           "Breakout includes 1.8V LDO, BSS138 I2C level shifters, and 10k pull-ups on SDA/SCL.\n"
           "R_PU1 / R_PU2 are DNP by default to avoid duplicate pull-ups (populate only if cable >20cm).\n"
           "Onboard 0-deg white LED is disabled in firmware; use external 45-deg high-CRI white LED.", 20, 22, 1.4)

    ja = s.add_sym("Connector:Conn_AS7341_1x06", "J_AS7341", "Adafruit_AS7341_PID4698", 160, 80,
                   footprint="Connector_PinHeader_2.54mm:PinHeader_1x06_P2.54mm_Vertical",
                   datasheet="https://learn.adafruit.com/adafruit-as7341-10-channel-light-color-sensor-breakout")
    cas = s.add_sym("Device:C_V", "C_AS1", "100nF_X7R", 130, 82,
                    footprint="Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P2.50mm")
    rpu1 = s.add_sym("Device:R_V", "R_PU1", "10k_DNP", 98, 66,
                     footprint="Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal", dnp=True)
    rpu2 = s.add_sym("Device:R_V", "R_PU2", "10k_DNP", 112, 66,
                     footprint="Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal", dnp=True)

    p3d = s.add_sym("power:+3V3_DIG", "#PWR20", "+3V3_DIG", 112, 54)
    gnd = s.add_sym("power:GND", "#PWR21", "GND", 130, 96)
    tp7 = s.add_sym("Connector:TestPoint", "TP7", "TP_SDA", 82, 76, footprint="TestPoint:TestPoint_Pad_D1.5mm")
    tp8 = s.add_sym("Connector:TestPoint", "TP8", "TP_SCL", 70, 76, footprint="TestPoint:TestPoint_Pad_D1.5mm")

    # Pin 1 VIN -> +3V3_DIG
    s.wire_ortho(ja["1"], (130, 73.65), horiz_first=True)
    s.wire((130, 73.65), cas["1"])
    s.wire_ortho((130, 73.65), (112, 58), horiz_first=False)
    s.wire((112, 58), p3d["1"])
    s.wire((98, 58), (112, 58))
    s.wire((98, 58), rpu1["1"])
    s.wire((112, 58), rpu2["1"])
    s.wire((98, 58), (55, 58))
    s.hlabel("+3V3_DIG", "input", (55, 58))

    # Pin 2 GND
    s.wire_ortho(ja["2"], (130, 92), horiz_first=False)
    s.wire(cas["2"], (130, 92))
    s.wire((130, 92), gnd["1"])
    s.wire((130, 92), (55, 92))
    s.hlabel("GND", "passive", (55, 92))

    # Pin 3 SCL
    s.wire(ja["3"], (70, ja["3"][1]))
    s.wire_ortho(rpu1["2"], (98, ja["3"][1]), horiz_first=False)
    s.wire((70, ja["3"][1]), tp8["1"])
    s.wire((70, ja["3"][1]), (55, ja["3"][1]))
    s.hlabel("I2C_SCL", "bidirectional", (55, ja["3"][1]))

    # Pin 4 SDA
    s.wire(ja["4"], (82, ja["4"][1]))
    s.wire_ortho(rpu2["2"], (112, ja["4"][1]), horiz_first=False)
    s.wire((82, ja["4"][1]), tp7["1"])
    s.wire((82, ja["4"][1]), (55, ja["4"][1]))
    s.hlabel("I2C_SDA", "bidirectional", (55, ja["4"][1]))

    # Pin 5 INT
    s.wire(ja["5"], (55, ja["5"][1]))
    s.hlabel("AS7341_INT", "output", (55, ja["5"][1]))

    # Pin 6 GPIO unused
    s.nc(ja["6"])

    return s


def build_analog_afe_sheet():
    s = SheetBuilder("analog_afe.kicad_sch", "Sheet 4: BPW34 Photodiode & MCP6002 Transimpedance Amplifier")
    s.text("SHEET 4: ANALOG FRONT END — VISHAY BPW34 + MICROCHIP MCP6002 (REPLACING OPA380)\n"
           "OPA380 rejected (VCM max 1.5V at 3.3V). MCP6002 is RRIO CMOS (IB=1pA typ, GBW=1MHz).\n"
           "Half B buffers VREF = 0.254V (keeps dark baseline above ESP32 ADC1 150mV dead zone).\n"
           "Half A TIA: V_OUT = 0.254V + I_ph * R_F1 (100k PROVISIONAL); C_F1 = 100pF C0G (PM > 75 deg).\n"
           "KEEP TIA_SUM NODE EXTREMELY SHORT (<10mm) WITH GUARD RING.", 20, 18, 1.35)

    # Buffered Reference (Half B input)
    rref1 = s.add_sym("Device:R_V", "R_REF1", "120k_1%", 45, 118,
                      footprint="Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal")
    rref2 = s.add_sym("Device:R_V", "R_REF2", "10k_1%", 45, 136,
                      footprint="Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal")
    cref = s.add_sym("Device:C_V", "C_REF", "100nF_X7R", 62, 136,
                     footprint="Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P2.50mm")

    # BPW34 Photodiode (Anode -> GND, Cathode -> TIA_SUM)
    pd = s.add_sym("Device:BPW34", "D_PD1", "BPW34", 82, 84,
                   footprint="OptoDevice:Vishay_BPW34",
                   datasheet="https://www.vishay.com/en/product/81521/")

    # MCP6002 Dual Op-Amp
    u2 = s.add_sym("Amplifier_Operational:MCP6002_PDIP8", "U2", "MCP6002-I/P", 125, 86,
                   footprint="Package_DIP:DIP-8_W7.62mm",
                   datasheet="https://www.microchip.com/en-us/product/mcp6002")

    # Feedback network (Rf = 100k PROVISIONAL, Cf = 100pF C0G)
    rf = s.add_sym("Device:R_H", "R_F1", "100k_1%_PROV", 125, 62,
                   footprint="Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal")
    cf = s.add_sym("Device:C_H", "C_F1", "100pF_C0G", 125, 50,
                   footprint="Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P2.50mm")

    # Output RC Anti-Aliasing & ADC Protection Filter
    rout = s.add_sym("Device:R_H", "R_OUT1", "1.0k_1%", 172, 80.92,
                     footprint="Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal")
    cout = s.add_sym("Device:C_V", "C_OUT3", "100nF_X7R", 190, 92,
                     footprint="Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P2.50mm")

    # Supply Decoupling for U2 (+3V3_ANA)
    cu2a = s.add_sym("Device:C_V", "C_U2A", "100nF_X7R", 155, 66,
                     footprint="Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P2.50mm")
    cu2b = s.add_sym("Device:C_V", "C_U2B", "10uF_X5R", 168, 66,
                     footprint="Capacitor_THT:CP_Radial_D5.0mm_P2.00mm")

    # Power symbols
    p3a1 = s.add_sym("power:+3V3_ANA", "#PWR30", "+3V3_ANA", 45, 108)
    p3a2 = s.add_sym("power:+3V3_ANA", "#PWR31", "+3V3_ANA", 125, 42)
    gnd1 = s.add_sym("power:GND", "#PWR32", "GND", 45, 148)
    gnd2 = s.add_sym("power:GND", "#PWR33", "GND", 82, 98)
    gnd3 = s.add_sym("power:GND", "#PWR34", "GND", 125, 108)
    gnd4 = s.add_sym("power:GND", "#PWR35", "GND", 190, 104)
    gnd5 = s.add_sym("power:GND", "#PWR36", "GND", 155, 76)

    # Test points
    tp9 = s.add_sym("Connector:TestPoint", "TP9", "TP_VREF_0V25", 155, 102, footprint="TestPoint:TestPoint_Pad_D1.5mm")
    tp10 = s.add_sym("Connector:TestPoint", "TP10", "TP_TIA_OUT", 156, 86, footprint="TestPoint:TestPoint_Pad_D1.5mm")

    # Wire +3V3_ANA
    s.wire(p3a1["1"], rref1["1"])
    s.wire(p3a2["1"], (125, 46))
    s.wire_ortho((125, 46), u2["8"], horiz_first=False)
    s.wire((125, 46), (155, 46))
    s.wire((155, 46), cu2a["1"])
    s.wire((155, 46), (168, 46))
    s.wire((168, 46), cu2b["1"])
    s.wire((45, 108), (28, 108))
    s.hlabel("+3V3_ANA", "input", (28, 108))

    # Wire Reference Divider -> U2B IN+ (Pin 5)
    s.wire(rref1["2"], (45, 127))
    s.wire((45, 127), rref2["1"])
    s.wire((45, 127), (62, 127))
    s.wire((62, 127), cref["1"])
    s.wire_ortho((62, 127), u2["5"], horiz_first=True)
    s.label("VREF_RAW", (65, 127))

    # U2B Unity-Gain Buffer: OUTB (Pin 7) -> INB- (Pin 6) & INA+ (Pin 3)
    s.wire(u2["7"], (148, u2["7"][1]))
    s.wire((148, u2["7"][1]), (148, 96))
    s.wire((148, 96), (104, 96))
    s.wire_ortho((104, 96), u2["6"], horiz_first=False)
    s.wire((104, 96), (104, u2["3"][1]))
    s.wire((104, u2["3"][1]), u2["3"])
    s.wire_ortho((148, 96), tp9["1"], horiz_first=True)
    s.label("VREF_BIAS", (106, 96))

    # BPW34 Cathode -> TIA_SUM (U2A IN-, Pin 2) + Rf/Cf left
    s.wire(pd["2"], (82, u2["2"][1]))
    s.wire((82, u2["2"][1]), u2["2"])
    s.wire((102, u2["2"][1]), (102, 62))
    s.wire((102, 62), rf["1"])
    s.wire((102, 62), (102, 50))
    s.wire((102, 50), cf["1"])
    s.label("TIA_SUM", (86, u2["2"][1]))

    # U2A OUTA (Pin 1) -> Rf/Cf right + R_OUT1 -> C_OUT3 -> TIA_ADC_IN
    s.wire(u2["1"], (156, u2["1"][1]))
    s.wire((146, u2["1"][1]), (146, 62))
    s.wire((146, 62), rf["2"])
    s.wire((146, 62), (146, 50))
    s.wire((146, 50), cf["2"])
    s.wire((156, u2["1"][1]), rout["1"])
    s.wire((156, u2["1"][1]), tp10["1"])
    s.label("TIA_OUT", (148, u2["1"][1]))

    s.wire(rout["2"], (190, rout["2"][1]))
    s.wire((190, rout["2"][1]), cout["1"])
    s.wire((190, rout["2"][1]), (210, rout["2"][1]))
    s.hlabel("TIA_ADC_IN", "output", (210, rout["2"][1]))

    # Grounds
    s.wire(rref2["2"], gnd1["1"])
    s.wire_ortho(cref["2"], gnd1["1"], horiz_first=False)
    s.wire(pd["1"], gnd2["1"])
    s.wire(u2["4"], gnd3["1"])
    s.wire(cout["2"], gnd4["1"])
    s.wire(cu2a["2"], gnd5["1"])
    s.wire_ortho(cu2b["2"], gnd5["1"], horiz_first=False)
    s.wire((45, 148), (28, 148))
    s.hlabel("GND", "passive", (28, 148))

    return s


def build_led_drivers_sheet():
    s = SheetBuilder("led_drivers.kicad_sch", "Sheet 5: Five Switched Low-Side LED Drivers (AO3400A)")
    s.text("SHEET 5: FIVE INDEPENDENT LOW-SIDE MOSFET LED DRIVERS (4 NIR + 1 45-DEG HIGH-CRI WHITE)\n"
           "Topology: +5V_PROT (~4.70V) -> R_LEDx -> Optical Head LEDx -> AO3400A Drain (Pin 3), Source (Pin 2) -> GND.\n"
           "ESP32 GPIO (3.3V) -> 100R -> Gate (Pin 1) w/ 100k pulldown. FIRMWARE ENFORCES MAX 1 LED ON AT A TIME.\n"
           "CH1: 740nm (20mA, 150R) | CH2: 850nm (50mA, 68R 0.5W) | CH3: 890nm (50mA, 68R 0.5W) | CH4: 940nm (50mA, 68R 0.5W) | CH5: White 45d (20mA, 82R)",
           15, 16, 1.3)

    channels = [
        (1, "LED_740_CTRL", "150R_1/4W", "MTE1074N1-R_740nm", "Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal", "LED_THT:LED_D5.0mm"),
        (2, "LED_850_CTRL", "68R_1/2W",  "TSHG6400_850nm",    "Resistor_THT:R_Axial_DIN0309_L9.0mm_D3.2mm_P12.70mm_Horizontal", "LED_THT:LED_D5.0mm"),
        (3, "LED_890_CTRL", "68R_1/2W",  "TSHF5410_890nm",    "Resistor_THT:R_Axial_DIN0309_L9.0mm_D3.2mm_P12.70mm_Horizontal", "LED_THT:LED_D5.0mm"),
        (4, "LED_940_CTRL", "68R_1/2W",  "TSAL6200_940nm",    "Resistor_THT:R_Axial_DIN0309_L9.0mm_D3.2mm_P12.70mm_Horizontal", "LED_THT:LED_D5.0mm"),
        (5, "LED_WHT_CTRL", "82R_1/4W",  "158563450_White",   "Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal", "LED_SMD:LED_5630"),
    ]

    # Local +5V_PROT decoupling
    p5_bus = s.add_sym("power:+5V_PROT", "#PWR40", "+5V_PROT", 30, 38)
    cl1 = s.add_sym("Device:C_V", "C_LED1", "10uF_X5R", 22, 56, footprint="Capacitor_THT:CP_Radial_D5.0mm_P2.00mm")
    cl2 = s.add_sym("Device:C_V", "C_LED2", "100nF_X7R", 34, 56, footprint="Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P2.50mm")
    gl0 = s.add_sym("power:GND", "#PWR41", "GND", 22, 68)
    s.wire((30, 38), (30, 44))
    s.wire((22, 44), (34, 44))
    s.wire((22, 44), cl1["1"])
    s.wire((34, 44), cl2["1"])
    s.wire(cl1["2"], gl0["1"])
    s.wire_ortho(cl2["2"], gl0["1"], horiz_first=False)
    s.wire((22, 44), (15, 44))
    s.hlabel("+5V_PROT", "input", (15, 44))
    s.wire((22, 68), (15, 68))
    s.hlabel("GND", "passive", (15, 68))

    for idx, ctrl_net, rval, ledval, rfp, lfp in channels:
        cx = 62 + (idx - 1) * 44
        rled = s.add_sym("Device:R_V", f"R_LED{idx}", rval, cx, 56, footprint=rfp)
        dled = s.add_sym("Device:LED_V", f"D_LED{idx}", ledval, cx, 82, footprint=lfp)
        q = s.add_sym("Transistor_FET:AO3400A", f"Q{idx}", "AO3400A", cx, 114,
                      footprint="Package_TO_SOT_SMD:SOT-23",
                      datasheet="https://www.aosmd.com/res/datasheets/AO3400A.pdf")
        rg = s.add_sym("Device:R_H", f"R_G{idx}", "100R", cx - 14, 114,
                       footprint="Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal")
        rpd = s.add_sym("Device:R_V", f"R_PD{idx}", "100k", cx - 8, 128,
                        footprint="Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal")
        tp = s.add_sym("Connector:TestPoint", f"TP{10 + idx}", f"TP_LED{idx}_D", cx + 8, 102,
                       footprint="TestPoint:TestPoint_Pad_D1.5mm")
        gq = s.add_sym("power:GND", f"#PWR42_{idx}", "GND", cx, 140)

        # +5V_PROT bus to R_LED top
        s.wire((34, 44), (cx, 44))
        s.wire((cx, 44), rled["1"])

        # R_LED bottom -> LED Anode (expose LEDx_A port)
        s.wire(rled["2"], dled["1"])
        s.label(f"LED{idx}_A", (cx, 69))

        # LED Cathode -> MOSFET Drain + Test Point
        s.wire(dled["2"], q["3"])
        s.wire_ortho((cx, 98), tp["1"], horiz_first=True)
        s.label(f"LED{idx}_K", (cx, 96))

        # MOSFET Gate -> R_G & R_PD -> Control Port
        s.wire(q["1"], rg["2"])
        s.wire((cx - 8, 114), rpd["1"])
        s.wire(rg["1"], (cx - 22, 114))
        s.hlabel(ctrl_net, "input", (cx - 22, 114), rot=180)

        # Grounds
        s.wire(q["2"], gq["1"])
        s.wire_ortho(rpd["2"], gq["1"], horiz_first=False)

    return s


def build_connectors_sheet():
    s = SheetBuilder("connectors_tp.kicad_sch", "Sheet 6: Optical Chamber Harness & Mounting Holes")
    s.text("SHEET 6: OPTICAL CHAMBER HARNESS CONNECTOR & M3 MECHANICAL MOUNTING HOLES\n"
           "J_OPT_LED (1x10 / 2x5 header) connects mainboard LED drivers to the 3D-printed matte-black optical head.\n"
           "Note: BPW34 photodiode mounts directly on mainboard (or <20mm shielded leads) to minimize stray capacitance.\n"
           "H1-H4: Four M3 (3.2mm) non-plated mounting holes matching optical chamber enclosure.", 20, 22, 1.4)

    jopt = s.add_sym("Connector:Conn_OptHead_1x10", "J_OPT_LED", "Optical_Head_LEDs", 120, 82,
                     footprint="Connector_PinHeader_2.54mm:PinHeader_2x05_P2.54mm_Vertical")
    for idx in range(1, 6):
        pa = jopt[str(2 * idx - 1)]
        pk = jopt[str(2 * idx)]
        s.wire(pa, (pa[0] - 20, pa[1]))
        s.label(f"OPT_LED{idx}_A", (pa[0] - 20, pa[1]))
        s.wire(pk, (pk[0] - 20, pk[1]))
        s.label(f"OPT_LED{idx}_K", (pk[0] - 20, pk[1]))

    for i, (hx, hy) in enumerate([(175, 60), (200, 60), (175, 85), (200, 85)], start=1):
        s.add_sym("Mechanical:MountingHole", f"H{i}", "M3_Mount", hx, hy,
                  footprint="MountingHole:MountingHole_3.2mm_M3")

    return s


def build_root_sheet():
    s = SheetBuilder(f"{PROJ_NAME}.kicad_sch", "Top-Level Hierarchical Schematic",
                     sheet_uuid=uid("root"))
    s.text("SOILSENSE HANDHELD AGRICULTURAL OPTICAL DIAGNOSTIC INSTRUMENT — TOP-LEVEL HIERARCHY\n"
           "Locked Build: Option 3 (4-Band NIR: 740/850/890/940nm + 45-deg High-CRI White LED + AS7341 + BPW34/MCP6002 + ESP32-DevKitC-32E)\n"
           "SCIENTIFIC NOTE: Reflectance proxy instrument only — requires separate soil/leaf laboratory calibration models.", 15, 16, 1.4)

    # Sheet 1: Power
    p_pwr = s.add_subsheet("Power_Input_LDO", "power.kicad_sch", 20, 35, 50, 32, [
        ("+5V_PROT", "output", "right", 8),
        ("+3V3_ANA", "output", "right", 16),
        ("GND", "passive", "right", 24),
    ])

    # Sheet 2: ESP32 Controller
    p_esp = s.add_subsheet("ESP32_Controller", "esp32_controller.kicad_sch", 105, 35, 60, 68, [
        ("+5V_PROT", "input", "left", 8),
        ("GND", "passive", "left", 16),
        ("TIA_ADC_IN", "input", "left", 28),
        ("+3V3_DIG", "output", "right", 8),
        ("I2C_SDA", "bidirectional", "right", 16),
        ("I2C_SCL", "bidirectional", "right", 24),
        ("AS7341_INT", "input", "right", 32),
        ("LED_740_CTRL", "output", "right", 40),
        ("LED_850_CTRL", "output", "right", 46),
        ("LED_890_CTRL", "output", "right", 52),
        ("LED_940_CTRL", "output", "right", 58),
        ("LED_WHT_CTRL", "output", "right", 64),
    ])

    # Sheet 3: AS7341 Sensor
    p_as = s.add_subsheet("AS7341_Sensor", "as7341_sensor.kicad_sch", 205, 35, 55, 38, [
        ("+3V3_DIG", "input", "left", 8),
        ("I2C_SDA", "bidirectional", "left", 16),
        ("I2C_SCL", "bidirectional", "left", 24),
        ("AS7341_INT", "output", "left", 32),
        ("GND", "passive", "right", 20),
    ])

    # Sheet 4: Analog Front End
    p_afe = s.add_subsheet("Analog_AFE_BPW34", "analog_afe.kicad_sch", 20, 82, 50, 30, [
        ("+3V3_ANA", "input", "right", 8),
        ("TIA_ADC_IN", "output", "right", 16),
        ("GND", "passive", "right", 24),
    ])

    # Sheet 5: 5 LED Drivers
    p_led = s.add_subsheet("NIR_White_LED_Drivers", "led_drivers.kicad_sch", 205, 85, 55, 52, [
        ("+5V_PROT", "input", "left", 6),
        ("LED_740_CTRL", "input", "left", 14),
        ("LED_850_CTRL", "input", "left", 20),
        ("LED_890_CTRL", "input", "left", 26),
        ("LED_940_CTRL", "input", "left", 32),
        ("LED_WHT_CTRL", "input", "left", 38),
        ("GND", "passive", "left", 46),
    ])

    # Sheet 6: Connectors & Mounting Holes
    s.add_subsheet("Connectors_Mechanical", "connectors_tp.kicad_sch", 20, 126, 50, 22, [])

    # Inter-sheet Connections on Root Sheet (clean net labels + wires)
    def link_pin(pt, net, dx):
        ep = (round(pt[0] + dx, 2), pt[1])
        s.wire(pt, ep)
        s.label(net, ep if dx > 0 else pt)

    # Power -> ESP32 / AFE / LEDs
    s.wire(p_pwr["+5V_PROT"], p_esp["+5V_PROT"])
    s.label("+5V_PROT", (82, p_pwr["+5V_PROT"][1]))
    link_pin(p_pwr["+3V3_ANA"], "+3V3_ANA", 12)
    link_pin(p_pwr["GND"], "GND", 12)

    link_pin(p_esp["GND"], "GND", -12)
    link_pin(p_esp["TIA_ADC_IN"], "TIA_ADC_IN", -12)

    # ESP32 <-> AS7341 direct horizontal wires
    for net in ["+3V3_DIG", "I2C_SDA", "I2C_SCL", "AS7341_INT"]:
        s.wire(p_esp[net], p_as[net])
        s.label(net, (176, p_esp[net][1]))
    link_pin(p_as["GND"], "GND", 10)

    # AFE
    link_pin(p_afe["+3V3_ANA"], "+3V3_ANA", 12)
    link_pin(p_afe["TIA_ADC_IN"], "TIA_ADC_IN", 12)
    link_pin(p_afe["GND"], "GND", 12)

    # ESP32 -> LED Drivers
    for net in ["LED_740_CTRL", "LED_850_CTRL", "LED_890_CTRL", "LED_940_CTRL", "LED_WHT_CTRL"]:
        link_pin(p_esp[net], net, 14)
        link_pin(p_led[net], net, -14)
    link_pin(p_led["+5V_PROT"], "+5V_PROT", -14)
    link_pin(p_led["GND"], "GND", -14)

    return s


def write_kicad_pro():
    pro = {
        "board": {"design_settings": {"defaults": {"board_outline_line_width": 0.1}, "rules": {"min_track_width": 0.2, "min_via_diameter": 0.6, "min_via_annular_width": 0.15}}},
        "boards": [],
        "cvpcb": {"equivalence_files": []},
        "libraries": {"pinned_footprint_libs": [], "pinned_symbol_libs": []},
        "meta": {"filename": f"{PROJ_NAME}.kicad_pro", "version": 1},
        "net_settings": {
            "classes": [
                {"name": "Default", "clearance": 0.2, "track_width": 0.25, "via_diameter": 0.6, "via_drill": 0.3},
                {"name": "Power", "clearance": 0.25, "track_width": 0.6, "via_diameter": 0.8, "via_drill": 0.4},
                {"name": "Analog", "clearance": 0.3, "track_width": 0.3, "via_diameter": 0.6, "via_drill": 0.3},
            ],
            "meta": {"version": 3},
            "net_colors": None,
            "netclass_assignments": {
                "+5V_IN": "Power", "+5V_PROT": "Power", "+3V3_DIG": "Power", "+3V3_ANA": "Analog",
                "GND": "Power", "TIA_SUM": "Analog", "VREF_BIAS": "Analog", "TIA_OUT": "Analog", "TIA_ADC_IN": "Analog"
            },
        },
        "pcbnew": {"last_paths": {"gencad": "", "idf": "", "netlist": "", "specctra_dsn": "", "step": "", "vrml": ""}},
        "schematic": {
            "legacy_lib_dir": "",
            "legacy_lib_list": [],
            "meta": {"version": 1},
            "ngspice": {"fix_include_paths": True, "fix_passive_vals": False, "meta": {"version": 0}},
            "page_layout_descr_file": "",
            "plot_directory": "",
            "spice_current_sheet_as_root": False,
        },
        "sheets": [
            [uid("root"), ""],
            [uid("sheet:power.kicad_sch"), "Power_Input_LDO"],
            [uid("sheet:esp32_controller.kicad_sch"), "ESP32_Controller"],
            [uid("sheet:as7341_sensor.kicad_sch"), "AS7341_Sensor"],
            [uid("sheet:analog_afe.kicad_sch"), "Analog_AFE_BPW34"],
            [uid("sheet:led_drivers.kicad_sch"), "NIR_White_LED_Drivers"],
            [uid("sheet:connectors_tp.kicad_sch"), "Connectors_Mechanical"],
        ],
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
        build_analog_afe_sheet(),
        build_led_drivers_sheet(),
        build_connectors_sheet(),
    ]
    for sh in sheets:
        out_path = ROOT / sh.filename
        out_path.write_text(sh.render(), encoding="utf-8")
        print(f"Generated {out_path.name} ({len(sh.symbols)} symbols, {len(sh.wires)} wires)")


if __name__ == "__main__":
    main()
