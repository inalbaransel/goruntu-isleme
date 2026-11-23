"""
Hafta 10 - Görev 1: Stereo Eşleştirme ile Fark Haritası (Disparity Map)

Tsukuba veri setindeki 1. (scene1.row3.col1.ppm) ve 3. (scene1.row3.col3.ppm)
resimler kullanılarak OpenCV'nin StereoBM ve StereoSGBM fonksiyonlarıyla
fark haritası oluşturulur.

Kamera soldan sağa kaydığı için col1 = SOL resim, col3 = SAĞ resimdir.
"""
import os
import cv2
import numpy as np

KLASOR = os.path.dirname(os.path.abspath(__file__))
SOL_DOSYA = os.path.join(KLASOR, "scene1.row3.col1.ppm")
SAG_DOSYA = os.path.join(KLASOR, "scene1.row3.col3.ppm")

# col1 ile col3 arasında 2 kamera adımı var -> fark değerleri en fazla ~30 piksel.
# numDisparities 16'nın katı olmak zorunda; 32 bu aralığı kapsar.
NUM_DISP = 32
BLOK = 9


def normalize_et(disp):
    """Geçersiz (negatif) pikselleri 0 yapıp 0-255 aralığına ölçekle."""
    d = disp.copy()
    d[d < 0] = 0
    return cv2.normalize(d, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)


def renk_skalasi_ekle(renkli, dmin, dmax):
    """Resmin sağına renk çubuğu (lejant) ekle: üst = yakın, alt = uzak."""
    h = renkli.shape[0]
    cubuk = np.linspace(255, 0, h).astype(np.uint8).reshape(-1, 1)
    cubuk = np.repeat(cubuk, 25, axis=1)
    cubuk = cv2.applyColorMap(cubuk, cv2.COLORMAP_JET)
    bosluk = np.full((h, 95, 3), 255, np.uint8)
    cv2.putText(bosluk, f"{dmax:.0f} px", (5, 15), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 0, 0), 1)
    cv2.putText(bosluk, "YAKIN", (5, 35), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 0, 200), 1)
    cv2.putText(bosluk, "UZAK", (5, h - 25), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (200, 0, 0), 1)
    cv2.putText(bosluk, f"{dmin:.0f} px", (5, h - 8), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 0, 0), 1)
    return np.hstack([renkli, cubuk, bosluk])


def main():
    sol = cv2.imread(SOL_DOSYA)
    sag = cv2.imread(SAG_DOSYA)
    if sol is None or sag is None:
        raise SystemExit("Resimler okunamadı. .ppm dosyaları bu klasörde olmalı.")

    sol_gri = cv2.cvtColor(sol, cv2.COLOR_BGR2GRAY)
    sag_gri = cv2.cvtColor(sag, cv2.COLOR_BGR2GRAY)
    h, w = sol_gri.shape
    print("=" * 60)
    print("   GORUNTU ISLEME - HAFTA 10: GOREV 1 (Disparity Map)")
    print("=" * 60)
    print(f"Sol resim : {os.path.basename(SOL_DOSYA)}  ({w}x{h})")
    print(f"Sag resim : {os.path.basename(SAG_DOSYA)}  ({w}x{h})")

    # ---- 1) StereoBM: Blok eşleştirme (SAD tabanlı, hızlı, gürültülü) ----
    bm = cv2.StereoBM_create(numDisparities=NUM_DISP, blockSize=15)
    # OpenCV sonucu 16 ile çarpılmış sabit noktalı (int16) döndürür
    disp_bm = bm.compute(sol_gri, sag_gri).astype(np.float32) / 16.0

    # ---- 2) StereoSGBM: Yarı-global eşleştirme (daha pürüzsüz, daha doğru) ----
    kanal = 3
    sgbm = cv2.StereoSGBM_create(
        minDisparity=0,
        numDisparities=NUM_DISP,
        blockSize=BLOK,
        P1=8 * kanal * BLOK ** 2,     # komşu piksel farkı 1 ise ceza
        P2=32 * kanal * BLOK ** 2,    # komşu piksel farkı >1 ise ceza (kenar dışı süreklilik)
        disp12MaxDiff=1,              # sol-sağ tutarlılık kontrolü
        uniquenessRatio=10,
        speckleWindowSize=100,
        speckleRange=2,
        mode=cv2.STEREO_SGBM_MODE_SGBM_3WAY,
    )
    disp_sgbm = sgbm.compute(sol, sag).astype(np.float32) / 16.0

    # Sol kenardaki numDisparities genişliğindeki şerit hesaplanamaz (sağ resimde karşılığı yok)
    for ad, d in (("StereoBM", disp_bm), ("StereoSGBM", disp_sgbm)):
        gecerli = d[:, NUM_DISP:] > 0
        print(f"\n[{ad}]")
        print(f"  Fark araligi (gecerli)  : {d[:, NUM_DISP:][gecerli].min():.2f} - {d.max():.2f} piksel")
        print(f"  Gecersiz piksel orani   : %{100 * (1 - gecerli.mean()):.1f}")

    # ---- Görselleştirme ----
    bm_gri = normalize_et(disp_bm)
    sgbm_gri = normalize_et(disp_sgbm)
    # Renkli gösterimde yalnızca geçerli fark aralığını [dmin, dmax] -> [0, 255] ölçekle
    gecerli = disp_sgbm[disp_sgbm > 0]
    dmin, dmax = gecerli.min(), gecerli.max()
    olcekli = np.clip((disp_sgbm - dmin) / (dmax - dmin) * 255, 0, 255).astype(np.uint8)
    sgbm_renkli = cv2.applyColorMap(olcekli, cv2.COLORMAP_JET)
    sgbm_renkli[disp_sgbm <= 0] = 0  # geçersiz bölgeler siyah
    sgbm_lejant = renk_skalasi_ekle(sgbm_renkli, dmin, dmax)

    cv2.imwrite(os.path.join(KLASOR, "disparity_bm.png"), bm_gri)
    cv2.imwrite(os.path.join(KLASOR, "disparity_sgbm_gri.png"), sgbm_gri)
    cv2.imwrite(os.path.join(KLASOR, "disparity_sgbm_renkli.png"), sgbm_lejant)

    # Karşılaştırma paneli: sol | sağ | BM | SGBM(renkli)
    def etiket(img, yazi):
        img = img if img.ndim == 3 else cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)
        img = img.copy()
        cv2.rectangle(img, (0, 0), (img.shape[1], 22), (0, 0, 0), -1)
        cv2.putText(img, yazi, (5, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        return img

    ust = np.hstack([etiket(sol, "Sol (col1)"), etiket(sag, "Sag (col3)")])
    alt = np.hstack([etiket(bm_gri, "StereoBM"), etiket(sgbm_renkli, "StereoSGBM (JET)")])
    panel = np.vstack([ust, alt])
    cv2.imwrite(os.path.join(KLASOR, "karsilastirma.png"), panel)
    print("\nKaydedildi: disparity_bm.png, disparity_sgbm_gri.png, "
          "disparity_sgbm_renkli.png, karsilastirma.png")

    if os.environ.get("GOSTERME") != "1":
        cv2.imshow("Karsilastirma", panel)
        cv2.imshow("SGBM Disparity (renk skalasi)", sgbm_lejant)
        print("Kapatmak icin bir tusa basin...")
        cv2.waitKey(0)
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
