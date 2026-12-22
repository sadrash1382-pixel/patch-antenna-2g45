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

| Layer | Inhalt | Altium-Layer |
|---|---|---|
| `BOARD_OUTLINE` | Platinenkontur 70 × 70 mm | Mechanical 4 → Board Shape |
| `COPPER_TOP` | Patch + Inset + Leitung, zwei Masse-Pads für die SMA-Beinchen | Top Layer (als Region) |
| `MASK_TOP` | Lötstopp-Öffnung am Leitungsende (7 × 4,5 mm) | Top Solder |
| `MASK_BOT` | dieselbe Öffnung unten für die unteren Beinchen | Bottom Solder |
| `VIAS` | Markierung der vier Masse-Vias | Mechanical 7 (nur Referenz) |

Ursprung unten links, Einheit mm. Die Leitung endet bei x = 35 mm, y = 0 an der Kante.
Erzeugt mit [`dxf/erzeuge_dxf.py`](dxf/erzeuge_dxf.py).

## SMA-Buchse

**BAT Wireless BWSMA-KE-P001** (LCSC C496550), Edge-Mount, 0–6 GHz, ca. 0,21 \$/Stück.
Damit kann die Buchse zusammen mit den Platinen bei JLCPCB/LCSC bestellt werden.

Maße aus der Zeichnung im Datenblatt (Kap. 4): Flansch 6,5 mm, Mittelstift Ø 0,95 mm,
Beinchen 0,9 mm breit und 4 mm lang, Innenkanten 4,2 mm / Außenkanten 6,0 mm auseinander
(Beinchenmitte ±2,55 mm), Spalt zwischen den Beinchenreihen 1,7 mm → passt auf 1,6-mm-Platinen.
Mittelstift und zwei Beinchen liegen auf der Oberseite, die anderen zwei auf der Massefläche.

Footprint direkt im Layout statt als Bibliotheksbauteil:

- Masse-Pads oben: 1,2 × 7 mm bei x = 35 ± 2,55 mm, Abstand zur Leitung 0,41 mm
- je zwei Vias (Bohrung 0,3 mm, Ø 0,6 mm) bei y = 5,2 und 6,4 mm verbinden sie mit der Massefläche
- Lötstopp oben und unten auf den ersten 4,5 mm offen

Die Masse-Pads so dicht an der Leitung bilden kurz eine koplanare Leitung; bei 2,45 GHz
und 4,5 mm Länge ist die Stoßstelle vernachlässigbar.

Vorher geplant war die Cinch 142-0701-801 (Mouser 530-142-0701-801). Für sie gibt es
keine vollständige Maßzeichnung und keinen Altium-Footprint, deshalb der Wechsel.

## Altium

Projekt `Patch_2G45`, je Variante ein PcbDoc (`Patch_L27p8_SMA`, `Patch_L28p5_SMA`,
`Patch_L29p2_SMA`). DRC: 0 Verletzungen (Standardregeln, Abstand 0,254 mm).

## Fertigungsdaten (JLCPCB)

[`gerber/erzeuge_gerber.py`](gerber/erzeuge_gerber.py) schreibt aus derselben Geometrie
Gerber (RS-274X, mm) und Excellon-Bohrdaten, je Variante ein ZIP:
`gerber/Patch_L27p8_JLCPCB.zip`, `…L28p5…`, `…L29p2…`.

| Datei | Inhalt |
|---|---|
| `.GTL` | Top Copper: Patch + Leitung, Masse-Pads, Via-Ringe |
| `.GBL` | Bottom Copper: Massefläche (0,3 mm von der Kante, an der Buchse bis zur Kante) |
| `.GTS` / `.GBS` | Lötstopp-Öffnung am Anschluss (Vias abgedeckt) |
| `.GTO` | Beschriftung `PATCH 2.45GHz L=…` |
| `.GKO` | Platinenkontur 70 × 70 mm |
| `.DRL` | 4 Vias, 0,3 mm, durchkontaktiert |

Bestellparameter: 2 Lagen, FR-4, 1,6 mm, 1 oz Cu, 70 × 70 mm, 5 Stück je Variante.
Buchsen separat bei LCSC: C496550 (BWSMA-KE-P001).

Die Gerber kommen aus dem Skript statt aus dem Altium-Export, sind aber dieselbe Geometrie
wie in den `Patch_L…_SMA.PcbDoc` (Patchflächen identisch: 1082,15 / 1107,11 / 1132,07 mm²).

## Erfahrung aus der Fertigung

Die drei Varianten wurden als getrennte Designs bestellt und kamen aus zwei Chargen:
L = 27,8 mm mit dunkler, blaugrüner Lötstoppmaske, die beiden anderen mit hellerer.
Die Messung zeigt dazu passend ein um etwa 3 % unterschiedliches effektives
$\varepsilon_r$ (siehe [`docs/messung.md`](../docs/messung.md)). Für einen sauberen
Vergleich gehören alle Varianten auf **einen gemeinsamen Nutzen**.
