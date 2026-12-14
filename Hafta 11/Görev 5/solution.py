"""
Hafta 11 - Görev 5: ORB (Oriented FAST and Rotated BRIEF)

cv2.ORB_create(nfeatures=500): FAST köşeleri + Harris sıralaması, 8 seviyeli
piramit, yoğunluk merkezi ile yön, döndürülmüş BRIEF (256 bit = 32 bayt).
SIFT ile aynı 45° + 0.7x testi yapılır; eşleştirme Hamming mesafesiyle.
"""
import os
import time
import cv2
import numpy as np

KLASOR = os.path.dirname(os.path.abspath(__file__))
RESIM = os.path.join(KLASOR, "..", "goruntu.jpg")


def main():
    resim = cv2.imread(RESIM)
    if resim is None:
        raise SystemExit("goruntu.jpg okunamadı")
    gri = cv2.cvtColor(resim, cv2.COLOR_BGR2GRAY)

    orb = cv2.ORB_create(nfeatures=500)
    sift = cv2.SIFT_create()
    orb.detectAndCompute(gri, None); sift.detectAndCompute(gri, None)   # ısınma
    t = time.perf_counter()
    kp, des = orb.detectAndCompute(gri, None)
    t_orb = (time.perf_counter() - t) * 1000
    t = time.perf_counter()
    sift.detectAndCompute(gri, None)
    t_sift = (time.perf_counter() - t) * 1000
    print(f"ORB: {len(kp)} nokta, tanımlayıcı {des.shape} {des.dtype} ({des.shape[1]*8} bit)")
    print(f"Süre: ORB {t_orb:.1f} ms, SIFT {t_sift:.1f} ms")

    zengin = cv2.drawKeypoints(resim, kp, None, (0, 255, 255), cv2.DRAW_MATCHES_FLAGS_DRAW_RICH_KEYPOINTS)
    cv2.imwrite(os.path.join(KLASOR, "orb_noktalar.png"), zengin)

    h, w = gri.shape
    M = cv2.getRotationMatrix2D((w / 2, h / 2), 45, 0.7)
    gri2 = cv2.warpAffine(gri, M, (w, h), borderValue=255)
    kp2, des2 = orb.detectAndCompute(gri2, None)
    eslesmeler = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True).match(des, des2)
    p1 = np.float32([kp[m.queryIdx].pt for m in eslesmeler])
    p2 = np.float32([kp2[m.trainIdx].pt for m in eslesmeler])
    dogru = int(np.sum(np.linalg.norm(p1 @ M[:, :2].T + M[:, 2] - p2, axis=1) < 3))
    print(f"45° + 0.7x: {len(eslesmeler)} eşleşme (crossCheck), {dogru} tanesi doğru (%{100*dogru/len(eslesmeler):.1f})")

    cizim = cv2.drawMatches(gri, kp, gri2, kp2, sorted(eslesmeler, key=lambda m: m.distance)[:80], None,
                            flags=cv2.DrawMatchesFlags_NOT_DRAW_SINGLE_POINTS)
    cv2.imwrite(os.path.join(KLASOR, "orb_eslesme.png"), cizim)


if __name__ == "__main__":
    main()
