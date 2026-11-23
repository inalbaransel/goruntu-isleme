# Hafta 10 – Görev 1: Stereo Eşleştirme ile Fark Haritası (Disparity Map)

> **Görev:** Tsukuba veri setinin 1. ve 3. resimlerini (`scene1.row3.col1.ppm`, `scene1.row3.col3.ppm`) kullanarak OpenCV'nin stereo eşleştirme fonksiyonlarıyla bir fark haritası oluşturmak, haritadaki renklerin anlamını yorumlamak ve bu haritanın gerçek bir derinlik ölçümü sağlayıp sağlamadığını tartışmak.

Çalıştırmak için:

```bash
python3 solution.py
```

Üretilen dosyalar: `disparity_bm.png`, `disparity_sgbm_gri.png`, `disparity_sgbm_renkli.png` (renk skalalı), `karsilastirma.png` (4'lü panel).

---

## 1. Yöntem

### 1.1. Fark (disparity) nedir?

Aynı sahne, yatayda kaydırılmış iki kamerayla çekildiğinde bir 3B nokta sol resimde $x_L$, sağ resimde $x_R$ sütununda görünür. Fark:

$$d = x_L - x_R$$

Tsukuba resimleri zaten **rektifiye** edilmiştir (kameralar paralel, epipolar doğrular yatay). Bu yüzden eşleşen nokta aynı satırda aranır; arama 2B yerine 1B olur.

Kamera `col1 → col5` yönünde sağa kaydığı için **col1 = sol**, **col3 = sağ** resimdir. İki resim arasında 2 kamera adımı olduğundan farklar yaklaşık 0–30 piksel aralığındadır; bu nedenle `numDisparities = 32` seçildi (16'nın katı olmak zorunda).

### 1.2. Kullanılan OpenCV fonksiyonları

| Fonksiyon | Mantık | Sonuç |
|---|---|---|
| `cv2.StereoBM_create(numDisparities=32, blockSize=15)` | Her piksel için 15×15 bloğu sağ resimde aynı satırda kaydırıp SAD (mutlak fark toplamı) en küçük olanı seçer. Yerel ve hızlı. | Gürültülü, dokusuz bölgelerde boşluklar; geçersiz piksel ≈ **%21.5** |
| `cv2.StereoSGBM_create(...)` | Blok maliyetine ek olarak, komşu pikseller arası fark değişimine ceza ($P_1$: ±1 değişim, $P_2$: büyük sıçrama) ekler ve maliyeti birkaç yönde toplar (yarı-global). | Pürüzsüz, nesne sınırları belirgin; geçersiz piksel ≈ **%4.5** |

> `compute()` sonucu **16 ile çarpılmış** `int16` döner, bu nedenle gerçek piksel farkı için `/ 16.0` yapılır.

---

## 2. Sonuçlar

![Karşılaştırma](karsilastirma.png)

![SGBM renkli fark haritası](disparity_sgbm_renkli.png)

SGBM haritasından ölçülen ortalama fark değerleri:

| Nesne | Fark $d$ (piksel) | Renk (JET) |
|---|---|---|
| Lamba | ≈ 28 | Kırmızı |
| Ön plandaki kutu | ≈ 23 | Sarı |
| Heykel (yüz) | ≈ 21 | Sarı-yeşil |
| Masa / kamera arkası | ≈ 12–17 | Açık mavi / camgöbeği |
| Arka plandaki raf / duvar | ≈ 10 | Koyu mavi |

---

## 3. Renklerin Anlamı

* Haritadaki her pikselin rengi, o noktanın **iki resim arasında ne kadar kaydığını** (piksel cinsinden fark) gösterir.
* **Kırmızı / sıcak renkler (gri haritada beyaz) → büyük fark → kameraya YAKIN nesneler.** Lamba sahnenin en önündedir, bu yüzden en kırmızı bölgedir.
* **Mavi / soğuk renkler (gri haritada koyu) → küçük fark → kameradan UZAK nesneler.** Arka plandaki raf ve duvar mavi görünür.
* Heykel ve kutu ara renklerdedir (sarı/turuncu): lambanın arkasında, rafın önündedirler. Yani renk sıralaması sahnedeki **derinlik sıralamasını** doğru veriyor.
* **Siyah bölgeler → geçersiz / hesaplanamayan pikseller:**
  * **Sol kenardaki şerit:** Sol resmin en solundaki pikseller sağ resimde hiç görünmez (görüş alanı dışında), bu yüzden en az `numDisparities` genişliğinde şerit boştur.
  * **Nesnelerin sol kenarlarındaki ince siyah gölgeler (oklüzyon):** Önde duran nesne (lamba, heykel) bir kamerada arkadaki yüzeyi örter; o yüzeyin karşılığı diğer resimde yoktur.
  * **Dokusuz / tekrarlı bölgeler:** Düz duvar, tekdüze yüzey gibi yerlerde eşleştirme belirsizdir; özellikle StereoBM burada boşluk bırakır.

Burada kullanılan temel ilişki şudur: **fark ne kadar büyükse nesne o kadar yakındır** (aşağıdaki formüldeki ters orantı).

---

## 4. Fark Haritası Gerçek Bir Derinlik Ölçümü Sağlıyor mu?

**Kısa cevap: Hayır, tek başına sağlamaz. Sağladığı şey göreli (bağıl) derinlik bilgisidir.** Gerçek (metrik) derinliğe ancak kamera kalibrasyonu bilinirse dönüştürülebilir.

### 4.1. Fark → derinlik dönüşümü

Rektifiye edilmiş paralel stereo düzende benzer üçgenlerden:

$$Z = \frac{f \cdot B}{d}$$

* $Z$: noktanın kameraya uzaklığı (metre)
* $f$: odak uzaklığı (piksel)
* $B$: iki kamera merkezi arası mesafe, **baseline** (metre)
* $d$: fark (piksel)

Fark haritası yalnızca $d$'yi verir. $f$ ve $B$ bilinmeden **metre cinsinden** bir değer elde edilemez. Bu ödevde bize kalibrasyon bilgisi verilmediği için harita sadece "lamba heykelden daha yakın, heykel raftan daha yakın" türünden **sıralama / göreli derinlik** söyler.

Ayrıca ilişki **doğrusal değildir** ($Z \propto 1/d$): fark 28'den 21'e düştüğünde derinlik ~%33 artar, ama 10'dan 3'e düştüğünde ~3 kat artar. Yani renkler arasındaki eşit adımlar, eşit mesafe farkı anlamına gelmez.

### 4.2. Kalibrasyon bilinse bile ölçüm neden kusurlu?

1. **Ayrık (piksel) çözünürlük:** $d$ yalnızca piksel (SGBM'de 1/16 piksel) adımlarla bulunur. Derinlik hatası $\Delta Z \approx \dfrac{Z^2}{f B}\,\Delta d$ şeklinde mesafenin **karesiyle** büyür; uzak nesnelerde ölçüm çok kaba olur.
2. **Eksik veriler:** Oklüzyon bölgeleri, görüş alanı dışı şerit ve dokusuz yüzeylerde fark hiç hesaplanamıyor (siyah). Bu pikseller için derinlik yok.
3. **Hatalı eşleştirmeler:** StereoBM çıktısında görüldüğü gibi bloklar nesne sınırlarına "taşar", dokusuz bölgelerde yanlış değerler çıkar. SGBM daha iyi ama yine de sınırlarda yumuşatma yapar.
4. **Parametre bağımlılığı:** `blockSize`, `P1`, `P2`, `uniquenessRatio` gibi parametreler değiştikçe harita değişir; yani sonuç sahnenin fiziksel gerçeği kadar algoritma seçimine de bağlıdır.

### 4.3. Sonuç

Fark haritası, sahnedeki nesnelerin **kameraya göre sıralamasını ve göreli uzaklıklarını** başarıyla gösteriyor (lamba > kutu > heykel > masa > arka plan). Ancak bu bir **piksel cinsinden kayma** ölçüsüdür, doğrudan bir derinlik ölçümü değildir. Gerçek derinlik için kamera kalibrasyonu ($f$, $B$) gerekir ve elde edilen derinlik de piksel çözünürlüğü, oklüzyonlar ve eşleştirme hataları nedeniyle özellikle uzak ve dokusuz bölgelerde güvenilirliğini kaybeder.
