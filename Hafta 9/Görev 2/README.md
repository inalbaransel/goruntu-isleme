# Hafta 9 – Görev 2: 1000x1000 BMP Açma, Griye Dönüştürme ve Boyut Kıyaslaması

> **Görev:** OpenCV kullanarak $1000 \times 1000$ boyutunda renkli bir Bitmap (`.bmp`) resmi açmak, ekranda göstermek, bu resmi gri tonlu resme dönüştürüp tekrar `.bmp` formatında kaydetmek ve iki resmin diskte kapladığı alanı çözünürlük ile kanal sayısı açısından kıyaslamak.

---

## 1. Mantık ve Matematiksel Hesaplama

### 1.1. Bitmap (.BMP) Dosya Yapısı

Sıkıştırmasız (uncompressed) standart bir Windows BMP dosyasının yapısı aşağıdaki ana bölümlerden oluşur:

1. **BMP Dosya Başlığı (File Header):** 14 bayt (Dosya türü `BM`, dosya boyutu, veri başlangıç ofseti vb.)
2. **DIB Bilgi Başlığı (BITMAPINFOHEADER):** 40 bayt (Genişlik, yükseklik, renk derinliği/bpp, sıkıştırma türü vb.)
3. **Renk Paleti (Color Table):**
   - **24-bit renkli BMP'de:** Renk paleti **yoktur** (0 bayt). Her piksel doğrudan kendi B, G, R değerini taşır.
   - **8-bit gri seviye BMP'de:** 256 gri seviyenin her biri için 4 baytlık bir renk paleti girişi bulunur:  
     $$256 \times 4\text{ bayt} = 1024\text{ bayt}$$
4. **Piksel Verisi Dizisi (Pixel Array):** Piksellerin ham bayt dizisi.

---

### 1.2. Çözünürlük ve Kanal Sayısı İlişkisi

* **Çözünürlük (Resolution):**  
  $$\text{Toplam Piksel} = \text{Genişlik} \times \text{Yükseklik} = 1000 \times 1000 = 1.000.000\text{ piksel}$$

* **Renkli Resim (24-bit BGR - 3 Kanal):**
  - Kanal sayısı: **3** (Mavi, Yeşil, Kırmızı)
  - Piksel başına bayt: **3 bayt** ($3 \times 8\text{ bit} = 24\text{ bit}$)
  - Ham piksel verisi boyutu:  
    $$1000 \times 1000 \times 3 = 3.000.000\text{ bayt}$$
  - Toplam dosya boyutu (Başlık + Piksel):  
    $$14 + 40 + 3.000.000 = \mathbf{3.000.054\text{ bayt}}\; (\approx 2.861\text{ MiB})$$

* **Gri Tonlu Resim (8-bit Grayscale - 1 Kanal):**
  - Kanal sayısı: **1** (Yalnızca Parlaklık / Luma)
  - Piksel başına bayt: **1 bayt** ($8\text{ bit}$)
  - Ham piksel verisi boyutu:  
    $$1000 \times 1000 \times 1 = 1.000.000\text{ bayt}$$
  - Toplam dosya boyutu (Başlık + Palet + Piksel):  
    $$14 + 40 + 1024 + 1.000.000 = \mathbf{1.001.078\text{ bayt}}\; (\approx 0.955\text{ MiB})$$

---

## 2. Karşılaştırma Tablosu

| Metrik / Özellik | Renkli Resim (`renkli_1000x1000.bmp`) | Gri Tonlu Resim (`gri_1000x1000.bmp`) | Değişim / Oran |
| :--- | :--- | :--- | :--- |
| **Genişlik x Yükseklik** | $1000 \times 1000$ piksel | $1000 \times 1000$ piksel | Aynı ($1:1$) |
| **Toplam Piksel Sayısı** | $1.000.000$ | $1.000.000$ | Aynı ($1:1$) |
| **Kanal Sayısı** | **3 kanal** (BGR) | **1 kanal** (Gray) | **$3 \rightarrow 1$ ($1/3$ oran)** |
| **Renk Derinliği** | 24-bit (3 bayt/piksel) | 8-bit (1 bayt/piksel) | $1/3$ oran |
| **Başlık + Palet Boyutu** | $54$ bayt | $1078$ bayt ($54 + 1024$) | $+1024$ bayt (Palet) |
| **Ham Piksel Verisi** | $3.000.000$ bayt | $1.000.000$ bayt | **Tam 3 kat** ($3.00\times$) |
| **Diskteki Gerçek Boyut** | **$3.000.054$ bayt** | **$1.001.078$ bayt** | **$\approx 2.9968$ kat (~3 kat)** |
| **Diskteki Boyut (MB)** | $\approx 2.861$ MB | $\approx 0.955$ MB | $\approx 3$ kat küçülme |

