"""
Hafta 4 - Görev 2: Prewitt filtresi  [[-1 -1 -1], [0 0 0], [1 1 1]]

Bu kernel y yönündeki (yukarıdan aşağı) parlaklık değişimini ölçer, yani
görüntüdeki YATAY kenarları bulur. Filtreden önce görüntü 5x5 Gauss (sigma=1)
ile hafifçe yumuşatılır. Kıyas için Gauss'suz sonuç da üretilir.
"""
import os
import sys
import cv2
import numpy as np

KLASOR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(KLASOR))
from ortak import gri_oku, gauss, uygula, olcekle, panel, goster, PREWITT_Y  # noqa: E402

ESIK = 80  # ikili kenar haritası için |gradyan| eşiği (ham filtre çıktısı biriminde)


def main():
    gri = gri_oku()
    yumusak = gauss(gri)

    gy_ham = uygula(gri, PREWITT_Y)        # Gauss'suz
    gy = uygula(yumusak, PREWITT_Y)        # Gauss + Prewitt

    gy_ham_g = olcekle(gy_ham)
    gy_g = olcekle(gy)
    ikili = np.where(np.abs(gy) > ESIK, 255, 0).astype(np.uint8)

    print("=" * 60)
    print("   HAFTA 4 - GOREV 2: Prewitt [[-1-1-1],[000],[111]] (yatay kenarlar)")
    print("=" * 60)
    print("Kernel:\n", PREWITT_Y.astype(int))
    print(f"Ham Prewitt   : min={gy_ham.min():.0f}  max={gy_ham.max():.0f}")
    print(f"Gauss+Prewitt : min={gy.min():.0f}  max={gy.max():.0f}")
    # Aynı eşikte kaç piksel "kenar" çıkıyor? Gauss yoksa gürültü de kenar sayılır.
    print(f"Esik ({ESIK}) ustu piksel orani  ham: %{100*np.mean(np.abs(gy_ham)>ESIK):.1f}"
          f"   gauss: %{100*np.mean(np.abs(gy)>ESIK):.1f}")

    # İşaretli gösterim: pozitif (üst karanlık, alt aydınlık) beyaz, negatif siyah, 0 gri
    isaretli = np.clip(128 + gy / np.abs(gy).max() * 127, 0, 255).astype(np.uint8)

    cv2.imwrite(os.path.join(KLASOR, "prewitt_y.png"), gy_g)
    cv2.imwrite(os.path.join(KLASOR, "prewitt_y_ikili.png"), ikili)
    p = panel([
        [(gri, "Orijinal"), (yumusak, "Gauss 5x5 s=1"), (isaretli, "Gauss+Prewitt (isaretli)")],
        [(gy_ham_g, "Prewitt Y (Gauss YOK)"), (gy_g, "Prewitt Y (Gauss VAR)"), (ikili, f"Gauss+Prewitt |g| > {ESIK}")],
    ])
    cv2.imwrite(os.path.join(KLASOR, "karsilastirma.png"), p)
    print("Kaydedildi: prewitt_y.png, prewitt_y_ikili.png, karsilastirma.png")
    goster({"Gorev 2 - Prewitt Y": p})


if __name__ == "__main__":
    main()
