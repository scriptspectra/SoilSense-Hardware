#!/usr/bin/env python3
"""
SoilSense NIR — Multi-Sheet Vector PDF Renderer from .kicad_sch files
"""
import math
from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas

from validate_soilsense_nir import ch, parse_sexpr, prop

ROOT = Path(__file__).resolve().parent.parent
SHEETS = [
    "SoilSense_NIR.kicad_sch",
    "power.kicad_sch",
    "esp32_controller.kicad_sch",
    "as7341_sensor.kicad_sch",
    "bpw34_tia_adc.kicad_sch",
    "nir_led_drivers.kicad_sch",
    "connectors_tp.kicad_sch",
]


def draw_sheet(c: canvas.Canvas, path: Path, idx: int, total: int):
    W, H = landscape(A4)
    tree = parse_sexpr(path.read_text(encoding="utf-8"))
    c.setStrokeColor(colors.HexColor("#1e293b"))
    c.setLineWidth(0.8)
    c.rect(8 * mm, 8 * mm, W - 16 * mm, H - 16 * mm)

    tb = ch(tree, "title_block")
    title = ch(tb[0], "title")[0][1] if tb and ch(tb[0], "title") else path.name
    c.setFillColor(colors.HexColor("#f8fafc"))
    c.rect(W - 122 * mm, 8 * mm, 114 * mm, 16 * mm, fill=1, stroke=1)
    c.setFillColor(colors.HexColor("#0f172a"))
    c.setFont("Helvetica-Bold", 8.2)
    c.drawString(W - 119 * mm, 19.5 * mm, title[:62])
    c.setFont("Helvetica", 6.8)
    c.drawString(W - 119 * mm, 14.8 * mm, f"File: {path.name}  |  Rev: 2.0-DIY  |  Sheet {idx}/{total}")
    c.drawString(W - 119 * mm, 10.5 * mm, "30-Pin ESP32 DevKit V1 + USB Only + ADS1115 + BPW34 Dual-Range TIA + AS7341")

    def tx(x): return x * mm
    def ty(y): return H - y * mm

    lib_geo = {}
    lb = ch(tree, "lib_symbols")
    if lb:
        for sym in ch(lb[0], "symbol"):
            rects, polys, pins = [], [], []
            for sub in ch(sym, "symbol"):
                for rc in ch(sub, "rectangle"):
                    st, en = ch(rc, "start")[0], ch(rc, "end")[0]
                    rects.append((float(st[1]), float(st[2]), float(en[1]), float(en[2])))
                for pl in ch(sub, "polyline"):
                    polys.append([(float(p[1]), float(p[2])) for p in ch(ch(pl, "pts")[0], "xy")])
                for pn in ch(sub, "pin"):
                    at = ch(pn, "at")[0]
                    pins.append((float(at[1]), float(at[2]), float(at[3]), float(ch(pn, "length")[0][1]), ch(pn, "name")[0][1]))
            lib_geo[sym[1]] = (rects, polys, pins)

    for sh in ch(tree, "sheet"):
        at, sz = ch(sh, "at")[0], ch(sh, "size")[0]
        sx, sy, sw, shg = float(at[1]), float(at[2]), float(sz[1]), float(sz[2])
        c.setFillColor(colors.HexColor("#eff6ff"))
        c.setStrokeColor(colors.HexColor("#1d4ed8"))
        c.rect(tx(sx), ty(sy + shg), sw * mm, shg * mm, fill=1, stroke=1)
        c.setFillColor(colors.HexColor("#1e3a8a"))
        c.setFont("Helvetica-Bold", 7.8)
        c.drawString(tx(sx), ty(sy - 1.5), prop(sh, "Sheetname"))
        c.setFont("Helvetica", 6.2)
        c.drawString(tx(sx), ty(sy + shg + 3.0), prop(sh, "Sheetfile"))
        for pin in ch(sh, "pin"):
            pat = ch(pin, "at")[0]
            px, py = float(pat[1]), float(pat[2])
            c.setFillColor(colors.HexColor("#b45309"))
            c.circle(tx(px), ty(py), 0.65 * mm, fill=1, stroke=0)
            c.setFont("Helvetica", 5.6)
            if abs(px - sx) < 0.5:
                c.drawString(tx(px + 1.3), ty(py + 0.7), pin[1])
            else:
                c.drawRightString(tx(px - 1.3), ty(py + 0.7), pin[1])

    c.setStrokeColor(colors.HexColor("#15803d"))
    c.setLineWidth(0.7)
    for w in ch(tree, "wire"):
        xys = ch(ch(w, "pts")[0], "xy")
        c.line(tx(float(xys[0][1])), ty(float(xys[0][2])), tx(float(xys[1][1])), ty(float(xys[1][2])))

    for sym in ch(tree, "symbol"):
        lid = ch(sym, "lib_id")[0][1]
        at = ch(sym, "at")[0]
        sx, sy = float(at[1]), float(at[2])
        ref, val = prop(sym, "Reference"), prop(sym, "Value")
        rects, polys, pins = lib_geo.get(lid, ([], [], []))
        c.setStrokeColor(colors.HexColor("#991b1b"))
        c.setFillColor(colors.HexColor("#fefce8"))
        c.setLineWidth(0.6)
        for x1, y1, x2, y2 in rects:
            c.rect(tx(sx + min(x1, x2)), ty(sy - min(y1, y2)), abs(x2 - x1) * mm, abs(y2 - y1) * mm, fill=1, stroke=1)
        for pts in polys:
            p = c.beginPath()
            p.moveTo(tx(sx + pts[0][0]), ty(sy - pts[0][1]))
            for px, py in pts[1:]:
                p.lineTo(tx(sx + px), ty(sy - py))
            c.drawPath(p, stroke=1, fill=0)
        c.setFont("Helvetica", 4.8)
        for px, py, prot, plen, pname in pins:
            rad = math.radians(prot)
            ex, ey = px + plen * math.cos(rad), py + plen * math.sin(rad)
            c.setStrokeColor(colors.HexColor("#991b1b"))
            c.line(tx(sx + px), ty(sy - py), tx(sx + ex), ty(sy - ey))
            if plen > 0 and pname not in ("~", ""):
                c.setFillColor(colors.HexColor("#334155"))
                if prot == 0:
                    c.drawString(tx(sx + ex + 0.7), ty(sy - ey + 0.5), pname)
                elif prot == 180:
                    c.drawRightString(tx(sx + ex - 0.7), ty(sy - ey + 0.5), pname)
        if not ref.startswith("#"):
            c.setFillColor(colors.HexColor("#0f172a"))
            c.setFont("Helvetica-Bold", 6.2)
            c.drawCentredString(tx(sx), ty(sy - 4.0), ref)
            c.setFont("Helvetica", 5.5)
            c.setFillColor(colors.HexColor("#1e40af"))
            c.drawCentredString(tx(sx), ty(sy + 4.9), val)
        elif not ref.startswith("#FLG"):
            c.setFillColor(colors.HexColor("#b91c1c"))
            c.setFont("Helvetica-Bold", 5.8)
            c.drawCentredString(tx(sx), ty(sy - 3.0), val)

    c.setStrokeColor(colors.HexColor("#2563eb"))
    for nc in ch(tree, "no_connect"):
        at = ch(nc, "at")[0]
        nx, ny = float(at[1]), float(at[2])
        c.line(tx(nx - 0.7), ty(ny - 0.7), tx(nx + 0.7), ty(ny + 0.7))
        c.line(tx(nx - 0.7), ty(ny + 0.7), tx(nx + 0.7), ty(ny - 0.7))

    for lbl in ch(tree, "label"):
        at = ch(lbl, "at")[0]
        c.setFillColor(colors.HexColor("#0f172a"))
        c.setFont("Helvetica-Bold", 5.8)
        c.drawString(tx(float(at[1]) + 0.7), ty(float(at[2]) - 0.7), lbl[1])

    for hl in ch(tree, "hierarchical_label"):
        at = ch(hl, "at")[0]
        lx, ly, rot = float(at[1]), float(at[2]), float(at[3])
        c.setFillColor(colors.HexColor("#9a3412"))
        c.setFont("Helvetica-Bold", 6.0)
        if rot == 180:
            c.drawRightString(tx(lx - 0.9), ty(ly + 0.5), f"[{hl[1]}]")
        else:
            c.drawString(tx(lx + 0.9), ty(ly + 0.5), f"[{hl[1]}]")

    for txt in ch(tree, "text"):
        at = ch(txt, "at")[0]
        c.setFillColor(colors.HexColor("#334155"))
        c.setFont("Helvetica", 6.4)
        for i, ln in enumerate(txt[1].split("\\n")):
            c.drawString(tx(float(at[1])), ty(float(at[2]) + i * 3.2), ln)

    c.showPage()


def main():
    out = ROOT / "SoilSense_NIR_Schematics.pdf"
    c = canvas.Canvas(str(out), pagesize=landscape(A4))
    c.setTitle("SoilSense NIR (Rev 2.0 DIY) — Multi-Sheet Schematics")
    for idx, sname in enumerate(SHEETS, start=1):
        draw_sheet(c, ROOT / sname, idx, len(SHEETS))
    c.save()
    print(f"Rendered {out.name} ({len(SHEETS)} pages)")


if __name__ == "__main__":
    main()
