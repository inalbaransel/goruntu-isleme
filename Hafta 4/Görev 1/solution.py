"""
Hafta 4 - Görev 1: Prewitt filtresi  [[-1 0 1], [-1 0 1], [-1 0 1]]

Bu kernel x yönündeki (soldan sağa) parlaklık değişimini ölçer, yani
görüntüdeki DİKEY kenarları bulur. Filtreden önce görüntü 5x5 Gauss (sigma=1)
ile hafifçe yumuşatılır. Kıyas için Gauss'suz sonuç da üretilir.
"""
import os
import sys
import cv2
import numpy as np

KLASOR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(KLASOR))
from ortak import gri_oku, gauss, uygula, olcekle, panel, goster, PREWITT_X  # noqa: E402

ESIK = 80  # ikili kenar haritası için |gradyan| eşiği (ham filtre çıktısı biriminde)


def main():
    gri = gri_oku()
    yumusak = gauss(gri)

    gx_ham = uygula(gri, PREWITT_X)        # Gauss'suz
    gx = uygula(yumusak, PREWITT_X)        # Gauss + Prewitt

    gx_ham_g = olcekle(gx_ham)
    gx_g = olcekle(gx)
    ikili = np.where(np.abs(gx) > ESIK, 255, 0).astype(np.uint8)

    print("=" * 60)
    print("   HAFTA 4 - GOREV 1: Prewitt [[-1 0 1]x3] (dikey kenarlar)")
    print("=" * 60)
    print("Kernel:\n", PREWITT_X.astype(int))
    print(f"Ham Prewitt   : min={gx_ham.min():.0f}  max={gx_ham.max():.0f}")
    print(f"Gauss+Prewitt : min={gx.min():.0f}  max={gx.max():.0f}")
    # Aynı eşikte kaç piksel "kenar" çıkıyor? Gauss yoksa gürültü de kenar sayılır.
    print(f"Esik ({ESIK}) ustu piksel orani  ham: %{100*np.mean(np.abs(gx_ham)>ESIK):.1f}"
          f"   gauss: %{100*np.mean(np.abs(gx)>ESIK):.1f}")

    # İşaretli gösterim: pozitif (karanlık->aydınlık) beyaz, negatif siyah, 0 gri
    isaretli = np.clip(128 + gx / np.abs(gx).max() * 127, 0, 255).astype(np.uint8)

    cv2.imwrite(os.path.join(KLASOR, "prewitt_x.png"), gx_g)
    cv2.imwrite(os.path.join(KLASOR, "prewitt_x_ikili.png"), ikili)
    p = panel([
        [(gri, "Orijinal"), (yumusak, "Gauss 5x5 s=1"), (isaretli, "Gauss+Prewitt (isaretli)")],
        [(gx_ham_g, "Prewitt X (Gauss YOK)"), (gx_g, "Prewitt X (Gauss VAR)"), (ikili, f"Gauss+Prewitt |g| > {ESIK}")],
    ])
    cv2.imwrite(os.path.join(KLASOR, "karsilastirma.png"), p)
    print("Kaydedildi: prewitt_x.png, prewitt_x_ikili.png, karsilastirma.png")
    goster({"Gorev 1 - Prewitt X": p})


if __name__ == "__main__":
    main()
