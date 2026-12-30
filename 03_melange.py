"""Mélangeur d'un quadrirotor en X : quatre ordres vers quatre moteurs, et ce qui arrive quand un moteur sature."""
import numpy as np
np.set_printoptions(precision=2, suppress=True)
l, k = .16, .016                                         # demi-écart entre moteurs (m), couple de traînée / poussée (m)
#            avant-droit  arrière-gauche  avant-gauche  arrière-droit   (les deux premiers tournent dans un sens, les deux autres dans l'autre)
M = np.array([[1, 1, 1, 1], [-l, l, l, -l], [-l, l, -l, l], [k, k, -k, -k]])       # poussée, roulis, tangage, lacet
INV = np.linalg.inv(M)
def melanger(T, r, p, y, fmax=8., priorite=True):
    f = INV @ [T, r, p, y]
    if priorite:                                         # garder l'attitude ; sacrifier d'abord le lacet, puis l'altitude
        a, b = INV @ [0, r, p, 0], INV @ [0, 0, 0, y]
        if np.ptp(a) > fmax: a *= fmax / np.ptp(a)
        s = 1.
        while s > 0 and np.ptp(a + s * b) > fmax: s -= .02
        c = a + max(s, 0) * b; f = c + np.clip(T / 4, -c.min(), fmax - c.max())
    return np.clip(f, 0, fmax)
if __name__ == "__main__":
    for nom, o in (("vol sur place", (12, 0, 0, 0)), ("roulis à droite", (12, -.3, 0, 0)), ("tangage", (12, 0, .3, 0)), ("lacet", (12, 0, 0, .05)), ("lacet, même couple que le roulis", (12, 0, 0, .3))): print(f"{nom:34s} poussées {INV @ o} N")
    o = (28, 1., 0, .1)
    for p in (False, True): f = melanger(*o, priorite=p); print(f"demande excessive, {'avec' if p else 'sans'} priorités : poussées {f}, obtenu : poussée {(M @ f)[0]:.1f}, roulis {(M @ f)[1]:.2f} sur 1,00")
