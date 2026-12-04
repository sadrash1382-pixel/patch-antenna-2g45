#!/usr/bin/env python3
"""Erzeugt alle Konturen für den Import in Altium als DXF (Einheit mm).

Ursprung unten links, Platine 70 x 70 mm. Die 50-Ohm-Leitung endet bei y = 0 an
der Platinenkante; dort sitzt die Edge-Mount-SMA-Buchse BAT Wireless BWSMA-KE-P001
(LCSC C496550, Zeichnung im Datenblatt, Kap. 4).

Buchse (aus der Zeichnung): Flansch 6,5 mm, Mittelstift Ø0,95, Beinchen 0,9 mm breit
(Außenkanten 6,0 mm, Innenkanten 4,2 mm -> Mitten bei ±2,55 mm), 4 mm lang,
Spalt zwischen den Beinchenreihen 1,7 mm -> passt auf 1,6-mm-Platine.
Mittelstift + zwei Beinchen liegen auf der Oberseite (Microstrip-Seite),
die anderen zwei Beinchen auf der Unterseite (Massefläche).

Layer:
  BOARD_OUTLINE  Platinenkontur
  COPPER_TOP     Patch + Inset + Leitung, zwei Masse-Pads für die oberen Beinchen
  MASK_TOP       Lötstopp-Öffnung oben (Leitungsende + Masse-Pads)
  MASK_BOT       Lötstopp-Öffnung unten (untere Beinchen auf der Massefläche)
  VIAS           Kreise an den Via-Positionen (nur als Markierung)
"""
import ezdxf, numpy as np

# Patch (aus CST)
W, y0, wf, g, B = 37.2, 8.5, 3.08, 1.0, 70.0
cx = B / 2
# SMA-Anschluss
LEG_X = 2.55        # Beinchenmitte von der Leitungsmitte
PAD_W = 1.2         # Pad-Breite (Beinchen 0,9 mm)
PAD_L = 7.0         # Pad-Länge ab Kante (Beinchen 4 mm + Platz für Vias)
MASK_L = 4.5        # Lötstopp-Öffnung ab Kante
MASK_HW = 3.5       # halbe Breite der Lötstopp-Öffnung
VIA_Y = (5.2, 6.4)  # Via-Positionen auf den oberen Masse-Pads
VIA_D = 0.6         # Via-Außendurchmesser (Bohrung 0,3)


def rect(x0, y0_, x1, y1):
    return [(x0, y0_), (x1, y0_), (x1, y1), (x0, y1)]


def patch_outline(L):
    yb = B / 2 - L / 2; yt = B / 2 + L / 2; yi = yb + y0
    xf0, xf1 = cx - wf / 2, cx + wf / 2
    xg0, xg1 = cx - wf / 2 - g, cx + wf / 2 + g
    xp0, xp1 = cx - W / 2, cx + W / 2
    return [(xf0, 0), (xf1, 0), (xf1, yi), (xg1, yi), (xg1, yb), (xp1, yb),
            (xp1, yt), (xp0, yt), (xp0, yb), (xg0, yb), (xg0, yi), (xf0, yi)]


def area(p):
    x, y = np.array(p).T
    return 0.5 * abs(np.dot(x, np.roll(y, 1)) - np.dot(y, np.roll(x, 1)))


gnd_pads = [rect(cx + s * LEG_X - PAD_W / 2, 0, cx + s * LEG_X + PAD_W / 2, PAD_L) for s in (-1, 1)]
vias = [(cx + s * LEG_X, y) for s in (-1, 1) for y in VIA_Y]
mask = rect(cx - MASK_HW, 0, cx + MASK_HW, MASK_L)

if __name__ == "__main__":
    gap = (LEG_X - PAD_W / 2) - wf / 2
    print("Abstand Leitung <-> Masse-Pad: %.2f mm" % gap)
    for L in (27.8, 28.5, 29.2):
        doc = ezdxf.new("R2000", setup=False)
        doc.units = ezdxf.units.MM
        # Ausdehnung korrekt setzen, sonst nimmt Altium A3 (420 x 297) an
        doc.header["$EXTMIN"] = (0, 0, 0); doc.header["$EXTMAX"] = (B, B, 0)
        doc.header["$LIMMIN"] = (0, 0); doc.header["$LIMMAX"] = (B, B)
        msp = doc.modelspace()
        for lay in ("BOARD_OUTLINE", "COPPER_TOP", "MASK_TOP", "MASK_BOT", "VIAS"):
            doc.layers.add(lay)
        msp.add_lwpolyline(rect(0, 0, B, B), close=True, dxfattribs={"layer": "BOARD_OUTLINE"})
        pts = patch_outline(L)
        msp.add_lwpolyline(pts, close=True, dxfattribs={"layer": "COPPER_TOP"})
        for p in gnd_pads:
            msp.add_lwpolyline(p, close=True, dxfattribs={"layer": "COPPER_TOP"})
        msp.add_lwpolyline(mask, close=True, dxfattribs={"layer": "MASK_TOP"})
        msp.add_lwpolyline(mask, close=True, dxfattribs={"layer": "MASK_BOT"})
        for v in vias:
            msp.add_circle(v, VIA_D / 2, dxfattribs={"layer": "VIAS"})
        name = f"patch_L{str(L).replace('.', 'p')}mm.dxf"
        doc.saveas(name)
        exp = W * L - 2 * g * y0 + wf * (B / 2 - L / 2)
        print(name, "Patchfläche %.2f (erwartet %.2f)" % (area(pts), exp),
              "Patch y %.2f..%.2f" % (B / 2 - L / 2, B / 2 + L / 2))
    print("Vias:", ", ".join("(%.2f, %.2f)" % v for v in vias))
