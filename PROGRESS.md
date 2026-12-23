# İlerleme takibi

**Hedef:** 24 Aralık 2026 Perşembe akşamı rapor ve sunum hazır.
**Son güncelleme:** 22 Aralık 2026 Salı

Bir iş bitince kutusunu işaretle (`[x]`) ve en alttaki günlüğe bir satır ekle. Kodlar:
**A** = ACT-R tarafı, **S** = SOAR tarafı, **O** = ikiniz birlikte, **Q** = karar veya soru.
K1–K6 ise raporun değerlendirme kriterleridir.

| Bölüm | Durum |
| --- | --- |
| Ortak kod (`env/`, `analysis/`, testler) | Bitti, GitHub'da `ACT-R` dalında |
| ACT-R modeli, deney ve sonuç metni | Bitti: [report/actr_results.md](report/actr_results.md) |
| SOAR modeli | Arkadaşının deposunda otoyol sürüş prototipi var; kavşak görevi ve öğrenme henüz yok (Q5) |
| Rapor (Word şablonu) | Başlamadı, ACT-R verisi hazır |
| Hocaya gösterilecek taslak | Hazır: [report/project_draft.docx](report/project_draft.docx); sarı alanlar doldurulacak |
| Sunum | Başlamadı |

---

## 1. Gün gün plan

| Gün | ACT-R tarafı | SOAR tarafı | Gün sonunda elde olması gereken |
| --- | --- | --- | --- |
| **Salı 22** | A1, A2 | S1, S2 | Ortak kod GitHub'da; Soar, Python'dan çalışıyor |
| **Çarşamba 23** | A3, A4, A5 | S3, S4, S5, S6, S7 | ACT-R bölümleri Word'de; Soar sonuçları çıktı |
| **Perşembe 24** | A6, A7, A8 | S8, S9, S10 | O1–O6 bitti: rapor ve sunum teslime hazır |

Ortak kod GitHub'da olduğu için SOAR tarafı S1'e hemen başlayabilir.

**Çarşamba akşamı kontrolü:** S7 bitmediyse sırayla şunlardan vazgeçin:

1. Hatalı Soar koşulu (S8).
2. Soar'ın tam deneyi. Yerine tek bir durum için adım adım süreç izi yazılır; yönerge bunu
   kabul ediyor. Bu durumda raporda "K3 karşılaştırması test edilmedi" denir.

**Bu planın dışında kalanlar:** highway-env katmanı (Q1) ve isteğe bağlı eğri biçimi
karşılaştırması. CLAUDE.md §10, zaman daralınca ikisinin de bırakılmasına izin veriyor.

---

## 2. ACT-R tarafı

Kod ve deney tamam. Kalan işler paylaşım, rapor ve sunum.

- [x] **A0** Model, testler, 10 seed'lik deney, tablolar, grafikler, İngilizce sonuç metni
- [x] **A1** (Salı) ACT-R dalını commit edip GitHub'a gönder
  - [ ] Arkadaşına haber ver: S1'e başlayabilir
- [ ] **A2** (Salı) Kodu ve sonuçları okuyup açıklayabilir hale gel. Çalışma notu hazır:
  [report/actr_aciklama_tr.md](report/actr_aciklama_tr.md); 7. bölümdeki soruları nota bakmadan
  cevaplayabilince işaretle. En az şunlar:
  - Production compilation, utility learning ve base-level learning ne yapıyor?
  - K2 neden sağlanmadı? (%72,6; hedef en çok %60)
  - Öğrenilen tek adımlık kurallar neden hiç seçilmedi?
  - "Olgular önceden 10 kez kullanıldı" varsayımı sonucu nasıl etkiliyor?
- [x] **A3** (Çarşamba) Bilgi akışı diyagramı: `results/figures/figB_actr_model.png`
  (`python -m analysis.diagram`)
