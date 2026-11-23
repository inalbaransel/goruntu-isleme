"""
Hafta 10 - Görev 2: Kendi Blok Eşleştirme (Block Matching) Fonksiyonumuz

cv2.StereoBM KULLANILMADAN, StereoBM'e benzer şekilde çalışan bir blok
eşleştirme algoritması yazılmıştır. OpenCV yalnızca resim okuma/yazma,
gri tona çevirme ve renklendirme için kullanılır; eşleştirmenin tamamı
NumPy ile yapılır.

Algoritma (sol resim referans):
  Her (y, x) pikseli için sol resimde N x N blok al,
  sağ resimde AYNI satırda x, x-1, ..., x-(D-1) konumlarındaki bloklarla
  SAD (Sum of Absolute Differences) maliyetini hesapla,
  maliyeti en küçük olan kaydırma miktarı d o pikselin farkıdır.

İki sürüm var:
  1) blok_eslestir_basit : Döngülerle, tanımın birebir kodu (yavaş, eğitim amaçlı)
  2) blok_eslestir        : Aynı sonucu veren hızlı, vektörize sürüm
                            (integral image ile blok toplamı) + StereoBM'deki
                            gibi doku / benzersizlik / sol-sağ tutarlılık filtreleri
"""
import os
import time
import cv2
import numpy as np

KLASOR = os.path.dirname(os.path.abspath(__file__))
SOL_DOSYA = os.path.join(KLASOR, "scene1.row3.col1.ppm")
SAG_DOSYA = os.path.join(KLASOR, "scene1.row3.col3.ppm")

MAKS_FARK = 32   # aranacak fark sayısı (0..31) - StereoBM'deki numDisparities
BLOK = 15        # blok boyutu (tek sayı) - StereoBM'deki blockSize
GECERSIZ = -1.0


# --------------------------------------------------------------------------
# 1) Basit (döngülü) blok eşleştirme - algoritmanın tanımı
# --------------------------------------------------------------------------
def blok_eslestir_basit(sol, sag, maks_fark=MAKS_FARK, blok=BLOK):
    sol = sol.astype(np.int32)
    sag = sag.astype(np.int32)
    h, w = sol.shape
    r = blok // 2
    fark = np.full((h, w), GECERSIZ, np.float32)

    for y in range(r, h - r):
        for x in range(r + maks_fark - 1, w - r):
            sol_blok = sol[y - r:y + r + 1, x - r:x + r + 1]
            en_iyi_d, en_iyi_maliyet = 0, None
            for d in range(maks_fark):
                sag_blok = sag[y - r:y + r + 1, x - d - r:x - d + r + 1]
                maliyet = np.abs(sol_blok - sag_blok).sum()        # SAD
                if en_iyi_maliyet is None or maliyet < en_iyi_maliyet:
                    en_iyi_maliyet, en_iyi_d = maliyet, d
            fark[y, x] = en_iyi_d
    return fark


# --------------------------------------------------------------------------
# 2) Hızlı (vektörize) blok eşleştirme
# --------------------------------------------------------------------------
def blok_toplami(img, blok):
    """Her pikselin etrafındaki blok x blok penceredeki toplam (integral image ile).
    Kenarda tam blok sığmayan pikseller np.inf olur."""
    h, w = img.shape
    r = blok // 2
    ii = np.zeros((h + 1, w + 1), np.float64)
    ii[1:, 1:] = img.cumsum(0).cumsum(1)
    toplam = np.full((h, w), np.inf)
    toplam[r:h - r, r:w - r] = (ii[blok:, blok:] - ii[:-blok, blok:]
                                - ii[blok:, :-blok] + ii[:-blok, :-blok])
    return toplam


def maliyet_hacmi(ref, hedef, maks_fark, blok, yon):
    """Her d için SAD maliyet görüntüsü -> (D, H, W) maliyet hacmi.
    yon=+1: ref sol resim (sağda x-d'ye bak), yon=-1: ref sağ resim (solda x+d'ye bak)."""
    h, w = ref.shape
    hacim = np.full((maks_fark, h, w), np.inf)
    for d in range(maks_fark):
        mutlak = np.full((h, w), np.inf)
        if yon > 0:   # sol[y, x] <-> sag[y, x-d]
            mutlak[:, d:] = np.abs(ref[:, d:] - hedef[:, :w - d])
        else:         # sag[y, x] <-> sol[y, x+d]
            mutlak[:, :w - d] = np.abs(ref[:, :w - d] - hedef[:, d:])
        # inf içeren blokları hesaplamamak için inf'leri geçici 0 yap, sonra maskele
        gecerli = np.isfinite(mutlak)
        toplam = blok_toplami(np.where(gecerli, mutlak, 0), blok)
        tam = blok_toplami(gecerli.astype(np.float64), blok) == blok * blok
        hacim[d] = np.where(tam, toplam, np.inf)
    return hacim


