# Hafta 5 – Görev 4: Renk Uzayı Dönüşüm Fonksiyonları

```bash
python3 solution.py
```

BGR → **HSV**, **YCrCb**, **XYZ** dönüşümleri kendimiz yazıldı. Fonksiyonlar `DONUSUMLER` tablosunda tutulup döngüde çağrılıyor: C++'taki fonksiyon pointer dizisinin Python karşılığı. C++ / CUDA sürümünde gerçek `__device__` fonksiyon pointer tablosu kullanıldı (bkz. `Ödev/main_cuda.cu`).

Kıyas hem fotoğrafta hem de **16.7 milyon rengin tamamını** içeren 4096×4096 bir görüntüde yapıldı:

| Dönüşüm | Fotoğraf SAD | Max | Tüm renkler SAD | Max |
|---|---|---|---|---|
| YCrCb | **0** | 0 | **0** | 0 |
| XYZ | **0** | 0 | **0** | 0 |
| HSV | 229 | 1 | 6 582 (16.7M renkte) | 1 |

### Hatayı 0 yapmak için yapılanlar
* OpenCV 8 bitlik görüntülerde float değil **sabit noktalı tam sayı** aritmetik kullanıyor; aynı katsayılar ve aynı yuvarlama (`+ 2^(k-1)`, `>> k`) kullanıldı.
* YCrCb'de Y için 14 bitlik katsayılar (4899, 9617, 1868) kullanılıyor; gri dönüşümde (Görev 3) ise 15 bitlik katsayılar. Bu farkı bulunca YCrCb hatası 99 500'den 0'a indi.
* HSV'de bölme yerine `(255<<12)/V` ve `(180<<12)/(6·diff)` tabloları ile çarpılıyor.

### HSV'de neden tam 0 değil?
Ton (H) ve parlaklık (V) kanallarında hata **0**; fark sadece doygunlukta (S), 16.7 milyon rengin **%0.04**'ünde ve en fazla **1**. Örneğin BGR = (1, 1, 2) için S = 255·1/2 = **127.5**: bizim kod 128'e, OpenCV 127'ye yuvarlıyor. Sebep büyük olasılıkla OpenCV'nin HSV'yi işlemcinin SIMD (vektör) komutlarıyla float olarak hesaplaması. Denemede aynı renk, tek başına küçük bir resimde verilince tablo yöntemiyle birebir aynı çıktı, büyük resmin içindeyken 1 farklı çıktı; yani OpenCV'nin kendi sonucu da hangi kod yolundan geçtiğine bağlı. Bu küçük fark algoritmanın yanlışlığından değil, tam .5'teki yuvarlama yönünden kaynaklanıyor.
