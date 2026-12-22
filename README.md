# Patchantenne 2,45 GHz auf FR-4

Rechteckige Mikrostreifen-Patchantenne mit Inset-Speisung für das 2,4-GHz-ISM-Band:
von der Entwurfsrechnung über die 3D-Feldsimulation in **CST Studio Suite** bis zur
Fertigung als Leiterplatte und zur Messung am Netzwerkanalysator.

> Status: 🟢 Gefertigt und gemessen – Plots aus den Rohdaten und zweite Iteration offen

![CST-Modell](docs/img/cst_modell.png)

## Ziel

| Größe | Ziel |
|---|---|
| Mittenfrequenz | 2,45 GHz |
| Anpassung | $S_{11}$ < −10 dB im Band, an 50 Ω |
| Substrat | FR-4, 1,6 mm, 2 Lagen (JLCPCB-Standard) |
| Anschluss | SMA, Randmontage |

FR-4 ist für 2,45 GHz kein gutes HF-Material (hohe Verluste, $\varepsilon_r$ nur
ungefähr bekannt). Es ist hier bewusst gewählt: billig, überall zu fertigen, und die
Abweichungen zwischen Rechnung, Simulation und Messung werden deutlich sichtbar.

## Vorgehen

1. **Entwurfsrechnung** mit dem Transmission-Line-Modell → [`calc/patch_design.py`](calc/patch_design.py)
2. **Feldsimulation** in CST (Zeitbereichslöser), Abgleich von Länge und Inset-Tiefe → [`docs/simulation.md`](docs/simulation.md)
3. **Layout** in Altium, Fertigung bei JLCPCB in drei Längenvarianten → [`hardware/`](hardware/)
4. **Messung** von $S_{11}$ am VNA (R&S ZNL6), Vergleich mit der Simulation → [`docs/messung.md`](docs/messung.md)

## Ergebnisse der Simulation

| | Handrechnung ($\varepsilon_r$ = 4,4) | Simulation, abgeglichen |
|---|---|---|
| Patchbreite $W$ | 37,2 mm | 37,2 mm |
| Patchlänge $L$ | 28,8 mm | **28,5 mm** |
| Inset-Tiefe $y_0$ | 10,7 mm | **8,5 mm** |
| Leitungsbreite (50 Ω) | 3,08 mm | 3,08 mm |
| Resonanzfrequenz | 2,45 GHz (Soll) | 2,45 GHz |
| $S_{11}$ bei Resonanz | – | −36,9 dB (51 Ω) |
| Bandbreite ($S_{11}$ < −10 dB) | – | 73 MHz (2,414 … 2,487 GHz) |
| Richtwirkung | – | 6,8 dBi |
| Strahlungswirkungsgrad | – | 39 % (−4,1 dB) |
| Gewinn | – | ≈ 2,7 dBi |

![S11 über Inset-Tiefe](docs/img/s11_sweep_y0.png)

Mit den Maßen aus der Handrechnung lag die simulierte Resonanz bei 2,42 GHz
(1,2 % zu tief) mit nur −13 dB Anpassung. Die Länge ließ sich direkt proportional
korrigieren. Die Inset-Tiefe weicht dagegen um über 2 mm vom $\cos^2$-Modell ab und
wurde per Parameter-Sweep bestimmt.

## Ergebnisse der Messung

Gemessen am R&S ZNL6 nach 1-Port-OSM-Kalibrierung, 2 … 3 GHz.

| | L = 29,2 mm | L = 28,5 mm | L = 27,8 mm |
|---|---|---|---|
| Fertigungscharge | hell | hell | dunkel |
| Resonanzfrequenz | 2,301 GHz | 2,351 GHz | **2,441 GHz** |
| $S_{11}$ am Minimum | −21 dB | −21 dB | −13,5 dB |
| Bandbreite ($S_{11}$ < −10 dB) | 40 MHz | 40 MHz | 34 MHz (2,426 … 2,460 GHz) |
| Abweichung zur Simulation | −3,9 % | −4,0 % | −2,7 % |

- **Ziel erreicht:** Die Variante L = 27,8 mm deckt 2,45 GHz mit $S_{11}$ < −10 dB ab.
- **Die Anpassung sitzt:** 43 … 46 Ω bei Resonanz (Simulation 51 Ω), −21 dB.
- **Das FR-4 hat ein höheres $\varepsilon_r$:** Aus der Messung folgen effektiv 4,68 statt
  der 4,3 aus der CST-Bibliothek, die Resonanz liegt dadurch 4 % zu tief.
- **Zwei Fertigungschargen:** Die Variante 27,8 mm kam mit anderer Lötstoppmaske und
  verhält sich wie ein um etwa 3 % kleineres $\varepsilon_r$. Varianten gehören deshalb
  auf einen gemeinsamen Nutzen.

<!-- TODO: Plot S11 Messung vs. Simulation -->

## Ordner

```
calc/          Entwurfsrechnung (Python)
simulation/    CST-Exporte und Auswerteskript
hardware/      Layout und Fertigungsdaten
measurements/  VNA-Messungen
docs/          Dokumentation und Bilder
```

## Werkzeuge

CST Studio Suite 2026 (Learning Edition) · Python (NumPy, SciPy, Matplotlib) · Altium Designer · R&S ZNL6

## Lizenz

MIT, siehe [LICENSE](LICENSE).
