# Hafta 9 – Görev 4: RGB Resmin Farklı Renk Uzaylarına (HSV, HSI, YUV, CIE Lab) Dönüştürülmesi

> **Görev:** RGB renk uzayında ve `.bmp` formatında renkli bir görüntüyü açmak, bu görüntüyü farklı renk uzaylarına (**HSV**, **HSI**, **YUV**, **CIE Lab**) dönüştürmek ve elde edilen her bir görüntüyü tekrar `.bmp` formatında diske kaydetmek.

---

## 1. Dönüştürülen Renk Uzayları ve Matematiksel Formülleri

Görüntü işlemede RGB tabanlı bir görüntüyü farklı renk uzaylarına taşırken aşağıdaki dönüşüm kuralları ve standartlar uygulanır:

### 1.1. RGB $\rightarrow$ HSV (Hue, Saturation, Value)
- **$V$ (Parlaklık):** Kanalların maksimum değeri:
  $$V = \max(R, G, B)$$
- **$S$ (Doygunluk):**
  $$S = \begin{cases} 0, & V = 0 \\ \frac{V - \min(R, G, B)}{V}, & V \neq 0 \end{cases}$$
- **$H$ (Ton):** Açısal renk dalga boyu ($0^\circ - 360^\circ$). OpenCV 8-bit görüntülerde $H \in [0, 180]$, $S, V \in [0, 255]$ olarak kodlanır.

---

### 1.2. RGB $\rightarrow$ HSI (Hue, Saturation, Intensity)
HSI modeli, insan algısını modelleyen bir diğer silindirik uzaydır. HSV'den en temel farkı, parlaklık bileşeninin tepe değer yerine **üç kanalın ortalaması (Intensity)** olmasıdır.

Normalize $r = R/255$, $g = G/255$, $b = B/255$ değerleri üzerinden:
1. **Intensity ($I$):**
   $$I = \frac{r + g + b}{3}$$
2. **Saturation ($S$):**
   $$S = 1 - \frac{3}{r + g + b} \min(r, g, b) \quad (r + g + b > 0)$$
3. **Hue ($H$):**
   $$\theta = \arccos\left(\frac{\frac{1}{2}[(r - g) + (r - b)]}{\sqrt{(r - g)^2 + (r - b)(g - b)}}\right)$$
   $$H = \begin{cases} \theta, & b \le g \\ 360^\circ - \theta, & b > g \end{cases}$$
*8-bit BMP dosyasında saklayabilmek için $H$, $S$ ve $I$ değerleri $[0, 255]$ aralığına tam sayı olarak ölçeklenmiştir.*

---

### 1.3. RGB $\rightarrow$ YUV (Luma, Chroma Blue, Chroma Red)
Standart video ve televizyon yayın standardı (PAL/NTSC dönüşümü):
$$\begin{bmatrix} Y \\ U \\ V \end{bmatrix} = \begin{bmatrix} 0.299 & 0.587 & 0.114 \\ -0.14713 & -0.28886 & 0.436 \\ 0.615 & -0.51499 & -0.10001 \end{bmatrix} \begin{bmatrix} R \\ G \\ B \end{bmatrix}$$
- **$Y$:** Parlaklık (Luminance) bilgisini taşır.
- **$U$ ve $V$:** Renk farkı (Chrominance) bilgilerini taşır ($B-Y$ ve $R-Y$).

---

