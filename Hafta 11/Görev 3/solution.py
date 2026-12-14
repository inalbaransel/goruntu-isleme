"""
Hafta 11 - Görev 3: HOG (Histogram of Oriented Gradients)

scikit-image hog(): 9 yön selesi, 8x8 hücre, 2x2 blok, L2-Hys normalizasyon.
visualize=True her hücrenin baskın gradyan yönlerini çizgi olarak gösterir.
"""
import os
import cv2
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from skimage.feature import hog
from skimage import exposure

KLASOR = os.path.dirname(os.path.abspath(__file__))
RESIM = os.path.join(KLASOR, "..", "goruntu.jpg")


def main():
    gri = cv2.imread(RESIM, cv2.IMREAD_GRAYSCALE)
    if gri is None:
        raise SystemExit("goruntu.jpg okunamadı")

    oz, hog_resmi = hog(gri, orientations=9, pixels_per_cell=(8, 8),
                        cells_per_block=(2, 2), block_norm="L2-Hys", visualize=True)
    hog_resmi = exposure.rescale_intensity(hog_resmi, out_range=(0, 255)).astype(np.uint8)
    cv2.imwrite(os.path.join(KLASOR, "hog.png"), hog_resmi)

    h, w = gri.shape
    hucre = (h // 8, w // 8)
    beklenen = (hucre[0] - 1) * (hucre[1] - 1) * 2 * 2 * 9
    print(f"Resim {w}x{h}, hücre ızgarası {hucre[1]}x{hucre[0]}")
    print(f"skimage HOG vektör boyu: {oz.size}  (beklenen {beklenen})")


    gx = cv2.Sobel(gri, cv2.CV_32F, 1, 0)
    gy = cv2.Sobel(gri, cv2.CV_32F, 0, 1)
    buyukluk = cv2.magnitude(gx, gy)

    fig, ax = plt.subplots(1, 3, figsize=(16, 5.8))
    ax[0].imshow(gri, cmap="gray"); ax[0].set_title("Orijinal")
    ax[1].imshow(buyukluk, cmap="gray"); ax[1].set_title("Gradyan büyüklüğü")
    ax[2].imshow(hog_resmi, cmap="gray"); ax[2].set_title("HOG (9 yön, 8x8 hücre)")
    for a in ax:
        a.axis("off")
    plt.tight_layout()
    plt.savefig(os.path.join(KLASOR, "karsilastirma.png"), dpi=90)


if __name__ == "__main__":
    main()
