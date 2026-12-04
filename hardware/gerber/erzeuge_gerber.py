#!/usr/bin/env python3
"""Erzeugt Gerber- (RS-274X) und Excellon-Bohrdaten für die drei Längenvarianten.

Die Geometrie kommt aus ../dxf/erzeuge_dxf.py, also aus derselben Quelle wie das
Altium-Layout. Ausgabe je Variante ein Ordner + ZIP für JLCPCB.

Lagen:
  .GTL  Top Copper     Patch + Leitung (RF), Masse-Pads (GND), Via-Ringe
  .GBL  Bottom Copper  Massefläche, 0,3 mm von der Kante zurückgezogen,
                       außer im Bereich der SMA-Buchse (bis zur Kante)
  .GTS  Top Mask       Öffnung 7 x 4,5 mm am Leitungsende
  .GBS  Bottom Mask    dieselbe Öffnung unten
  .GTO  Top Silk       Beschriftung der Variante
  .GKO  Outline        70 x 70 mm
  .DRL  Excellon       4 Vias, 0,3 mm, durchkontaktiert
"""
import os, sys, zipfile
import numpy as np
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "dxf"))
import erzeuge_dxf as g  # noqa: E402

B = g.B
EDGE = 0.3          # Rückzug der unteren Massefläche von der Kante
VIA_HOLE = 0.3


def fmt(v):
    # Format 4.6, mm, führende Nullen weggelassen
    return str(int(round(v * 1e6)))


class Gerber:
    def __init__(self, name, function):
        self.lines = [
            f"G04 Patch 2G45 - {name}*",
            f"%TF.FileFunction,{function}*%",
            "%FSLAX46Y46*%", "%MOMM*%", "%LPD*%",
            "%ADD10C,0.100*%",            # Kontur-Linie
            f"%ADD11C,{g.VIA_D:.3f}*%",   # Via-Ring
            "G01*",
        ]

    def region(self, pts, clear=False):
        if clear:
            self.lines.append("%LPC*%")
        self.lines.append("G36*")
        x0, y0 = pts[0]
        self.lines.append(f"X{fmt(x0)}Y{fmt(y0)}D02*")
        for x, y in pts[1:]:
            self.lines.append(f"X{fmt(x)}Y{fmt(y)}D01*")
        self.lines.append(f"X{fmt(x0)}Y{fmt(y0)}D01*")
        self.lines.append("G37*")
        if clear:
            self.lines.append("%LPD*%")

    def polygon(self, poly):
        self.region(list(poly.exterior.coords)[:-1])
        for hole in poly.interiors:
            self.region(list(hole.coords)[:-1], clear=True)

    def flash(self, x, y, ap=11):
        self.lines += [f"D{ap}*", f"X{fmt(x)}Y{fmt(y)}D03*"]

    def outline(self, pts):
        self.lines.append("D10*")
        x0, y0 = pts[0]
        self.lines.append(f"X{fmt(x0)}Y{fmt(y0)}D02*")
        for x, y in pts[1:] + [pts[0]]:
            self.lines.append(f"X{fmt(x)}Y{fmt(y)}D01*")

    def save(self, path):
        with open(path, "w") as f:
            f.write("\n".join(self.lines + ["M02*", ""]))


def text_polys(text, x, y, height):
    """Text als gefüllte Polygone (Silkscreen)."""
    tp = TextPath((0, 0), text, size=height * 1.37,
                  prop=FontProperties(family="DejaVu Sans", weight="bold"))
    rings = [Polygon(r) for r in tp.to_polygons() if len(r) >= 3]
    rings = [r.buffer(0) for r in rings if r.area > 1e-4]
    out = []
    # Ringe, die in einem anderen liegen, sind Löcher (z. B. in "A", "P", "4")
    for r in sorted(rings, key=lambda p: -p.area):
        for i, o in enumerate(out):
            if o.contains(r):
                out[i] = o.difference(r)
                break
        else:
            out.append(r)
    from shapely.affinity import translate
    res = []
    for p in out:
        p = translate(p, x, y)
        res += list(p.geoms) if p.geom_type == "MultiPolygon" else [p]
    return res


def build(L, outdir):
    tag = f"L{str(L).replace('.', 'p')}"
    os.makedirs(outdir, exist_ok=True)
    base = os.path.join(outdir, f"Patch_{tag}")

    # Top Copper
    top = Gerber(tag, "Copper,L1,Top")
    patch = Polygon(g.patch_outline(L))
    top.polygon(patch)
    for p in g.gnd_pads:
        top.polygon(Polygon(p))
    for vx, vy in g.vias:
        top.flash(vx, vy)
    top.save(base + ".GTL")

    # Bottom Copper: Massefläche
    cx = B / 2
    plane = unary_union([box(EDGE, EDGE, B - EDGE, B - EDGE),
                         box(cx - g.MASK_HW, 0, cx + g.MASK_HW, 1.0)])
    bot = Gerber(tag, "Copper,L2,Bot")
    bot.polygon(plane)
    for vx, vy in g.vias:
        bot.flash(vx, vy)
    bot.save(base + ".GBL")

    # Lötstopp
    for ext, fn in ((".GTS", "Soldermask,Top"), (".GBS", "Soldermask,Bot")):
        m = Gerber(tag, fn)
        m.region(g.mask)
        m.save(base + ext)

    # Silkscreen
    silk = Gerber(tag, "Legend,Top")
    label = f"PATCH 2.45GHz L={L:.1f}"
    for p in text_polys(label, 4.0, 63.0, 2.0):
        silk.polygon(p)
    silk.save(base + ".GTO")

    # Kontur
    ko = Gerber(tag, "Profile,NP")
    ko.outline([(0, 0), (B, 0), (B, B), (0, B)])
    ko.save(base + ".GKO")

    # Bohrungen (Excellon, mm)
    with open(base + ".DRL", "w") as f:
        f.write("M48\n; Patch 2G45 " + tag + " - plated vias\nMETRIC,TZ\nFMAT,2\n")
        f.write(f"T1C{VIA_HOLE:.3f}\n%\nG90\nG05\nT1\n")
        for vx, vy in g.vias:
            f.write(f"X{vx:.3f}Y{vy:.3f}\n")
        f.write("T0\nM30\n")

    zpath = os.path.join(os.path.dirname(outdir), f"Patch_{tag}_JLCPCB.zip")
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
        for fn in sorted(os.listdir(outdir)):
            z.write(os.path.join(outdir, fn), fn)
    return patch.area, zpath


if __name__ == "__main__":
    for L in (27.8, 28.5, 29.2):
        tag = f"L{str(L).replace('.', 'p')}"
        a, z = build(L, os.path.join(HERE, tag))
        print(f"{tag}: Patchfläche {a:.2f} mm², {os.path.basename(z)}")
