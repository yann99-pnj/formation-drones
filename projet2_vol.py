"""Simulateur de vol à six degrés de liberté : physique, capteurs bruités, et quatre boucles en cascade."""
import numpy as np
from importlib import import_module
mel = import_module("03_melange"); g, m, J = 9.81, 1.2, np.array([.011, .011, .02])
def rot(q): w, x, y, z = q; return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)], [2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)], [2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)]])
def deriver(q, w): a, b, c, d = q; p, r, s = w; return .5 * np.array([-b * p - c * r - d * s, a * p + c * s - d * r, a * r - b * s + d * p, a * s + b * r - c * p])

class Pilote:
    """Position → vitesse → inclinaison → vitesse de rotation → couples. Chaque boucle est plus rapide que celle qui la commande."""
    def __init__(s, gains=1.): s.i = np.zeros(3); s.iv = np.zeros(3); s.k = gains; s.w0 = np.zeros(3); s.T, s.qd = m * g, np.array([1., 0, 0, 0])
    def lent(s, p, v, cible, dt):                         # 50 Hz
        vc = np.clip(1.1 * (cible - p), [-6, -6, -2], [6, 6, 3]); e = vc - v; s.iv = np.clip(s.iv + .6 * e * dt, -3, 3); a = np.clip(2.5 * e + s.iv, [-5, -5, -4], [5, 5, 6])
        z = a + [0, 0, g]; s.T = m * np.linalg.norm(z); z /= np.linalg.norm(z); ax = np.cross([0, 0, 1], z); q = np.r_[1 + z[2], ax]; s.qd = q / np.linalg.norm(q)      # cap constant
    def rapide(s, q, w, dt):                              # 500 Hz
        a, b = q[0], -q[1:]; e = np.r_[a * s.qd[0] - b @ s.qd[1:], a * s.qd[1:] + s.qd[0] * b + np.cross(b, s.qd[1:])]; er = 2 * e[1:] * (1 if e[0] >= 0 else -1)
        wc = np.array([9, 9, 3]) * er; ew = wc - w; s.i = np.clip(s.i + ew * dt, -.5, .5); d = (w - s.w0) / dt; s.w0 = w.copy()
        return s.k * J * (22 * ew + 30 * s.i) - J * .12 * d
def voler(cibles, T=12., vent=0., rafale=0., panne=None, gains=1., bruit=True, dt=.002, retard=.03):
    r = np.random.default_rng(1); p, v, q, w, f = np.zeros(3), np.zeros(3), np.array([1., 0, 0, 0]), np.zeros(3), np.full(4, m * g / 4); C = Pilote(gains); L = []; cap = np.zeros(4); u = f.copy(); air = 0.
    for k in range(int(T / dt)):
        t = k * dt; c = next(x for tt, x in reversed(cibles) if t >= tt)
        if k % 10 == 0: C.lent(p + r.normal(0, .02, 3) * bruit, v + r.normal(0, .05, 3) * bruit, np.array(c, float), .02)
        u = mel.melanger(C.T, *C.rapide(q, w + r.normal(0, .01, 3) * bruit, dt)); f += dt / retard * (u - f)       # les moteurs répondent en 30 ms
        if panne and t > panne: f[0] = 0.
        air += dt * (-air / .8) + rafale * np.sqrt(dt * 2 / .8) * r.normal(); W = np.array([vent + air, 0, 0]); R = rot(q); To, *M = mel.M @ f
        v = v + dt * (R @ [0, 0, To / m] - [0, 0, g] - .25 * (v - W) * np.linalg.norm(v - W) * .12 / m - .15 * (v - W) / m); p = p + dt * v
        w = w + dt * ((np.array(M) - np.cross(w, J * w)) / J); q = q + dt * deriver(q, w); q /= np.linalg.norm(q); L.append(np.r_[t, p, np.degrees(np.arccos(np.clip(rot(q)[2, 2], -1, 1))), c])
        if p[2] < -.5 and t > 1: break
    return np.array(L)
if __name__ == "__main__":
    M = [(0, (0, 0, 5)), (4, (8, 0, 5))]
    def bilan(nom, L):
        e = np.linalg.norm(L[:, 1:4] - L[:, 5:8], axis=1); fin = L[:, 0] > 10
        if L[-1, 0] < 11.9: print(f"{nom:36s} CHUTE à t = {L[-1, 0]:.1f} s, incliné de {L[-1, 4]:.0f}°"); return
        a = L[L[:, 0] >= 4]; ea = np.abs(a[:, 1] - 8); r = a[np.nonzero(ea > .4)[0][-1], 0] - 4; print(f"{nom:36s} 8 m en {r:.1f} s, dépassement {100 * max(0, a[:, 1].max() / 8 - 1):.0f} %, inclinaison max {L[:, 4].max():.0f}°, écart final {100 * e[fin].mean():.0f} cm")
    bilan("air calme", voler(M)); bilan("vent de 8 m/s", voler(M, vent=8)); bilan("vent de 8 m/s et rafales", voler(M, vent=8, rafale=3))
    bilan("gains de rotation divisés par 10", voler(M, gains=.1)); bilan("gains de rotation multipliés par 10", voler(M, gains=10)); bilan("moteurs lents (200 ms)", voler(M, retard=.2)); bilan("un moteur s'arrête à 6 s", voler(M, panne=6))
