# Hafta 5 – Görev 2: calcHist'in Kendi Yazdığımız Hali

```bash
python3 solution.py
```

`kendi_calchist(kanal)` her piksel değeri için sayaç dizisini bir artırır (`hist[deger] += 1`). Hız için bu işlem `np.add.at` ile yapılıyor; doğrulama için aynı fonksiyonun açık döngülü hali (`kendi_calchist_dongu`) de yazıldı.

| Kanal | Toplam piksel | \|kendi − cv2.calcHist\| | \|döngü − cv2.calcHist\| |
|---|---|---|---|
| B | 262 144 | 0 | 0 |
| G | 262 144 | 0 | 0 |
| R | 262 144 | 0 | 0 |

![kendi histogramlar](kendi_histogramlar.png)
