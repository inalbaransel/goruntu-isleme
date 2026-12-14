"""Hafta 12 - ortak yardımcılar (veri yolu, NMS'li şablon arama)."""
import os
import json
import cv2
import numpy as np

VERI = os.path.join(os.path.dirname(os.path.abspath(__file__)), "veri")


def yol(ad):
    return os.path.join(VERI, ad)


def gri_oku(ad):
    g = cv2.imread(yol(ad), cv2.IMREAD_GRAYSCALE)
    if g is None:
        raise SystemExit(f"{ad} okunamadı (veri/ klasöründe olmalı)")
    return g


def json_oku(ad):
    with open(yol(ad), encoding="utf-8") as f:
        return json.load(f)


def nms_bul(skor, sw, sh, esik, nms_esik=0.3):
    """Skor haritasında esik üstü noktaları kutuya çevirip NMSBoxes uygular.
    Döndürür: [(merkez_x, merkez_y, skor), ...] skora göre azalan."""
    ys, xs = np.where(skor >= esik)
    if len(xs) == 0:
        return []
    kutular = [[int(x), int(y), sw, sh] for x, y in zip(xs, ys)]
    skorlar = skor[ys, xs].astype(float).tolist()
    idx = cv2.dnn.NMSBoxes(kutular, skorlar, esik, nms_esik)
    idx = np.array(idx).reshape(-1)
    sonuc = [(xs[i] + sw / 2, ys[i] + sh / 2, skorlar[i]) for i in idx]
    return sorted(sonuc, key=lambda t: -t[2])


# ---------------------------------------------------------------- video (Görev 4-5)
SAYIM_X = 480


def video_tespitleri(video_ad, sablon, esik_min=0.4):
    """Her karede TM_CCOEFF_NORMED + NMS. Döndürür: kare başına [(x, y, skor), ...]
    (esik_min üstündekiler; daha yüksek eşikler bu listeden süzülerek elde edilir —
    açgözlü NMS'de bastıran kutu her zaman daha yüksek skorlu olduğu için sonuç aynıdır)."""
    cap = cv2.VideoCapture(yol(video_ad))
    sh, sw = sablon.shape
    sonuc = []
    while True:
        ok, kare = cap.read()
        if not ok:
            break
        g = cv2.cvtColor(kare, cv2.COLOR_BGR2GRAY)
        skor = cv2.matchTemplate(g, sablon, cv2.TM_CCOEFF_NORMED)
        sonuc.append(nms_bul(skor, sw, sh, esik_min))
    return sonuc


def say(tespitler, esik, hiz=6, kayip_sinir=6):
    """Basit takip + çizgi geçiş sayımı.
    Her iz bir önceki karedeki konumuna göre (bant soldan sağa ~hiz px/kare)
    en yakın tespitle eşleştirilir. İzin merkezi x=SAYIM_X'i soldan sağa
    geçtiği karede bir kez sayılır.
    Döndürür: (sayımlar [(kare, x, y)], kare başına izler [(id, x, y, sayildi)])"""
    izler, yeni_id, sayimlar, kare_izleri = [], 0, [], []
    for k, dets in enumerate(tespitler):
        dets = [d for d in dets if d[2] >= esik]
        kullanildi = set()
        for iz in izler:
            tahmin = iz["x"] + hiz * (iz["kayip"] + 1)
            en, en_i = 1e9, -1
            for i, (x, y, s) in enumerate(dets):
                if i in kullanildi:
                    continue
                d = abs(x - tahmin) + abs(y - iz["y"])
                if abs(x - tahmin) <= 15 and abs(y - iz["y"]) <= 15 and d < en:
                    en, en_i = d, i
            if en_i >= 0:
                kullanildi.add(en_i)
                x, y, _ = dets[en_i]
                if not iz["sayildi"] and iz["x"] < SAYIM_X <= x:
                    iz["sayildi"] = True
                    sayimlar.append((k, x, y))
                iz.update(x=x, y=y, kayip=0)
            else:
                iz["kayip"] += 1
        izler = [iz for iz in izler if iz["kayip"] <= kayip_sinir]
        for i, (x, y, s) in enumerate(dets):
            if i not in kullanildi:
                izler.append(dict(id=yeni_id, x=x, y=y, kayip=0, sayildi=x >= SAYIM_X))
                yeni_id += 1
        kare_izleri.append([(iz["id"], iz["x"], iz["y"], iz["sayildi"]) for iz in izler if iz["kayip"] == 0])
    return sayimlar, kare_izleri


def degerlendir(sayimlar, kutular_json):
    """Her sayımı, o karede çizgiye en yakın gerçek nesneye bağlar (türünü öğrenir).
    Döndürür: {'hedef': n, 'square': n, 'hex': n, 'yok': n}"""
    kareler = kutular_json["kareler"]
    sonuc = {"hedef": 0, "square": 0, "hex": 0, "yok": 0}
    for k, x, y in sayimlar:
        aday = [(np.hypot(n["merkez_xy"][0] - x, n["merkez_xy"][1] - y), n["tur"]) for n in kareler[k]]
        aday = [a for a in aday if a[0] < 20]
        sonuc[min(aday)[1] if aday else "yok"] += 1
    return sonuc
