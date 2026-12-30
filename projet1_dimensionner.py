"""Choisir hélices, moteurs et batterie pour une mission : 300 g de charge, 20 minutes, et de la réserve pour lutter contre le vent."""
import numpy as np
rho, g = 1.225, 9.81; CHARGE, DUREE, MARGE = .300, 20., 2.0
HELICES = {8: .008, 10: .014, 12: .021, 15: .034}                          # pouces : masse d'une hélice (kg)
MOTEURS = [("2212-920", .056, 920, .12, 20, 4), ("2814-700", .098, 700, .085, 30, 4), ("3508-580", .105, 580, .09, 28, 6), ("4006-380", .078, 380, .19, 20, 6), ("4010-370", .115, 370, .11, 30, 6)]     # nom, masse, KV, résistance, courant max, éléments max
BATTERIES = [(s, c) for s in (3, 4, 6) for c in (2.2, 3.3, 5., 8., 10.)]   # éléments, Ah
Ct, Cp = .11, .045
def bras(p): return .5 * p * .0254 * 1.15 / np.sin(np.pi / 4)             # les hélices ne doivent pas se toucher
def essai(p, mot, bat):
    nom, mm, kv, R, imax, smax = mot; s, ah = bat
    if s > smax: return None
    D = p * .0254; mb = s * (ah * 3.7 / 190) + .03; chassis = .18 + 4 * .16 * bras(p)      # tubes de carbone
    m = CHARGE + chassis + 4 * (mm + HELICES[p] + .018) + mb; Kt = 9.55 / kv; V = 3.7 * s
    def point(T):
        n = np.sqrt(T / Ct / rho / D ** 4); C = Cp / 2 / np.pi * rho * n * n * D ** 5; I = C / Kt + .5; return n, I, 60 * n / kv + R * I       # tension demandée
    n, I, U = point(m * g / 4)
    if U > .85 * V: return None
    P = 4 * U * I / .95 + 8; t = .8 * ah * V / P * 60
    lo, hi = 0., 60.                                                      # poussée maximale : tension ou courant atteints
    for _ in range(40): T = (lo + hi) / 2; _, i, u = point(T); lo, hi = (T, hi) if u < .95 * V and i < imax else (lo, T)
    return dict(m=m, P=P, t=t, tw=4 * lo / m / g, I=4 * I, txt=f"{p:2d} pouces, {nom}, {s}S {ah:4.1f} Ah")
L = [r for p in HELICES for a in MOTEURS for b in BATTERIES if (r := essai(p, a, b))]
bons = sorted((r for r in L if r["t"] >= DUREE and r["tw"] >= MARGE), key=lambda r: r["m"])
print(f"{len(HELICES) * len(MOTEURS) * len(BATTERIES)} combinaisons, {len(L)} peuvent voler, {len(bons)} remplissent le cahier des charges")
print("les plus légères"); [print(f"  {r['txt']:30s} {r['m']:.2f} kg, {r['P']:4.0f} W, {r['t']:4.1f} min, poussée/poids {r['tw']:.1f}") for r in bons[:5]]
r = max((r for r in L if r["tw"] >= MARGE), key=lambda r: r["t"]); print(f"la plus endurante : {r['txt']}, {r['m']:.2f} kg, {r['t']:.0f} min")
r = max((r for r in L if r["tw"] < 1.3), key=lambda r: r["t"]); print(f"un piège : {r['txt']}, {r['t']:.0f} min sur le papier, mais poussée/poids {r['tw']:.2f} : la première rafale le fait tomber")
