# ACT-R modeli: çalışma notu

Ekipteki herkesin ACT-R tarafını anlatabilmesi için kısa Türkçe açıklama. Rapor metni
[actr_results.md](actr_results.md) dosyasındadır. Sayılar `results/summary/` tablolarından gelir.

## 1. Bir dakikada proje

Sürücü sinyalize kavşağa yaklaşıyor ve tek bir karar veriyor: geç (`go`), dur (`stop`) ya da
yol ver (`yield`). Kırmızı ve yeşilde cevap bellidir. Sarıda ipuçları çatışır ve düşünmek
gerekir. Sorumuz: aynı durumlar tekrarlandıkça bu düşünme nasıl hızlı ve otomatik bir tepkiye
dönüşür? Cevabı iki mimaride arıyoruz; ACT-R bunlardan biri.

## 2. Model bir kararı nasıl veriyor?

**Kolay durum** (yaya, kırmızı, yeşil): tek kural çalışır, bellekten bilgi istenmez. Yaklaşık
300 ms sürer ve pratikle değişmez.

**Sarı ışık** (yaya yok): üç kural ve iki bellek erişimi gerekir.

| Adım | Kural | Ne yapar? |
| --- | --- | --- |
| 1 | `yellow-retrieve-stop` | "Bu hızda, bu zeminde durabilir miyim?" bilgisini bellekten ister |
| 2 | `harvest-stop-request-go` | Cevabı not eder, "Sarı bitmeden geçebilir miyim?" bilgisini ister |
| 3 | `decide-...` | Durabiliyorsa durur; duramıyor ama geçebiliyorsa geçer; ikisi de olmuyorsa arkadaki araca bakar |

Bilgi hatırlanamazsa güvenli cevap verilir: dur.

## 3. Öğrenmeyi sağlayan üç mekanizma

**Base-level learning: bilgi kullanıldıkça daha hızlı hatırlanır.** Her bilginin bir aktivasyonu
vardır. Kullanım artırır, zaman azaltır. Gürültüsüz erişim süresi örnekleri:

| Önceki kullanım (1000 s içinde) | Aktivasyon | Erişim süresi |
| --- | --- | --- |
| 5 | −1,15 | 1581 ms |
| 10 (bizim varsayımımız) | −0,46 | 791 ms |
| 20 | 0,24 | 395 ms |

**Production compilation: iki kural birleşip tek kural olur.** Birinci kural bir bilgi istiyor,
ikincisi onu kullanıyorsa, bilgi yeni kuralın içine yazılır ve o bellek erişimi ortadan kalkar.
Sonunda "sarı, near, mid, kuru → g tuşu" gibi tek adımlık bir kural oluşabilir.

**Utility learning: kural güven kazandıkça seçilir.** Yeni kuralın faydası 0'dan başlar. Her
yeniden oluştuğunda eski kuralın faydasına olan farkın %20'sini kapatır: 5 tekrarda %67, 10
tekrarda %89. O zamana kadar çoğunlukla eski, yavaş yol kazanır.

## 4. Ne bulduk?

- **Doğruluk (K1):** öğrenme açıkken 4000 kararda 0 hata, kapalıyken 2 hata. Sağlandı.
- **Hızlanma (K2):** 10. blokta maliyet 1. bloğun %72,6'sı. Hedef en çok %60'tı. **Sağlanmadı.**
- **Tam otomatik karar (K3):** 10 blokta hiç olmadı.
- **Yalnızca sarı ışık kararları:** 2144 ms'den 1417 ms'ye indi (%66).
- **Islak zemin (K5):** maliyet %102,9'a döndü, yani model yeniden düşünmeye başladı.

## 5. Gelebilecek sorular

**K2 hedefi neden tutmadı?**
Hızlanan yalnızca sarı ışık kararları ve bunlar denemelerin dörtte biri. Hedef için 10. blokta
yaklaşık 1000 ms'ye inmeleri gerekirdi; 1417 ms'de kaldılar. Kazancın büyük kısmı bilgiyi daha
hızlı hatırlamaktan geldi. 10. blokta bu kararların yalnızca %30'unda bir bellek erişimi atlandı.

