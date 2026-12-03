# Layout

## Drei Längenvarianten

Die Resonanzfrequenz hängt von $\varepsilon_r$ des FR-4 ab, und das ist nur ungefähr
bekannt (CST-Bibliothek: 4,3). Damit eine Platine sicher bei 2,45 GHz trifft, werden
drei Längen gefertigt:

| Datei | $L$ | trifft 2,45 GHz bei etwa |
|---|---|---|
| [`dxf/patch_L27p8mm.dxf`](dxf/patch_L27p8mm.dxf) | 27,8 mm | $\varepsilon_r \approx 4{,}5$ |
| [`dxf/patch_L28p5mm.dxf`](dxf/patch_L28p5mm.dxf) | 28,5 mm | $\varepsilon_r \approx 4{,}3$ (Simulation) |
| [`dxf/patch_L29p2mm.dxf`](dxf/patch_L29p2mm.dxf) | 29,2 mm | $\varepsilon_r \approx 4{,}1$ |

Alle anderen Maße sind gleich: $W$ = 37,2 mm, $y_0$ = 8,5 mm, Leitung 3,08 mm, Spalt 1 mm,
Platine 70 × 70 × 1,6 mm, Rückseite vollflächig Masse.

![Vorschau](dxf/vorschau.png)

## DXF-Inhalt

- Layer `COPPER_TOP`: geschlossene Kontur aus Patch, Inset-Schlitzen und Speiseleitung
- Layer `BOARD_OUTLINE`: Platinenkontur 70 × 70 mm
- Ursprung unten links, Einheit mm. Die Leitung endet bei x = 35 mm, y = 0 an der Kante.

Erzeugt mit [`dxf/erzeuge_dxf.py`](dxf/erzeuge_dxf.py).

## SMA-Buchse

Cinch (Johnson) **142-0701-801**, End-Launch/Board-Edge, für 0,062" (1,57 mm) Platinen,
0–18 GHz. Mouser: 530-142-0701-801.
