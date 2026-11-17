# Hafta 9 – Görev 5: RGB ve YCbCr Renk Uzaylarında İnsan Teni Tespiti ve Maskeleme

> **Görev:**  
> 1. RGB renk uzayında insan tenini ayırt etmek ve ten olmayan bölgeleri tam kırmızı (`BGR: (0, 0, 255)`) olarak göstermek.  
> 2. Bu problem için **daha uygun bir renk uzayına (YCbCr)** geçmek ve aynı şekilde ten dışı bölgeleri tam kırmızı ile göstermek.  
> 3. İki renk uzayının başarısını, aydınlatma hassasiyetini ve sonuçlarını karşılaştırmak.

---

## 1. Ten Tespiti Yöntemleri ve Matematiksel Mantık

### 1.1. RGB Uzayında Kural Tabanlı Ten Tespiti
Literatürde standart kabul gören kural tabanlı RGB ten tespiti (Peer et al., Kovac et al.) şu koşullara dayanır:
- $R > 95$
- $G > 40$
- $B > 20$
- $\max(R, G, B) - \min(R, G, B) > 15$
- $|R - G| > 15$
- $R > G$ ve $R > B$

#### RGB'nin Kısıtları ve Neden Yetersiz Kaldığı:
- **Yüksek Korelasyon:** RGB uzayında parlaklık (aydınlık) ile renk bilgisi birbirinden ayrılamaz.
- **Işık ve Gölge Kırılganlığı:** Yüzün veya vücudun gölgede kalan kısımlarında $R, G, B$ değerleri orantısal olarak düşer; dolayısıyla $R > 95$ veya $|R-G| > 15$ şartı sağlanamaz ve gölgedeki ten pikselleri **kaybolur**.
- **Yanlış Pozitifler:** Ten rengine yakın aydınlatılmış ahşap, sarı/kahverengi arka plan nesneleri kolayca ten zannedilebilir.

---

### 1.2. Neden YCbCr Renk Uzayı Bu Problem İçin Daha Uygundur?

Literatürde (Chai & Ngan, 1999; Hsu et al., 2002) ten rengi tespiti için altın standart **YCbCr** renk uzayıdır:

1. **Aydınlatma Bağımsızlığı ($Y$ Ayrımı):**
   - $Y$ kanalı aydınlık/şiddet (luma) bilgisini taşır.
   - $Cb$ (mavi farkı) ve $Cr$ (kırmızı farkı) kanalları ise saf kromatik renk bilgisini taşır.
2. **Krominans Düzleminde Kümelenme (Melanin Özelliği):**
   - İnsanların ten renkleri (Asyalı, Kafkas, Afrikalı vb.) temelde melanin pigmenti yoğunluğuna göre değişir; ancak kromatik renk tonları $Cb-Cr$ düzleminde **çok dar ve sabit bir elips** içerisinde toplanır.
   - Aydınlatma şiddeti artsa veya azalsa dahi $Cb$ ve $Cr$ değerleri büyük ölçüde değişmez.

#### Standart YCbCr Ten Aralığı (Chai & Ngan Kriteri):
$$77 \le Cb \le 127$$
$$133 \le Cr \le 173$$
$$Y \ge 50 \quad (\text{Aşırı karanlık bölgeleri filtrelemek için})$$

---

## 2. Karşılaştırmalı Sonuçlar ve Performans Analizi

Aynı portre görüntüsü (`insan.bmp` - $512 \times 512 = 262.144\text{ piksel}$) üzerinde elde edilen sonuçlar:

| Metrik / Özellik | RGB Yöntemi (`ten_rgb.bmp`) | YCbCr Yöntemi (`ten_ycrcb.bmp`) | Açıklama |
| :--- | :--- | :--- | :--- |
| **Tespit Edilen Ten Pikselleri** | **$61.721$ piksel** | **$129.129$ piksel** | YCbCr ~2 kat daha fazla ten alanı yakaladı |
| **Görüntüdeki Yüzdesi** | **$\%23.54$** | **$\%49.26$** | Gerçek ten alanıyla YCbCr çok daha uyumlu |
| **Gölgede Kalan Yüz/Boyun** | **Başarısız** (Kırmızıya boyandı) | **Başarılı** (Ten olarak korundu) | YCbCr aydınlatmadan etkilenmedi |
| **Ten Dışı Alanların Maskelenmesi** | Kırmızı (`0, 0, 255`) | Kırmızı (`0, 0, 255`) | Ten dışı tam kırmızı yapıldı |
| **Hesaplama Karmaşıklığı** | 6 adet mantıksal karşılaştırma | 1 renk dönüşümü + aralık kontrolü | İkisi de gerçek zamanlı çalışır |

