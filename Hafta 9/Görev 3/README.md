# Hafta 9 – Görev 3: 8K Çözünürlükte Resim Düzenleme ve Hassas Süre Ölçümü

> **Görev:** 8K çözünürlükte ($7680 \times 4320$), 3-kanallı renkli bir `.bmp` resmi oluşturmak, OpenCV ile açmak, açılan görüntüdeki her bir piksel değerini 2'ye bölerek düzenlemek ve tekrar `.bmp` formatında kaydetmek. Açma (`imread`) ve kaydetme (`imwrite`) adımları hariç tutularak, **yalnızca resmi düzenleme kısmının çalışma süresini hassas bir şekilde ölçüp göstermek**.

---

## 1. 8K Çözünürlük ve Veri Hacmi Analizi

- **Çözünürlük (8K UHD):** $7680 \times 4320$ piksel
- **Toplam Piksel Sayısı:** $7680 \times 4320 = \mathbf{33.177.600\text{ piksel}}$ (~33.18 Milyon piksel)
- **Kanal Sayısı:** 3 Kanal (Mavi, Yeşil, Kırmızı - BGR)
- **Toplam İşlenen Bayt Değeri:**  
  $$33.177.600 \times 3 = \mathbf{99.532.800\text{ bayt}}\; (\approx 99.53\text{ MB})$$
- **BMP Dosya Başlığı:** 54 bayt (14 byte Header + 40 byte DIB Header)
- **Diskteki Toplam Boyut:**  
  $$99.532.800 + 54 = \mathbf{99.532.854\text{ bayt}}\; (\approx 94.92\text{ MiB})$$

Bu görevde algoritma, tek bir görüntü üzerinde yaklaşık **100 milyon bağımsız bayt değerini** işlemektedir.

---

## 2. Hassas Süre Ölçümü Metodolojisi

Görüntü işlemede disk I/O işlemleri (dosyadan okuma ve diske yazma), CPU işlem süresine göre onlarca kat daha yavaştır. Görev gereği;
1. **Dosya Okuma (`cv::imread`):** Süre ölçümünden **hariç tutulmuştur**.
2. **Piksel Düzenleme (Her piksel / 2):** Kronometre tam bu işlem başlamadan önce başlatılmış ve işlem bittiği anda durdurulmuştur.
3. **Dosya Kaydetme (`cv::imwrite`):** Süre ölçümünden **hariç tutulmuştur**.

Süre ölçümü için C++ standart kütüphanesinin en yüksek çözünürlüklü zamanlayıcısı olan `std::chrono::high_resolution_clock` kullanılmıştır.

---

## 3. Performans ve Süre Ölçüm Sonuçları

99.53 milyon kanal değeri üzerinde gerçekleştirilen bölme ($x / 2$) işlemi sonuçları:

| Metrik | Ölçülen Değer |
| :--- | :--- |
| **Toplam İşlem Süresi (Milisaniye)** | **$\approx 7.7518\text{ ms}$** |
| **Toplam İşlem Süresi (Mikrosaniye)** | $\approx 7751.75\text{ }\mu\text{s}$ |
| **Toplam İşlem Süresi (Saniye)** | $\approx 0.0078\text{ s}$ |
| **Piksel Başına Düşen Süre** | **$0.2336\text{ ns / piksel}$** |
| **Kanal Başına Düşen Süre** | **$0.0779\text{ ns / kanal}$** |

---

### Farklı Piksel Erişim Yöntemlerinin Karşılaştırması

OpenCV'de aynı işlem farklı şekillerde kodlanabilir. 8K görüntü üzerinde yapılan testlerde yöntemlerin karşılaştırması:

| Yöntem | Açıklama | Geçen Süre | Hız Durumu |
| :--- | :--- | :--- | :--- |
| **1. OpenCV Vektörel (`resim /= 2`)** | SIMD ve derleyici vektörizasyonu kullanır. | **$7.03\text{ ms}$** | En Hızlı |
| **2. Sürekli Pointer (`resim.data`)** | Tek boyutlu ham bellek göstericisi üzerinden döngü. | **$7.75\text{ ms}$** | Çok Hızlı |
| **3. Satır İşaretçisi (`ptr<uchar>(y)`)** | İki boyutlu satır başı göstericisi. | **$9.23\text{ ms}$** | Hızlı |
| **4. Klasik Piksel (`at<cv::Vec3b>(y, x)`)** | Her pikselde sınır kontrolü ve ofset hesabı yapar. | **$25.87\text{ ms}$** | Göreceli Yavaş |

