"""Hafta 5 - Görev 2: calcHist fonksiyonunu kendimiz yazıp her kanal için çalıştırıyoruz.
Sonuç cv2.calcHist ile karşılaştırılır (fark 0 olmalı)."""
import os
import cv2
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

KLASOR = os.path.dirname(os.path.abspath(__file__))


def kendi_calchist(kanal, bins=256):
    """Her pikselin değerini sayaç dizisinde 1 artırır (klasik döngü mantığı).
    Döngü yavaş olacağı için aynı işi np.add.at yapıyor: hist[deger] += 1"""
    hist = np.zeros(bins, np.int64)
    np.add.at(hist, kanal.ravel(), 1)
    return hist


def kendi_calchist_dongu(kanal, bins=256):
    """Aynı fonksiyonun açık döngülü hali (yalnızca doğrulama için, yavaş)."""
    hist = [0] * bins
    for deger in kanal.ravel().tolist():
        hist[deger] += 1
    return np.array(hist)


img = cv2.imread(os.path.join(KLASOR, "..", "goruntu.jpg"))
fig, ax = plt.subplots(1, 3, figsize=(14, 3.5))
for i, (ad, renk) in enumerate([("B", "b"), ("G", "g"), ("R", "r")]):
    h = kendi_calchist(img[..., i])
    h_dongu = kendi_calchist_dongu(img[..., i])
    h_cv = cv2.calcHist([img], [i], None, [256], [0, 256]).ravel()
    print(f"Kanal {ad}: toplam={h.sum()}  |kendi - cv2| toplami={np.abs(h - h_cv).sum():.0f}"
          f"  |dongu - cv2|={np.abs(h_dongu - h_cv).sum():.0f}")
    ax[i].bar(range(256), h, color=renk, width=1); ax[i].set_title(f"Kendi calcHist - {ad}")
plt.tight_layout()
plt.savefig(os.path.join(KLASOR, "kendi_histogramlar.png"), dpi=90)
print("Kaydedildi: kendi_histogramlar.png")
