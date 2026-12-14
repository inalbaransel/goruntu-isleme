# Hafta 12 – Görev 3: Kendi SSD ve NCC Fonksiyonlarımız

> **Görev:** `my_ssd` ve `my_ncc` fonksiyonlarını NumPy ile yazmak, OpenCV'nin `TM_SQDIFF` ve `TM_CCOEFF_NORMED` sonuçlarıyla piksel farkı ve süre açısından karşılaştırmak, sonra `fikstur_B`'de denemek ve eğimli ışıkta hangisinin neden daha dayanıklı olduğunu açıklamak.

```bash
python3 solution.py
```

Çıktılar: `fikstur_B_ssd_ncc.png`, `cikti.txt`

## Formüller

$$SSD(x,y)=\sum_{i,j}\big(I(x+i,y+j)-T(i,j)\big)^2=\sum I^2-2\sum I\,T+\sum T^2$$

$$NCC(x,y)=\frac{\sum (I-\bar I)(T-\bar T)}{\sqrt{\sum (I-\bar I)^2\,\sum (T-\bar T)^2}}$$

* $\sum I$ ve $\sum I^2$ (pencere toplamları) **integral resim** (`cumsum`) ile her konum için O(1) hesaplanır.
* $\sum I\,T$ (çapraz terim) iki yolla yazıldı:
  * `capraz_dogrudan`: `sliding_window_view` + `einsum`, tanımın birebir karşılığı;
  * `capraz`: korelasyon teoremiyle **NumPy FFT** ($\mathcal{F}^{-1}\{\mathcal{F}(I)\cdot\overline{\mathcal{F}(T)}\}$). İki sonuç arasındaki göreli fark 7e-16.
* NCC'de $\sum(T-\bar T)=0$ olduğu için pay $\sum I\,(T-\bar T)$ olarak sadeleşir.

## Karşılaştırma (fikstur_A, 683x463 konum)

| | Maks. fark | Ort. fark | Göreli maks. fark | Kendi süre | OpenCV süre |
|---|---|---|---|---|---|
| my_ssd ↔ TM_SQDIFF | 1.0 (değerler ~1e7) | 0.07 | 4e-8 | 17.7 ms | 5.2 ms |
| my_ncc ↔ TM_CCOEFF_NORMED | 4.7e-5 | 1.8e-6 | 4.7e-5 | 24.7 ms | 5.1 ms |

* Sonuçlar **sayısal olarak aynı**. Farklar float32 (OpenCV) ile float64 (bizim) yuvarlama farkından geliyor. En iyi konum iki yöntemde de birebir aynı.
* Süre (aynı makinede):
  * çift `for` döngüsüyle SSD (tahmini): **~4600 ms**
  * `sliding_window_view` + `einsum` (çapraz terim): **~410 ms**
  * FFT + integral resim: **~18–25 ms**
  * OpenCV: **~5 ms** (optimize C++/SIMD, yine DFT tabanlı)

## fikstur_B'de deneme

![SSD ve NCC](fikstur_B_ssd_ncc.png)

Doğru takılı 17 parçanın cep merkezindeki skorları (ışık soldan sağa artıyor):

| | En iyi parça | En kötü parça | Oran | En iyi boş cep |
|---|---|---|---|---|
| my_ssd (küçük = iyi) | 1.24e6 | 2.11e7 | **17x** | 2.14e7 |
| my_ncc (büyük = iyi) | 0.960 | 0.931 | 1.03x | 0.05 |

Sabit eşikle bulunan parça sayısı (doğrusu 17–18):

| SSD < 2e6 | SSD < 5e6 | SSD < 1e7 | SSD < 2e7 | NCC > 0.5 | NCC > 0.8 | NCC > 0.9 |
|---|---|---|---|---|---|---|
| 4 | 10 | **31** (yanlışlar başladı) | 191 | 19 | 18 | 17 |

## Hangisi daha dayanıklı, neden?

**NCC çok daha dayanıklı.**

* **SSD**, piksel değerlerini doğrudan çıkarır. Eğimli ışık resmin solunu karartınca parça şablondan $b$ kadar koyu görünür ve SSD'ye her piksel için $b^2$ eklenir ($68\times68$ piksel üzerinden). Bu yüzden aynı parçanın skoru solda sağdakinin **17 katı**. En kötü doğru parça (2.11e7) ile en iyi boş cep (2.14e7) arasında yalnızca %1.3 fark var. Sabit bir eşik ya karanlık parçaları kaçırıyor (2e6'da 4 parça) ya da parça bulmadan önce parlak zeminde yanlış tespitler üretmeye başlıyor (1e7'de 31 tespit).
* **NCC**, pencerenin ortalamasını çıkarır ($\Rightarrow$ $+b$ parlaklık kaymasını yok eder) ve standart sapmaya böler ($\Rightarrow$ $a\cdot I$ kontrast değişimini yok eder). Böylece $I' = aI+b$ biçimindeki yerel ışık değişimlerinden etkilenmez. 68 piksellik pencerede ışık eğimi yaklaşık sabit kaldığı için tüm parçalar 0.93–0.96, boş cepler ≈0.05 veriyor. 0.5 ile 0.9 arasındaki her eşik çalışıyor.
* NCC'nin bedeli: daha fazla hesap (pencere ortalaması ve varyansı) ve düz, dokusuz bölgelerde paydanın sıfıra yaklaşması. Bu nedenle kodda payda 0 olduğunda skor 0 yapılır.