> **Mühendislik Yorumu:** RGB yönteminde gölgede kalan yanak, boyun ve omuz bölgeleri $R > 95$ eşiğinin altına düştüğü için hatalı şekilde "ten değil" olarak değerlendirilmiş ve kırmızıya boyanmıştır. YCbCr renk uzayında ise $Y$ parlaklığından bağımsız olan $Cb$ ve $Cr$ değerleri sayesinde yüzün ve omuzların gölgede kalan tüm detayları başarıyla korunmuştur.

---

## 3. Üretilen Dosyalar

- `insan.bmp`: Orijinal test görüntüsü ($512 \times 512$, 24-bit BMP).
- `ten_rgb.bmp`: RGB ile tespit edilen ten pikselleri (ten dışı tam kırmızı).
- `ten_ycrcb.bmp`: YCbCr ile tespit edilen ten pikselleri (ten dışı tam kırmızı).
- `ten_hsv.bmp`: Alternatif HSV renk uzayı ten tespiti.
- `karsilastirma.png` / `karsilastirma.bmp`: Orijinal, RGB ve YCbCr sonuçlarının yan yana paneli.

---

## 4. Kod İncelemesi (`main.cpp`)

### 4.1. RGB Ten Tespiti ve Kırmızı Maskeleme
```cpp
bool tenMi = (r > 95) && (g > 40) && (b > 20) &&
             ((maxVal - minVal) > 15) &&
             (std::abs(r - g) > 15) &&
             (r > g) && (r > b);

if (!tenMi) {
    resimRGB.at<cv::Vec3b>(y, x) = cv::Vec3b(0, 0, 255); // Tam kırmızı
}
```

### 4.2. YCbCr Dönüşümü ve Eşikleme
```cpp
cv::Mat resimYCrCb;
cv::cvtColor(resimOrijinal, resimYCrCb, cv::COLOR_BGR2YCrCb);

// OpenCV YCrCb sırasında: Kanal 0: Y, Kanal 1: Cr, Kanal 2: Cb
bool tenMi = (Cr_val >= 133 && Cr_val <= 173) &&
             (Cb_val >= 77  && Cb_val <= 127) &&
             (Y_val >= 50);

if (!tenMi) {
    resimYCbCr.at<cv::Vec3b>(y, x) = cv::Vec3b(0, 0, 255); // Tam kırmızı
}
```

---

## 5. Derleme ve Çalıştırma

### C++ (CMake):
```bash
cd "Hafta 9/Görev 5"
mkdir -p build && cd build
cmake ..
cmake --build .

# Çalıştır (GUI pencereleri ile):
./gorev5

# GUI olmadan (hızlı test):
./gorev5 --no-gui
```

### Python Alternatifi:
```bash
python3 solution.py
```

---

## 6. Terminal Çıktısı

```text
==========================================================
         GORUNTU ISLEME - HAFTA 9: GOREV 5                
           INSAN TENI TESPITI VE MASKELENMESI             
==========================================================
[1] Goruntu acildi: insan.bmp (512x512)

[2] RGB Ten Tespiti Tamamlandi:
    - Ten tespit edilen piksel sayisi : 61721 (%23.54)
    - Kaydedilen dosya                : ten_rgb.bmp

[3] YCbCr (Daha Uygun Uzay) Ten Tespiti Tamamlandi:
    - Ten tespit edilen piksel sayisi : 129129 (%49.26)
    - Kaydedilen dosya                : ten_ycrcb.bmp

[4] Karsilastirma panosu olusturuldu : karsilastirma.bmp / .png

==========================================================
         RENK UZAYI KIYASLAMA DEGERLENDIRMESI             
==========================================================
1. RGB KISITI: RGB uzayinda aydinlatma siddeti ve renk birbiriyle
   dogrudan baglantilidir (korelasyonludur). Isik dustugunde veya
   golge olustugunda R, G ve B degerleri ayni anda duser ve kural
   kumeleri golgedeki ten bolgelerini kacirir veya ten disi
   parlak nesneleri ten zanneder.

2. YCbCr USTUNLUGU: Parlaklik (Y) ayrilmistir. Ten rengi kumesi
   yalnizca krominans (Cb ve Cr) bilesenlerinde dar ve aydinlatmadan
   bagimsiz kume olusturur. Bu sayede golgeli ve parlamali alanlarda
   RGB'ye gore belirgin sekilde daha dogru ve puruzsuz ten tespiti yapar.
==========================================================
```
