"""
Hafta 12 - Görev 1: Fikstürde tek parça bulma (6 matchTemplate yöntemi)

fikstur_A.png (ödev) ve karşılaştırma için fikstur_B.png üzerinde sablon_parca.png aranır; her yöntem için minMaxLoc ile
en iyi konum bulunur (SQDIFF yöntemlerinde minimum, diğerlerinde maksimum).
Bulunan konum doğru cevaptaki "dolu ve düz takılmış" bir cebin merkezine
5 pikselden yakınsa DOĞRU sayılır.
"""
import os
import sys
import cv2
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from ortak import gri_oku, json_oku

KLASOR = os.path.dirname(os.path.abspath(__file__))
YONTEMLER = ["TM_SQDIFF", "TM_SQDIFF_NORMED", "TM_CCORR",
             "TM_CCORR_NORMED", "TM_CCOEFF", "TM_CCOEFF_NORMED"]


def calistir(resim_ad):
    print(f"--- {resim_ad}")
    resim = gri_oku(f"{resim_ad}.png")
    sablon = gri_oku("sablon_parca.png")
    sh, sw = sablon.shape
    cevap = json_oku(f"{resim_ad}_dogru_cevap.json")
    dogru_cepler = np.array([c["merkez_xy"] for c in cevap["cepler"]
                             if c["durum"] == "dolu" and "aci_derece" not in c])
    bos_cep = next(c["merkez_xy"] for c in cevap["cepler"] if c["durum"] == "bos")

    fig, ax = plt.subplots(2, 6, figsize=(26, 8))
    for i, ad in enumerate(YONTEMLER):
        yontem = getattr(cv2, ad)
        skor = cv2.matchTemplate(resim, sablon, yontem)
        mn, mx, mnk, mxk = cv2.minMaxLoc(skor)
        sqdiff = yontem in (cv2.TM_SQDIFF, cv2.TM_SQDIFF_NORMED)
        sol_ust = mnk if sqdiff else mxk
        deger = mn if sqdiff else mx
        merkez = np.array([sol_ust[0] + sw / 2, sol_ust[1] + sh / 2])
        uzaklik = np.min(np.linalg.norm(dogru_cepler - merkez, axis=1))
        dogru = uzaklik < 5
        # Ayırt edicilik: boş bir cepteki skor, en iyi skora ne kadar yakın?
        bx, by = bos_cep[0] - sw // 2, bos_cep[1] - sh // 2
        bos_deger = skor[by, bx]
        print(f"{ad:18s} en iyi merkez=({merkez[0]:5.1f},{merkez[1]:5.1f}) "
              f"değer={deger:.4g}  en yakın doğru cebe {uzaklik:6.1f} px -> "
              f"{'DOĞRU' if dogru else 'YANLIŞ'}   | boş cepteki değer={bos_deger:.4g}")

        ax[0, i].imshow(skor, cmap="jet")
        ax[0, i].set_title(f"{ad}\n({'min' if sqdiff else 'max'} aranır)")
        renkli = cv2.cvtColor(resim, cv2.COLOR_GRAY2RGB)
        r = (0, 200, 0) if dogru else (255, 0, 0)
        cv2.rectangle(renkli, sol_ust, (sol_ust[0] + sw, sol_ust[1] + sh), r, 4)
        ax[1, i].imshow(renkli)
        ax[1, i].set_title(f"{'DOĞRU' if dogru else 'YANLIŞ'}  ({merkez[0]:.0f},{merkez[1]:.0f})",
                           color="green" if dogru else "red")
        for a in ax[:, i]:
            a.axis("off")
    plt.tight_layout()
    plt.savefig(os.path.join(KLASOR, f"skor_haritalari_{resim_ad[-1]}.png"), dpi=70)


def main():
    calistir("fikstur_A")   # ödevde istenen
    calistir("fikstur_B")   # karşılaştırma: eğimli ışık, vinyet, gürültü


if __name__ == "__main__":
    main()
