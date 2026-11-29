"""Hafta 5 - Görev 4: Renk uzayı dönüşümlerini kendimiz yazıp OpenCV ile sayısal kıyaslama.

  BGR -> HSV     (8 bit: H 0-180, S 0-255, V 0-255)
  BGR -> YCrCb
  BGR -> XYZ

Dönüşüm fonksiyonları bir tabloda tutulur (C++'taki fonksiyon pointer dizisinin
Python karşılığı: fonksiyonlar birer değişken gibi listeye konur ve döngüde çağrılır).
OpenCV uint8 görüntülerde tam sayı (sabit noktalı) aritmetik kullandığı için aynı
tam sayı hesap yapılır; böylece hata 0 çıkar. Test hem fotoğrafta hem de
16.7 milyon rengin TAMAMINI içeren bir görüntüde yapılır.
"""
import os
import cv2
import numpy as np

KLASOR = os.path.dirname(os.path.abspath(__file__))


def kanallar(img):
    return [img[..., i].astype(np.int64) for i in range(3)]   # b, g, r


def bgr2hsv(img):
    b, g, r = kanallar(img)
    v = np.maximum(np.maximum(r, g), b)
    vmin = np.minimum(np.minimum(r, g), b)
    diff = v - vmin

    # OpenCV, bölme yerine önceden hesaplanmış tablolarla çarpar (12 bit sabit nokta)
    idx = np.arange(256)
    sdiv = np.zeros(256, np.int64); sdiv[1:] = np.rint((255 << 12) / idx[1:])
    hdiv = np.zeros(256, np.int64); hdiv[1:] = np.rint((180 << 12) / (6.0 * idx[1:]))

    s = (diff * sdiv[v] + (1 << 11)) >> 12
    # Ton: hangi kanal en büyükse ona göre (R öncelikli, sonra G, sonra B)
    h = np.where(v == r, g - b, np.where(v == g, 2 * diff + b - r, 4 * diff + r - g))
    h = (h * hdiv[diff] + (1 << 11)) >> 12
    h = np.where(h < 0, h + 180, h)
    return np.stack([h, s, v], -1).astype(np.uint8)


def bgr2ycrcb(img):
    b, g, r = kanallar(img)
    # Dikkat: OpenCV YCrCb için Y'yi 14 bit katsayılarla hesaplıyor (gri dönüşümde 15 bit)
    y = (r * 4899 + g * 9617 + b * 1868 + (1 << 13)) >> 14
    # Cr = (R - Y) * 0.713 + 128 ,  Cb = (B - Y) * 0.564 + 128   (14 bit sabit nokta)
    cr = ((r - y) * 11682 + (128 << 14) + (1 << 13)) >> 14
    cb = ((b - y) * 9241 + (128 << 14) + (1 << 13)) >> 14
    return np.clip(np.stack([y, cr, cb], -1), 0, 255).astype(np.uint8)


XYZ_M = np.array([[0.412453, 0.357580, 0.180423],
                  [0.212671, 0.715160, 0.072169],
                  [0.019334, 0.119193, 0.950227]])


def bgr2xyz(img):
    b, g, r = kanallar(img)
    m = np.rint(XYZ_M * (1 << 12)).astype(np.int64)                    # 12 bit sabit nokta
    out = [(r * m[i, 0] + g * m[i, 1] + b * m[i, 2] + (1 << 11)) >> 12 for i in range(3)]
    return np.clip(np.stack(out, -1), 0, 255).astype(np.uint8)


# "Fonksiyon pointer" tablosu: (ad, kendi fonksiyonumuz, OpenCV kodu)
DONUSUMLER = [
    ("HSV", bgr2hsv, cv2.COLOR_BGR2HSV),
    ("YCrCb", bgr2ycrcb, cv2.COLOR_BGR2YCrCb),
    ("XYZ", bgr2xyz, cv2.COLOR_BGR2XYZ),
]


def tum_renkler():
    v = np.arange(256 ** 3, dtype=np.uint32)
    return np.stack([(v >> 16) & 255, (v >> 8) & 255, v & 255], -1).astype(np.uint8).reshape(4096, 4096, 3)


def main():
    foto = cv2.imread(os.path.join(KLASOR, "..", "goruntu.jpg"))
    hepsi = tum_renkler()
    print(f"{'Donusum':8s} | {'Foto SAD':>9} {'max':>4} | {'16.7M renk SAD':>15} {'max':>4}")
    for ad, fonk, kod in DONUSUMLER:
        sonuc = []
        for img in (foto, hepsi):
            fark = np.abs(fonk(img).astype(np.int64) - cv2.cvtColor(img, kod).astype(np.int64))
            sonuc += [fark.sum(), fark.max()]
        print(f"{ad:8s} | {sonuc[0]:9d} {sonuc[1]:4d} | {sonuc[2]:15d} {sonuc[3]:4d}")
        cv2.imwrite(os.path.join(KLASOR, f"kendi_{ad.lower()}.png"), fonk(foto))


if __name__ == "__main__":
    main()