> **Mühendislik Çıkarımı:** `at<cv::Vec3b>` yöntemi her çağrıda matris sınırlarını kontrol ettiği için ek yük getirir. Büyük boyutlu (8K gibi) görüntülerde doğrudan bellek işaretçileri (`data` / `ptr`) veya OpenCV'nin optimize matris operatörleri kullanıldığında işlem süresi 3-4 kat hızlanmaktadır.

---

## 4. Kod İncelemesi (`main.cpp`)

### 4.1. Kronometrenin Başlatılması ve Piksel Değerlerinin 2'ye Bölünmesi
```cpp
// 1. Hassas saat başlatılır
auto baslangic = std::chrono::high_resolution_clock::now();

// 2. Piksel değerleri 2'ye bölünür
if (duzenlenenResim.isContinuous()) {
    uchar* p = duzenlenenResim.data;
    for (size_t i = 0; i < toplamKanalDegeri; ++i) {
        p[i] = p[i] / 2;
    }
}

// 3. Hassas saat durdurulur
auto bitis = std::chrono::high_resolution_clock::now();
```

### 4.2. Sürenin Hesaplanması
```cpp
std::chrono::duration<double, std::milli> sureMilli = bitis - baslangic;
std::chrono::duration<double, std::micro> sureMikro = bitis - baslangic;

std::cout << "Gecen Sure: " << sureMilli.count() << " ms ("
          << sureMikro.count() << " us)" << std::endl;
```

---

## 5. Derleme ve Çalıştırma

### C++ (CMake):
```bash
# Görev 3 klasörüne geçin
cd "Hafta 9/Görev 3"

# Build klasöründe derleyin
mkdir -p build && cd build
cmake ..
cmake --build .

# Programı çalıştırın
./gorev3
```

### Alternatif Python Çözümü:
```bash
python3 solution.py
```

---

## 6. Örnek Terminal Çıktısı

```text
==========================================================
         GORUNTU ISLEME - HAFTA 9: GOREV 3                
==========================================================

[ADIM 1] 8K resim diskten aciliyor (cv::imread)...
    - Cozunurluk         : 7680 x 4320 (8K UHD)
    - Kanal Sayisi       : 3 (BGR - 3 Kanal)
    - Toplam Piksel      : 33177600 piksel (33.18 Milyon)
    - Toplam Islem       : 99532800 kanal degeri (99.53 Milyon bayt)

[ADIM 2] Resmi duzenleme islemi (her piksel / 2) basliyor...
    [V] Duzenleme basariyla tamamlandi.

==========================================================
         HASSAS SURE OLCUMU (YALNIZCA DUZENLEME)          
==========================================================
  - Gecen Sure (Milisaniye) : 7.7518 ms
  - Gecen Sure (Mikrosaniye): 7751.7500 us
  - Gecen Sure (Saniye)     : 0.0078 s
  - Piksel Basina Islem     : 0.2336 ns / piksel
  - Kanal Basina Islem      : 0.0779 ns / kanal
==========================================================

[EK ANALIZ] Farkli Piksel Erisim Yontemleri Karsilastirmasi:
  Erisim Yontemi                      Sure (ms)       
  --------------------------------------------------------
  1. Surekli Pointer (data ptr)       7.7518           ms
  2. Satir Isaretcisi (ptr<uchar>)    9.2335           ms
  3. OpenCV Vektorel (resim /= 2)     7.0299           ms
  4. Klasik Piksel (at<cv::Vec3b>)    25.8681          ms
==========================================================

[ADIM 3] Duzenlenmis 8K resim diske kaydediliyor (cv::imwrite)...
    - Duzenlenmis resim kaydedildi: resim_8k_duzenlenmis.bmp

[BILGI] Diskteki Dosya Boyutlari:
  - Orijinal 8K Resim    : 99532854 Bayt (94.92 MB)
  - Duzenlenmis 8K Resim : 99532854 Bayt (94.92 MB)
==========================================================
```
