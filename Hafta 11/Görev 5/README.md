# Hafta 11 – Görev 5: ORB (Oriented FAST and Rotated BRIEF)

> **Görev:** Resmin ORB özniteliklerini çıkarmak ve öznitelik resmini görselleştirmek.

```bash
python3 solution.py
```

Çıktılar: `orb_noktalar.png`, `orb_eslesme.png`, `cikti.txt`

## Yöntem (`cv2.ORB_create(nfeatures=500)`)

1. **FAST** köşe dedektörü 8 seviyeli bir görüntü piramidinde (ölçek faktörü 1.2) çalıştırılır. Adaylar Harris köşe skoruna göre sıralanır ve en iyi 500 tanesi tutulur.
2. **Yön:** Yamanın yoğunluk merkezi (intensity centroid) ile merkez arasındaki vektörün açısı alınır. FAST'te olmayan döndürme bilgisi bu şekilde eklenir.
3. **rBRIEF tanımlayıcı:** Yama baskın yöne göre döndürülür. Öğrenilmiş 256 piksel çiftinin karşılaştırmasından 256 bitlik (**32 bayt**) ikili bir vektör elde edilir.
4. Eşleştirme **Hamming mesafesiyle** yapılır (XOR + bit sayımı), bu yüzden çok hızlıdır.

## Sonuç

![ORB anahtar noktaları](orb_noktalar.png)

* 500 nokta, tanımlayıcı 500 × 32 `uint8` (256 bit).
* Noktalar FAST'in köşe tercihi nedeniyle **yüksek kontrastlı yerlerde kümelenir**: gözlerin iris / göz bebeği sınırı, beyaz kaş uçları, gaga çevresi. SIFT'e göre resme daha az yayılırlar.

### Değişmezlik testi (SIFT ile aynı: 45° + 0.7x)

![ORB eşleşme](orb_eslesme.png)

| | Nokta | Eşleşme | Doğru eşleşme | Süre (bu resim) |
|---|---|---|---|---|
| **ORB** | 500 | 263 (crossCheck) | 233 (**%88.6**) | ≈ 7 ms |
| SIFT (Görev 4) | 1202 | 423 (oran testi) | 403 (%95.3) | ≈ 16 ms |

ORB döndürme ve ölçek değişimini büyük ölçüde tolere ediyor. Doğruluğu SIFT'ten biraz düşük ama SIFT'ten yaklaşık 2 kat daha hızlı. Tanımlayıcısı da 4 kat daha küçük (32 bayt ↔ 128 float = 512 bayt). Süreler makineye göre değişir.