### 1.4. RGB $\rightarrow$ CIE L\*a\*b\*
CIE L\*a\*b\* uzayına geçerken önce RGB değerleri doğrusal CIE XYZ uzayına, ardından insan algısına göre homojen $L^*, a^*, b^*$ değerlerine dönüştürülür:
- **$L^*$:** Algılanan parlaklık ($0 - 100$ arası, 8-bit'te $0 - 255$).
- **$a^*$:** Yeşil $-$ Kırmızı ekseni.
- **$b^*$:** Mavi $-$ Sarı ekseni.
*Cihazdan bağımsız bir uzaydır; Euclidean mesafesi $\Delta E$ doğrudan algılanan renk farkına karşılık gelir.*

---

## 2. Üretilen ve Kaydedilen Dosyalar

| Dosya Adı | Renk Uzayı | Çözünürlük | Kanal | Dosya Formatı | Boyut |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `orijinal_rgb.bmp` | RGB (BGR) | $800 \times 600$ | 3 | BMP (24-bit) | 1.440.054 Bayt |
| `renk_hsv.bmp` | **HSV** | $800 \times 600$ | 3 | BMP (24-bit) | 1.440.054 Bayt |
| `renk_hsi.bmp` | **HSI** | $800 \times 600$ | 3 | BMP (24-bit) | 1.440.054 Bayt |
| `renk_yuv.bmp` | **YUV** | $800 \times 600$ | 3 | BMP (24-bit) | 1.440.054 Bayt |
| `renk_lab.bmp` | **CIE L\*a\*b\*** | $800 \times 600$ | 3 | BMP (24-bit) | 1.440.054 Bayt |

> **Not:** Tüm dosyalar 3 kanallı (24-bit) ve $800 \times 600$ çözünürlükte olduğundan diskte kapladıkları alan eşittir:
> $$\text{Boyut} = (800 \times 600 \times 3) + 54\text{ bayt başlık} = \mathbf{1.440.054\text{ bayt}}\; (\approx 1.37\text{ MiB})$$

---

## 3. Kod Açıklaması (`main.cpp`)

### 3.1. HSV, YUV ve CIE Lab Dönüşümleri (OpenCV)
```cpp
// 1. HSV Dönüşümü
cv::Mat resimHsv;
cv::cvtColor(resimBgr, resimHsv, cv::COLOR_BGR2HSV);
cv::imwrite("renk_hsv.bmp", resimHsv);

// 2. YUV Dönüşümü
cv::Mat resimYuv;
cv::cvtColor(resimBgr, resimYuv, cv::COLOR_BGR2YUV);
cv::imwrite("renk_yuv.bmp", resimYuv);

// 3. CIE L*a*b* Dönüşümü
cv::Mat resimLab;
cv::cvtColor(resimBgr, resimLab, cv::COLOR_BGR2Lab);
cv::imwrite("renk_lab.bmp", resimLab);
```

### 3.2. Özel HSI Dönüşüm Fonksiyonu
OpenCV doğrudan `COLOR_BGR2HSI` bayrağı içermediği için (yalnızca HLS ve HSV bulunur), HSI dönüşümü ders müfredatındaki teorik formüllere uygun olarak `bgrToHsi()` fonksiyonu ile pikseller üzerinde hesaplanmıştır:
```cpp
double I = (r + g + b) / 3.0;
double S = 1.0 - (3.0 / (r + g + b)) * min({r, g, b});
double H = acos(...); // b > g kontrolü ile 360 - theta
```

---

## 4. Derleme ve Çalıştırma

### C++ (CMake ile):
```bash
cd "Hafta 9/Görev 4"
mkdir -p build && cd build
cmake ..
cmake --build .
./gorev4
```

### Python Alternatifi:
```bash
python3 solution.py
```

---

## 5. Terminal Çıktısı

```text
==========================================================
         GORUNTU ISLEME - HAFTA 9: GOREV 4                
==========================================================
[BILGI] Test resmi olusturuldu: orijinal_rgb.bmp
[ADIM 1] Orijinal BMP resmi aciliyor: orijinal_rgb.bmp
    - Cozunurluk : 800 x 600
    - Kanal      : 3 (RGB / BGR)

[ADIM 2] Renk uzayi donusumleri gerceklestiriliyor...
    [1] HSV donusumu tamamlandi  -> renk_hsv.bmp
    [2] HSI donusumu tamamlandi  -> renk_hsi.bmp
    [3] YUV donusumu tamamlandi  -> renk_yuv.bmp
    [4] CIE Lab donusumu tamamlandi -> renk_lab.bmp

==========================================================
              KAYDEDILEN DOSYALARIN LISTESI               
==========================================================
Dosya Adi                Renk Uzayi     Diskteki Boyut    
----------------------------------------------------------
orijinal_rgb.bmp         RGB (BGR)      1440054 Bayt
renk_hsv.bmp             HSV            1440054 Bayt
renk_hsi.bmp             HSI            1440054 Bayt
renk_yuv.bmp             YUV            1440054 Bayt
renk_lab.bmp             CIE Lab        1440054 Bayt
==========================================================
```
