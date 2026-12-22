# Messung am Netzwerkanalysator

Gemessen wurde der Reflexionsfaktor $S_{11}$ aller drei Längenvarianten an einem
**Rohde & Schwarz ZNL6** (Vektor-Netzwerkanalysator, 5 kHz – 6 GHz) am 22.12.2026.

**Ergebnis:** Die Antennen sind gut angepasst und verhalten sich wie berechnet, aber das
gefertigte FR-4 hat ein höheres $\varepsilon_r$ als in der Simulation angenommen. Die
Resonanz liegt dadurch rund 4 % zu tief. Die drei Varianten stammen außerdem aus zwei
verschiedenen Fertigungschargen mit messbar unterschiedlichem Material. Die Variante
L = 27,8 mm trifft 2,45 GHz mit $S_{11}$ < −10 dB.

---

## Messaufbau

| | |
|---|---|
| Messgerät | R&S ZNL6, Port 1 (mit Opferstecker) |
| Kabel | N-Stecker auf SMA-Stecker, ca. 1 m |
| Kalibrierung | 1-Port-OSM (Open, Short, Match) am SMA-Ende des Kabels, Kalibrierkit R&S ZN-Z135 (3,5 mm, female) |
| Frequenzbereich | 2 … 3 GHz, 1001 Punkte (Schrittweite 1 MHz) |
| Messbandbreite (IF) | 1 kHz |
| Quellleistung | −10 dBm |
| Antenne | frei liegend, Abstand zu Metall und Hand |

<!-- TODO: Foto vom Messaufbau -->

Das Kalibrierkit hat Präzisionsbuchsen (3,5 mm), das Kabel einen SMA-Stecker. Die beiden
sind steckkompatibel. Vor dem Verbinden wurde der SMA-Stecker auf einen sauberen,
nicht überstehenden Mittelstift geprüft, damit er die Kit-Buchsen nicht beschädigt.

### Kontrolle der Kalibrierung

Nach der Kalibrierung und noch einmal am Ende der Messreihe wurde der Match-Standard
gemessen. Beide Male lag $S_{11}$ bei etwa −60 dB; im Smith-Diagramm schrumpft die
Kurve auf einen Punkt bei $Z \approx 49{,}9\,\Omega + j\,0{,}1\,\Omega$. Die Kalibrierung war
also über die ganze Messung stabil.

---

## Ergebnisse

| | L = 29,2 mm | L = 28,5 mm | L = 27,8 mm |
|---|---|---|---|
| Charge (Farbe Lötstoppmaske) | hell | hell | dunkel |
| Resonanzfrequenz (Minimum $S_{11}$) | **2,301 GHz** | **2,351 GHz** | **2,441 GHz** |
| $S_{11}$ am Minimum | −21 dB | −20 … −23 dB | −13,5 dB |
| −10-dB-Grenzen | 2,281 … 2,322 GHz | 2,332 … 2,371 GHz | 2,426 … 2,460 GHz |
| Bandbreite ($S_{11}$ < −10 dB) | 40 MHz | 39 … 40 MHz | 34 MHz |
| Impedanz am Minimum | 42,9 + j2,9 Ω | 45,5 + j5,8 Ω | 34,6 + j9,9 Ω |
| Simulation (CST, $\varepsilon_r$ = 4,3) | 2,394 GHz | 2,450 GHz | 2,509 GHz |
| Abweichung zur Simulation | −3,9 % | −4,0 % | −2,7 % |

Die Simulationswerte für 27,8 und 29,2 mm sind aus dem CST-Ergebnis für 28,5 mm mit dem
Transmission-Line-Modell skaliert. Der Wert am Minimum schwankt bei tiefen Dips um
etwa ±2 dB (Kabellage, Anschrauben), deshalb sind dort Bereiche angegeben.

<!-- TODO: Plot S11 aller drei Varianten + Simulation (aus den .s1p-Dateien) -->
<!-- TODO: Plot Smith-Diagramm aller drei Varianten -->

| $S_{11}$, L = 28,5 mm | Smith-Diagramm, L = 28,5 mm |
|---|---|
| <img src="img/messung/vna_L28p5_s11.jpg" width="380"> | <img src="img/messung/vna_L28p5_smith.jpg" width="380"> |

| $S_{11}$, L = 27,8 mm (deckt 2,45 GHz ab) |
|---|
| <img src="img/messung/vna_L27p8_s11.jpg" width="420"> |

*Bildschirmfotos vom ZNL6. Marker M1 am Minimum, M2/M3 an den −10-dB-Grenzen.*

### Reproduzierbarkeit

Die Variante L = 28,5 mm wurde am Ende der Messreihe ein zweites Mal angeschlossen:

| | 1. Messung | Wiederholung |
|---|---|---|
| Resonanzfrequenz | 2,3508 GHz | 2,3510 GHz |
| Bandbreite | 40,1 MHz | 39,2 MHz |

Frequenz und Bandbreite stimmen auf die Schrittweite von 1 MHz überein.

---

## Auswertung

### 1. Die Anpassung funktioniert

Die beiden Platinen der hellen Charge sehen bei Resonanz 43 … 46 Ω, in der Simulation
waren es 51 Ω. Mit −21 dB wird weniger als 1 % der Leistung reflektiert. Die per
Parameter-Sweep bestimmte Inset-Tiefe $y_0$ = 8,5 mm passt also auch in der Realität.