**Tek adımlık kurallar öğrenildiyse neden kullanılmadı?**
Öğrenmek ve seçilmek ACT-R'da ayrı şeylerdir. Koşu başına ortalama 6,3 tek adımlık kural oluştu,
ama faydaları 0'dan başladığı için eski kurallarla yarışı kazanamadı. Her durum 10 blokta
yalnızca 5–6 kez görülüyor ve otomatikleşme iki aşamalı: önce bir erişim, sonra diğeri kalkıyor.

**Daha uzun pratikte ne olurdu?**
40 blokta maliyet %55,5'e indi ve sarı ışık kararlarının %28'i tek adımda verildi. Bu, ana
sonuçlardan sonra yapılmış bir keşif denemesidir; K2'nin sonucunu değiştirmez.

**"10 önceki kullanım" nereden geliyor?**
Bizim varsayımımız: sürücü kuralları kurstan biliyor. Sonuç buna duyarlı: 5 kullanımda %58,5
(hedef tutardı), 20 kullanımda %88,1. Az bilinen bilgi başta yavaş hatırlanır, bu yüzden
hızlanacak yer daha çoktur. Değeri sonuçlardan önce seçtik ve sonra değiştirmedik.

**Hedef tutmadıysa eşiği neden değiştirmediniz?**
Kriterler sonuçlardan önce yazıldı. Sonuca göre eşik değiştirmek testi anlamsız kılardı.

**Öğrenme kapalıyken maliyet neden %95?**
10. blokta sarı ışık kararı biraz daha az (93'e karşı 101). Aynı karışımla %99,8 çıkıyor.
Öğrenme açıkken de aynı düzeltme %75,5 veriyor.

**Islak zeminde neden yavaşladı?**
"Durabilir miyim?" bilgisi zemine bağlı, bu yüzden kuru zeminde öğrenilen kurallar uymuyor.
Islak zemin bilgileri de pratik boyunca kullanılmadığı için zayıflamış. "Geçebilir miyim?"
bilgisi zemine bağlı değil; o kısım kısmen aktarıldı (103 kararın 17'si).

**Neden 10 seed?**
ACT-R'da gürültü var, yani aynı deney her seed'de biraz farklı sonuç verir. Ortalama ve yayılım
ancak birkaç koşuyla görülür. Soar'da gürültü olmadığı için orada 5 seed planlandı.

**Neden pyactr değil?**
pyactr'da production compilation yok; bizim sorumuz tam olarak o mekanizmayla ilgili.

**İnsanlar da böyle mi karar veriyor?**
Bunu söyleyemeyiz. İnsan verisi toplamadık. Yalnızca bu mekanizmaların böyle bir davranışı
üretebildiğini gösterdik. Süreler sürücü tepki süresi diye okunmamalı.

## 6. Kod haritası

Okuma sırası olarak önerilir:

| Dosya | İçinde ne var? |
| --- | --- |
| [env/knowledge.py](../env/knowledge.py) | Durma ve geçiş hesapları, doğru cevabı veren `reference_action` |
| [env/scenarios.py](../env/scenarios.py) | 216 durum ve denemelerin sırası (karıştırılmış deste) |
| [agents/actr/driver-model.lisp](../agents/actr/driver-model.lisp) | **Modelin kendisi:** parametreler ve 12 kural |
| [agents/actr/actr_agent.py](../agents/actr/actr_agent.py) | Python ile ACT-R arasındaki bağlantı: `decide` sorar, `feedback` ödül verir |
| [env/runner.py](../env/runner.py) | Deney döngüsü; her karar bir CSV satırı olur |
| [analysis/criteria.py](../analysis/criteria.py) | K1–K6 hesapları |

## 7. Kendini dene

Bunları nota bakmadan anlatabiliyorsan A2 tamamdır:

1. Sarı ışıkta tek bir kararı baştan sona anlat (`results/summary/actr_traces.txt`, iz A).
2. İz A ile iz B arasında ne değişti? Hangi bellek erişimleri nereye gitti?
3. Üç mekanizmayı birer cümleyle açıkla ve hangisinin K2'ye en çok katkı yaptığını söyle.
4. K2'nin sağlanmadığını ve bunun neden yine de bir sonuç olduğunu anlat.
5. Şekil 1 ve Şekil 2'yi eksenlerini okuyarak yorumla.
