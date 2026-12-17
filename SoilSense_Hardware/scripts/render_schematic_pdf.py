#!/usr/bin/env python3
"""
SoilSense Hardware — Native .kicad_sch to Multi-Sheet Vector PDF Renderer
Parses the actual generated KiCad 8 .kicad_sch files and renders a clean,
printable A4 landscape multi-sheet schematic PDF using ReportLab.
"""

from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas

from validate_kicad import find_children, get_prop, parse_sexpr

ROOT = Path(__file__).resolve().parent.parent
SHEET_ORDER = [
    "SoilSense_Hardware.kicad_sch",
    "power.kicad_sch",
    "esp32_controller.kicad_sch",
    "as7341_sensor.kicad_sch",
    "analog_afe.kicad_sch",
    "led_drivers.kicad_sch",
    "connectors_tp.kicad_sch",
]


def draw_sheet(c: canvas.Canvas, sch_path: Path, page_idx: int, total_pages: int):
    W, H = landscape(A4)  # 297mm x 210mm
    tree = parse_sexpr(sch_path.read_text(encoding="utf-8"))

    # Page border & title block
    c.setStrokeColor(colors.HexColor("#1e293b"))
    c.setLineWidth(0.8)
    c.rect(8 * mm, 8 * mm, W - 16 * mm, H - 16 * mm)

    tb = find_children(tree, "title_block")
    title = sch_path.name
    rev = "1.0"
    if tb:
        t = find_children(tb[0], "title")
        r = find_children(tb[0], "rev")
        if t:
            title = t[0][1]
        if r:
            rev = r[0][1]

    # Title block box (bottom-right)
    c.setFillColor(colors.HexColor("#f8fafc"))
    c.rect(W - 118 * mm, 8 * mm, 110 * mm, 18 * mm, fill=1, stroke=1)
    c.setFillColor(colors.HexColor("#0f172a"))
    c.setFont("Helvetica-Bold", 8.5)
    c.drawString(W - 115 * mm, 21 * mm, title[:58])
    c.setFont("Helvetica", 7)
    c.drawString(W - 115 * mm, 16 * mm, f"File: {sch_path.name}   |   Rev: {rev}   |   Date: 2026-12-17")
    c.drawString(W - 115 * mm, 11.5 * mm, f"Sheet {page_idx} of {total_pages}   |   SoilSense Option 3 (ESP32-DevKitC + MCP6002 + AS7341)")

    # Coordinate transform: KiCad A4 (0..297, 0..210 Y-down) -> ReportLab (Y-up)
    def tx(x):
        return x * mm

    def ty(y):
        return H - y * mm

    # Parse lib_symbols geometry for rendering
    lib_geo = {}
    lib_block = find_children(tree, "lib_symbols")
    if lib_block:
        for sym in find_children(lib_block[0], "symbol"):
            lid = sym[1]
            rects, polys, pins = [], [], []
            for sub in find_children(sym, "symbol"):
                for rc in find_children(sub, "rectangle"):
                    st = find_children(rc, "start")[0]
                    en = find_children(rc, "end")[0]
                    rects.append((float(st[1]), float(st[2]), float(en[1]), float(en[2])))
                for pl in find_children(sub, "polyline"):
                    pts = [(float(p[1]), float(p[2])) for p in find_children(find_children(pl, "pts")[0], "xy")]
                    polys.append(pts)
                for pn in find_children(sub, "pin"):
                    at = find_children(pn, "at")[0]
                    px, py, prot = float(at[1]), float(at[2]), float(at[3])
                    plen = float(find_children(pn, "length")[0][1])
                    pname = find_children(pn, "name")[0][1]
                    pnum = find_children(pn, "number")[0][1]
                    pins.append((px, py, prot, plen, pname, pnum))
            lib_geo[lid] = (rects, polys, pins)

    # 1. Draw subsheets (on root sheet)
    for sh in find_children(tree, "sheet"):
        at = find_children(sh, "at")[0]
        sz = find_children(sh, "size")[0]
        sx, sy, sw, sheight = float(at[1]), float(at[2]), float(sz[1]), float(sz[2])
        c.setFillColor(colors.HexColor("#eff6ff"))
        c.setStrokeColor(colors.HexColor("#1d4ed8"))
        c.setLineWidth(0.9)
        c.rect(tx(sx), ty(sy + sheight), sw * mm, sheight * mm, fill=1, stroke=1)
        sname = get_prop(sh, "Sheetname")
        sfile = get_prop(sh, "Sheetfile")
        c.setFillColor(colors.HexColor("#1e3a8a"))
        c.setFont("Helvetica-Bold", 8)
        c.drawString(tx(sx), ty(sy - 1.5), sname)
        c.setFont("Helvetica", 6.5)
        c.drawString(tx(sx), ty(sy + sheight + 3.2), sfile)
        for pin in find_children(sh, "pin"):
            pat = find_children(pin, "at")[0]
            px, py = float(pat[1]), float(pat[2])
            c.setFillColor(colors.HexColor("#b45309"))
            c.circle(tx(px), ty(py), 0.7 * mm, fill=1, stroke=0)
            c.setFont("Helvetica", 6)
            if abs(px - sx) < 0.5:
                c.drawString(tx(px + 1.5), ty(py + 0.8), pin[1])
            else:
                c.drawRightString(tx(px - 1.5), ty(py + 0.8), pin[1])

    # 2. Draw wires
    c.setStrokeColor(colors.HexColor("#15803d"))
    c.setLineWidth(0.75)
    for w in find_children(tree, "wire"):
        xys = find_children(find_children(w, "pts")[0], "xy")
        x1, y1 = float(xys[0][1]), float(xys[0][2])
        x2, y2 = float(xys[1][1]), float(xys[1][2])
        c.line(tx(x1), ty(y1), tx(x2), ty(y2))

    # 3. Draw placed symbols
    for sym in find_children(tree, "symbol"):
        lid = find_children(sym, "lib_id")[0][1]
        at = find_children(sym, "at")[0]
        sx, sy = float(at[1]), float(at[2])
        ref = get_prop(sym, "Reference")
        val = get_prop(sym, "Value")
        rects, polys, pins = lib_geo.get(lid, ([], [], []))

        c.setStrokeColor(colors.HexColor("#991b1b"))
        c.setFillColor(colors.HexColor("#fefce8"))
        c.setLineWidth(0.65)
        for x1, y1, x2, y2 in rects:
            rx = min(x1, x2)
            ry = max(y1, y2)
            c.rect(tx(sx + rx), ty(sy - min(y1, y2)), abs(x2 - x1) * mm, abs(y2 - y1) * mm, fill=1, stroke=1)
        for pts in polys:
            p = c.beginPath()
            p.moveTo(tx(sx + pts[0][0]), ty(sy - pts[0][1]))
            for px, py in pts[1:]:
                p.lineTo(tx(sx + px), ty(sy - py))
            c.drawPath(p, stroke=1, fill=0)

        import math
        c.setFont("Helvetica", 5)
        for px, py, prot, plen, pname, pnum in pins:
            rad = math.radians(prot)
            ex = px + plen * math.cos(rad)
            ey = py + plen * math.sin(rad)
            c.setStrokeColor(colors.HexColor("#991b1b"))
            c.line(tx(sx + px), ty(sy - py), tx(sx + ex), ty(sy - ey))
            if plen > 0 and pname not in ("~", ""):
                c.setFillColor(colors.HexColor("#334155"))
                if prot == 0:
                    c.drawString(tx(sx + ex + 0.8), ty(sy - ey + 0.6), pname)
                elif prot == 180:
                    c.drawRightString(tx(sx + ex - 0.8), ty(sy - ey + 0.6), pname)

        if not ref.startswith("#"):
            c.setFillColor(colors.HexColor("#0f172a"))
            c.setFont("Helvetica-Bold", 6.5)
            c.drawCentredString(tx(sx), ty(sy - 4.2), ref)
            c.setFont("Helvetica", 5.8)
            c.setFillColor(colors.HexColor("#1e40af"))
            c.drawCentredString(tx(sx), ty(sy + 5.2), val)
        elif not ref.startswith("#FLG"):
            c.setFillColor(colors.HexColor("#b91c1c"))
            c.setFont("Helvetica-Bold", 6)
            c.drawCentredString(tx(sx), ty(sy - 3.2), val)

    # 4. Draw No-Connects
    c.setStrokeColor(colors.HexColor("#2563eb"))
    c.setLineWidth(0.5)
    for nc in find_children(tree, "no_connect"):
        at = find_children(nc, "at")[0]
        nx, ny = float(at[1]), float(at[2])
        c.line(tx(nx - 0.8), ty(ny - 0.8), tx(nx + 0.8), ty(ny + 0.8))
        c.line(tx(nx - 0.8), ty(ny + 0.8), tx(nx + 0.8), ty(ny - 0.8))

    # 5. Draw Labels & Hierarchical Labels
    for lbl in find_children(tree, "label"):
        at = find_children(lbl, "at")[0]
        lx, ly = float(at[1]), float(at[2])
        c.setFillColor(colors.HexColor("#0f172a"))
        c.setFont("Helvetica-Bold", 6.2)
        c.drawString(tx(lx + 0.8), ty(ly - 0.8), lbl[1])

    for hl in find_children(tree, "hierarchical_label"):
        at = find_children(hl, "at")[0]
        lx, ly, rot = float(at[1]), float(at[2]), float(at[3])
        c.setFillColor(colors.HexColor("#9a3412"))
        c.setFont("Helvetica-Bold", 6.5)
        if rot == 180:
            c.drawRightString(tx(lx - 1.0), ty(ly + 0.6), f"[{hl[1]}]")
        else:
            c.drawString(tx(lx + 1.0), ty(ly + 0.6), f"[{hl[1]}]")

    # 6. Draw Engineering Notes
    for txt in find_children(tree, "text"):
        at = find_children(txt, "at")[0]
        tx0, ty0 = float(at[1]), float(at[2])
        lines = txt[1].split("\\n")
        c.setFillColor(colors.HexColor("#334155"))
        c.setFont("Helvetica", 6.8)
        for i, ln in enumerate(lines):
            c.drawString(tx(tx0), ty(ty0 + i * 3.4), ln)

    c.showPage()


def main():
    out_pdf = ROOT / "SoilSense_Hardware_Schematics.pdf"
    c = canvas.Canvas(str(out_pdf), pagesize=landscape(A4))
    c.setTitle("SoilSense Hardware — Multi-Sheet Schematics (Option 3)")
    for idx, name in enumerate(SHEET_ORDER, start=1):
        draw_sheet(c, ROOT / name, idx, len(SHEET_ORDER))
    c.save()
    print(f"Rendered {out_pdf.name} ({len(SHEET_ORDER)} sheets)")


if __name__ == "__main__":
    main()
