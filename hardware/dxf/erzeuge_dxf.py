#!/usr/bin/env python3
"""Erzeugt die Kupferkontur (Patch + Inset + 50-Ohm-Leitung) und die Platinenkontur
als DXF für den Import in Altium. Maße aus der CST-Simulation; Ursprung unten links,
Leitung endet bei y = 0 an der Platinenkante (dort sitzt die SMA-Buchse)."""
import ezdxf, numpy as np
W, y0, wf, g, B = 37.2, 8.5, 3.08, 1.0, 70.0
cx = B/2
def outline(L):
    yb = B/2 - L/2; yt = B/2 + L/2; yi = yb + y0
    xf0, xf1 = cx - wf/2, cx + wf/2
    xg0, xg1 = cx - wf/2 - g, cx + wf/2 + g
    xp0, xp1 = cx - W/2, cx + W/2
    return [(xf0,0),(xf1,0),(xf1,yi),(xg1,yi),(xg1,yb),(xp1,yb),(xp1,yt),(xp0,yt),(xp0,yb),(xg0,yb),(xg0,yi),(xf0,yi)]
def area(p):
    x,y=np.array(p).T; return 0.5*abs(np.dot(x,np.roll(y,1))-np.dot(y,np.roll(x,1)))
for L in (27.8, 28.5, 29.2):
    doc = ezdxf.new("R2000", setup=False); doc.units = ezdxf.units.MM
    msp = doc.modelspace()
    doc.layers.add("COPPER_TOP"); doc.layers.add("BOARD_OUTLINE")
    pts = outline(L)
    msp.add_lwpolyline(pts, close=True, dxfattribs={"layer":"COPPER_TOP"})
    msp.add_lwpolyline([(0,0),(B,0),(B,B),(0,B)], close=True, dxfattribs={"layer":"BOARD_OUTLINE"})
    name = f"patch_L{str(L).replace('.','p')}mm.dxf"; doc.saveas(name)
    # check: area = patch - 2 gaps + feed below patch
    exp = W*L - 2*g*y0 + wf*(B/2-L/2)
    print(name, "Fläche %.2f (erwartet %.2f)"%(area(pts),exp), "Patch y %.2f..%.2f"%(B/2-L/2,B/2+L/2))
    for p in pts: print("   %.2f, %.2f"%p)
