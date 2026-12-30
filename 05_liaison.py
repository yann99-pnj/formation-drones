import numpy as np
def fspl(d, f): return 20 * np.log10(d) + 20 * np.log10(f) - 147.55                       # affaiblissement en espace libre, d en m, f en Hz
def portee(P, G, sens, f, marge=12): return 10 ** ((P + G - sens - marge + 147.55 - 20 * np.log10(f)) / 20)
print("liaison            fréquence   puissance  sensibilité  portée théorique avec 12 dB de marge")
for nom, f, P, G, S in (("vidéo numérique", 5.8e9, 25, 5, -85), ("télécommande", 2.4e9, 20, 4, -105), ("télémétrie LoRa", 868e6, 14, 4, -120)): print(f"{nom:18s} {f / 1e9:5.2f} GHz  {P:4d} dBm   {S:5d} dBm   {portee(P, G, S, f) / 1000:7.1f} km")
print("doubler la distance coûte", round(fspl(2000, 2.4e9) - fspl(1000, 2.4e9), 1), "dB ; passer de 2,4 à 5,8 GHz aussi, presque :", round(fspl(1000, 5.8e9) - fspl(1000, 2.4e9), 1), "dB")

# Une trame MAVLink 2 : le message HEARTBEAT, octet par octet
def crc(d, extra):
    c = 0xFFFF
    for o in d + bytes([extra]): t = (o ^ c) & 255; t ^= (t << 4) & 255; c = (c >> 8) ^ (t << 8) ^ (t << 3) ^ (t >> 4)
    return c & 0xFFFF
charge = (0).to_bytes(4, "little") + bytes([2, 3, 81, 4, 3]); corps = bytes([len(charge), 0, 0, 7, 1, 1]) + (0).to_bytes(3, "little") + charge; c = crc(corps, 50); trame = bytes([0xFD]) + corps + c.to_bytes(2, "little")
print("\nHEARTBEAT :", trame.hex(" ")); print("  fd début | 09 longueur | 00 00 options | 07 numéro | 01 système | 01 composant | 00 00 00 message n° 0 | charge | somme de contrôle")
abime = bytearray(trame); abime[12] ^= 1; print("un bit changé en vol : somme", "acceptée" if crc(bytes(abime[1:-2]), 50) == c else "refusée, la trame est jetée")
