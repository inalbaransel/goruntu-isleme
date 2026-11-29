# Hafta 5 – Görev 5: X-Işını Bagaj Görüntülerinin Renklendirilmesi

> Kaggle [HUMS X-ray dataset](https://www.kaggle.com/datasets/orvile/hums-x-ray-dataset) → `ThreadsRGB` klasöründeki 5 görüntü, bu klasördeki **`ThreadsRGB/`** altına konmalı (Kaggle girişi gerektirdiği için elle indiriliyor).

```bash
python3 solution.py
```

Çıktılar `sonuclar/` klasörüne yazılıyor: her görüntü için `_gri.png`, `_bagaj.png` ve 4'lü `_panel.jpg` (Orijinal | Gri | Bagaj paleti | TURBO).

## Akış
1. BGR → gri (Görev 3'teki ağırlıklı formül)
2. **CLAHE** (clip 2.0, 8×8): bagajın yoğun bölgelerinin içindeki detay da görünsün diye yerel kontrast artırma
3. Kendi tasarladığımız **"bagaj" paleti** ile LUT renklendirme (kıyas için `COLORMAP_TURBO` da üretiliyor)

## Palet ve seçilme nedeni

![palet](bagaj_paleti.png)

| Gri seviye | Renk | Anlamı (X-ışınında koyu = çok soğurulan = yoğun) |
|---|---|---|
| 0 | Siyah | Işını tamamen durduran kalın metal |
| 40 | Koyu mavi | Metal / yoğun inorganik (bıçak, silah, batarya) |
| 100 | Yeşil | Orta yoğunluk, karışık malzeme (plastik, cam) |
| 170 | Turuncu | Düşük yoğunluklu organik (kumaş, gıda, patlayıcı şüphesi) |
| 235 | Açık sarı | Çok ince malzeme |
| 255 | Beyaz | Boş alan |

* **Alışkanlık:** Havalimanı tarayıcılarında operatörler zaten *turuncu = organik, yeşil = karışık, mavi = metal* kuralıyla çalışıyor. Aynı sırayı kullanmak operatörün yeni bir renk sistemi öğrenmesini gerektirmiyor.
* **Tehlike vurgusu:** En yoğun nesneler (silah, bıçak) en koyu ve en doygun renklerde (siyah/koyu mavi) kalıyor; açık renkli arka plandan en çok bunlar ayrışıyor.
* **Neden JET/TURBO değil:** Gökkuşağı paletleri yoğunlukla ilgisi olmayan sahte sınırlar (sarı–camgöbeği geçişleri) oluşturuyor ve kırmızıyı "tehlike" gibi gösteriyor. TURBO kıyas için panelde var; nesne sınırları belirgin ama renk–malzeme ilişkisi sezgisel değil.
* CLAHE sayesinde metal nesnenin içi tek düze siyah yerine dokulu görünüyor (ör. bir silahın namlu/kabza ayrımı).

## Orijinal renkli görüntü ile fark

Script her görüntü için orijinal ile bizim renklendirme arasındaki ortalama ton (hue) farkını yazıyor.

* Orijinal veri setindeki renkler **çift enerjili** (dual-energy) tarayıcıdan geliyor: iki farklı enerjideki soğurma oranından malzemenin **atom numarası** tahmin edilip renk ona göre veriliyor. Yani orijinalde renk = *malzeme türü*.
* Bizim elimizde tek bir gri kanal var; renk = sadece *ne kadar soğurulduğu* (kalınlık × yoğunluk). Bu yüzden **ince bir metal levha ile kalın bir organik blok aynı gri seviyede olabilir ve aynı renge boyanır**: orijinalde biri mavi biri turuncu iken bizde ikisi de aynı renk olur.
* Gri dönüşümde kaybolan malzeme bilgisi geri getirilemez; renklendirme yalnızca **yoğunluk farklarını göze daha kolay okunur** hale getiriyor. Orijinal resmin yerini tutmaz, ama CLAHE sayesinde yoğun bölgelerin içindeki şekiller orijinalden daha net görünebiliyor.

> Gerçek resimler indirilip çalıştırıldıktan sonra `sonuclar/*_panel.jpg` dosyalarına bakarak bu bölüme resim bazında gözlem eklenebilir.
