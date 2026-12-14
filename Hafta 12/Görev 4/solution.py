"""
Hafta 12 - Görev 4: Videoda parça sayımı

Her karede sablon_konveyor.png ile TM_CCOEFF_NORMED + eşik + NMSBoxes uygulanır.
Tespitler basit bir izleyiciyle kareden kareye bağlanır (bant soldan sağa
~6 px/kare); bir izin merkezi x = 480 çizgisini soldan sağa geçtiğinde bir kez sayılır.
Sayaçlı çıktı videoları kaydedilir ve sonuç doğru cevap dosyalarıyla karşılaştırılır.
"""
import os
import sys
import cv2
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from ortak import gri_oku, json_oku, yol, video_tespitleri, say, degerlendir, SAYIM_X

KLASOR = os.path.dirname(os.path.abspath(__file__))
ESIK = 0.8


def video_yaz(video_ad, cikti_ad, sablon, kare_izleri, sayimlar):
    sh, sw = sablon.shape
    cap = cv2.VideoCapture(yol(video_ad))
    w, h, fps = int(cap.get(3)), int(cap.get(4)), cap.get(5)
    yaz = cv2.VideoWriter(os.path.join(KLASOR, cikti_ad), cv2.VideoWriter_fourcc(*"mp4v"), fps, (w, h))
    sayim_kareleri = [k for k, _, _ in sayimlar]
    for k, izler in enumerate(kare_izleri):
        ok, kare = cap.read()
        if not ok:
            break
        sayac = sum(1 for s in sayim_kareleri if s <= k)
        yeni = k in sayim_kareleri
        cv2.line(kare, (SAYIM_X, 0), (SAYIM_X, h), (0, 255, 0) if yeni else (0, 0, 255), 3)
        for iz_id, x, y, sayildi in izler:
            r = (0, 200, 0) if sayildi else (0, 200, 255)
            x0, y0 = int(x - sw / 2), int(y - sh / 2)
            cv2.rectangle(kare, (x0, y0), (x0 + sw, y0 + sh), r, 2)
            cv2.putText(kare, f"#{iz_id}", (x0, y0 - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.5, r, 1)
        cv2.rectangle(kare, (10, 10), (290, 60), (0, 0, 0), -1)
        cv2.putText(kare, f"SAYAC: {sayac}", (20, 48), cv2.FONT_HERSHEY_SIMPLEX, 1.1, (255, 255, 255), 2)
        cv2.putText(kare, f"kare {k}", (w - 120, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
        yaz.write(kare)
        if k == kare_izleri.__len__() // 2:
            cv2.imwrite(os.path.join(KLASOR, cikti_ad.replace(".mp4", "_ornek_kare.png")), kare)
    yaz.release()


def main():
    sablon = gri_oku("sablon_konveyor.png")
    for tur in ("kolay", "zor"):
        video = f"konveyor_{tur}.mp4"
        cevap = json_oku(f"konveyor_{tur}_dogru_cevap.json")
        kutular = json_oku(f"konveyor_{tur}_kare_kutulari.json")
        tespitler = video_tespitleri(video, sablon, ESIK)
        sayimlar, kare_izleri = say(tespitler, ESIK)
        d = degerlendir(sayimlar, kutular)
        dogru_n = cevap["cizgiyi_gecen_hedef_parca"]
        print(f"=== {video} (eşik {ESIK})")
        print(f"  Sayım: {len(sayimlar)}   doğru cevap: {dogru_n} hedef parça "
              f"(+{cevap['cizgiyi_gecen_diger_parca']} sayılmaması gereken diğer parça)")
        print(f"  Sayılanların türü: {d}  -> kaçan hedef: {dogru_n - d['hedef']}, "
              f"yanlış sayım: {len(sayimlar) - d['hedef']}")
        gt = [g["kare"] for g in cevap["gecisler"] if g["tur"] == "hedef"]
        bizim = [k for k, _, _ in sayimlar]
        print(f"  Geçiş kareleri (doğru): {gt}")
        print(f"  Geçiş kareleri (bizim): {bizim}")
        if len(gt) == len(bizim):
            print(f"  Kare farkı (bizim - doğru): {sorted(set(np.array(bizim) - np.array(gt)))}")
        video_yaz(video, f"sayim_{tur}.mp4", sablon, kare_izleri, sayimlar)


if __name__ == "__main__":
    main()
