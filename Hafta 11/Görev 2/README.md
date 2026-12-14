# Hafta 11 – Görev 2: LBP (Local Binary Patterns)

> **Görev:** Resmin LBP özniteliklerini çıkarmak ve öznitelik resmini görselleştirmek.

```bash
python3 solution.py
```

Çıktılar: `lbp.png` (kendi LBP, 0–255), `lbp_uniform.png`, `karsilastirma.png`, `cikti.txt`

## Yöntem

**Kendi LBP'miz (3x3):** 8 komşunun her biri merkez piksel ile karşılaştırılır. Komşu ≥ merkez ise bit 1, değilse 0 olur. Bitler sol üstten başlayıp saat yönünde dizilir ve 8 bitlik bir kod (0–255) elde edilir:

$$LBP(x_c)=\sum_{p=0}^{7} s(g_p-g_c)\,2^{7-p},\quad s(u)=\begin{cases}1&u\ge0\\0&u<0\end{cases}$$

Döngü piksel piksel değil, 8 kaydırılmış resim karşılaştırmasıyla vektörel olarak yapılır.

**Uniform LBP (scikit-image, P=8, R=1):** En fazla 2 adet 0↔1 geçişi olan desenler (kenar, köşe, düz bölge, uç) kendi sınıflarını alır, geri kalanların hepsi tek bir sınıfta toplanır. Böylece 256 sele yerine 10 sele olur ve desen döndürmeye dayanıklı hale gelir.

## Sonuç

![karşılaştırma](karsilastirma.png)

## Yorum

* LBP resmi parlaklığı değil **yerel dokuyu** gösterir. Baykuşun koyu ve açık tüyleri LBP'de benzer görünür, çünkü ikisi de aynı çizgisel desene sahiptir. Buna karşılık tüy yönleri ve gözün çevresindeki halkalar açıkça seçilir.
* En sık kod **255 (%15.6)**: tüm komşuların merkezden büyük ya da merkeze eşit olduğu durum. Bu kod, düz bölgelerde (beyaz arka plan, eşit pikseller) ve yerel minimumlarda çıkar. Sonraki en sık kod **0 (%5.8)**, yerel maksimumlarda görülür.
* Uniform histogramda 8 (düz bölge / hepsi 1) ve 9 (uniform olmayan, gürültülü tüy dokusu) sınıfları en büyük paya sahip. Bu da resmin hem düz arka plan hem de yoğun ve düzensiz doku içerdiğini gösteriyor.
* LBP **tekdüze parlaklık değişimine karşı değişmezdir**: tüm resme sabit eklemek ya da monoton bir ton eğrisi uygulamak kodları değiştirmez. Doku sınıflandırma ve yüz tanıma için histogramı genellikle hücre hücre çıkarılır.
