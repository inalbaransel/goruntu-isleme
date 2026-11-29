"""Hafta 5 - Görev 1: Renkli görüntüyü OpenCV ile oku, her kanal için ayrı histogram çıkar."""
import os
import cv2
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

KLASOR = os.path.dirname(os.path.abspath(__file__))
img = cv2.imread(os.path.join(KLASOR, "..", "goruntu.jpg"))   # OpenCV: B, G, R sırası
print("Boyut:", img.shape)

fig, ax = plt.subplots(1, 3, figsize=(14, 3.5))
for i, (ad, renk) in enumerate([("Mavi (B)", "b"), ("Yesil (G)", "g"), ("Kirmizi (R)", "r")]):
    hist = cv2.calcHist([img], [i], None, [256], [0, 256]).ravel()
    ax[i].bar(range(256), hist, color=renk, width=1)
    ax[i].set_title(ad); ax[i].set_xlim(0, 255)
    print(f"{ad:12s} ortalama={img[..., i].mean():6.1f}  en sik deger={hist.argmax():3d}")
plt.tight_layout()
plt.savefig(os.path.join(KLASOR, "histogramlar.png"), dpi=90)
print("Kaydedildi: histogramlar.png")
