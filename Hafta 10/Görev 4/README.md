# Hafta 10 – Görev 4: SGM (Semi-Global Matching) Algoritmasının Kendi Gerçeklemesi

> **Görev:** SGBM algoritmasını kendimiz gerçeklemek ve smoothness (yumuşak geçiş) parametresinin ne işe yaradığını yazmak.

```bash
python3 solution.py
```

`cv2.StereoSGBM` kullanılmadı; tüm algoritma NumPy ile yazıldı. Doğruluk, Tsukuba'nın **gerçek fark haritasına** (`truedisp.row3.col3.pgm`, hocanın verdiği zip'ten) göre ölçüldü. Ortak değerlendirme kodu: [`../stereo_ortak.py`](../stereo_ortak.py).

> Gerçek fark haritası 3. kameranın (col3 = sağ resim) bakışına göre ve komşu kameralar arası fark ×16 olarak kaydedilmiş. col1–col3 arasında 2 kamera adımı olduğu için gerçek fark = değer / 16 × 2. Bu yüzden değerlendirmede bütün yöntemler **sağ resim referans** alınarak çalıştırıldı (resimler aynalanıp yer değiştiriliyor). Kötü piksel = gerçek farktan 2 pikselden fazla sapan piksel; kenardaki 18 piksel sayılmıyor (Middlebury standardı).

---

## 1. Algoritma

| Adım | Fonksiyon | Açıklama |
|---|---|---|
| 1. Eşleştirme maliyeti | `census`, `maliyet_hacmi` | 7×7 **Census** dönüşümü: her komşu merkezden küçük mü → 48 bitlik kod. Maliyet = iki kodun **Hamming** uzaklığı. Parlaklık farkına dayanıklı. Sonuç: $C(p,d)$, boyut 288×384×32 |
| 2. Yarı-global birleştirme | `yol_birlestir`, `bir_adim` | **8 yönde** (yatay, dikey, 4 çapraz) dinamik programlama |
| 3. Fark seçimi | `sgm` | $d(p)=\arg\min_d S(p,d)$ + parabolik alt-piksel |
| 4. Son işlem | `sgm` | Sol-sağ tutarlılık kontrolü (oklüzyonları ele) + 3×3 medyan |

Her yön $r$ için, resmin kenarından başlayarak yol boyunca:

$$L_r(p,d) = C(p,d) + \min\Big(L_r(p-r,d),\; L_r(p-r,d\pm1)+P_1,\; \min_k L_r(p-r,k)+P_2\Big) - \min_k L_r(p-r,k)$$

$$S(p,d) = \sum_{r} L_r(p,d)$$

Sondaki $-\min_k L_r$ terimi sonucu değiştirmez, sadece değerlerin yol boyunca sınırsız büyümesini engeller. Hız için her adımda bir sütunun (veya satırın) tamamı vektörel olarak işleniyor.

## 2. Sonuç

![karşılaştırma](karsilastirma.png)

| Yöntem | Kötü piksel (>2 px) | Ortalama hata | Kapsama | Süre |
|---|---|---|---|---|
| cv2.StereoSGBM | 5.5 % | 0.81 px | 92.7 % | 0.01 s |
| **Kendi SGM** (P1=8, P2=96) | **4.6 %** | **0.58 px** | 92.4 % | 0.33 s |

Kendi gerçeklememiz OpenCV'den biraz **daha doğru**. Bunun başlıca sebebi maliyet olarak blok SAD yerine Census kullanılması ve 8 yön (OpenCV `SGBM_3WAY` modu daha az yön kullanıyor). OpenCV ise C++ ve SIMD sayesinde ~30 kat hızlı.

## 3. Smoothness (P1, P2) parametresi ne işe yarar?

Yalnızca piksel maliyetine bakılırsa (WTA = winner takes all), dokusuz ya da tekrarlı bölgelerde birçok fark değeri aynı derecede iyi görünür ve harita gürültülü olur. SGM, maliyete **komşu pikseller arasındaki fark değişimi için bir ceza** ekler:

* **P1:** Komşu ile fark **±1** değişirse verilen küçük ceza. Eğik yüzeylerin (masa, zemin) pürüzsüz ama eğimli çıkmasını sağlar.
* **P2:** Fark **1'den fazla sıçrarsa** verilen büyük ceza. Nesne sınırı dışında ani sıçramaları engeller; gerçek bir derinlik sınırı varsa o noktadaki maliyet farkı P2'yi aşacak kadar büyük olduğunda sıçramaya izin verilir.

Yani P1/P2, "**veriye uy**" (maliyet C) ile "**pürüzsüz ol**" (ceza) arasındaki dengeyi ayarlar. Deney (sol-sağ kontrolü kapalı):

| P1 | P2 | Kötü piksel | Ortalama hata | Yorum |
|---|---|---|---|---|
| 0 | 0 | 26.1 % | 2.16 | Yumuşatma yok = sadece Census WTA: tuz-biber gibi gürültülü |
| 2 | 24 | 9.0 % | 1.10 | Zayıf: gürültü büyük ölçüde gitti |
| **8** | **96** | **8.3 %** | **0.93** | **En iyi denge** |
| 30 | 400 | 12.0 % | 1.10 | Güçlü: lambanın kolu ve ince yapılar kayboluyor |
| 120 | 2000 | 17.3 % | 1.87 | Aşırı: harita birkaç düz bölgeye çöküyor, lamba ve heykel arka plana karışıyor |

![smoothness](smoothness.png)

* **Çok küçük ceza** → gürültülü, lekeli harita (yanlış eşleşmeler düzeltilmiyor).
* **Çok büyük ceza** → aşırı düzleştirme: ince nesneler (lamba kolu, kamera ayağı) ve nesne sınırları siliniyor, çünkü sıçrama yapmak her zaman çok pahalı.
* **P2 ≫ P1** olmalı: küçük değişimlere (eğik yüzey) ucuz, büyük sıçramalara pahalı ceza.

**Neden 8 yön?** Sadece 2 yatay yönle (klasik satır bazlı dinamik programlama) hata %9.5'e çıkıyor ve haritada yatay **çizgiler** oluşuyor (2. satır ortadaki resim): her satır diğerlerinden bağımsız çözülüyor. Dikey ve çapraz yönler bu tutarsızlığı gideriyor. Algoritmaya "yarı-global" denmesi bu yüzden: gerçek 2B global optimizasyon çok pahalı (NP-zor), SGM bunu birçok 1B yolun toplamıyla yaklaşık olarak çözüyor.
