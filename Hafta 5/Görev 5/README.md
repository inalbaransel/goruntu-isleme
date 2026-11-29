# Hafta 5 – Görev 5: X-Işını Bagaj Görüntülerinin Renklendirilmesi

> Kaggle [HUMS X-ray dataset](https://www.kaggle.com/datasets/orvile/hums-x-ray-dataset), Kaggle sayfasının kaynağı olan [GitHub reposundan](https://github.com/ElifErarslan1/HUMS-X-ray-Dataset) alındı. Veri setindeki klasörün asıl adı `ThreatsRGB`. Bu klasörden seçilen 5 görüntü `ThreadsRGB/` altında: `image_0_1000`, `_1072`, `_1196`, `_1212`, `_1222`.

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

## Sonuçlar

Panellerde sırasıyla Orijinal | Gri | Bagaj paleti | TURBO var.

![](sonuclar/image_0_1000_panel.jpg)
![](sonuclar/image_0_1212_panel.jpg)
![](sonuclar/image_0_1072_panel.jpg)
![](sonuclar/image_0_1196_panel.jpg)
![](sonuclar/image_0_1222_panel.jpg)

| Görüntü | Boyut | Gri ortalama | Orijinal ile ortalama ton farkı (0–90) |
|---|---|---|---|
| image_0_1000 | 789×478 | 220.6 | 22.6 |
| image_0_1072 | 581×478 | 187.9 | 13.1 |
| image_0_1196 | 581×478 | 178.7 | 14.0 |
| image_0_1212 | 793×584 | 217.1 | 12.2 |
| image_0_1222 | 643×520 | 197.0 | 11.4 |

### Gözlemler
* **Kalın metal en belirgin.** Valiz iskeleti, tekerlek ve çekme kolu gibi kalın metal parçalar bagaj paletinde koyu mavi/siyah çıkıyor; orijinalde de mavi. Bu bölgelerde iki renklendirme benzer.
* **İnce bıçaklar farklı renge düşüyor.** Orijinalde bütün bıçaklar malzemeleri metal olduğu için mavi. Bizde ince bıçak ağızları az soğurduğu için orta gri seviyede kalıyor ve **yeşil** (karışık malzeme) oluyor. Yukarıda anlatılan kalınlık–malzeme karışıklığı burada açıkça görülüyor: tek kanallı gri görüntüden ince bir metal ile kalın bir plastiği ayırmak mümkün değil.
* **Organik içerik turuncu.** Kumaş ve valiz kabuğu gibi organik içerik turuncu/sarı tonlarda çıkıyor, orijinaldeki turuncu tonlarla uyumlu. Ortalama ton farkının küçük olması (11–23 / 90) da bu yüzden.
* **CLAHE'nin yan etkisi.** CLAHE, bıçakların içindeki dokuyu ve üst üste binen nesnelerin sınırlarını gri resme göre daha görünür kılıyor. Ama tarayıcının yatay şerit gürültüsünü de (1212'nin üst kısmı) güçlendiriyor.
* **TURBO uygun değil.** TURBO'da boş arka plan **kırmızı** çıkıyor ve bütün resim alarm gibi görünüyor. Tehlikeli nesne ayrışmıyor. Bu, gökkuşağı paletlerinin güvenlik operatörü için uygun olmadığını doğruluyor.
* **image_0_1000'de ton farkı daha yüksek (22.6).** Bu resimde çok sayıda ince metal nesne var ve bunlar bizde yeşil, orijinalde mavi çıkıyor.
