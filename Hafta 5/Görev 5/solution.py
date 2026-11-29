"""Hafta 5 - Görev 5: X-ışını bagaj görüntülerini gri tona çevirip güvenlik
operatörleri için yeniden renklendirme.

Kaggle "HUMS X-ray dataset" -> ThreadsRGB klasöründeki 5 görüntü bu klasördeki
ThreadsRGB/ altına konmalı (Kaggle girişi gerektirdiği için elle indirilir).

Akış (her görüntü için):
  1) BGR -> gri (Görev 3'teki ağırlıklı formül)
  2) CLAHE ile yerel kontrast artırma (yoğun bölgelerin içindeki detay görünsün)
  3) Kendi tasarladığımız "bagaj" paleti + kıyas için TURBO paleti ile renklendirme
  4) Orijinal | gri | bagaj paleti | TURBO yan yana kaydedilir
"""
import glob
import os
import cv2
import numpy as np

KLASOR = os.path.dirname(os.path.abspath(__file__))
GIRDI = os.path.join(KLASOR, "ThreadsRGB")
CIKTI = os.path.join(KLASOR, "sonuclar")


def bagaj_paleti():
    """256 elemanlı renk tablosu (LUT). X-ışınında KOYU = çok soğurulmuş = yoğun.

    Gri seviye -> renk (BGR) ara noktaları; aralar doğrusal enterpolasyon:
      0   siyah        : ışını tamamen durduran (kalın metal) -> en tehlikeli, en göze batan
      40  koyu mavi    : metal / yoğun inorganik (bıçak, silah, batarya)
      100 yeşil        : orta yoğunluk (karışık malzeme, plastik/cam)
      170 turuncu      : düşük yoğunluk organik (kumaş, gıda, patlayıcı şüphesi)
      235 açık sarı    : çok ince malzeme
      255 beyaz        : boş alan (arka plan)
    Bu, havalimanı tarayıcılarının alıştığı turuncu=organik / yeşil=karışık /
    mavi=metal geleneğine benzer; operatör renkleri yeniden öğrenmek zorunda kalmaz.
    """
    noktalar = [(0, (0, 0, 0)), (40, (160, 30, 0)), (100, (60, 170, 30)),
                (170, (0, 140, 255)), (235, (170, 235, 255)), (255, (255, 255, 255))]
    lut = np.zeros((256, 1, 3), np.uint8)
    for (x0, c0), (x1, c1) in zip(noktalar, noktalar[1:]):
        for x in range(x0, x1 + 1):
            t = (x - x0) / (x1 - x0)
            lut[x, 0] = [round(a + (b - a) * t) for a, b in zip(c0, c1)]
    return lut


def etiket(img, yazi):
    img = img.copy()
    cv2.rectangle(img, (0, 0), (img.shape[1], 26), (0, 0, 0), -1)
    cv2.putText(img, yazi, (6, 19), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1, cv2.LINE_AA)
    return img


def main():
    dosyalar = sorted(f for f in glob.glob(os.path.join(GIRDI, "*"))
                      if f.lower().endswith((".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff")))[:5]
    if not dosyalar:
        raise SystemExit(f"Goruntu bulunamadi. Kaggle'dan ThreadsRGB icindeki 5 resmi su klasore koy:\n  {GIRDI}")
    os.makedirs(CIKTI, exist_ok=True)
    lut = bagaj_paleti()
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))

    for yol in dosyalar:
        ad = os.path.splitext(os.path.basename(yol))[0]
        img = cv2.imread(yol)
        gri = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        gri_c = clahe.apply(gri)
        bagaj = cv2.LUT(cv2.cvtColor(gri_c, cv2.COLOR_GRAY2BGR), lut)
        turbo = cv2.applyColorMap(gri_c, cv2.COLORMAP_TURBO)

        # Orijinal renkli ile bizim renklendirmenin ton (hue) farkı
        h_org = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)[..., 0].astype(int)
        h_biz = cv2.cvtColor(bagaj, cv2.COLOR_BGR2HSV)[..., 0].astype(int)
        dh = np.minimum(np.abs(h_org - h_biz), 180 - np.abs(h_org - h_biz))
        print(f"{ad:30s} {img.shape[1]}x{img.shape[0]}  gri ort={gri.mean():5.1f}  "
              f"ortalama ton farki={dh.mean():5.1f} (0-90)")

        cv2.imwrite(os.path.join(CIKTI, f"{ad}_gri.png"), gri)
        cv2.imwrite(os.path.join(CIKTI, f"{ad}_bagaj.png"), bagaj)
        panel = np.hstack([etiket(img, "Orijinal"), etiket(cv2.cvtColor(gri, cv2.COLOR_GRAY2BGR), "Gri"),
                           etiket(bagaj, "Bagaj paleti"), etiket(turbo, "TURBO")])
        olcek = min(1.0, 1800 / panel.shape[1])
        cv2.imwrite(os.path.join(CIKTI, f"{ad}_panel.jpg"),
                    cv2.resize(panel, None, fx=olcek, fy=olcek, interpolation=cv2.INTER_AREA))

    # Paletin kendisi (renk çubuğu)
    cubuk = cv2.LUT(cv2.cvtColor(np.tile(np.arange(256, dtype=np.uint8), (40, 1)), cv2.COLOR_GRAY2BGR), lut)
    cv2.imwrite(os.path.join(KLASOR, "bagaj_paleti.png"), cv2.resize(cubuk, (512, 40), interpolation=cv2.INTER_NEAREST))
    print(f"Kaydedildi: {CIKTI}/  ve bagaj_paleti.png")


if __name__ == "__main__":
    main()
