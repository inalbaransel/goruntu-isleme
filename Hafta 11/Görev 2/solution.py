"""
Hafta 11 - Görev 2: LBP (Local Binary Patterns)

Kendi LBP'miz (3x3, 8 komşu): her komşu merkezden >= ise 1, değilse 0;
bitler saat yönünde (sol üstten başlayarak) 8 bitlik koda dizilir -> 0..255.
Karşılaştırma için scikit-image'ın 'uniform' LBP'si (P=8, R=1 -> 10 desen) da çizilir.
"""
import os
import cv2
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from skimage.feature import local_binary_pattern

KLASOR = os.path.dirname(os.path.abspath(__file__))
RESIM = os.path.join(KLASOR, "..", "goruntu.jpg")

# (dy, dx) sol üstten saat yönünde; ilk komşu en anlamlı bit
KOMSULAR = [(-1, -1), (-1, 0), (-1, 1), (0, 1), (1, 1), (1, 0), (1, -1), (0, -1)]


def lbp(gri):
    g = gri.astype(np.int16)
    p = np.pad(g, 1, mode="edge")
    h, w = g.shape
    kod = np.zeros((h, w), np.uint8)
    for i, (dy, dx) in enumerate(KOMSULAR):
        komsu = p[1 + dy:1 + dy + h, 1 + dx:1 + dx + w]
        kod |= ((komsu >= g).astype(np.uint8) << (7 - i))
    return kod


def main():
    gri = cv2.imread(RESIM, cv2.IMREAD_GRAYSCALE)
    if gri is None:
        raise SystemExit("goruntu.jpg okunamadı")

    kod = lbp(gri)
    cv2.imwrite(os.path.join(KLASOR, "lbp.png"), kod)

    uni = local_binary_pattern(gri, P=8, R=1, method="uniform")   # 0..9
    cv2.imwrite(os.path.join(KLASOR, "lbp_uniform.png"), (uni * 255 / 9).astype(np.uint8))

    hist = np.bincount(kod.ravel(), minlength=256) / kod.size
    hist_u = np.bincount(uni.astype(int).ravel(), minlength=10) / uni.size
    print("En sık 5 LBP kodu:", [(int(k), f"{hist[k]*100:.1f}%") for k in np.argsort(hist)[::-1][:5]])
    print("Uniform histogram (%):", np.round(hist_u * 100, 1))

    fig, ax = plt.subplots(2, 3, figsize=(15, 9))
    ax[0, 0].imshow(gri, cmap="gray"); ax[0, 0].set_title("Orijinal (gri)")
    ax[0, 1].imshow(kod, cmap="gray"); ax[0, 1].set_title("Kendi LBP (0-255)")
    ax[0, 2].imshow(uni, cmap="nipy_spectral"); ax[0, 2].set_title("Uniform LBP (P=8, R=1)")
    for a in ax[0]:
        a.axis("off")
    ax[1, 0].bar(range(256), hist, width=1.0); ax[1, 0].set_title("Kendi LBP histogramı (256 sele)")
    ax[1, 1].bar(range(10), hist_u); ax[1, 1].set_title("Uniform LBP histogramı (10 sele)")
    ax[1, 1].set_xticks(range(10))
    ax[1, 2].imshow(kod[180:280, 130:230], cmap="gray", interpolation="nearest")
    ax[1, 2].set_title("Kendi LBP - sol göz yakın plan"); ax[1, 2].axis("off")
    plt.tight_layout()
    plt.savefig(os.path.join(KLASOR, "karsilastirma.png"), dpi=90)


if __name__ == "__main__":
    main()
