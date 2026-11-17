import cv2
import numpy as np
import time
import os

def main():
    giris_dosya = "resim_8k.bmp"
    cikis_dosya = "resim_8k_duzenlenmis.py.bmp"

    # 1. 8K Resim Yoksa Oluştur
    if not os.path.exists(giris_dosya):
        print("[BILGI] 8K (7680x4320) ornek test resmi uretiliyor...")
        resim = np.zeros((4320, 7680, 3), dtype=np.uint8)
        cv2.circle(resim, (3840, 2160), 1200, (0, 255, 255), -1)
        cv2.putText(resim, "8K UHD TEST GORUNTUSU", (2240, 2190), cv2.FONT_HERSHEY_SIMPLEX, 3.5, (255, 255, 255), 8)
        cv2.imwrite(giris_dosya, resim)
        print(f"[BILGI] {giris_dosya} olusturuldu.")

    # 2. Resmi OpenCV ile Aç (imread) - Süreye dahil DEĞİL
    print("\n[ADIM 1] 8K resim aciliyor (cv2.imread)...")
    resim = cv2.imread(giris_dosya, cv2.IMREAD_COLOR)
    h, w, c = resim.shape
    toplam_piksel = w * h

    print(f"    - Cozunurluk   : {w} x {h} (8K UHD)")
    print(f"    - Kanal Sayisi : {c} (BGR)")
    print(f"    - Toplam Piksel: {toplam_piksel:,}")

    # 3. YALNIZCA DÜZENLEME KISMI - HASSAS SÜRE ÖLÇÜMÜ
    print("\n[ADIM 2] Piksel degerleri 2'ye bolunuyor (Sure olcumu baslatildi)...")
    t_baslangic = time.perf_counter()

    # NumPy vektörel tamsayı bölmesi (her piksel / 2)
    duzenlenen_resim = resim // 2

    t_bitis = time.perf_counter()
    gecen_sure_s = t_bitis - t_baslangic
    gecen_sure_ms = gecen_sure_s * 1000.0

    print("    [V] Duzenleme tamamlandi.")
    print("=" * 60)
    print(f"Gecen Sure (Milisaniye) : {gecen_sure_ms:.4f} ms")
    print(f"Gecen Sure (Saniye)     : {gecen_sure_s:.6f} s")
    print(f"Piksel Basina Sure      : {(gecen_sure_s * 1e9) / toplam_piksel:.2f} ns/piksel")
    print("=" * 60)

    # 4. Düzenlenmiş Resmi Kaydet (imwrite) - Süreye dahil DEĞİL
    print("\n[ADIM 3] Duzenlenmis resim kaydediliyor (cv2.imwrite)...")
    cv2.imwrite(cikis_dosya, duzenlenen_resim)
    print(f"    - Kaydedildi: {cikis_dosya}")

if __name__ == "__main__":
    main()