### Neden Tam 3.00 Kat Değil?
Ham piksel verisi tam olarak $3:1$ ($3.000.000 / 1.000.000 = 3.00$) oranındadır. Ancak diskteki dosya boyutunda 8-bit BMP dosyasına eklenen **1024 baytlık renk paleti (Color Palette Table)** yer aldığından, toplam dosya oranı:
$$\frac{3.000.054}{1.001.078} \approx 2.99683$$
olarak gerçekleşir.

---

## 3. Kod Açıklaması (`main.cpp`)

### 3.1. Resmi Açma ve Kontrol Etme
```cpp
cv::Mat renkliResim = cv::imread("renkli_1000x1000.bmp", cv::IMREAD_COLOR);
if (renkliResim.empty()) {
    std::cerr << "Dosya okunamadi!" << std::endl;
    return -1;
}
```
- `cv::IMREAD_COLOR`: Resmi 3 kanallı BGR renk uzayında yükler.
- `renkliResim.empty()`: Dosyanın başarıyla okunup okunmadığını kontrol eder.

### 3.2. Ekranda Gösterme
```cpp
cv::namedWindow("1 - Renkli Resim (1000x1000)", cv::WINDOW_AUTOSIZE);
cv::imshow("1 - Renkli Resim (1000x1000)", renkliResim);
```
- `cv::imshow`: Görüntüyü bir GUI penceresi içinde ekrana basar.

### 3.3. Gri Seviyeye Dönüştürme
```cpp
cv::Mat griResim;
cv::cvtColor(renkliResim, griResim, cv::COLOR_BGR2GRAY);
```
- `cv::cvtColor` fonksiyonu ve `COLOR_BGR2GRAY` bayrağı kullanılarak 3 kanal ($B, G, R$), tek bir parlaklık ($Y$) kanalına indirgenir:
  $$Y = 0.299 \cdot R + 0.587 \cdot G + 0.114 \cdot B$$

### 3.4. Gri Resmi BMP Olarak Diske Kaydetme
```cpp
cv::imwrite("gri_1000x1000.bmp", griResim);
```
- Tek kanallı `cv::Mat` matrisi, 8-bit indeksli BMP formatında diske yazılır.

### 3.5. Dosya Boyutlarını Disktan Okuma ve Kıyaslama
```cpp
std::uintmax_t renkliBoyut = std::filesystem::file_size("renkli_1000x1000.bmp");
std::uintmax_t griBoyut = std::filesystem::file_size("gri_1000x1000.bmp");
```
- `std::filesystem::file_size` ile dosyanın diskteki kesin bayt değeri okunur ve ekrana tablo halinde yazdırılır.

---

## 4. Derleme ve Çalıştırma

### C++ (CMake ile):
```bash
# Görev 2 klasörüne gidin
cd "Hafta 9/Görev 2"

# Build klasörü oluşturup derleyin
mkdir -p build && cd build
cmake ..
cmake --build .

# Programı çalıştırın (Pencereler ekranda açılır)
./gorev2

# GUI olmadan (terminalden hızlı test için):
./gorev2 --no-gui
```

---

## 5. Çıktı Ekranı (Terminal Logu)

```text
==========================================================
         GORUNTU ISLEME - HAFTA 9: GOREV 2                
==========================================================
[1] Renkli resim basariyla acildi: renkli_1000x1000.bmp
    - Cozunurluk   : 1000 x 1000 piksel
    - Kanal Sayisi : 3 (Mavi, Yesil, Kirmizi - BGR)

[2] Resim gri seviyeye donusturuldu (cv::COLOR_BGR2GRAY).
    - Cozunurluk   : 1000 x 1000 piksel
    - Kanal Sayisi : 1 (Tek Kanal - Parlaklik / Luma)
    - Gri resim kaydedildi: gri_1000x1000.bmp

==========================================================
         DISK VE BELLEK BOYUTU KIYASLAMASI                
==========================================================
Metrik / Ozellik        Renkli Resim (.bmp)   Gri Resim (.bmp)      
----------------------------------------------------------
Format                  BMP (24-bit RGB/BGR)  BMP (8-bit Gray)      
Cozunurluk (W x H)      1000 x 1000           1000 x 1000           
Toplam Piksel           1.000.000 piksel      1.000.000 piksel      
Kanal Sayisi            3 Kanal               1 Kanal               
Piksel Basina Bayt      3 Bayt (24 bit)       1 Bayt (8 bit)        
Ham Piksel Verisi       3.000.000 Bayt        1.000.000 Bayt        
Gercek Dosya Boyutu     3000054 Bayt          1001078 Bayt
Boyut (MB)              2.861 MB              0.955 MB
----------------------------------------------------------
[ANALIZ] Cozunurluk ayni kalirken kanal sayisi 3'ten 1'e dusmustur.
         Buna bagli olarak disk boyutu yaklasik 3.00 kat azalmistir.
         (Farkin tam 3.00 olmamasinin nedeni, 8-bit BMP dosyasindaki
          1024 baytlik renk paleti tablosudur).
==========================================================
```
