# Hafta 10 – Görev 3: Blok Benzerlik Ölçütleri – SAD, SSD ve ZNCC

> **Görev:** Stereo eşleştirmede blok benzerliğini ölçmek için üç yöntemi (SAD, SSD, ZNCC) test etmek ve avantaj/dezavantajlarını tablo olarak vermek. C++ sürümünde üç fonksiyon aynı parametre sayı ve türleriyle yazılıp **fonksiyon pointer** ile kullanılacak.

Görev hem Python hem C++ ile yapıldı. İki sürüm aynı algoritmayı ve aynı testleri çalıştırıyor ve gürültüsüz senaryolarda birebir aynı sayıları üretiyor.

```bash
# Python
python3 solution.py

# C++
cmake -S . -B build && cmake --build build
./build/gorev3 .
```

`GOSTERME=1` ortam değişkeni verilirse pencere açılmadan yalnızca dosyalar kaydedilir.

| Dosya | İçerik |
|---|---|
| `solution.py` | Python sürümü (ölçütler parametre olarak verilen fonksiyonlar) |
| `main.cpp`, `CMakeLists.txt` | C++ sürümü (`BenzerlikFn` fonksiyon pointer'ı) |
| `karsilastirma.png` / `cpp_karsilastirma.png` | 4 senaryo × 3 yöntem paneli |
| `fark_sad.png`, `fark_ssd.png`, `fark_zncc.png` | Orijinal resimlerde her yöntemin fark haritası |

---

## 1. Üç Benzerlik Ölçütü

$a$ sol resimdeki blok, $b$ sağ resimde $d$ kadar kaydırılmış blok, $n = N \times N$ blok piksel sayısı olsun.

### SAD – Sum of Absolute Differences

$$\text{SAD} = \sum_{i} |a_i - b_i|$$

### SSD – Sum of Squared Differences

$$\text{SSD} = \sum_{i} (a_i - b_i)^2$$

### ZNCC – Zero-mean Normalized Cross Correlation

$$\text{ZNCC} = \frac{\sum_i (a_i - \bar a)(b_i - \bar b)}{\sqrt{\sum_i (a_i - \bar a)^2 \cdot \sum_i (b_i - \bar b)^2}} \in [-1, 1]$$

ZNCC = 1 iki bloğun mükemmel benzer olduğunu gösterir. Üç ölçüt de "küçük = iyi" olacak şekilde kullanılsın diye ZNCC'nin **maliyeti** $1 - \text{ZNCC}$ olarak alındı. Bloğun varyansı sıfırsa (tamamen düz bölge) ZNCC tanımsızdır; bu durumda maliyet sonsuz kabul edilir.

**Neden ZNCC parlaklıktan etkilenmez?** Sağ resim $b' = \alpha b + \beta$ olarak değişsin (kazanç $\alpha$, parlaklık kayması $\beta$):
- Ortalamanın çıkarılması $\beta$'yı yok eder: $b' - \bar{b'} = \alpha (b - \bar b)$.
- Standart sapmaya bölmek $\alpha$'yı yok eder.

Böylece $\text{ZNCC}(a, b') = \text{ZNCC}(a, b)$ olur. SAD ve SSD'de ise bu değişim doğrudan maliyete eklenir.

---

## 2. Kodun Yapısı

### 2.1. C++ – fonksiyon pointer

Üç fonksiyon **aynı imzaya** sahip:

```cpp
typedef double (*BenzerlikFn)(const cv::Mat&, const cv::Mat&, int, int, int, int);
//                            sol resim       sag resim       x    y    d    r

double sad (const cv::Mat& sol, const cv::Mat& sag, int x, int y, int d, int r);
double ssd (const cv::Mat& sol, const cv::Mat& sag, int x, int y, int d, int r);
double zncc(const cv::Mat& sol, const cv::Mat& sag, int x, int y, int d, int r);
```

Blok eşleştirme fonksiyonu ölçütü parametre olarak alıyor ve içeride `olcut(sol, sag, x, y, d, r)` diye çağırıyor; hangi ölçütün kullanıldığını bilmiyor:

```cpp
cv::Mat blokEslestir(const cv::Mat& sol, const cv::Mat& sag, BenzerlikFn olcut, ...);

struct Olcut { const char* ad; BenzerlikFn fn; };
const Olcut olcutler[] = {{"SAD", &sad}, {"SSD", &ssd}, {"ZNCC", &zncc}};
for (const auto& o : olcutler)
    cv::Mat f = blokEslestir(sol, s.sag, o.fn);   // aynı kod, farklı ölçüt
```

### 2.2. Python

Python'da fonksiyonlar da birer nesne olduğu için aynı fikir doğrudan uygulanır: `sad`, `ssd`, `zncc` fonksiyonları `(sol_blok, sag_blok) -> maliyet` imzasıyla yazıldı ve `blok_eslestir_basit(sol, sag, olcut)` fonksiyonuna parametre olarak verildi.

Döngülü sürüm tüm resim için yavaş olduğundan her ölçütün integral image ile hızlandırılmış bir eşi (`sad_hizli`, `ssd_hizli`, `zncc_hizli`) de yazıldı. ZNCC'nin hızlı sürümü için şu blok toplamları kullanıldı: $\sum a$, $\sum b$, $\sum a^2$, $\sum b^2$, $\sum ab$. Program iki sürümün **%100 aynı** sonucu verdiğini bir şerit üzerinde doğruluyor.

### 2.3. Ortak ayarlar

* Blok 11×11, aranan fark 0–31.
* Ham gri seviyeler kullanıldı; Görev 2'deki türev ön filtresi bu sefer **kullanılmadı**. Ön filtre parlaklık farkını kendisi giderdiği için ölçütler arasındaki farkı gizlerdi.
* Sol-sağ tutarlılık kontrolü (±1 px) her yöntemde aynı şekilde uygulandı.

---

## 3. Test Düzeneği

Sol resim sabit tutuldu, sağ resim dört farklı şekilde bozuldu:

| Senaryo | Sağ resme uygulanan | Neyi test ediyor? |
|---|---|---|
| Orijinal | — | Temel doğruluk |
| Parlaklık/kontrast | $0.8 \cdot I + 40$ | Farklı pozlama, kamera kazancı farkı |
| Gauss gürültüsü | $\sigma = 10$ | Sensör gürültüsü |
| Tuz-biber gürültüsü | Piksellerin %5'i rastgele 0 veya 255 | Aykırı değerler (ölü piksel, yansıma) |

**Doğruluk ölçüsü:** Veri setinin gerçek fark haritası (ground truth) elimizde olmadığı için, OpenCV StereoSGBM'in **orijinal** resimlerdeki sonucu **yaklaşık referans** olarak alındı. "Doğru" sayılan pikseller, referansın geçerli olduğu yerlerde referansa 1 pikselden yakın olanlardır; geçersiz bırakılan pikseller yanlış sayılır.

---

## 4. Sonuçlar

![SAD / SSD / ZNCC karşılaştırma](karsilastirma.png)

*Satırlar: senaryo, sütunlar: SAD / SSD / ZNCC. Siyah = geçersiz piksel.*

| Senaryo | Yöntem | Doğru (<1 px) | Geçersiz | Süre (Python / C++) |
|---|---|---:|---:|---:|
| Orijinal | SAD | **77.2%** | 24.0% | 0.14 s / 0.20 s |
| | SSD | 75.5% | 24.3% | 0.13 s / 0.23 s |
| | ZNCC | 76.4% | 24.7% | 0.36 s / 0.50 s |
| Parlaklık/kontrast | SAD | 14.9% | 63.9% | |
| | SSD | 20.3% | 61.0% | |
| | ZNCC | **76.4%** | 24.7% | |
| Gauss gürültüsü | SAD | 61.5% | 35.0% | |
| | SSD | **61.7%** | 34.9% | |
| | ZNCC | 57.5% | 38.2% | |
| Tuz-biber gürültüsü | SAD | **58.5%** | 41.3% | |
| | SSD | 28.0% | 64.8% | |
| | ZNCC | 35.0% | 53.6% | |

*(Gürültülü senaryolarda C++ sürümü farklı bir rastgele sayı üreteci kullandığı için sonuçlar ±1–2 puan farklıdır; sıralama aynıdır. Python sürümü toplam maliyeti integral image ile hesapladığı için daha hızlıdır; C++ sürümü fonksiyon pointer gösterimi için her bloğu döngüyle toplar.)*

### Gözlemler

1. **Orijinal resimlerde** üç yöntem birbirine çok yakın (%75–77). Tsukuba resimleri aynı kamerayla, aynı pozlamayla çekildiği için parlaklık farkı yok ve basit SAD yeterli.
2. **Parlaklık/kontrast değişince SAD ve SSD çöküyor** (%15–20): yalnızca heykel gibi yüksek kontrastlı bölgeler eşleşebiliyor. **ZNCC'nin sonucu ise hiç değişmiyor** (76.4% → 76.4%). Bölüm 1'deki matematiksel değişmezlik deneyde birebir görülüyor.
3. **Gauss gürültüsünde** SAD ve SSD neredeyse eşit. SSD, Gauss gürültüsü için istatistiksel olarak en uygun ölçüt (en küçük kareler) olduğundan çok az önde. ZNCC biraz daha kötü: normalize ettiği için düşük varyanslı (az dokulu) bloklarda gürültüyü de büyütüyor.
4. **Tuz-biber gürültüsünde SSD çöküyor** (%28), SAD ise en dayanıklı (%58.5). Bir aykırı pikselin farkı ~200 ise SAD'ye 200, SSD'ye 40 000 ekliyor; tek bir bozuk piksel tüm bloğun maliyetini belirliyor. ZNCC de karesel terimler içerdiğinden etkileniyor.
5. **Hız:** SAD ≈ SSD < ZNCC. ZNCC her blok için 5 ayrı toplam, bir karekök ve bir bölme gerektiriyor; yaklaşık 2.5 kat daha yavaş.

---

## 5. Avantaj / Dezavantaj Tablosu

| Ölçüt | Avantajları | Dezavantajları | Ne zaman tercih edilir? |
|---|---|---|---|
| **SAD** | • En basit ve en hızlı (yalnızca çıkarma + mutlak değer)<br>• Donanımda (FPGA, SIMD) kolay; çarpma yok<br>• Aykırı değerlere (tuz-biber, yansıma) **en dayanıklı**: hata doğrusal büyür<br>• OpenCV StereoBM'in kullandığı ölçüt | • Parlaklık/kontrast farkına **çok duyarlı** (%77 → %15)<br>• Gauss gürültüsü için istatistiksel olarak en uygun ölçüt değil | Aynı kamera ayarlı, kalibre stereo çiftler; gerçek zamanlı ve gömülü sistemler |
| **SSD** | • SAD kadar hızlı<br>• Gauss gürültüsü için en uygun (en küçük kareler)<br>• Türevlenebilir: alt-piksel ve optimizasyon yöntemlerine uygun<br>• Büyük hataları sert cezalandırdığı için ayırt edicilik biraz daha yüksek | • Aykırı değerlere **en duyarlı** ölçüt: tek bozuk piksel maliyeti domine eder (tuz-biberde %28)<br>• Parlaklık/kontrast farkına duyarlı<br>• Büyük sayılar: taşma riski için geniş veri tipi gerekir | Gauss tipi gürültülü ama aynı pozlamalı görüntüler; optimizasyon tabanlı yöntemler |
| **ZNCC** | • Parlaklık kayması **ve** kontrast/kazanç farkına karşı **tamamen değişmez** (sonuç hiç değişmedi)<br>• Sonuç $[-1, 1]$ aralığında, sahneden bağımsız yorumlanabilir: güven ölçüsü ve eşik olarak kullanılabilir<br>• Farklı kameralar, farklı pozlama, vinyetleme durumunda en güvenilir | • En yavaş (~2.5×): 5 toplam + karekök + bölme<br>• Düz/dokusuz bloklarda varyans ≈ 0 → tanımsız ya da gürültüye aşırı duyarlı<br>• Karesel terimler nedeniyle aykırı değerlerden etkilenir<br>• Yalnızca doğrusal ($\alpha I + \beta$) ışık değişimlerini telafi eder | Farklı kameralar veya otomatik pozlama, değişen aydınlatma; şablon eşleştirme (`TM_CCOEFF_NORMED`) |

### Sonuç

Tek bir "en iyi" ölçüt yok; seçim görüntülerin bozulma türüne bağlı:

* Kameralar aynı ayarlıysa ve hız önemliyse → **SAD**
* Gürültü Gauss tipindeyse → **SSD** (SAD'den çok az iyi)
* Kameralar arasında parlaklık/kontrast farkı varsa → **ZNCC** (fark çok büyük: %15–20'ye karşı %76)
* Aykırı değerler varsa → **SAD** (SSD'den iki kat iyi)

Pratik sistemler bu yüzden çoğu zaman ya SAD'yi bir ön filtreyle (Görev 2'deki türev filtresi gibi, parlaklık farkını önceden yok eder) ya da ZNCC'yi kullanır.
