import numpy as np
rho, g = 1.225, 9.81
def vol(m_bat, m_sec=.75, D=.254, wh_kg=180, rend=.55, annexe=8):
    """Durée de vol sur place. rend : hélice x moteur x variateur. On garde 20 % de batterie."""
    m = m_sec + m_bat; P = 4 * (m * g / 4) ** 1.5 / np.sqrt(2 * rho * np.pi * D ** 2 / 4) / rend + annexe; return .8 * wh_kg * m_bat / P * 60, P, m
print("batterie   masse totale   puissance   durée")
for b in (.1, .2, .4, .8, 1.5, 3.): t, P, m = vol(b); print(f" {1000 * b:5.0f} g      {m:.2f} kg     {P:5.0f} W   {t:5.1f} min")
B = np.linspace(.05, 6, 1000); t = [vol(b)[0] for b in B]; print(f"durée maximale {max(t):.0f} min avec {B[int(np.argmax(t))]:.1f} kg de batterie, soit deux fois la masse du reste ; 90 % de ce maximum dès {B[np.argmax(np.array(t) > .9 * max(t))]:.2f} kg")
print(f"100 g de charge en plus, batterie de 400 g : {vol(.4)[0]:.1f} → {vol(.4, .85)[0]:.1f} min")
print("\nchute de tension d'une batterie 4S de 5000 mAh, 20 milliohms au total")
for I in (10, 40, 100): print(f"  {I:3d} A ({I / 5:.0f} C) : {16.0 - .02 * I:.1f} V, perte de {.02 * I * I:.0f} W dans la batterie")
