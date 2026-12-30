import numpy as np
rho, g = 1.225, 9.81
Ct, Cp = .11, .045                                       # hélice courante, valeurs mesurées typiques
def helice(D, n): return Ct * rho * n ** 2 * D ** 4, Cp * rho * n ** 3 * D ** 5         # poussée (N), puissance (W)
def ideale(T, D): return T ** 1.5 / np.sqrt(2 * rho * np.pi * D ** 2 / 4)               # le minimum imposé par la physique
m = 1.2; T = m * g / 4; print(f"drone de {m} kg : chaque hélice doit porter {T:.2f} N")
for pouces in (5, 8, 10, 13):
    D = pouces * .0254; n = np.sqrt(T / Ct / rho / D ** 4); P = helice(D, n)[1]; print(f"  hélice de {pouces:2d} pouces : {60 * n:6.0f} tr/min, {4 * P:4.0f} W pour voler sur place, {1000 * m / 4 / P:4.1f} g/W, rendement {100 * ideale(T, D) / P:.0f} %")
D = .254; print("doubler la vitesse de rotation : poussée x", round(helice(D, 200)[0] / helice(D, 100)[0]), ", puissance x", round(helice(D, 200)[1] / helice(D, 100)[1]))
print("à 3000 m d'altitude, l'air pèse 0,91 kg/m³ : il faut tourner", f"{100 * (np.sqrt(1.225 / .91) - 1):.0f} % plus vite et {100 * (np.sqrt(1.225 / .91) - 1):.0f} % de puissance en plus")
