# Hafta 11 – Görev 1: nxn Komşulukta 8 Seleli Histogram (Yerel Mod)

> **Görev:** Her pikselin nxn komşuluğu için 8 seleli parlaklık histogramı oluşturmak, çıktı pikseline en yüksek selenin id'sini yazmak, sonucu 32 ile çarpıp kaydetmek ve incelemek.

```bash
python3 solution.py
```

Çıktılar: `histogram_modu_n3.png`, `histogram_modu_n7.png`, `histogram_modu_n15.png`, `karsilastirma.png`, `cikti.txt`

## Yöntem

* Sele genişliği 256 / 8 = 32 olduğu için sele id'si `piksel // 32`: 0–31 → 0, 32–63 → 1, …, 224–255 → 7.
* Her piksel için nxn penceredeki 8 sele sayılır, en büyük sayının id'si (0..7) çıktıya yazılır. Eşitlikte küçük id seçilir.
* Hız için her sele ayrı bir ikili maske olarak tutulur ve maske nxn kutu filtresiyle (`cv2.boxFilter`, normalize=False) toplanır. Böylece her piksel için o seledeki komşu sayısı bulunur, ardından 8 kanal üzerinde `argmax` alınır. Sonucun düz çift döngülü tanımla birebir aynı olduğu 60x60'lık bir parça üzerinde `assert` ile kontrol edildi.
* Kaydederken id × 32 yapılır (0, 32, …, 224). Çarpılmasaydı 0–7 değerleri neredeyse tamamen siyah görünürdü.

## Sonuç

![karşılaştırma](karsilastirma.png)

## İnceleme

* Çıktı yalnızca **8 gri tonundan** oluşur. Bu bir tür **niceleme + mod filtresi**: her piksel, komşuluğunda en çok görülen parlaklık aralığına çekilir.
* **n büyüdükçe** resim düz bölgelere (posterize / "karikatür" görünümü) ayrılır. Tüyler gibi ince dokular kaybolur, küçük bölgeler büyük komşularına yutulur (n=15'te gözün içindeki parlama ve tüy çizgileri yok olur).
* Ortalama filtresinden farklı olarak **kenarlar bulanıklaşmaz**. Mod, bölge sınırını kaydırır ama yeni ara tonlar üretmez. Bu yüzden gözler, beyaz kaşlar ve gaga keskin kalır (medyan filtresine benzer, kenarı koruyan bir davranış).
* Sele dağılımı (`cikti.txt`): n arttıkça çoğunluktaki seleler (1 = koyu tüy, 6 = beyaz tüy) büyür, ara seleler (3–4) küçülür. Yani pencere büyüdükçe baskın tonlar azınlıktakileri yutar.
* Kullanım alanı: basit bölütleme ön adımı, gürültü temizleme, doku bölgelerini etiketleme.
