"""Mission de cartographie : hauteur, lignes de vol, nombre de photos et de batteries pour un champ quelconque."""
import numpy as np
CHAMP = np.array([(0, 0), (420, 60), (380, 330), (150, 390), (-40, 250)], float)           # mètres
CAP, FOC, PX = (13.2, 8.8), 8.8, (5472, 3648)                                             # capteur (mm), focale (mm), pixels
GSD, AVANT, COTE, V, AUTONOMIE, VENT, VAIR = .025, .75, .65, 8., 18., 5., 14.            # 2,5 cm par pixel ; recouvrements ; m/s ; minutes utiles ; vent ; vitesse max dans l'air
h = GSD * PX[0] * FOC / CAP[0]; lx, ly = GSD * PX[0], GSD * PX[1]; pas, inter = ly * (1 - AVANT), lx * (1 - COTE)
S = abs(np.cross(np.c_[CHAMP, np.zeros(5)], np.c_[np.roll(CHAMP, -1, 0), np.zeros(5)])[:, 2].sum()) / 2
print(f"hauteur {h:.0f} m ; une photo couvre {lx:.0f} x {ly:.0f} m ; une photo tous les {pas:.0f} m, une ligne tous les {inter:.0f} m ; champ de {S / 1e4:.1f} hectares")
print(f"cadence : une photo toutes les {pas / V:.1f} s ; flou de bougé à 1/1000 s : {V / 1000 / GSD:.2f} pixel, à 1/200 s : {V / 200 / GSD:.1f} pixel")
def lignes(a):
    c, s = np.cos(a), np.sin(a); P = CHAMP @ np.array([[c, -s], [s, c]]); L = []; y0, y1 = P[:, 1].min(), P[:, 1].max(); n = int(np.ceil((y1 - y0) / inter)); 
    for k in range(n):
        y = y0 + (y1 - y0) * (k + .5) / n; X = []
        for A, B in zip(P, np.roll(P, -1, 0)):
            if (A[1] - y) * (B[1] - y) < 0: X.append(A[0] + (B[0] - A[0]) * (y - A[1]) / (B[1] - A[1]))
        x0, x1 = min(X) - ly / 2, max(X) + ly / 2; L.append(((x0, y), (x1, y)) if k % 2 == 0 else ((x1, y), (x0, y)))
    return [np.array(l) @ np.array([[c, s], [-s, c]]) for l in L]
def temps(L, vent=0., dirv=0.):
    t = d = 0.; w = vent * np.array([np.cos(dirv), np.sin(dirv)]); p = None
    for l in L:
        for A, B in (((p, l[0]),) if p is not None else ()) + ((l[0], l[1]),):
            D = np.linalg.norm(B - A); u = (B - A) / max(D, 1e-9); wl, wt = w @ u, w @ [-u[1], u[0]]; sol = min(V, wl + np.sqrt(max(VAIR ** 2 - wt ** 2, 0))); t += D / sol + 3; d += D                # 3 s par virage
        p = l[1]
    return t / 60, d
R = [(temps(lignes(np.radians(a)))[0], a) for a in range(0, 180, 5)]; (t0, a0), (t1, a1) = min(R), max(R); L = lignes(np.radians(a0)); t, d = temps(L)
print(f"meilleure direction {a0}° : {len(L)} lignes, {d / 1000:.1f} km, {t0:.1f} min ; la pire, {a1}° : {t1:.1f} min")
photos = sum(int(np.linalg.norm(l[1] - l[0]) / pas) + 1 for l in L); tv = max(temps(L, VENT, x)[0] for x in np.linspace(0, 2 * np.pi, 24)); fort = max(temps(L, 11, x)[0] for x in np.linspace(0, 2 * np.pi, 24))
print(f"{photos} photos, environ {photos * 8 / 1000:.1f} Go ; vent de {VENT:.0f} m/s : {tv:.1f} min ; vent de 11 m/s : {fort:.1f} min"); total = tv
def nb(t):
    n = 1
    while t / n + 2 + 1.5 > AUTONOMIE: n += 1             # 2 min de trajet et de montée, 1,5 min de réserve
    return n
print(f"batteries : {nb(total)} par vent modéré, {nb(fort)} par vent fort")
for g in (.01, .025, .05): print(f"  pour {100 * g:.1f} cm par pixel : voler à {g * PX[0] * FOC / CAP[0]:3.0f} m, environ {S / (g * PX[0] * (1 - COTE)) / V / 60:4.0f} min de lignes{'   au-dessus des 120 m autorisés en Europe' if g * PX[0] * FOC / CAP[0] > 120 else ''}")