- [ ] **A4** (Çarşamba) `actr_results.md` içeriğini Word şablonuna taşı (eşleme §5'te)
- [ ] **A5** (Çarşamba) "Cognitive-science background" bölümünü yaz: pratikle otomatikleşme ve
  sarı ışık ikilemi. Kaynaklar CLAUDE.md §14'te. Koddan gelmiyor ve henüz hiç yazılmadı
- [ ] **A6** (Perşembe) Şablonda istenip metinde eksik olanları ekle: belleklerin kısıtları ve
  kullanılmayan ACT-R mekanizmaları (spreading activation, partial matching) ile gerekçesi
- [ ] **A7** (Perşembe) Soar verisi gelince: K6'nın Soar hesabını `analysis/criteria.py`'ye ekle,
  Şekil 1 ve 2'de çakışan etiketleri düzelt
- [ ] **A8** (Perşembe) Sunumun ACT-R slaytları

---

## 3. SOAR tarafı

Ayrıntılı tanım: CLAUDE.md §5.5 (kurallar), §12 (bilinen tuzaklar).

- [ ] **S1** (Salı) Kurulum: SOAR dalına `origin/ACT-R`'yi birleştir, sonra
  `pip install soar-sml pandas matplotlib pytest ruff` ve `pytest -q`. ACT-R kurulu değilse
  1 atlanan test normaldir. `soar-sml` 9.6.5 macOS, Windows ve Linux için hazır paket sunuyor
- [ ] **S2** (Salı) *Arkadaşının prototipi bunu zaten yapıyor; doğrulayınca işaretleyin.* Küçük bir betikle Soar'ı Python'dan çalıştır: çekirdek aç, girdi yaz, çıktı
  oku. CLAUDE.md'de `VERIFY` yazan çağrıları burada doğrula
- [ ] **S3** (Çarşamba) `tools/gen_knowledge.py` içine `render_soar` ekle ve `TARGETS`'a kaydet.
  *Bitti:* 27 olgunun tablolarla aynı olduğunu gösteren test geçiyor
- [ ] **S4** (Çarşamba) Kurallar: `propose`, `preferences`, `tie-substate`, `output`, `fallback`.
  *Bitti:* sarı ışıkta tie impasse oluşuyor
- [ ] **S5** (Çarşamba) `agents/soar/soar_agent.py`: `SoarAgent(condition, seed)`. Beklenenler:
  - `decide` → `Result`: `steps` = karar döngüsü, `impasse` = `True`/`False`,
    `learned_total` = chunk sayısı, `time_ms` ve `retrievals` = `None`
  - Denemeler arasında `init-soar` (chunk'lar kalır); `off` → `chunk never`, `on` → `chunk always`
  - `save_details(out_dir, stem)`: chunk'ları `soar_rules_{stem}.json` olarak yaz
    (`name`, `text`). K6 için gerekli
- [ ] **S6** (Çarşamba) `tests/test_soar.py`. *Bitti:* 216 durumun hepsi referansla aynı;
  öğrenme açıkken aynı durum ikinci kez gelince impasse yok
- [ ] **S7** (Çarşamba) Deneyi koş ve sonuçlara bak:
  `python -m env.runner --arch soar --condition both --seeds 0-4`, sonra
  `python -m analysis.criteria` ve `python -m analysis.plots`
- [ ] **S8** (Perşembe) Hatalı koşul (`flawed`). **Dikkat:** ıslak zemini kuru sayma hatası 216
  durumun yalnızca **birinde** kararı değiştiriyor: sarı, far, high, wet, follower close (doğrusu
  go, hatalı model stop der). Standart deneyde bu durum koşu başına en çok 1 kez geliyor, yani
  hatanın tekrarlandığı görünmez. Bunun yerine aynı durumu art arda 2–3 kez verip izini göster
- [ ] **S9** (Perşembe) Rapor için Soar izi: ilk karşılaşma (impasse ve alt durum), ikinci
  karşılaşma (chunk), ikilem durumu, hata durumu
- [ ] **S10** (Perşembe) Soar metinleri (§5'te "Soar" sütunu) ve sunumun Soar slaytları.
  Karşılaştırma tablosu, CoALA tablosu ve mekanizma metni sonuç beklemez, erken yazılabilir

---

## 4. Ortak işler (Perşembe)

- [ ] **O1** İki dalı birleştir ve iki modeli **aynı bilgisayarda** koş. Ham veriler git'e
  girmediği için karşılaştırma ancak böyle hesaplanır. SBCL kurulu olan ACT-R bilgisayarı uygun
- [ ] **O2** Karşılaştırma ve tartışma: K3 sonucu, H1–H4, araştırma sorusunun cevabı, sınırlar
- [ ] **O3** Executive Summary ve Conclusion (en son yazılır)
- [ ] **O4** Kaynakça: her kaydı aslından kontrol et, DOI ekle; metinde geçmeyen kaynak kalmasın
- [ ] **O5** Biçim: A4, 2,54 cm kenar, Times New Roman 10–12, sayfa numarası, numaralı şekil ve
  tablolar. Ana metin 10–15 sayfa, kaynakça dahil en çok 20. Köşeli parantezli yer tutucu kalmasın
- [ ] **O6** 10–12 dakikalık sunumu birleştir ve bir kez prova et; ikiniz de iki modeli
  açıklayabilmelisiniz

**Çakışmayı önlemek için:** SOAR tarafı yalnızca `agents/soar/`, `tests/test_soar.py`,
`tests/test_generated.py` ve `tools/gen_knowledge.py` dosyalarına dokunur. `env/` değişecekse önce
haberleşin, çünkü iki modelin sonucunu da etkiler.

---

## 5. Rapor şablonuna girecek veriler

"AR" = [report/actr_results.md](report/actr_results.md) bölümü. Tablolar `results/summary/`,
şekiller `results/figures/` klasöründe.

| Şablon bölümü | Koddan girecek veri | ACT-R | Soar |
| --- | --- | --- | --- |
| **Executive Summary** (2 p) | Ana sonuçlar: K1, K2, K3 | Son gün | Son gün |
| **Description of the Project** (2,5 p) | | | |
| Problem, soru, hipotezler | Koddan veri yok; CLAUDE.md §1 | Yazılacak | – |
| Scope, task, materials | 6 ipucu, 216 durum (108 kuru, 108 ıslak), 3 eylem, sarı ışık payı %50, yapay görev, insan verisi yok | AR 2.1, 3 | – |
| **Theoretical Framework** (25 p) | | | |
| Cognitive-science background | Koddan veri yok | A5 | – |
| Related accounts (tablo) | 6 ölçütlük karşılaştırma | AR 1.2 | S10 |
| CoALA (tablo) | Tamponlar, 27 olgu, 12 kural, eylemler, döngü | AR 1.3 | S10 |
| Architecture and mechanisms | Üç öğrenme mekanizması ve formülleri | AR 1.1; eksiği A6 | S10 |
| Comparative analysis | Farkların nedeni | O2 | O2 |
| **CoALA Model and Components** (28 p) | | | |
| Overview | Bilgi akışı diyagramı (`figB_actr_model.png`) | Hazır | S10 |
| Inputs, outputs | İpuçları, `go`/`stop`/`yield`, ölçülen değişkenler ve birimleri | AR 2.1 | S10 |
| Memory structures | 18 durma ve 9 geçiş olgusu, ön kullanım 10 kez / 1000 s, erişim süresi formülü | AR 1.3, 2.3; eksiği A6 | S10 |
| Actions, decision rules | Kural tablosu; hatırlanamazsa `stop` | AR 2.2 | S10 |
| Learning and updates | Parametre tablosu, ödül 10 / 0 | AR 1.1, 2.3 | S10 |
| Worked example (tablo) | İlk karşılaşma 2615 ms ve 2 erişim; 17. karşılaşma 200 ms ve 0 erişim; ikilem ve hata örneği | AR 2.4 | S9 |
| **Implementation** (puansız) | | | |
| Implementation details | ACT-R 7.27.7, SBCL 2.6.11, Python 3.12; dosyalar, komutlar, depo adresi | AR 3, README | S10 |
| Demonstration procedure | 2 koşul × 10 seed × 400 karar, artı 40 kararlık ıslak blok | AR 3 | 5 seed |
| Evaluation criteria | K1–K6 kuralları; sonuçlardan önce belirlendi | CLAUDE.md §8 | aynı |
| **Results and Analysis** (20 p) | | | |
| Demonstration outcomes | Şekil 1 ve 2; `conflict_trials_by_block`, `speedup_sources`, `k5_fact_times`, `k6_learned_rules` | AR 4.2–4.5 | S7 |
| Evaluation against criteria | `criteria.csv`: K1 %100, K2 %72,6 (sağlanmadı), K3 ulaşılmadı, K4 158 ms, K5 %102,9 | AR 4.1 | S7 |
| Beklenmeyen sonuçlar | 40 blok (Şekil 3) ve varsayım duyarlılığı: %58,5 / %88,1. "Exploratory" diye etiketli | AR 5 | – |
| Interpretation and limits | Neyi gösterir, neyi göstermez | AR 6 | O2 |
| **Discussion and Conclusion** (20 p) | Araştırma sorusunun cevabı, güçlü ve zayıf yanlar | AR 6 taslak, O2 | O2 |
| **References and Format** (2,5 p) | 5 kaynak hazır; Laird (Soar) ve Newell & Rosenbloom eklenecek | AR 7, O4 | O4 |
| Yapay zekâ beyanı | Taslak hazır, hocanın kuralına göre düzenlenecek | AR 8 | O4 |
| **Appendix** | Kuralların tamamı (`driver-model.lisp`), tam izler (`actr_traces.txt`), duyarlılık tablosu | Hazır | Soar kuralları, S9 izi |

Kapakta gerekenler: başlık, ekip üyelerinin adı, numarası ve kurumsal e-postası, hocanın adı,
teslim tarihi.

---

## 6. Karar ve soru bekleyenler

- [ ] **Q5** (**en acil**) İki model aynı görevi çözmeli. ACT-R kavşak kararını, arkadaşının Soar kodu
  otoyol sürüşünü çözüyor ve öğrenme içermiyor. Bu plan ve hoca taslağı kavşak görevini varsayıyor
- [ ] **Q1** highway-env katmanı bırakılsın mı? Bu plan bırakıldığını varsayıyor. Kalırsa
  perşembeye sığması riskli: adaptör, referans ajan, iki modelin koşuları ve yeni paketler gerekir
- [ ] **Q2** Hocaya sorulacak: teslim tarihi ve biçimi, geçerli puanlama (yönerge ile şablon
  farklı), yapay zekâ beyanının biçimi
- [ ] **Q3** Hocaya onay notu: "Ana mimari Soar, karşılaştırma aynı görevde ACT-R"
- [ ] **Q4** Takım adı (öneri: *Amber Minds*)

---

## 7. Günlük

| Tarih | Ne oldu |
| --- | --- |
| 22.12 | ACT-R modeli, deneyi ve sonuç metni bitti (A0). Ortak analiz kodu, taklit Soar verisiyle denendi ve çalışıyor. Bu plan yazıldı. |
| 22.12 | A1: ortak kod ve ACT-R tarafı GitHub'a gönderildi. A2 için Türkçe çalışma notu eklendi. Rapora blok karışımı düzeltmesi eklendi (`k2_same_mix.csv`); K2 sonucu değişmedi. |
| 22.12 | Hocaya gösterilecek 5 sayfalık İngilizce Word taslağı ve bilgi akışı diyagramı (A3) hazırlandı. Kaynakça kayıtları Crossref ve arXiv'den doğrulandı. |
