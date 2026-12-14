# Hafta 12 – Görev 2: Fikstür Doluluk Kontrolü

> **Görev:** `TM_CCOEFF_NORMED` + eşik + `cv2.dnn.NMSBoxes` ile her iki fikstürdeki tüm parçaları bulmak, her cebi "doğru, boş, ters/eğik veya kusurlu" olarak raporlamak, sonucu `*_dogru_cevap.json` ile karşılaştırmak ve 0.6 ile 0.8 eşiklerinin `fikstur_B` üzerindeki farkını yorumlamak.

```bash
python3 solution.py
```

Çıktılar: `fikstur_A_esik08.png`, `fikstur_B_esik06.png`, `fikstur_B_esik08.png`, `cikti.txt`

## Yöntem

1. `TM_CCOEFF_NORMED` skor haritası çıkarılır. Eşik üstündeki tüm noktalar 68x68 kutuya çevrilir ve `cv2.dnn.NMSBoxes` (IoU 0.3) ile her parça için tek bir kutu kalır (`ortak.py → nms_bul`).
2. Her cep (fikstürün 4x6 ızgarası) için karar verilir:

| Koşul | Durum |
|---|---|
| Şablon −180…180° arasında 3° adımla döndürülse bile cepteki en iyi skor < 0.3 | **BOŞ** |
| Eşik üstü düz tespit var, ama döndürülmüş şablon belirgin daha iyi (> +0.03) | **TERS/EĞİK** |
| Eşik üstü düz tespit var, merkez deliği karanlık | **DOĞRU** |
| Eşik üstü düz tespit var, merkez deliği yok (merkez, gövde kadar parlak) | **KUSURLU** |
| Düz tespit yok, döndürülmüş şablon eşiği geçiyor | **TERS/EĞİK** (açısıyla) |
| Hiçbir açıda eşiği geçmiyor ama cep boş da değil | **KUSURLU** |

> Boşluk kararını parlaklıkla vermek ilk denemede B'de başarısız oldu: vinyet yüzünden sol alttaki dolu bir cep (73) sağdaki boş bir cepten (64) yalnızca biraz daha parlaktı. Döndürülmüş şablon skoru ise ışıktan etkilenmiyor: boş cep ≈ 0.05, en kötü parça (kusurlu) 0.68.

## Sonuçlar

| Fikstür | Eşik | NMS sonrası tespit | Doğru cevapla uyuşan cep |
|---|---|---|---|
| fikstur_A | 0.8 | 20 | **24 / 24** |
| fikstur_B | 0.6 | 19 | **24 / 24** |
| fikstur_B | 0.8 | 18 | **24 / 24** |

![A](fikstur_A_esik08.png)
![B 0.6](fikstur_B_esik06.png)

**fikstur_A:** 3 boş cep (0,4), (2,1), (3,5) ve 90° ters takılmış (1,2) bulundu (döndürülmüş şablon 0.98). Kalan 20 parçanın skoru 1.00.

**fikstur_B:**

| Cep | Bizim sonuç | Doğru cevap | Ayrıntı |
|---|---|---|---|
| (0,0), (1,3), (2,5), (3,2) | BOŞ | boş | en iyi skor 0.04–0.05 |
| (0,3) | TERS/EĞİK | dolu, 6° | düz skor 0.88, 6° döndürünce 0.97 |
| (2,2) | TERS/EĞİK | dolu, 35° | düz tespit yok, 33° döndürünce 0.94 |
| (3,4) | KUSURLU | kusurlu | skor 0.68, merkez deliği yok |
| diğer 17 cep | DOĞRU | dolu | skor 0.93–0.96 |

## 0.6 ve 0.8 eşiklerinin farkı (fikstur_B)

B'deki tespit skorları: 17 doğru parça **0.93–0.96**, 6° eğik parça **0.88**, kusurlu parça **0.68**.

| Eşik | Tespit | Fark |
|---|---|---|
| 0.5 / **0.6** | 19 | Kusurlu parça (0.68) da "parça var" diye tespit ediliyor |
| 0.7 – 0.85 | 18 | Kusurlu parça elendi, 6° eğik parça (0.88) hâlâ geçiyor |
| 0.9 | 17 | Yalnızca doğru takılı parçalar kalıyor |

* **0.6'da** kusurlu parça (merkez deliği yok) eşiği geçiyor. Yalnızca eşiğe bakılsaydı "dolu ve doğru" sayılırdı. Bu yüzden ek bir merkez deliği kontrolü gerekti.
* **0.8'de** kusurlu parça doğrudan reddediliyor. Bu sefer "boş mu, kusurlu mu?" sorusunu döndürülmüş şablon cevaplıyor: skor 0.68, boş cepte 0.05, yani cepte parça var ama şablona uymuyor → kusurlu.
* İki eşikte de 6° eğik parça (0.88) geçiyor. Küçük bir açı, eşikle yakalanamayacak kadar az skor düşürüyor. Bunu yakalamak için ya eşiği 0.9'a çıkarmak gerekiyor ya da (burada yapıldığı gibi) dönmüş şablonla karşılaştırmak.
* **Sonuç:** Düşük eşik (0.6) eğimli ışıkta hiçbir parçayı kaçırmaz ama kusurlu parçayı da kabul eder. Yüksek eşik (0.8) kusurluyu reddeder ama tek başına ince eğikliği ayırt edemez. Kalite kontrolü için tek bir eşik yeterli değil: tespit eşiği ile yön ve kusur kontrolü ayrı adımlar olmalı. Ayrıca TM_CCOEFF_NORMED B'deki ışık eğimine rağmen doğru parçaları 0.93–0.96 gibi dar bir aralıkta tuttu; bu da eşik seçimini kolaylaştırıyor.
