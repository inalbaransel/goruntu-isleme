# Hafta 4 – Ödev 1: Canny Kenar Bulma Algoritmasının Sıfırdan Yazılması

> **Ödev:** Canny algoritmasını sıfırdan yazmak; her adımı ayrı bir alt fonksiyon olarak göstermek:
> Gürültü bastırma (5×5 Gauss) · Sobel ile gradyan · Non-maximum suppression · Hysteresis thresholding

```bash
python3 canny_sifirdan.py
```

Üretilen dosyalar: `adimlar.png`, `kendi_vs_opencv.png`, `kendi_canny.png`, `cikti.txt`

OpenCV'nin hiçbir filtre fonksiyonu (`GaussianBlur`, `filter2D`, `Sobel`, `Canny`) algoritmanın içinde **kullanılmadı**; konvolüsyon dahil her şey NumPy ile yazıldı. OpenCV yalnızca resim okuma/yazma ve sonucu `cv2.Canny` ile kıyaslamak için kullanılıyor.

---

## 1. Fonksiyonlar

| Fonksiyon | Adım | Ne yapıyor |
|---|---|---|
| `konvolusyon(img, kernel)` | yardımcı | Kenarları tekrarlayarak doldurur, kernel'in her elemanı için kaydırılmış görüntüyü ağırlıkla toplar |
| `gauss_kernel(5, 1.4)` + `gurultu_bastir(img)` | **1** | $G(x,y) = e^{-(x^2+y^2)/2\sigma^2}$, toplamı 1'e normalize edilmiş 5×5 kernel ile konvolüsyon |
| `sobel_gradyan(img)` | **2** | $G_x$, $G_y$ → $|G| = \sqrt{G_x^2+G_y^2}$, $\theta = \operatorname{atan2}(G_y, G_x) \bmod 180°$ |
| `non_maximum_suppression(buyukluk, yon)` | **3** | $\theta$ en yakın 0/45/90/135°'ye yuvarlanır; piksel, o doğrultudaki iki komşusundan küçükse sıfırlanır |
| `hysteresis_esikleme(nms, alt, ust)` | **4** | `≥ ust` güçlü, `[alt, ust)` zayıf. Güçlü piksellerden başlayan yığın (stack) tabanlı arama, 8-komşulukla bağlı zayıf pikselleri kenara ekler |
| `canny(img, alt, ust)` | hepsi | 4 adımı sırayla çağırır |

### Non-maximum suppression doğrultuları

| Yuvarlanmış θ | Kenar | Kıyaslanan komşular |
|---|---|---|
| 0° | dikey | sol – sağ |
| 45° | çapraz | sol-üst – sağ-alt |
| 90° | yatay | üst – alt |
| 135° | çapraz | sağ-üst – sol-alt |

(Görüntüde y ekseni aşağı doğru arttığı için 45° doğrultusu (+x, +y), yani sağ-**alt** yöndür.)

## 2. Adım adım çıktılar

![adımlar](adimlar.png)

| Aşama | Piksel sayısı |
|---|---|
| Alt eşiği (50) geçen $|G|$ (NMS öncesi) | 72 556 |
| NMS sonrası sıfırdan büyük | 60 318 |
| Güçlü / zayıf aday | 11 102 / 12 760 |
| **Son kenar pikseli** | **18 251** |

Sobel $|G|$ kalın bantlar halinde (sağ üst), NMS sonrası her kenar tek piksel kalınlığa iniyor (alt orta), hysteresis ise turuncu zayıf piksellerden sadece beyaz güçlü kenarlara bağlı olanları tutuyor (alt sağ).

## 3. OpenCV ile karşılaştırma

Aynı girdi (bizim 5×5 Gauss'umuz), aynı eşikler (50, 100), aynı gradyan normu (`L2gradient=True`):

![kendi vs opencv](kendi_vs_opencv.png)

Sağdaki karede beyaz = ikisinde de var, kırmızı = sadece bizde, mavi = sadece OpenCV'de.

| | Kendi Canny | cv2.Canny |
|---|---|---|
| Kenar piksel sayısı | 18 251 | 18 404 |
| Piksel piksel uyum | **%99.42** | |
| F1 (1 px tolerans, OpenCV referans) | **0.986** | |

Küçük farkların sebepleri:
* OpenCV, Gauss sonrası görüntüyü `uint8`'e yuvarlıyor; bizim gradyanımız `float64` üzerinden hesaplanıyor.
* OpenCV NMS'de açıyı tam 22.5° sınırlarıyla `tan(22.5°)` karşılaştırmasıyla bölüyor ve eşit değerlerde tek taraflı (`>` / `>=`) kıyas yapıyor; biz `>=` kullandık.

### Sentetik görüntüde doğruluk (tolerans 2 px)

| Gürültü σ | Eşikler | Kendi F1 | cv2 F1 |
|---|---|---|---|
| 5 | (25, 50) | 1.000 | 1.000 |
| 15 | (40, 80) | 0.986 | 0.986 |
| 30 | (60, 120) | 0.950 | 0.949 |

İki gerçekleme aynı doğruluğu veriyor.

### Süre (512×512)

| Adım | Süre |
|---|---|
| 1) Gauss 5×5 | 4.7 ms |
| 2) Sobel | 7.1 ms |
| 3) NMS | 4.2 ms |
| 4) Hysteresis | 42.0 ms |
| **Toplam (kendi)** | **≈ 58 ms** |
| cv2.Canny | 0.4 ms |

1–3. adımlar NumPy ile vektörize edildiği için hızlı. Hysteresis bir bağlantı takibi (graf araması) olduğu için vektörize edilemiyor ve saf Python döngüsüyle çalışıyor; sürenin %70'i burada. OpenCV'nin aynı işi C++ ile ~100 kat hızlı yapması bu yüzden.

---

## Ödev 2 – Adımların neden gerekli olduğu

Bu madde **yapay zekâ tarafından üretilmemiş** bir belge istediği için buraya eklenmedi; öğrencinin kendisi tarafından yazılacaktır.
