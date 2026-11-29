# Hafta 4 – Görev 7: OpenCV Canny ve Diğer Algoritmalarla Kıyas (Süre + Doğruluk)

```bash
python3 solution.py
```

Üretilen dosyalar: `canny.png`, `karsilastirma.png`, `sentetik_karsilastirma.png`, `zoom_goz.png`, `cikti.txt`

---

## 1. Yöntem

| Yöntem | Uygulama |
|---|---|
| Prewitt | Gauss 5×5 → $|G|$ → eşik |
| Sobel | Gauss 5×5 → $|G|$ → eşik |
| Laplacian | Gauss 5×5 → Laplacian-4 → sıfır geçişi |
| LoG 7×7 | LoG (σ=1) → sıfır geçişi |
| **Canny** | Gauss 5×5 → `cv2.Canny(img, T/2, T)` |

* **Doğruluk:** Kenarları kesin bilinen sentetik görüntüde, 3 gürültü seviyesinde Precision / Recall / F1 (2 px tolerans). Her yönteme o görüntüde **F1'i en yüksek yapan eşik** verildi; yani kıyas eşik seçiminden bağımsız.
* **Kalınlık:** bulunan kenar pikseli / gerçek kenar pikseli. F1 toleranslı olduğu için kalın kenarları cezalandırmaz; bu sütun incelik farkını gösterir.
* **Süre:** 512×512 gerçek görüntüde Gauss dahil tam kenar haritası, `cv2.setNumThreads(1)` (hepsi tek çekirdek), 100 tekrar ortalaması.

## 2. Doğruluk

| Gürültü | Yöntem | Precision | Recall | F1 | Kalınlık |
|---|---|---|---|---|---|
| σ=5 | Prewitt | 1.000 | 1.000 | 1.000 | 3.73 |
| | Sobel | 1.000 | 1.000 | 1.000 | 3.61 |
| | Laplacian | 0.978 | 0.973 | 0.975 | 1.01 |
| | LoG 7×7 | 0.997 | 0.995 | 0.996 | 1.06 |
| | **Canny** | 1.000 | 1.000 | **1.000** | **1.05** |
| σ=15 | Prewitt | 0.990 | 0.989 | 0.990 | 3.16 |
| | Sobel | 0.992 | 0.984 | 0.988 | 3.05 |
| | Laplacian | 0.872 | 0.804 | 0.836 | 0.68 |
| | LoG 7×7 | 0.895 | 0.793 | 0.841 | 0.71 |
| | **Canny** | 0.982 | 0.986 | **0.984** | **1.06** |
| σ=30 | Prewitt | 0.957 | 0.918 | 0.937 | 1.93 |
| | Sobel | 0.964 | 0.900 | 0.931 | 1.80 |
| | Laplacian | 0.570 | 0.460 | 0.509 | 0.35 |
| | LoG 7×7 | 0.597 | 0.423 | 0.495 | 0.29 |
| | **Canny** | **0.971** | 0.898 | **0.933** | **1.00** |

![sentetik](sentetik_karsilastirma.png)

## 3. Çalışma süresi

| Yöntem | Süre (ms) |
|---|---|
| Prewitt | 0.66 |
| Sobel | 0.65 |
| **Canny** | **1.45** |
| LoG 7×7 | 3.35 |
| Laplacian | 4.00 |

Laplacian ve LoG'un yavaş olması kernel'den değil, sıfır geçişi adımının NumPy ile (C++ değil) yazılmasından kaynaklanıyor. Canny ise 4 adımlı bir algoritma olmasına rağmen tamamen C++ ile optimize olduğu için sadece Sobel'in ~2 katı sürüyor.

## 4. Gerçek görüntü

![karşılaştırma](karsilastirma.png)

Göz bölgesi yakınlaştırılmış (aynı eşik ayarı):

![zoom](zoom_goz.png)

## 5. Yorum

1. **Canny, doğruluğu ve inceliği aynı anda sağlayan tek yöntem.** F1'de Sobel/Prewitt ile aynı seviyede (σ=30'da 0.933 vs 0.931–0.937), ama kenar kalınlığı her gürültü seviyesinde **≈ 1.0** – yani gerçek kenarla piksel piksel aynı genişlikte. Sobel/Prewitt aynı F1'i 2–4 kat kalın kenarlarla alıyor; zoom görüntüsünde göz halkalarının Sobel'de kalın bant, Canny'de tek çizgi olduğu açıkça görülüyor.
2. **Yüksek gürültüde en yüksek precision Canny'de (0.971).** Hysteresis eşiklemesi, güçlü bir kenara bağlı olmayan tek tük gürültü piksellerini atıyor.
3. **Laplacian ve LoG ince kenar verse de gürültüde çöküyor** (σ=30'da F1 ≈ 0.5). Kalınlık değerlerinin 1'in altına düşmesi (0.29–0.35) kenarların büyük kısmının kesik olduğunu gösteriyor.
4. **Gerçek görüntüde** Canny kapalı, sürekli konturlar veriyor (göz halkaları, baş konturu, gaga). Sobel eşiklemesi tüy dokusunu kalın lekeler halinde alıyor; Laplacian/LoG çok seyrek ve kesik.
5. **Süre/doğruluk dengesi:** En hızlı Sobel/Prewitt (0.65 ms) ama ince kenar için ek işlem gerekir. Canny 1.45 ms ile **en iyi doğruluk/süre oranına** sahip. Kendi yazdığımız Python Canny'nin (Ödev) ~58 ms sürmesi, OpenCV'nin C++ optimizasyonunun ne kadar fark yarattığını gösteriyor.

| Kriter | En iyi |
|---|---|
| Hız | Sobel / Prewitt |
| Gürültüde F1 | Prewitt ≈ Canny ≈ Sobel |
| İnce (tek piksel) kenar | **Canny** (LoG/Laplacian ince ama kesik) |
| Gürültüde precision | **Canny** |
| Genel | **Canny** |
