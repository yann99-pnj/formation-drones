"""Estimer l'inclinaison : gyroscope seul, accéléromètre seul, filtre complémentaire."""
import numpy as np
r = np.random.default_rng(0); dt, N = .002, 30000; t = np.arange(N) * dt
vrai = 15 * np.sin(.8 * t) * (t % 20 < 12); w = np.gradient(vrai, dt)
gyro = w + 1.5 + r.normal(0, 1.5, N)                     # un biais de 1,5 °/s
acc_lat = np.where((t > 25) & (t < 30), 3., 0.)          # cinq secondes d'accélération latérale
acc = vrai + np.degrees(np.arctan(acc_lat / 9.81)) + r.normal(0, 6, N)       # les moteurs font vibrer
rms = lambda e, m=slice(None): np.sqrt((e[m] ** 2).mean()); calme = (t < 25) | (t > 35); pousse = (t > 25) & (t < 30)
g = np.cumsum(gyro) * dt; print(f"gyroscope seul        : erreur {rms(g - vrai):5.1f}°, elle atteint {abs(g - vrai)[-1]:.0f}° en une minute")
print(f"accéléromètre seul    : erreur {rms(acc - vrai):5.1f}°")
for tau in (.1, 1., 10.):
    e, b, L = 0., 0., np.empty(N); al = tau / (tau + dt)
    for k in range(N): p = al * (e + (gyro[k] - b) * dt) + (1 - al) * acc[k]; b -= .02 * (acc[k] - p) * dt * (tau > .5); e = p; L[k] = e      # b : biais appris lentement
    print(f"complémentaire {tau:4.1f} s  : erreur {rms(L - vrai, calme):5.1f}° en temps normal, {rms(L - vrai, pousse):5.1f}° pendant l'accélération")
