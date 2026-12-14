# Hafta 12 – Görev 5: Eşik ve Şablon Analizi

> **Görev:** Zor videoda eşiği 0.5'ten 0.9'a kadar değiştirip sayım sonuçlarını tablolamak, parçaların kaçmaya başladığı ve kare pul / somunların yanlışlıkla sayılmaya başladığı eşikleri bulmak, sonra fikstür şablonunu videoda deneyip şablonun neden arandığı sahneden kırpılması gerektiğini açıklamak.

```bash
python3 solution.py
```

Çıktılar: `esik_analizi.png`, `sablonlar.png`, `cikti.txt`

## Eşik tablosu (sablon_konveyor.png, zor video)

Doğru cevap: **14 hedef**. Çizgiyi ayrıca 4 kare pul ve 3 somun geçiyor; bunlar sayılmamalı.

| Eşik | Sayım | Hedef (doğru) | Kaçan hedef | Kare pul | Somun |
|---|---|---|---|---|---|
| 0.50 | 21 | 14 | 0 | **4** | **3** |
| 0.55 | 21 | 14 | 0 | 4 | 3 |
| 0.60 | 18 | 14 | 0 | 4 | 0 |
| 0.65 | 18 | 14 | 0 | 4 | 0 |
| 0.70 | 18 | 14 | 0 | 4 | 0 |
| **0.75** | **14** | 14 | 0 | 0 | 0 |
| **0.80** | **14** | 14 | 0 | 0 | 0 |
| **0.85** | **14** | 14 | 0 | 0 | 0 |
| 0.90 | 10 | 10 | **4** | 0 | 0 |

![Eşik analizi](esik_analizi.png)

Nesne türüne göre tepe skor (tüm kareler):

| Tür | Min | Medyan | Maks |
|---|---|---|---|
| hedef | **0.87** | 0.95 | 0.98 |
| kare pul | 0.70 | 0.71 | **0.71** |
| somun | 0.58 | 0.59 | **0.60** |

**Belirlenen eşikler:**

* **Kare pul ≤ 0.70'te**, **somun ≤ 0.55'te** (skoru ≈0.58–0.60) yanlışlıkla sayılmaya başlıyor. Kare pul, hedef parçaya daha çok benziyor: açık renkli düz bir gövde ve ortasında koyu bir delik var. Somunun altıgen dış hattı daha farklı.
* **0.90'da** hedef parçalar kaçmaya başlıyor (14 → 10). Hedef skorları 0.87–0.98 arasında ve iki tepeli bir dağılım gösteriyor. Düşük tepe (~0.88), büyük olasılıkla ±10° dönmüş parçalara ve ışık titremesine denk geliyor; bu parçalar 0.9'da elenir.
* **Güvenli aralık: 0.75 – 0.85.** En kötü hedef (0.87) ile en iyi yanlış nesne (0.71) arasında ≈0.16'lık bir boşluk var. Görev 4'te bu aralığın ortasındaki **0.8** kullanıldı.

## Fikstür şablonu videoda

| Eşik | 0.50–0.60 | 0.65 | 0.70 | ≥ 0.75 |
|---|---|---|---|---|
| Sayılan hedef (14'ten) | 14 | 10 | 8 | **0** |

| Şablon | Hedef skoru | Diğer nesneler | Arka plan (köşe) | Parça gövdesi |
|---|---|---|---|---|
| sablon_konveyor (66x66) | 0.87 – 0.98 | ≤ 0.71 | **56** (koyu bant) | 182 |
| sablon_parca (68x68) | **0.61 – 0.74** | ≤ 0.39 | **138** (açık fikstür) | 182 |

![Şablonlar](sablonlar.png)

Fikstür şablonu aynı parçayı gösterdiği halde skorlar **≈0.25 düşüyor**. Görev 4'teki 0.8 eşiğinde hiçbir parça bulunamıyor. Yalnızca 0.5–0.6 gibi düşük ve dar bir aralıkta tutuyor, bu da gerçek bir sahnede güvenilmez olurdu.

### Şablon neden arandığı sahneden kırpılmalı?

1. **Arka plan şablonun parçasıdır.** Kare bir şablonun köşeleri parçanın etrafındaki zemini de içerir. Fikstür şablonunda zemin açık gri (138), bantta koyu (56). NCC tüm pencereyi karşılaştırdığı için bu köşeler (68x68 pencerenin ≈%20'si) sistematik olarak uyumsuz kalır ve skoru düşürür. Parça–zemin kontrastının yönü bile farklı: fikstürde parçanın etrafında koyu bir yuva halkası var, bantta yok.
2. **Ölçek farklı.** Fikstür şablonu 68x68, videodaki parça 66x66'lık bir kutuya oturuyor. Template matching ölçeğe karşı değişmez değildir; birkaç piksellik fark bile kenarları kaydırır.
3. **Görüntüleme koşulları farklı.** Kamera, ışık, bulanıklık, gürültü ve sıkıştırma (video mp4) şablonun piksel değerlerini etkiler. Aynı sahneden kırpılan şablon bu etkileri zaten taşıdığı için birebir eşleşir (kolay videoda skor ≈1.00).
4. **Sonuç olarak** fikstür şablonuyla hedef ile yanlış nesneler arasındaki ayrım payı daralıyor (0.61 ↔ 0.39) ve tüm skorlar düşük bir bölgeye kayıyor. Gürültüdeki küçük bir artış ya da başka bir nesne bu payı kolayca kapatır. Template matching bir **piksel benzerliği** yöntemidir, "aynı nesne" kavramını bilmez. Bu yüzden şablon, arandığı sahnenin kendisinden (aynı kamera, ölçek, arka plan ve ışık) kırpılmalıdır.
