#!/usr/bin/env python3
"""
Effektives eps_r des gefertigten FR-4 aus den gemessenen Resonanzfrequenzen.

Transmission-Line-Modell (Balanis, "Antenna Theory", Kap. 14):
    f_r = c0 / (2 * (L + 2*dL) * sqrt(eps_eff))
mit eps_eff und dL nach Hammerstad (wie in patch_design.py).

Das Modell allein liegt gegenüber CST etwa 2 % daneben. Darum wird es zuerst auf die
CST-Simulation geeicht (L = 28,5 mm, eps_r = 4,3 -> 2,450 GHz) und erst dann nach
eps_r aufgelöst. Ergebnis: das eps_r, mit dem CST die gemessene Frequenz treffen würde.
Lötstoppmaske und Kupferdicke stecken damit pauschal im Wert mit drin.
"""
import numpy as np
from scipy.optimize import brentq

C0 = 299_792_458.0
W = 37.2e-3
H = 1.6e-3


def f_tl(L, er):
    ee = (er + 1) / 2 + (er - 1) / 2 * (1 + 12 * H / W) ** -0.5
    dL = 0.412 * H * (ee + 0.3) * (W / H + 0.264) / ((ee - 0.258) * (W / H + 0.8))
    return C0 / (2 * (L + 2 * dL) * np.sqrt(ee))


# Eichung auf CST
K = 2.450e9 / f_tl(28.5e-3, 4.3)

MESSUNG = [  # L [mm], f_r [GHz], Charge (Farbe der Lötstoppmaske)
    (29.2, 2.301, "hell"),
    (28.5, 2.351, "hell"),
    (27.8, 2.441, "dunkel"),
]


def main():
    print(f"Eichfaktor Modell -> CST: {K:.4f}\n")
    print(f"{'L/mm':>6} {'Charge':>7} {'f_mess/GHz':>11} {'f_sim/GHz':>10} {'Abw.':>7} {'eps_r':>6}")
    for L, f, charge in MESSUNG:
        f_sim = K * f_tl(L * 1e-3, 4.3)
        er = brentq(lambda e: K * f_tl(L * 1e-3, e) - f * 1e9, 3.0, 6.0)
        print(f"{L:6.1f} {charge:>7} {f:11.3f} {f_sim / 1e9:10.3f} {100 * (f * 1e9 / f_sim - 1):+6.1f}% {er:6.2f}")

    # Länge, die mit dem eps_r der jeweiligen Charge 2,45 GHz trifft
    print()
    for charge, er in (("hell", _er(28.5, 2.351)), ("dunkel", _er(27.8, 2.441))):
        L = brentq(lambda l: K * f_tl(l, er) - 2.45e9, 20e-3, 35e-3)
        print(f"Charge {charge:6}: eps_r = {er:.2f} -> L(2,45 GHz) = {L * 1e3:.2f} mm")


def _er(L, f):
    return brentq(lambda e: K * f_tl(L * 1e-3, e) - f * 1e9, 3.0, 6.0)


if __name__ == "__main__":
    main()