def blok_eslestir(sol, sag, maks_fark=MAKS_FARK, blok=BLOK,
                  doku_esigi=1.5, benzersizlik=10, lr_tolerans=1, alt_piksel=True):
    """StereoBM benzeri blok eşleştirme. Dönüş: float32 fark haritası (geçersiz = -1)."""
    sol = sol.astype(np.float64)
    sag = sag.astype(np.float64)

    # -- Ön işleme: StereoBM'deki gibi yatay gradyan (Sobel-x) benzeri prefiltre.
    #    Parlaklık farklarına karşı dayanıklılık sağlar. Burada saf NumPy ile:
    def x_turevi(img):
        t = np.zeros_like(img)
        t[:, 1:-1] = img[:, 2:] - img[:, :-2]
        return np.clip(t, -31, 31)
    sol_p, sag_p = x_turevi(sol), x_turevi(sag)

    # -- Maliyet hacmi ve kazanan-hepsini-alır (winner-takes-all) seçimi
    hacim = maliyet_hacmi(sol_p, sag_p, maks_fark, blok, yon=+1)
    fark = np.argmin(hacim, axis=0)
    en_iyi = np.take_along_axis(hacim, fark[None], 0)[0]
    gecersiz = ~np.isfinite(en_iyi)

    # -- 1) Doku filtresi: blok içinde yeterli doku yoksa eşleşme güvenilmez
    doku = blok_toplami(np.abs(sol_p), blok) / (blok * blok)
    gecersiz |= doku < doku_esigi

    # -- 2) Benzersizlik: en iyi maliyet, (d±1 dışındaki) ikinci en iyiden belirgin küçük olmalı
    h, w = fark.shape
    d_idx = np.arange(maks_fark)[:, None, None]
    komsu = np.abs(d_idx - fark[None]) <= 1
    ikinci = np.where(komsu, np.inf, hacim).min(axis=0)
    with np.errstate(invalid="ignore"):
        gecersiz |= en_iyi * (100 + benzersizlik) > ikinci * 100

    # -- 3) Alt-piksel iyileştirme: argmin etrafındaki 3 maliyete parabol oturt
    fark_f = fark.astype(np.float64)
    if alt_piksel:
        ic = (fark > 0) & (fark < maks_fark - 1)
        c0 = np.take_along_axis(hacim, np.clip(fark - 1, 0, None)[None], 0)[0]
        c1 = en_iyi
        c2 = np.take_along_axis(hacim, np.clip(fark + 1, None, maks_fark - 1)[None], 0)[0]
        ok = ic & np.isfinite(c0) & np.isfinite(c1) & np.isfinite(c2)
        with np.errstate(invalid="ignore"):
            payda = c0 - 2 * c1 + c2
        ok &= payda > 0
        fark_f[ok] += 0.5 * (c0[ok] - c2[ok]) / payda[ok]

    # -- 4) Sol-sağ tutarlılık: sağ resmi referans alıp tekrar eşleştir, sonuçlar uyuşmalı
    if lr_tolerans is not None:
        hacim_r = maliyet_hacmi(sag_p, sol_p, maks_fark, blok, yon=-1)
        fark_r = np.argmin(hacim_r, axis=0)
        xs = np.arange(w)[None, :] - fark                  # sol x  ->  sağ x - d
        xs = np.clip(xs, 0, w - 1)
        d_sag = np.take_along_axis(fark_r, xs, axis=1)
        gecersiz |= np.abs(fark - d_sag) > lr_tolerans

    fark_f[gecersiz] = GECERSIZ
    return fark_f.astype(np.float32)


# --------------------------------------------------------------------------
# Görselleştirme
# --------------------------------------------------------------------------
def renklendir(fark, dmin=None, dmax=None):
    g = fark[fark >= 0]
    dmin = g.min() if dmin is None else dmin
    dmax = g.max() if dmax is None else dmax
    olcek = np.clip((fark - dmin) / (dmax - dmin) * 255, 0, 255).astype(np.uint8)
    renkli = cv2.applyColorMap(olcek, cv2.COLORMAP_JET)
    renkli[fark < 0] = 0
    return renkli


def gri(fark, dmax=MAKS_FARK - 1):
    g = np.clip(fark, 0, None) / dmax * 255
    return g.astype(np.uint8)


