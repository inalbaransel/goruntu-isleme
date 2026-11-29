# Hafta 5 – Görev 3: RGB → Gri Dönüşüm ve Hata Değeri

```bash
python3 solution.py
```

**Doğru dönüşüm** düz ortalama değil, gözün yeşile en çok, maviye en az duyarlı olmasını hesaba katan ağırlıklı toplamdır (ITU-R BT.601):

$$Y = 0.299\,R + 0.587\,G + 0.114\,B$$

Hata = iki gri görüntüdeki eşleşen piksellerin mutlak farklarının toplamı (SAD).

| Yöntem | Hata (SAD) | Farklı piksel | Max fark |
|---|---|---|---|
| Kendi – float formül + yuvarlama | 4 | 4 | 1 |
| **Kendi – sabit noktalı (OpenCV ile aynı aritmetik)** | **0** | **0** | **0** |
| Düz ortalama (R+G+B)/3 – *yanlış yöntem* | 1 053 122 | 240 947 | 35 |

* Float formülde 4 pikselde 1'lik fark var: OpenCV `uint8` için ondalıklı sayı değil, **tam sayı** aritmetik kullanıyor. Katsayılar $2^{15}$ ile çarpılıp tam sayıya çevriliyor (9798, 19235, 3735), sonuç 15 bit sağa kaydırılıyor. Yuvarlama farkı bu yüzden.
* Aynı tam sayı hesap yapılınca hata **0**. 16.7 milyon rengin tamamında da denendi, fark yine 0.
* Düz ortalama ciddi şekilde farklı (35'e kadar): yeşili karanlık, maviyi aydınlık gösteriyor.
