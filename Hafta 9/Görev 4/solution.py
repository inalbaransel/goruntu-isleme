import cv2
import numpy as np
import os

def bgr_to_hsi(img_bgr):
    """
    BGR görüntüsünü matematiksel HSI formülleriyle dönüştürür.
    """
    bgr = img_bgr.astype(np.float64) / 255.0
    b, g, r = bgr[:, :, 0], bgr[:, :, 1], bgr[:, :, 2]

    # 1. Intensity (I)
    I = (r + g + b) / 3.0

    # 2. Saturation (S)
    toplam = r + g + b
    min_rgb = np.minimum(np.minimum(r, g), b)
    S = np.zeros_like(I)
    mask = toplam > 1e-6
    S[mask] = 1.0 - (3.0 / toplam[mask]) * min_rgb[mask]

    # 3. Hue (H)
    num = 0.5 * ((r - g) + (r - b))
    den = np.sqrt((r - g)**2 + (r - b) * (g - b))
    theta = np.zeros_like(I)
    valid_den = den > 1e-6
    theta[valid_den] = np.arccos(np.clip(num[valid_den] / den[valid_den], -1.0, 1.0))
    theta_deg = np.degrees(theta)

    H = theta_deg.copy()
    H[b > g] = 360.0 - H[b > g]

    # [0, 255] aralığına normalize et
    H_byte = np.round((H / 360.0) * 255.0).astype(np.uint8)
    S_byte = np.round(S * 255.0).astype(np.uint8)
    I_byte = np.round(I * 255.0).astype(np.uint8)

    return cv2.merge([H_byte, S_byte, I_byte])

def main():
    giris_dosya = "orijinal_rgb.bmp"

    # Resim yoksa oluştur
    if not os.path.exists(giris_dosya):
        resim = np.zeros((600, 800, 3), dtype=np.uint8)
        for y in range(600):
            for x in range(800):
                resim[y, x] = [int((x*255)/800), int((y*255)/600), int(((x+y)*255)/1400)]
        cv2.rectangle(resim, (50, 50), (150, 150), (0, 0, 255), -1)
        cv2.rectangle(resim, (170, 50), (270, 150), (0, 255, 0), -1)
        cv2.rectangle(resim, (290, 50), (390, 150), (255, 0, 0), -1)
        cv2.imwrite(giris_dosya, resim)

    # 1. Aç
    img_bgr = cv2.imread(giris_dosya, cv2.IMREAD_COLOR)

    # 2. Dönüştür
    img_hsv = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2HSV)
    img_hsi = bgr_to_hsi(img_bgr)
    img_yuv = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2YUV)
    img_lab = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2Lab)

    # 3. Kaydet
    cv2.imwrite("renk_hsv.bmp", img_hsv)
    cv2.imwrite("renk_hsi.bmp", img_hsi)
    cv2.imwrite("renk_yuv.bmp", img_yuv)
    cv2.imwrite("renk_lab.bmp", img_lab)

    print("[V] Tum renk uzayi donusumleri tamamlandi ve BMP olarak kaydedildi.")

if __name__ == "__main__":
    main()
