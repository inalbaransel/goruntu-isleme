"""
Hafta 4 - Görev 3: 3x3 yatay ve dikey Sobel filtreleri

  Sobel X = [[-1 0 1], [-2 0 2], [-1 0 1]]   -> x türevi -> dikey kenarlar
  Sobel Y = [[-1 -2 -1], [0 0 0], [1 2 1]]   -> y türevi -> yatay kenarlar

Gradyan büyüklüğü |G| = sqrt(Gx^2 + Gy^2) ile iki yön birleştirilir.
Filtreden önce görüntü 5x5 Gauss (sigma=1) ile hafifçe yumuşatılır.
Kendi filter2D sonucumuz cv2.Sobel ile de doğrulanır.
"""
import os
import sys
import cv2
import numpy as np

KLASOR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(KLASOR))
from ortak import (gri_oku, gauss, uygula, olcekle, gradyan_buyuklugu,  # noqa: E402
                   panel, goster, SOBEL_X, SOBEL_Y)

ESIK = 100  # |G| eşiği (ham filtre çıktısı biriminde)


def main():
    gri = gri_oku()
    yumusak = gauss(gri)

    gx = uygula(yumusak, SOBEL_X)
    gy = uygula(yumusak, SOBEL_Y)
    g = gradyan_buyuklugu(gx, gy)
    g_ham = gradyan_buyuklugu(uygula(gri, SOBEL_X), uygula(gri, SOBEL_Y))

    # Doğrulama: OpenCV'nin hazır Sobel'i ile aynı sonucu vermeli
    cv_gx = cv2.Sobel(yumusak.astype(np.float32), cv2.CV_32F, 1, 0, ksize=3,
                      borderType=cv2.BORDER_REPLICATE)
    fark = np.abs(cv_gx - gx).max()

    # Kenar yönü (derece) -> renk ile göster (HSV: ton = yön, parlaklık = büyüklük)
    aci = (np.degrees(np.arctan2(gy, gx)) + 180) / 2          # 0..180 (OpenCV hue aralığı)
    hsv = np.zeros((*gri.shape, 3), np.uint8)
    hsv[..., 0] = aci.astype(np.uint8)
    hsv[..., 1] = 255
    hsv[..., 2] = olcekle(g)
    yon_renkli = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)

    ikili = np.where(g > ESIK, 255, 0).astype(np.uint8)

    print("=" * 60)
    print("   HAFTA 4 - GOREV 3: Sobel X / Sobel Y / |G|")
    print("=" * 60)
    print("Sobel X:\n", SOBEL_X.astype(int))
    print("Sobel Y:\n", SOBEL_Y.astype(int))
    print(f"cv2.Sobel ile max fark : {fark:.4f}  (0 ise kendi filtremiz dogru)")
    print(f"|G| araligi (Gauss)    : 0 - {g.max():.0f}")
    print(f"|G|>{ESIK} piksel orani  ham: %{100*np.mean(g_ham>ESIK):.1f}   gauss: %{100*np.mean(g>ESIK):.1f}")

    cv2.imwrite(os.path.join(KLASOR, "sobel_x.png"), olcekle(gx))
    cv2.imwrite(os.path.join(KLASOR, "sobel_y.png"), olcekle(gy))
    cv2.imwrite(os.path.join(KLASOR, "sobel_buyukluk.png"), olcekle(g))
    cv2.imwrite(os.path.join(KLASOR, "sobel_ikili.png"), ikili)
    p = panel([
        [(gri, "Orijinal"), (olcekle(gx), "Gauss+Sobel X (dikey)"), (olcekle(gy), "Gauss+Sobel Y (yatay)")],
        [(olcekle(g_ham), "|G| Gauss YOK"), (olcekle(g), "|G| Gauss VAR"), (ikili, f"|G| > {ESIK}")],
    ])
    cv2.imwrite(os.path.join(KLASOR, "karsilastirma.png"), p)
    cv2.imwrite(os.path.join(KLASOR, "sobel_yon.png"), yon_renkli)
    print("Kaydedildi: sobel_x.png, sobel_y.png, sobel_buyukluk.png, sobel_ikili.png, "
          "sobel_yon.png, karsilastirma.png")
    goster({"Gorev 3 - Sobel": p})


if __name__ == "__main__":
    main()
