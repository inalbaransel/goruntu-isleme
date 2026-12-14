# Hafta 11 – Görev 3: HOG (Histogram of Oriented Gradients)

> **Görev:** Resmin HOG özniteliklerini çıkarmak ve öznitelik resmini görselleştirmek.

```bash
python3 solution.py
```

Çıktılar: `hog.png`, `karsilastirma.png`, `cikti.txt`

## Yöntem (`skimage.feature.hog`)

1. Her pikselde gradyan $G_x, G_y$, büyüklük $\sqrt{G_x^2+G_y^2}$ ve yön $\theta=\arctan(G_y/G_x)$ hesaplanır (işaretsiz, 0–180°).
2. Resim **8x8 piksellik hücrelere** bölünür. Her hücrede gradyan yönleri büyüklükleriyle ağırlıklandırılarak **9 seleli** (20°'lik) bir histograma toplanır.
3. **2x2 hücrelik bloklar** (1 hücre kaydırarak) L2-Hys ile normalize edilir. Bu adım aydınlatma ve kontrast değişimine dayanıklılık sağlar.
4. Tüm blok vektörleri art arda eklenir.

Vektör boyu: 512x512 resim → 64x64 hücre → 63x63 blok × (2·2·9) = **142 884** (kodda formülle kontrol edildi).

## Sonuç

![karşılaştırma](karsilastirma.png)

## Yorum

* HOG görselinde her hücreye, histogramındaki her yön için o yönün ağırlığı oranında parlak bir çizgi çizilir. Çizgiler **kenara diktir değil, kenar boyuncadır** (gradyana dik çizilir).
* Gözlerin çevresinde dairesel, başın dış hattında yay biçimli, gaga boyunca dikey çizgiler oluşur. Yani HOG nesnenin **şeklini ve konturunu** kaba bir ızgarada özetliyor. Beyaz arka plan ve düz bölgelerde gradyan olmadığı için çizgi de yok.
* Tek tek piksel değerlerini değil yerel yön dağılımını tuttuğu için küçük kaymalara ve aydınlatmaya dayanıklıdır. Ancak **döndürmeye ve ölçeğe karşı değişmez değildir**. Bu yüzden klasik kullanımı sabit boyutlu pencereyle kayan tarama yapmaktır (HOG + SVM yaya tespiti).