def etiket(img, yazi):
    img = img if img.ndim == 3 else cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)
    img = img.copy()
    cv2.rectangle(img, (0, 0), (img.shape[1], 22), (0, 0, 0), -1)
    cv2.putText(img, yazi, (5, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
    return img


def main():
    sol = cv2.imread(SOL_DOSYA, cv2.IMREAD_GRAYSCALE)
    sag = cv2.imread(SAG_DOSYA, cv2.IMREAD_GRAYSCALE)
    if sol is None or sag is None:
        raise SystemExit("Resimler okunamadı. .ppm dosyaları bu klasörde olmalı.")
    h, w = sol.shape
    print("=" * 62)
    print("  GORUNTU ISLEME - HAFTA 10: GOREV 2 (Kendi Blok Eslestirme)")
    print("=" * 62)
    print(f"Resim boyutu: {w}x{h}, blok: {BLOK}x{BLOK}, aranan fark: 0..{MAKS_FARK - 1}")

    # --- 1) Döngülü sürüm: yavaş olduğu için tüm resim yerine bir şeritte çalıştırılır
    #        ve vektörize sürümün filtresiz hâliyle birebir aynı sonucu verdiği doğrulanır.
    y0, y1 = 140, 160
    t = time.time()
    serit_basit = blok_eslestir_basit(sol[y0:y1], sag[y0:y1])
    t_basit = time.time() - t
    hacim = maliyet_hacmi(sol[y0:y1].astype(np.float64), sag[y0:y1].astype(np.float64),
                          MAKS_FARK, BLOK, yon=+1)
    serit_hizli = np.argmin(hacim, axis=0).astype(np.float32)
    maske = serit_basit >= 0
    ayni = np.array_equal(serit_basit[maske], serit_hizli[maske])
    print(f"\n[Dogrulama] {y1 - y0} satirlik serit, dongulu surum: {t_basit:.2f} sn")
    print(f"            Dongulu ve vektorize SAD sonuclari ayni mi? -> {'EVET' if ayni else 'HAYIR'}")

    # --- 2) Ham (filtresiz) blok eşleştirme: sadece SAD + argmin
    t = time.time()
    ham = blok_eslestir(sol, sag, doku_esigi=0, benzersizlik=-100,
                        lr_tolerans=None, alt_piksel=False)
    # (benzersizlik=-100 -> filtre etkisiz)
    print(f"\n[Ham BM]       sure: {time.time() - t:.2f} sn")

    # --- 3) Filtreli blok eşleştirme (StereoBM'e benzer)
    t = time.time()
    fark = blok_eslestir(sol, sag)
    print(f"[Filtreli BM]  sure: {time.time() - t:.2f} sn")
    g = fark[fark >= 0]
    print(f"               fark araligi: {g.min():.2f} - {g.max():.2f} piksel, "
          f"gecersiz piksel: %{100 * (fark < 0).mean():.1f}")

    # --- 4) Karşılaştırma için OpenCV StereoBM (yalnızca referans, algoritmada kullanılmıyor)
    bm = cv2.StereoBM_create(numDisparities=MAKS_FARK, blockSize=BLOK)
    ref = bm.compute(sol, sag).astype(np.float32) / 16.0
    ref[ref <= 0] = GECERSIZ
    ikisi = (fark >= 0) & (ref >= 0)
    hata = np.abs(fark[ikisi] - ref[ikisi])
    print(f"\n[OpenCV StereoBM ile kiyas] ortak gecerli piksel: %{100 * ikisi.mean():.1f}")
    print(f"   ortalama mutlak fark: {hata.mean():.2f} px, "
          f"1 pikselden az farkli olanlar: %{100 * (hata < 1).mean():.1f}")

    # Nesne bazında ölçüm
    noktalar = {"Lamba": (120, 270), "Heykel (yuz)": (170, 165),
                "On kutu": (260, 160), "Arka plan raf": (60, 330)}
    print("\n[Nesne bazinda fark (medyan, 7x7)]")
    for ad, (y, x) in noktalar.items():
        p = fark[y - 3:y + 4, x - 3:x + 4]
        p = p[p >= 0]
        print(f"   {ad:<14}: {np.median(p):5.1f} px" if p.size else f"   {ad:<14}: gecersiz")

    # --- Kaydet
    cv2.imwrite(os.path.join(KLASOR, "kendi_bm_ham.png"), gri(ham))
    cv2.imwrite(os.path.join(KLASOR, "kendi_bm_gri.png"), gri(fark))
    cv2.imwrite(os.path.join(KLASOR, "kendi_bm_renkli.png"), renklendir(fark))
    panel = np.vstack([
        np.hstack([etiket(cv2.imread(SOL_DOSYA), "Sol (col1)"),
                   etiket(gri(ham), "Kendi BM - ham (SAD + argmin)")]),
        np.hstack([etiket(renklendir(fark), "Kendi BM - filtreli"),
                   etiket(renklendir(ref, *(lambda g: (g.min(), g.max()))(fark[fark >= 0])),
                          "OpenCV StereoBM (referans)")]),
    ])
    cv2.imwrite(os.path.join(KLASOR, "karsilastirma.png"), panel)
    print("\nKaydedildi: kendi_bm_ham.png, kendi_bm_gri.png, kendi_bm_renkli.png, karsilastirma.png")

    if os.environ.get("GOSTERME") != "1":
        cv2.imshow("Karsilastirma", panel)
        print("Kapatmak icin bir tusa basin...")
        cv2.waitKey(0)
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
