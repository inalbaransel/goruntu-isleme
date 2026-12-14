"""
Hafta 12 - Görev 5: Eşik ve şablon analizi

1) Zor videoda eşik 0.50 -> 0.90 (0.05 adım) değiştirilerek sayım tablosu çıkarılır.
   Her sayım, kare_kutulari.json'daki gerçek nesneyle eşleştirilerek türü bulunur.
2) Kare pul / somun / hedef parçaların tepe skor dağılımı raporlanır (eşiklerin nedeni).
3) Fikstür şablonu (sablon_parca.png) videoda denenir.
"""
import os
import sys
import cv2
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from ortak import gri_oku, json_oku, video_tespitleri, say, degerlendir

KLASOR = os.path.dirname(os.path.abspath(__file__))
ESIKLER = np.round(np.arange(0.50, 0.901, 0.05), 2)


def tur_skorlari(tespitler, kutular):
    """Her gerçek nesne için o karede kendisine en yakın tespitin skoru (yoksa 0)."""
    tur = {}
    for k, dets in enumerate(tespitler):
        for n in kutular["kareler"][k]:
            x, y = n["merkez_xy"]
            if not 40 < x < 920:          # kenarda yarım görünen nesneleri katma
                continue
            s = max([d[2] for d in dets if np.hypot(d[0] - x, d[1] - y) < 10] or [0])
            tur.setdefault(n["tur"], []).append(s)
    return {t: np.array(v) for t, v in tur.items()}


def tablo(tespitler, kutular, cevap, baslik):
    hedef_n = cevap["cizgiyi_gecen_hedef_parca"]
    print(f"\n{baslik}")
    print("| Eşik | Sayım | Hedef (doğru) | Kaçan hedef | Kare pul | Somun | Diğer |")
    print("|---|---|---|---|---|---|---|")
    satirlar = []
    for e in ESIKLER:
        s, _ = say(tespitler, e)
        d = degerlendir(s, kutular)
        satirlar.append((e, len(s), d["hedef"], hedef_n - d["hedef"], d["square"], d["hex"], d["yok"]))
        print("| {:.2f} | {} | {} | {} | {} | {} | {} |".format(*satirlar[-1]))
    return satirlar


def main():
    cevap = json_oku("konveyor_zor_dogru_cevap.json")
    kutular = json_oku("konveyor_zor_kare_kutulari.json")
    print(f"Doğru cevap: {cevap['cizgiyi_gecen_hedef_parca']} hedef, "
          f"{cevap['cizgiyi_gecen_diger_parca']} diğer parça çizgiyi geçiyor "
          f"(4 kare pul + 3 somun)")

    # ---- 1-2) video şablonu
    sablon = gri_oku("sablon_konveyor.png")
    tespitler = video_tespitleri("konveyor_zor.mp4", sablon, 0.3)
    satirlar = tablo(tespitler, kutular, cevap, "Eşik tablosu – sablon_konveyor.png (zor video)")
    ts = tur_skorlari(tespitler, kutular)
    print("\nNesne türüne göre skor (her karede nesnenin üstündeki tepe):")
    for t, v in ts.items():
        print(f"  {t:7s} n={len(v):4d}  min {v.min():.2f}  %5 {np.percentile(v, 5):.2f}  "
              f"medyan {np.median(v):.2f}  maks {v.max():.2f}")

    # ---- 3) fikstür şablonu videoda
    fik = gri_oku("sablon_parca.png")
    tespitler_f = video_tespitleri("konveyor_zor.mp4", fik, 0.3)
    satirlar_f = tablo(tespitler_f, kutular, cevap, "Eşik tablosu – sablon_parca.png (FİKSTÜR şablonu, zor video)")
    tsf = tur_skorlari(tespitler_f, kutular)
    print("\nFikstür şablonu ile nesne türüne göre skor:")
    for t, v in tsf.items():
        print(f"  {t:7s} min {v.min():.2f}  %5 {np.percentile(v, 5):.2f}  medyan {np.median(v):.2f}  maks {v.max():.2f}")
    print("\nŞablonların karşılaştırması:")
    vid_parca = gri_oku("sablon_konveyor.png").astype(float)
    print(f"  sablon_konveyor: {sablon.shape}, arka plan (köşe 6x6) ort. {vid_parca[:6, :6].mean():.0f}, "
          f"parça ort. {vid_parca[28:38, 10:20].mean():.0f}")
    fk = fik.astype(float)
    print(f"  sablon_parca   : {fik.shape}, arka plan (köşe 6x6) ort. {fk[:6, :6].mean():.0f}, "
          f"parça ort. {fk[28:38, 10:20].mean():.0f}")

    # ---- grafik
    fig, ax = plt.subplots(1, 3, figsize=(18, 5))
    e = [r[0] for r in satirlar]
    ax[0].plot(e, [r[2] for r in satirlar], "o-", label="sayılan hedef")
    ax[0].plot(e, [r[4] for r in satirlar], "s-", label="yanlış: kare pul")
    ax[0].plot(e, [r[5] for r in satirlar], "^-", label="yanlış: somun")
    ax[0].axhline(cevap["cizgiyi_gecen_hedef_parca"], color="gray", ls="--", label="doğru hedef sayısı")
    ax[0].set_xlabel("eşik"); ax[0].set_ylabel("adet"); ax[0].set_title("Video şablonu – sayım"); ax[0].legend()
    for a, t_, baslik in [(ax[1], ts, "Video şablonu – skor dağılımı"), (ax[2], tsf, "Fikstür şablonu – skor dağılımı")]:
        for t, v in t_.items():
            a.hist(v, bins=np.linspace(0, 1, 101), alpha=0.6, label=t)
        a.set_title(baslik); a.set_xlabel("TM_CCOEFF_NORMED skoru"); a.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(KLASOR, "esik_analizi.png"), dpi=80)

    # Şablonları yan yana kaydet (büyütülmüş)
    pano = np.hstack([cv2.resize(sablon, (198, 198), interpolation=cv2.INTER_NEAREST),
                      np.full((198, 10), 255, np.uint8),
                      cv2.resize(fik, (204, 204), interpolation=cv2.INTER_NEAREST)[:198, :198]])
    cv2.imwrite(os.path.join(KLASOR, "sablonlar.png"), pano)


if __name__ == "__main__":
    main()
