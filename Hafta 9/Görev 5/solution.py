import cv2
import numpy as np
import os

def main():
    giris_dosya = "insan.bmp"

    # Resim kontrolü
    if not os.path.exists(giris_dosya):
        if os.path.exists("../../Hafta 2/goruntu.jpg"):
            img = cv2.imread("../../Hafta 2/goruntu.jpg")
            cv2.imwrite(giris_dosya, img)
        else:
            print("[HATA] insan.bmp bulunamadi!")
            return

    resim = cv2.imread(giris_dosya)
    h, w, _ = resim.shape
    toplam_piksel = h * w

    # Tam kırmızı (BGR: 0, 0, 255)
    tam_kirmizi = [0, 0, 255]

    # =========================================================
    # 1. RGB UZAYINDA TEN TESPİTİ
    # =========================================================
    # Peer & Kovac kuralları
    b = resim[:, :, 0]
    g = resim[:, :, 1]
    r = resim[:, :, 2]

    max_rgb = np.maximum(np.maximum(r, g), b)
    min_rgb = np.minimum(np.minimum(r, g), b)

    maske_rgb = (
        (r > 95) & (g > 40) & (b > 20) &
        ((max_rgb - min_rgb) > 15) &
        (np.abs(r.astype(int) - g.astype(int)) > 15) &
        (r > g) & (r > b)
    )

    sonuc_rgb = resim.copy()
    sonuc_rgb[~maske_rgb] = tam_kirmizi
    cv2.imwrite("ten_rgb.bmp", sonuc_rgb)
    ten_rgb_sayisi = np.sum(maske_rgb)

    # =========================================================
    # 2. YCbCr UZAYINDA TEN TESPİTİ (DAHA UYGUN RENK UZAYI)
    # =========================================================
    # Chai & Ngan (1999) standart aralıkları:
    # 77 <= Cb <= 127, 133 <= Cr <= 173
    resim_ycrcb = cv2.cvtColor(resim, cv2.COLOR_BGR2YCrCb)
    Y = resim_ycrcb[:, :, 0]
    Cr = resim_ycrcb[:, :, 1]
    Cb = resim_ycrcb[:, :, 2]

    maske_ycrcb = (
        (Cr >= 133) & (Cr <= 173) &
        (Cb >= 77) & (Cb <= 127) &
        (Y >= 50)
    )

    sonuc_ycrcb = resim.copy()
    sonuc_ycrcb[~maske_ycrcb] = tam_kirmizi
    cv2.imwrite("ten_ycrcb.bmp", sonuc_ycrcb)
    ten_ycrcb_sayisi = np.sum(maske_ycrcb)

    # =========================================================
    # 3. KARŞILAŞTIRMA VE BİLGİLENDİRME
    # =========================================================
    print("=" * 60)
    print("         GORUNTU ISLEME - HAFTA 9: GOREV 5 (PYTHON)")
    print("=" * 60)
    print(f"Toplam Piksel   : {toplam_piksel}")
    print(f"RGB ile Ten     : {ten_rgb_sayisi} piksel (%{100.0 * ten_rgb_sayisi / toplam_piksel:.2f})")
    print(f"YCbCr ile Ten   : {ten_ycrcb_sayisi} piksel (%{100.0 * ten_ycrcb_sayisi / toplam_piksel:.2f})")
    print("=" * 60)

    # Yan yana panel oluştur
    panel = np.hstack([resim, sonuc_rgb, sonuc_ycrcb])
    cv2.imwrite("karsilastirma.png", panel)
    print("[V] karsilastirma.png olusturuldu.")

if __name__ == "__main__":
    main()
