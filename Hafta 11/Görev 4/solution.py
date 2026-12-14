"""
Hafta 11 - Görev 4: SIFT (Scale-Invariant Feature Transform)

cv2.SIFT_create() ile anahtar noktalar + 128 boyutlu tanımlayıcılar çıkarılır.
DRAW_RICH_KEYPOINTS: daire yarıçapı = ölçek, çizgi = baskın yön.
Ölçek/döndürme değişmezliğini göstermek için resim 45° döndürülüp 0.7x
küçültülerek eşleştirme yapılır.
"""
import os
import cv2
import numpy as np

KLASOR = os.path.dirname(os.path.abspath(__file__))
RESIM = os.path.join(KLASOR, "..", "goruntu.jpg")


def main():
    resim = cv2.imread(RESIM)
    if resim is None:
        raise SystemExit("goruntu.jpg okunamadı")
    gri = cv2.cvtColor(resim, cv2.COLOR_BGR2GRAY)

    sift = cv2.SIFT_create()
    kp, des = sift.detectAndCompute(gri, None)
    print(f"SIFT: {len(kp)} anahtar nokta, tanımlayıcı boyutu {des.shape}")
    olcekler = np.array([k.size for k in kp])
    print(f"Ölçek (çap) aralığı: {olcekler.min():.1f} - {olcekler.max():.1f} px, medyan {np.median(olcekler):.1f}")

    zengin = cv2.drawKeypoints(resim, kp, None, (0, 255, 0), cv2.DRAW_MATCHES_FLAGS_DRAW_RICH_KEYPOINTS)
    cv2.imwrite(os.path.join(KLASOR, "sift_noktalar.png"), zengin)

    # Değişmezlik testi
    h, w = gri.shape
    M = cv2.getRotationMatrix2D((w / 2, h / 2), 45, 0.7)
    gri2 = cv2.warpAffine(gri, M, (w, h), borderValue=255)
    kp2, des2 = sift.detectAndCompute(gri2, None)
    eslesmeler = cv2.BFMatcher(cv2.NORM_L2).knnMatch(des, des2, k=2)
    iyi = [m for m, n in eslesmeler if m.distance < 0.75 * n.distance]   # Lowe oran testi

    # Doğru mu? Gerçek dönüşümle karşılaştır (3 px tolerans)
    p1 = np.float32([kp[m.queryIdx].pt for m in iyi])
    p2 = np.float32([kp2[m.trainIdx].pt for m in iyi])
    beklenen = p1 @ M[:, :2].T + M[:, 2]
    dogru = int(np.sum(np.linalg.norm(beklenen - p2, axis=1) < 3))
    print(f"45° + 0.7x: {len(kp2)} nokta, {len(iyi)} iyi eşleşme, {dogru} tanesi doğru (%{100*dogru/len(iyi):.1f})")

    cizim = cv2.drawMatches(gri, kp, gri2, kp2, sorted(iyi, key=lambda m: m.distance)[:80], None,
                            flags=cv2.DrawMatchesFlags_NOT_DRAW_SINGLE_POINTS)
    cv2.imwrite(os.path.join(KLASOR, "sift_eslesme.png"), cizim)


if __name__ == "__main__":
    main()
