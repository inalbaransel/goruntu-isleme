import cv2
import numpy as np
import os

def main():
    renkli_dosya = "renkli_1000x1000.bmp"
    gri_dosya = "gri_1000x1000.bmp"

    # 1. 1000x1000 renkli bmp yoksa oluştur
    if not os.path.exists(renkli_dosya):
        genislik, yukseklik = 1000, 1000
        resim = np.zeros((yukseklik, genislik, 3), dtype=np.uint8)
        for y in range(yukseklik):
            for x in range(genislik):
                resim[y, x] = [int((x * 255) / genislik), int((y * 255) / yukseklik), int(((x + y) * 255) / (genislik + yukseklik))]
        cv2.circle(resim, (500, 500), 220, (0, 255, 255), -1)
        cv2.circle(resim, (500, 500), 120, (255, 0, 0), -1)
        cv2.putText(resim, "1000x1000 BMP Test", (200, 515), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (255, 255, 255), 3)
        cv2.imwrite(renkli_dosya, resim)
        print(f"[BILGI] {renkli_dosya} olusturuldu.")

    # 2. Renkli BMP resmini aç
    renkli_resim = cv2.imread(renkli_dosya, cv2.IMREAD_COLOR)
    h, w, c = renkli_resim.shape
    print("=" * 60)
    print("         GORUNTU ISLEME - HAFTA 9: GOREV 2 (PYTHON)")
    print("=" * 60)
    print(f"[1] Renkli resim acildi: {renkli_dosya}")
    print(f"    - Cozunurluk   : {w} x {h}")
    print(f"    - Kanal Sayisi : {c} (BGR)")

    # 3. Ekranda göster
    cv2.imshow("1 - Renkli Resim (1000x1000)", renkli_resim)

    # 4. Gri tonlu resme dönüştür
    gri_resim = cv2.cvtColor(renkli_resim, cv2.COLOR_BGR2GRAY)
    print(f"\n[2] Resim gri seviyeye donusturuldu.")
    print(f"    - Cozunurluk   : {gri_resim.shape[1]} x {gri_resim.shape[0]}")
    print(f"    - Kanal Sayisi : 1 (Grayscale)")

    # 5. BMP olarak kaydet
    cv2.imwrite(gri_dosya, gri_resim)
    print(f"    - Gri resim kaydedildi: {gri_dosya}")

    cv2.imshow("2 - Gri Tonlu Resim (1000x1000)", gri_resim)

    # 6. Diskteki boyut kıyaslaması
    boyut_renkli = os.path.getsize(renkli_dosya)
    boyut_gri = os.path.getsize(gri_dosya)
    oran = boyut_renkli / boyut_gri

    print("\n" + "=" * 60)
    print("         DISK VE BELLEK BOYUTU KIYASLAMASI")
    print("=" * 60)
    print(f"{'Metrik':<22} {'Renkli Resim':<18} {'Gri Resim':<18}")
    print("-" * 60)
    print(f"{'Cozunurluk':<22} {w}x{h:<16} {gri_resim.shape[1]}x{gri_resim.shape[0]:<16}")
    print(f"{'Kanal Sayisi':<22} {c:<18} 1")
    print(f"{'Piksel Basina Bayt':<22} 3 Bayt (24-bit)    1 Bayt (8-bit)")
    print(f"{'Ham Veri (WxHxC)':<22} {w*h*c} Bayt       {w*h*1} Bayt")
    print(f"{'Diskteki Dosya':<22} {boyut_renkli} Bayt        {boyut_gri} Bayt")
    print(f"{'Diskteki MB':<22} {boyut_renkli/(1024*1024):.3f} MB          {boyut_gri/(1024*1024):.3f} MB")
    print("-" * 60)
    print(f"[SONUC] Boyut orani: {oran:.2f} kat (Yaklasik 3 kat azalma)")
    print("=" * 60)
    print("\nPencereleri kapatmak icin bir tusa basin...")
    cv2.waitKey(0)
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
