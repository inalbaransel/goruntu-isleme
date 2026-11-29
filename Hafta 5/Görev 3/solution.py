"""Hafta 5 - Görev 3: RGB -> gri dönüşümü (OpenCV ve kendi fonksiyonumuz) + hata değeri.

Doğru dönüşüm basit ortalama (R+G+B)/3 DEĞİL, gözün renklere duyarlılığına göre
ağırlıklı toplamdır (ITU-R BT.601):  Y = 0.299 R + 0.587 G + 0.114 B
"""
import os
import cv2
import numpy as np

KLASOR = os.path.dirname(os.path.abspath(__file__))


def gri_float(img):
    """Formülün doğrudan hali (float hesap + yuvarlama)."""
    b, g, r = [img[..., i].astype(np.float64) for i in range(3)]
    return np.clip(np.rint(0.299 * r + 0.587 * g + 0.114 * b), 0, 255).astype(np.uint8)


def gri_sabit_nokta(img):
    """OpenCV'nin uint8 için yaptığı gibi tam sayı (sabit noktalı) hesap:
    katsayılar 2^15 ile çarpılıp tam sayıya çevrilir, sonuç 15 bit sağa kaydırılır.
    (Bu katsayılar 16.7 milyon rengin tamamında cv2 ile denendi: fark 0.)"""
    b, g, r = [img[..., i].astype(np.int32) for i in range(3)]
    R, G, B = 9798, 19235, 3735           # 0.299, 0.587, 0.114  x 32768 (toplam = 32768)
    return ((r * R + g * G + b * B + (1 << 14)) >> 15).astype(np.uint8)


def gri_ortalama(img):
    """YANLIŞ yöntem (kıyas için): kanalların düz ortalaması."""
    return (img.astype(np.uint16).sum(axis=2) // 3).astype(np.uint8)


img = cv2.imread(os.path.join(KLASOR, "..", "goruntu.jpg"))
cv_gri = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
for ad, f in [("Kendi (float formul)", gri_float), ("Kendi (sabit nokta)", gri_sabit_nokta),
              ("Duz ortalama (yanlis)", gri_ortalama)]:
    g = f(img)
    fark = np.abs(g.astype(np.int32) - cv_gri.astype(np.int32))
    print(f"{ad:22s}: hata (SAD) = {fark.sum():8d}   farkli piksel = {(fark > 0).sum():6d}   max fark = {fark.max()}")
    if ad.startswith("Kendi (sabit"):
        cv2.imwrite(os.path.join(KLASOR, "gri_kendi.png"), g)
cv2.imwrite(os.path.join(KLASOR, "gri_opencv.png"), cv_gri)
print("Kaydedildi: gri_opencv.png, gri_kendi.png")
