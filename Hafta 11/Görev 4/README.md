# Hafta 11 – Görev 4: SIFT (Scale-Invariant Feature Transform)

> **Görev:** Resmin SIFT özniteliklerini çıkarmak ve öznitelik resmini görselleştirmek.

```bash
python3 solution.py
```

Çıktılar: `sift_noktalar.png`, `sift_eslesme.png`, `cikti.txt`

## Yöntem (`cv2.SIFT_create`)

1. **Ölçek uzayı:** Resim farklı σ değerleriyle Gauss bulanıklaştırılır, oktav oktav küçültülür ve ardışık seviyelerin farkı (DoG) alınır.
2. **Uç noktalar:** DoG'da hem uzayda hem ölçekte 26 komşusundan büyük ya da küçük olan noktalar aday seçilir. Düşük kontrastlı ve kenar üzerindeki adaylar elenir.
3. **Yön:** Noktanın çevresindeki gradyan yönlerinin histogramından baskın yön bulunur. Bu, döndürme değişmezliğini sağlar.
4. **Tanımlayıcı:** Nokta çevresindeki 16x16'lık bölge, baskın yöne göre döndürülerek 4x4 hücreye bölünür. Her hücreden 8 yönlü histogram alınır: 4·4·8 = **128 boyutlu** vektör.

## Sonuç

![SIFT anahtar noktaları](sift_noktalar.png)

Daire yarıçapı noktanın **ölçeğini**, daire içindeki çizgi **baskın yönünü** gösterir.

* **1202 anahtar nokta**, tanımlayıcı matrisi 1202 × 128 (float32).
* Noktaların çoğu küçük ölçekte (medyan çap 2.9 px) ve tüy dokusunun, göz çevresinin, kaşların üzerindedir. Büyük daireler (≈70 px'e kadar) baş bölgesindeki geniş leke / blob yapılarına aittir. Düz beyaz arka planda hiç nokta yoktur.

### Değişmezlik testi

Resim **45° döndürülüp 0.7x küçültüldü**. İki resim arasında eşleştirme yapıldı (BFMatcher L2 + Lowe oran testi 0.75) ve bulunan eşleşmeler bilinen dönüşümle karşılaştırıldı (3 px tolerans):

| İkinci resimdeki nokta | İyi eşleşme | Doğru eşleşme |
|---|---|---|
| 689 | 423 | **403 (%95.3)** |

![SIFT eşleşme](sift_eslesme.png)

Döndürme ve ölçek değişimine rağmen eşleşmelerin %95'i doğru çıktı. SIFT'in adındaki "ölçekten bağımsızlık" iddiasını bu sonuç doğruluyor.