### 2. Die Resonanz liegt 4 % zu tief, weil $\varepsilon_r$ größer ist

Die Abweichung ist bei beiden hellen Platinen gleich groß (−3,9 % und −4,0 %). Auch der
Abstand zwischen ihnen stimmt: +0,7 mm Länge verschieben die Resonanz um 50 MHz, das
Längenmodell sagt 54 MHz voraus. Geometrie und Fertigung verhalten sich also wie
geplant, die Abweichung steckt im Material.

Das Skript [`calc/eps_aus_messung.py`](../calc/eps_aus_messung.py) eicht das
Transmission-Line-Modell (Balanis, *Antenna Theory*, Kap. 14) auf das CST-Ergebnis und
löst dann nach $\varepsilon_r$ auf:

$$f_r = \frac{c_0}{2\,(L + 2\Delta L)\,\sqrt{\varepsilon_\text{eff}}}$$

| Charge | aus Platine | $\varepsilon_r$ | Länge für 2,45 GHz |
|---|---|---|---|
| hell | 29,2 mm | 4,67 | |
| hell | 28,5 mm | 4,68 | **27,3 mm** |
| dunkel | 27,8 mm | 4,55 | **27,7 mm** |

Der Wert ist ein *effektives* $\varepsilon_r$: Er enthält pauschal alles, was in der
Simulation fehlt, vor allem die Lötstoppmaske auf dem Patch. Für FR-4 bei 2,4 GHz ist
4,6 … 4,7 realistisch; der Bibliothekswert 4,3 war zu niedrig.

### 3. Zwei Fertigungschargen

Die drei Varianten wurden als getrennte Designs bestellt. Die Platinen mit
L = 27,8 mm haben eine dunklere, blaugrüne Lötstoppmaske, die beiden anderen Varianten
eine hellere (alle fünf Exemplare je Variante). Sie stammen also aus einer anderen Charge.

<img src="img/messung/platinen_chargen.jpg" width="420">

*Links L = 29,2 mm (helle Charge), rechts L = 27,8 mm (dunkle Charge).*

<!-- TODO: Foto der unbestückten Reserveplatinen, hell und dunkel nebeneinander -->

Die dunkle Platine fällt aus der Reihe: Mit dem $\varepsilon_r$ der hellen Charge läge
sie bei etwa 2,40 GHz, gemessen sind 2,441 GHz. Das entspricht einem um etwa 3 %
kleineren effektiven $\varepsilon_r$. Ob das am Basismaterial, an der Maske oder an
leicht anderen Ätzmaßen liegt, lässt sich aus der Messung allein nicht trennen; die
Nachmessung der Patchlängen soll die Maße ausschließen.

**Patchlängen, mit dem Messschieber nachgemessen:**

| Soll | gemessen |
|---|---|
| 27,8 mm | <!-- TODO --> |
| 28,5 mm | <!-- TODO --> |
| 29,2 mm | <!-- TODO --> |

### 4. Schlechtere Anpassung der dunklen Platine

Die Platine mit L = 27,8 mm sieht bei Resonanz nur 35 Ω, der Dip erreicht −13,5 dB.
Ein Teil davon folgt aus dem Inset-Modell: Bei gleichem $y_0$ und kürzerem Patch liegt
der Speisepunkt relativ tiefer, die Impedanz
$R_\text{in}(y_0) = R_\text{in}(0)\cos^2(\pi y_0/L)$ sinkt. Das erklärt aber nur wenige
Ohm; der Rest hängt vermutlich ebenfalls mit der anderen Charge zusammen.

### 5. Schmalere Bandbreite als simuliert

Gemessen sind 34 … 40 MHz statt 73 MHz. Mögliche Gründe:

- der weniger tiefe Dip: je flacher das Minimum, desto kürzer liegt die Kurve unter −10 dB,
- geringere Verluste als die $\tan\delta$ = 0,025 der CST-Bibliothek (Verluste verbreitern die Resonanz),
- das höhere $\varepsilon_r$.

Klären lässt sich das mit einer neuen Simulation mit $\varepsilon_r$ = 4,68 und
angepasstem $\tan\delta$, verglichen mit den gemessenen Kurven.

---

## Fazit und nächste Schritte

- Ziel erreicht: Die Variante L = 27,8 mm hat bei 2,45 GHz $S_{11}$ < −10 dB.
- Das gefertigte FR-4 hat effektiv $\varepsilon_r \approx 4{,}7$ (helle Charge) bzw.
  4,55 (dunkle Charge) statt 4,3.
- Lehre für die Fertigung: Längenvarianten nur dann vergleichen, wenn sie aus **einem
  Fertigungslos** stammen, also alle Varianten auf **einen gemeinsamen Nutzen** setzen.
- Nächste Iteration: Simulation mit dem gemessenen $\varepsilon_r$ wiederholen,
  Länge (ca. 27,3 mm für die helle Charge) und Inset-Tiefe nachjustieren.

## Daten

Rohdaten als Touchstone-Dateien (1-Port, Real/Imag, 2 … 3 GHz, 1001 Punkte) in
[`measurements/`](../measurements/). <!-- TODO: .s1p-Dateien vom ZNL6 kopieren -->
