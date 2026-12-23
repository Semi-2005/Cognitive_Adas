# CLAUDE.md — SOAR ve ACT-R ile kavşak kararı: karşılaştırmalı bilişsel model

Bu dosya, Claude Code'un bu depoda çalışırken bilmesi gereken her şeyi içerir:
projenin amacı, şimdiye kadar alınan kararlar, bileşenlerin teknik tanımı,
deney düzeni, değerlendirme kriterleri, kurulum ve bilinen tuzaklar.
Son güncelleme: 22 Aralık 2026 (D14–D20 eklendi, ACT-R sembolik deneyi tamamlandı).

---

## 0. Claude Code için çalışma kuralları

- **Dil:** Kullanıcıyla Türkçe konuş. Kod, yorumlar, değişken adları, commit mesajları ve
  README İngilizce olsun (final raporu İngilizce).
- **Bu bir bilişsel modelleme projesi, mühendislik projesi değil.** Amaç bir aracı
  sürmek değil, kararların pratikle nasıl otomatikleştiğini iki mimaride açıklamak.
  Algılama, sürekli kontrol, rota planlama veya yeni mimari eklemeyi önerme;
  kapsam dışıdır (bkz. §2, D3–D4).
- **Doğrulanmamış API'ye güvenme.** `VERIFY` ile işaretli her çağrıyı ilgili
  kütüphanenin kaynak koduna veya resmî örneğine bakarak doğrula. Emin değilsen
  küçük bir deneme betiğiyle dene, sonra kullan.
- **Alan bilgisi tek kaynaktan gelir.** Fren, geçiş ve boşluk tabloları yalnızca
  `env/knowledge.py` içinde tanımlanır. Soar ve ACT-R dosyalarındaki bilgi bu
  modülden **üretilir**; elle düzenlenmez (bkz. §5.1, D7).
- **Her şey tohumlu (seeded) ve yeniden üretilebilir olmalı.** Rastgelelik yalnızca
  açıkça verilen seed'lerden gelir. Rapordaki her sayı `results/` altındaki bir
  dosyadan bir betikle üretilebilmeli.
- **Sonuç uydurma.** Bir deney çalışmadıysa, sonuç yoksa veya bir kriter
  sağlanmadıysa bunu açıkça söyle. Kriterleri ve eşikleri sonuçları gördükten sonra
  değiştirme (§8).
- **Testler yeşil kalmalı.** Her değişiklikten sonra `pytest -q` çalıştır.
- **Karar değişirse §2'yi güncelle.** Yeni bir karar alındığında karar günlüğüne
  tarih ve gerekçeyle ekle; eski kararı silme, "yerine geçti" diye işaretle.
- **Birden fazla dosyaya dokunan işlerde** önce kısa bir plan yaz, kullanıcı
  onaylayınca uygula.

---

## 1. Proje özeti

- **Ders:** Cognitive Architectures (CSE3271), 2026–2027 Güz, Manisa Celal Bayar
  Üniversitesi. Final projesi + sunum, ders notunun %60'ı.
- **Bilişsel süreç:** Taktik karar vermenin pratikle otomatikleşmesi; bilinçli
  akıl yürütmeden kural temelli, hızlı tepkiye geçiş.
- **Görev:** Sinyalize bir kavşağa yaklaşırken çatışan ipuçlarıyla verilen tek bir
  karar (sarı ışık ikilemi, yeşil ışıkta yaya). İkinci katman: highway-env'de
  işaretsiz kavşakta boşluk kabulü (gap acceptance).
- **Açıklanan davranış:** Seçilen eylem (`go` / `stop` / `yield`), karar maliyeti
  (Soar: karar döngüsü, ACT-R: milisaniye ve kural sayısı), impasse / bellek erişimi
  sayısı, yeni durumlara aktarım.

**Araştırma sorusu (rapordaki hali):**

> How do Soar's impasse-driven chunking and ACT-R's production compilation, together
> with utility and base-level learning, differ in explaining the shift from deliberate
> to automatic decisions when a driving agent repeatedly faces conflicting cues at a
> signalized intersection?

**Hipotezler:**

- **H1, iki model de hızlanır:** Öğrenme açıkken karar maliyeti bloklar boyunca düşer;
  öğrenme kapalıyken düşmez.
- **H2, eğri biçimi farklıdır (birincil):** Tek bir konfigürasyon için Soar basamak
  gibi davranır (bir kez impasse, sonra chunk); ACT-R kademeli iner (derlenen kural
  düşük faydayla başlar, tekrarlarla devralır; olgu erişimi de hızlanır).
- **H3, değişkenlik farklıdır:** ACT-R gürültü nedeniyle denemeler arası değişkenlik
  ve erken bloklarda ara sıra hata gösterir; Soar deterministiktir.
- **H4, aktarım sınırlıdır:** Islak zemin blokunda iki model de yeniden düşünmeye
  döner; ACT-R'da kullanılmamış olguların erişimi daha yavaştır.

---

## 2. Karar günlüğü

| No | Tarih | Karar | Gerekçe |
| --- | --- | --- | --- |
| D1 | 15.12.2026 | Ana mimari **Soar**. | Impasse → substate → chunking döngüsü "önce düşün, sonra otomatik" geçişini doğrudan üretiyor. |
| D2 | 21.12.2026 | Karşılaştırma modeli **ACT-R**; ikisi de uygulanır ve aynı görevde koşar. CLARION karşılaştırması düştü (raporda yalnızca bir paragraf). | Hocanın önerisi; aynı fenomen için farklı mekanizma (chunking ve production compilation). |
| D3 | 15.12.2026 | Görev: sinyalize kavşakta **tek karar anı**. Kapsam dışı: algılama, sürekli kontrol, rota planlama, çok araçlı etkileşim. | Guideline odaklı ve yanıtlanabilir bir bilişsel soru istiyor. |
| D4 | 15.12.2026 | Algı soyut: girdiler sembolik bölmeler (bin) halinde verilir ve hatasız kabul edilir. | Soar sembolik çalışır; chunk genelliği temsile bağlıdır. |
| D5 | 15.12.2026 | Soar: sarı ışıkta go/stop **tie impasse**, alt durumda deterministik değerlendirme, `chunk always`. | §5.5 |
| D6 | 21.12.2026 | ACT-R: production compilation + utility learning + base-level learning. **Resmî ACT-R** yazılımı kullanılır; pyactr kullanılmaz. | pyactr'de production compilation yok; bu mekanizma H2 için şart. |
| D7 | 21.12.2026 | **Adil karşılaştırma:** iki model aynı alan bilgisini (aynı tablolar), aynı senaryo sırasını ve aynı seed'leri kullanır. Bilgi `env/knowledge.py`'den üretilir. | Farkın mimariden geldiğini gösterebilmek için. |
| D8 | 21.12.2026 | Deney 2 × 2: mimari (Soar, ACT-R) × öğrenme (kapalı, açık), ayrıca wet transfer blokları. | §7 |
| D9 | 21.12.2026 | Birincil ölçü **göreli maliyet** (her modelin kendi 1. bloğuna göre %). Soar'ın ms çevirisi (karar döngüsü × 50 ms) yalnızca ikincil ve etiketli. | Birimler farklı; 50 ms varsayımı Laird (2022b)'ye dayanır. |
| D10 | 21.12.2026 | **highway-env ikinci katman:** `intersection` ortamı (işaretsiz kavşak, boşluk kabulü), aynı iki ajan bir algı adaptörüyle bağlanır. Ana deney önce tamamlanır. | Ekolojik test ve sunum videosu; ancak ortamda trafik ışığı yok. |
| D11 | 21.12.2026 | highway-env'e trafik ışığı **eklenmeyecek**. | Diğer araçların da ışığa uyması gerekir; 1–2 haftalık ve riskli iş. |
| D12 | 15.12.2026 | İnsan verisi toplanmaz; "ampirik olarak doğrulandı" denmez. Sonuç dili: "bu mekanizma bu davranışı üretebilir". | Guideline kuralı. |
| D13 | 22.12.2026 | Fizik tablosunun sayısal parametreleri §5.1'deki gibi sabitlendi. | Referans politikanın elle yazılması yerine formülden türetilmesi için. |
| D14 | 22.12.2026 | ACT-R, hazır uygulama ve `actr.py` yerine **resmî 7.27.7 kaynak kodundan** (tek iş parçacıklı yapı, SBCL) derlenir; Python ile stdin/stdout üzerinden konuşur. §5.6'daki ilk iki maddenin **yerine geçti**. Kurulum: `python -m tools.setup_actr`. | Hazır uygulama macOS 27'de açılmıyor (sabit bellek adresi sistemle çakışıyor). Tek iş parçacıklı yapı ek kütüphane ve port istemez, paralel koşar. Kurulum Hafta 7 iziyle doğrulandı. |
| D15 | 22.12.2026 | Ortak çekirdeği (`env/`, `tools/gen_knowledge.py`, testler) ACT-R tarafı yazar. Soar üreticisi ve ajanı SOAR dalında eklenir. highway katmanı sembolik deneyden sonra yapılır. | İş bölümü; D7 ve D10. |
| D16 | 22.12.2026 | Denemeler **karıştırılmış desteden** çekilir (deste bitmeden konfigürasyon tekrarlanmaz). Sarı destesi 36, diğer deste 72 konfigürasyon. | Her sarı konfigürasyon koşu başına 5–6 kez görülür; K3 konfigürasyonlar arasında karşılaştırılabilir olur. |
| D17 | 22.12.2026 | ACT-R'da belirtilmeyen değerler: tabloda olmayan her parametre **ACT-R varsayılanında** (`:iu 0`, `:nu 0`, `:tt 2.0`). Olguların önceki kullanımı 10 kez / 1000 s. Öğrenme kapalıyken aktivasyon oturum başındaki değerde (−0.46) sabit. ACT-R seed'i = koşu seed'i + 1. | Varsayılanlar araştırmacı serbestliğini azaltır. −0.46, hiç kullanılmayan olgunun bile oturum boyunca eşiğin (−2) üstünde kalmasını sağlar. ACT-R 0 seed'ini kabul etmez. |
| D18 | 22.12.2026 | Kriterlerin işlemsel tanımları **öğrenme açık deneyden önce** `analysis/criteria.py` içinde sabitlendi (dosyanın başındaki açıklama). ACT-R'da `time_ms` = tuşa basılana kadar geçen süre; motor süresini içermeyen `decision_ms` ayrı dosyada yardımcı ölçüdür. | §8'deki kurallar değişmedi, yalnızca hesaplanışları netleşti. |
| D19 | 22.12.2026 | Ana sonuçlar görüldükten **sonra** keşif koşuları eklendi (`analysis/sensitivity.py`: parametre duyarlılığı ve 40 blokluk pratik; `k2_same_mix.csv`: blokların deneme karışımı eşitlenmiş maliyet). Kriterler yalnızca ana koşulardan hesaplanır; ana parametreler değişmedi. | ACT-R'da K2 sağlanmadı (%72,6; hedef ≤ %60) ve K3'te otomatik karara hiç ulaşılmadı. Keşif koşuları nedenini açıklar: sonuç, olguların önceden ne kadar iyi bilindiği varsayımına bağlı. Raporda ayrı ve etiketli verilir. |
| D20 | 22.12.2026 | Hedef bitiş **24.12.2026 Perşembe**. Görevler ve takvim `PROGRESS.md`'de izlenir; §10'daki tarihlerin **yerine geçti**. | Kullanıcının kararı. highway-env katmanının bu takvimde bırakılması yalnızca öneridir, onay bekliyor (`PROGRESS.md`, Q1). |

**Açık kararlar (kullanıcıya veya hocaya sorulacak):**

- Takım adı (öneri: *Amber Minds*). Henüz seçilmedi.
- Geçerli puanlama: guideline (100 puan, 7 kalem) mi, rapor şablonu (100 puan, 7
  bölüm) mu?
- Checkpoint ve teslim tarihleri (Teams'te duyurulacak). §10'daki takvim buna göre
  kaydırılır.
- highway-env katmanında ACT-R tepki süresinin eylemi geciktirmesi (E1, §5.7)
  yapılacak mı?

---

## 3. Depo yapısı

```
driver-models/
  CLAUDE.md
  README.md                  # kurulum ve yeniden üretme komutları (English)
  pyproject.toml             # veya requirements.txt
  env/
    knowledge.py             # TEK KAYNAK: bölmeler, fizik parametreleri, olgu tabloları, referans politika
    scenarios.py             # 216 konfigürasyon, eğitim/test ayrımı, blok üretici
    agent_api.py             # Result dataclass, Agent protocol
    runner.py                # sembolik deney döngüsü → results/symbolic_*.csv
  highway/
    adapter.py               # highway-env durumu → sembolik ipuçları; eylem eşleme
    reference_agent.py       # kural tabanlı referans (eşik ayarı ve uyum ölçümü için)
    runner_highway.py        # bölüm döngüsü, karar noktaları, kayıt, video
  agents/
    soar/
      driver.soar            # diğer dosyaları source eder
      propose.soar           # go / stop / yield önerileri
      preferences.soar       # yaya ve güvenlik tercihleri
      tie-substate.soar      # evaluate-stop, evaluate-go, compare
      output.soar
      fallback.soar          # state no-change → safe-stop
      generated/knowledge.soar   # ÜRETİLİR, elle düzenleme
      soar_agent.py
    actr/
      driver-model.lisp      # chunk tipleri, kurallar, parametreler
      generated/facts.lisp   # ÜRETİLİR (add-dm), elle düzenleme
      bridge.lisp            # ACT-R ↔ Python (stdin/stdout, D14)
      actr_agent.py
  tools/
    setup_actr.py            # ACT-R'ı indirir ve derler → third_party/ (git'e girmez)
    gen_knowledge.py         # knowledge.py → generated/*.soar ve *.lisp
  analysis/
    plots.py
    criteria.py              # K1–K6 hesapları
    sensitivity.py           # keşif koşuları (D19)
    traces.py                # rapor için örnek izler
    diagram.py               # ACT-R bilgi akışı diyagramı
  report/
    actr_results.md          # raporun ACT-R bölümü (İngilizce)
    actr_aciklama_tr.md      # ekip için Türkçe çalışma notu
    project_draft.docx       # hocaya gösterilecek taslak
  tests/
  results/                   # ham CSV'ler (git'e girmez), özetler girer
  videos/
```

---

## 4. Ortak sözlük

**Sembolik görev özellikleri (`env/knowledge.py`):**

| Özellik | Değerler |
| --- | --- |
| `light` | `green`, `yellow`, `red` (hata testi için `unknown`) |
| `distance` | `near`, `mid`, `far` |
| `speed` | `low`, `mid`, `high` |
| `surface` | `dry`, `wet` |
| `follower` | `none`, `close` |
| `pedestrian` | `none`, `crossing` |

Toplam 3 × 3 × 3 × 2 × 2 × 2 = **216 konfigürasyon**. Eylemler: `go`, `stop`, `yield`.

**highway-env katmanı özellikleri (`highway/adapter.py`):** `ego_dist` (`near`, `mid`,
`far`, `inside`), `ego_speed` (`stopped`, `slow`, `cruise`), `tta` (`none`, `short`,
`medium`, `long`), `ego_priority` (`yes`, `no`, yalnızca kayıt için). Eylemler: `go`,
`wait`.

---

## 5. Bileşen spesifikasyonları

### 5.1 `env/knowledge.py`: tek kaynak

Fizik parametreleri (proje varsayımı; model biçimi Gazis, Herman ve Maradudin 1960'tan):

```python
REACTION_TIME_S = 1.0
DECEL_MS2 = {"dry": 3.0, "wet": 2.0}  # konforlu yavaşlama
YELLOW_S = 3.0
SPEED_MS = {"low": 30 / 3.6, "mid": 50 / 3.6, "high": 70 / 3.6}  # bölme temsilcisi
DIST_M = {"near": 15.0, "mid": 44.0, "far": 90.0}
```

- Durma mesafesi: `d_stop = v * REACTION_TIME_S + v**2 / (2 * a)`.
  `stop_fact(speed, surface, distance) = "safe"` ⇔ `d_stop <= DIST_M[distance]`.
  **18 olgu.**
- Geçiş: `clear_fact(distance, speed) = "safe"` ⇔ `v * YELLOW_S >= DIST_M[distance]`.
  **9 olgu.**
- Tablolar kodla hesaplanır, elle yazılmaz. Testler beklenen sonucu kilitler:

| | low/dry | low/wet | mid/dry | mid/wet | high/dry | high/wet |
| --- | --- | --- | --- | --- | --- | --- |
| d_stop (m) | 19.9 | 25.7 | 46.0 | 62.1 | 82.5 | 114.0 |
| stop safe @ near (15) | no | no | no | no | no | no |
| stop safe @ mid (44) | yes | yes | no | no | no | no |
| stop safe @ far (90) | yes | yes | yes | yes | yes | no |

| | low | mid | high |
| --- | --- | --- | --- |
| v · 3 s (m) | 25.0 | 41.7 | 58.3 |
| clear safe @ near | yes | yes | yes |
| clear safe @ mid | no | no | yes |
| clear safe @ far | no | no | no |

**Referans politika** (`reference_action(config)`), sırayla:

1. `pedestrian == "crossing"` → `yield`
2. `light == "red"` → `stop`
3. `light == "green"` → `go`
4. `light == "yellow"`: `stop_fact` safe → `stop`; değilse `clear_fact` safe → `go`;
   ikisi de değilse (ikilem bölgesi) `follower == "close"` → `go`, değilse `stop`.
5. `light == "unknown"` → `stop` (güvenli varsayılan)

İkilem bölgesi: `mid` mesafe + `mid` hız (her iki zemin) ve `far` + `high` + `wet`.
`follower` yalnızca ikilemde kararı etkiler; bu, chunk genelliğinin göstergesidir (H2/H4).

**highway boşluk tablosu** `gap_fact(tta, ego_speed)` (12 olgu, başlangıç değerleri;
§5.7'deki ayar sürecinden sonra dondurulur):

| tta \ ego_speed | stopped | slow | cruise |
| --- | --- | --- | --- |
| none | safe | safe | safe |
| long (> 4 s) | safe | safe | safe |
| medium (2–4 s) | unsafe | unsafe | safe |
| short (< 2 s) | unsafe | unsafe | unsafe |

Bölme sınırları: `ego_speed` stopped < 1 m/s ≤ slow < 6 m/s ≤ cruise (ortamın hedef
hızları 0 / 4.5 / 9). Bu sınırlar da `knowledge.py`'de durur.

### 5.2 `env/scenarios.py`

- `all_configs()` → 216 sözlük; `train_configs()` → `surface == "dry"` (108);
  `test_configs()` → `surface == "wet"` (108).
- `make_blocks(seed, n_blocks=10, trials_per_block=40, yellow_share=0.5)`: her blokta
  denemelerin yarısı sarı ışıklı; aynı seed aynı sırayı verir. Bu oran bir tasarım
  seçimidir ve raporda yazılır.

### 5.3 `env/agent_api.py`

```python
from dataclasses import dataclass
from typing import Protocol


@dataclass
class Result:
    action: str  # "go" | "stop" | "yield" | "wait"
    steps: int  # Soar: decision cycles, ACT-R: productions fired
    time_ms: float | None  # ACT-R only (Soar: None)
    retrievals: int | None  # ACT-R only
    impasse: bool | None  # Soar only
    learned_total: int  # chunks or compiled productions so far


class Agent(Protocol):
    name: str

    def decide(self, features: dict[str, str]) -> Result: ...
    def feedback(self, correct: bool) -> None: ...  # Soar: no-op, ACT-R: reward
    def close(self) -> None: ...
```

Koşucular ajanın türünü bilmez; yalnızca bu arayüzü kullanır (adil karşılaştırmanın
teknik güvencesi).

### 5.4 `env/runner.py`

- Komut: `python -m env.runner --arch soar|actr|both --condition off|on --seeds 0-4`.
- Her denemede: özellikleri ver → `decide` → referansla karşılaştır → `feedback`
  → satırı yaz.
- Learning-on koşusunun 10. bloğundan sonra aynı ajanla bir **wet bloğu** (40 deneme,
  `test_configs`) koşulur.
- Çıktı: `results/symbolic_{arch}_{condition}_seed{n}.csv` (şema §7).

### 5.5 Soar ajanı (`agents/soar/`)

- Paket: `pip install soar-sml` (PyPI'da güncel sürüm 9.6.5; macOS ARM64 için hazır
  paket var). İçe aktarma adı `soar_sml` olarak bekleniyor (**VERIFY**).
- SML akışı (**VERIFY**, adları Soar'ın SML örnekleriyle karşılaştır):
  `Kernel.CreateKernelInNewThread()` → `CreateAgent("driver")` →
  `ExecuteCommandLine("source agents/soar/driver.soar")` →
  `ExecuteCommandLine("chunk always" | "chunk never")`. Her denemede input-link'e
  6 string WME yaz, `Commit()`, output-link'te `command` görünene kadar
  `RunSelf(1)` döngüsü. Karar döngüsü sayısını sayaçtan veya `stats` çıktısından oku.
  Sonra `init-soar` çalıştır: çalışma belleği sıfırlanır, chunk'lar kalır.
- Kurallar:
  - Önerme: `go` (green/yellow), `stop` (yellow/red), `yield` (pedestrian crossing).
    Sarıda go ve stop **yalnızca `+`** ile önerilir; `=` kullanma, yoksa tie impasse
    oluşmaz.
  - Tercih: yaya varsa `yield` best, `go` reject.
  - Tie alt durumu: `evaluate-stop` → `evaluate-go` → `compare`, `>` tercihleriyle
    **deterministik** sırada. `compare`, üst duruma `go > stop` veya `stop > go`
    tercihini sonuç olarak yazar. İkilem kuralı yalnızca burada `follower`'ı test eder.
  - Olgular `generated/knowledge.soar` içinde, alt durumda kullanılan elaboration
    kuralları olarak üretilir.
  - Hata: `light unknown` → no-change impasse → `safe-stop`.
  - Soar'ın varsayılan selection kurallarını **yükleme**.
- Ek koşul **B-flawed** (H3): `evaluate-stop` ıslak zemini kuru gibi değerlendirir;
  hatalı kararın chunk'a geçip tekrarlandığı gösterilir.

### 5.6 ACT-R ajanı (`agents/actr/`)

> İlk iki maddenin (hazır uygulama ve `actr.py`) yerine D14 geçti.

- Resmî ACT-R'ın hazır uygulaması (macOS için Intel ve Apple Silicon derlemeleri var).
  Python bağlantısı dağıtımdaki `tutorial/python/actr.py` modülüyle kurulur; bu dosyayı
  çalışan ACT-R sürümünden kopyala. ACT-R uygulaması Python bağlanmadan **önce**
  çalışıyor olmalı.
- Kullanılacak işlevler (**VERIFY**, `actr.py` ve tutorial ünitelerinin Python
  kodundan): `load_act_r_model`, `run`, `get_time`, `add_command`, `monitor_command`
  (`"output-key"`), `goal_focus` / `define_chunks` / `set_buffer_chunk` (imaginal'e
  durum yazmak için), ödül tetikleme.
- Tamponlar: `imaginal` = durum, `goal` = görev durumu (`state`, `stop-eval`),
  `retrieval` = olgu, `manual` = tuş (g = go, s = stop, y = yield; highway: g = go,
  w = wait).
- Kurallar: `green-go`, `red-stop`, `pedestrian-yield` (tek adım, bellek erişimi yok);
  `yellow-retrieve-stop` → `harvest-stop-request-go` → `decide-go` / `decide-stop` /
  `decide-dilemma`; `retrieval-failed` → stop.
- Parametreler (başlangıç değerleri, uydurulmuş değil):

| Parametre | Öğrenme kapalı | Öğrenme açık |
| --- | --- | --- |
| `:esc` | t | t |
| `:bll` | nil | 0.5 |
| `:ul` | nil | t |
| `:epl` | nil | t |
| `:alpha` | — | 0.2 |
| `:ans` | 0.25 | 0.25 |
| `:egs` | 0.5 | 0.5 |
| `:lf` | 0.5 | 0.5 |
| `:rt` | -2 | -2 |
| `:v` | nil | nil |
| `:seed` | koşu seed'i | koşu seed'i |

- Gürültü iki koşulda da açık; böylece öğrenme ile değişkenlik birbirine karışmaz.
- Doğru kararda ödül 10 (`feedback(True)`), yanlışta 0.
- **Denemeler arasında `reset` çağırma**; derlenen kuralları ve aktivasyon geçmişini
  siler. Her denemede yeni goal chunk'ı odaklanır, imaginal'e yeni durum yazılır,
  denemeler arasına 2 s simülasyon beklemesi konur (base-level bozunması buna bağlı).
- Olgulara "sürücü kursundan" birkaç önceki kullanım verilir; sayısı
  `knowledge.py`'de bir sabit olarak tutulur ve raporda varsayım olarak yazılır.

### 5.7 highway-env katmanı (`highway/`)

- Paket: `pip install highway-env`. `import highway_env` ve
  `gym.register_envs(highway_env)` ile kaydet.
- Ortam: `intersection-v2` (dokümantasyon yeni deneyler için v2'yi öneriyor; v0
  yalnızca eski sonuçlar için duruyor). Başlarken `env.unwrapped.config`'i yazdır ve
  aşağıdaki varsayılanları doğrula (**VERIFY**):
  - Eylem: `DiscreteMetaAction`, yalnızca boylamsal; hedef hızlar `[0, 4.5, 9]`.
    İndeksleri `env.unwrapped.action_type.actions_indexes["FASTER" | "IDLE" | "SLOWER"]`
    ile al, sabit sayı yazma.
  - Süre 13 s; ödüller: çarpışma −5, varış +1. `policy_frequency` ve
    `simulation_frequency` değerlerini yazdırıp kaydet.
- Ortamda **trafik ışığı yoktur**. Diğer araçlar şerit önceliği ve tahmini yörünge
  çakışmasına göre yol verir; ego araca yol verdirilmez. Karar tamamen ajanındır.
- **Adaptör** (`adapter.py`), ortam durumunu doğrudan `env.unwrapped` üzerinden okur
  (algı hatasız varsayılır, D4):
  - `ego_dist`: ego şeridinin kavşak girişine kalan mesafe (near ≤ 10 m < mid ≤ 25 m
    < far; kavşağa girmişse `inside`).
  - `ego_speed`: §5.1'deki bölmeler.
  - `tta`: farklı bir girişten yaklaşan ve henüz kavşağı geçmemiş en yakın aracın kavşak
    merkezine varış süresi (mesafe / max(hız, 0.1)); yoksa `none`.
  - Şerit ve konum alanlarının adları (`lane_index`, `lane.local_coordinates`, vb.)
    **VERIFY**.
- **Karar noktası:** ego `near` veya `mid` iken ve kavşağa girmemişken. Diğer adımlarda
  ajan çağrılmaz, varsayılan `go` uygulanır (kayıtta `decision_point=False`).
- **Eylem eşleme:** `go` → hız 9'un altındaysa FASTER, değilse IDLE; `wait` → SLOWER.
- **Referans ajan ve eşik ayarı:** `reference_agent.py`, boşluk tablosunu doğrudan
  uygular. Ayar seti (env seed 0–99) üzerinde bölme sınırları ve tablo, çarpışma oranı
  düşük olacak şekilde ayarlanır ve **dondurulur**. Değerlendirme seti env seed
  1000–1199'dur. Bilişsel ajanların her karar noktasındaki kararı referansla
  karşılaştırılır (`agree`) ve ACT-R'ın ödülü bu uyuma göre verilir.
- **Pasif çarpışma:** çarpışma anında ego hızı < 0.5 m/s ise `crash_type = passive`.
  Diğer araçların basit çarpışma tahmini bazen başarısız olduğu için bunları ayrı raporla.
- **Video:** yalnızca gösterim koşularında `render_mode="rgb_array"` +
  `gymnasium.wrappers.RecordVideo` kullan (moviepy gerekir). Deney koşularında
  görüntü üretme, yavaşlatır.
- **Opsiyonel uzantı E1:** ACT-R'ın tepki süresi politika adımından uzunsa, yeni eylem
  ancak `ceil(time_ms / step_ms)` adım sonra uygulanır. Varsayılan olarak kapalıdır.
  Ana sonuçlara karışmaz, ayrı bir koşul olarak raporlanır.
- Komut: `python -m highway.runner_highway --arch soar|actr|reference --condition on|off --runs 5 --episodes 200`.

---

## 6. Bilgi üretimi (`tools/gen_knowledge.py`)

- `knowledge.py`'den `agents/soar/generated/knowledge.soar` (sembolik: 27 olgu,
  highway: 12 olgu) ve `agents/actr/generated/facts.lisp` (`add-dm`) üretir.
- Üretilen dosyaların başına "GENERATED — DO NOT EDIT" yaz.
- Test: dosyayı yeniden üret ve depodaki hâliyle aynı olduğunu doğrula. Soar ve ACT-R
  tarafındaki olgu sayıları ve içerikleri birebir aynı olmalı.

---

## 7. Deney düzeni ve CSV şemaları

**Sembolik deney:**

| Koşul | Ayar | Seed | Hipotez |
| --- | --- | --- | --- |
| soar-off | `chunk never` | 0–4 | Taban çizgisi |
| soar-on | `chunk always` | 0–4 | H1, H2 |
| soar-flawed | `chunk always` + hatalı `evaluate-stop` | 0–4 | H3 (Soar tarafı) |
| actr-off | `:epl nil :ul nil :bll nil`, gürültü açık | 0–9 | Taban çizgisi, H3 |
| actr-on | `:epl t :ul t :bll 0.5`, gürültü açık | 0–9 | H1, H2, H3 |
| *-on + wet blok | 10. bloktan sonra 1 wet blok | aynı | H4 |

Her koşu 10 blok × 40 deneme. Soar'da seed yalnızca sırayı değiştirir; ACT-R'da
gürültüyü de değiştirdiği için daha çok seed kullanılır.

`results/symbolic_*.csv` sütunları:
`architecture, condition, seed, block, trial, light, distance, speed, surface,
follower, pedestrian, action, reference_action, correct, steps, time_ms, retrievals,
impasse, learned_total`

**highway katmanı:**

- `results/highway_steps_*.csv`: `architecture, condition, run_seed, episode,
  env_seed, step, decision_point, ego_dist, ego_speed, tta, ego_priority, action,
  reference_action, agree, steps, time_ms, retrievals, impasse, learned_total`
- `results/highway_episodes_*.csv`: `architecture, condition, run_seed, episode,
  env_seed, arrived, crashed, crash_type, duration_s, n_decision_points, n_wait`

---

## 8. Değerlendirme kriterleri (önceden tanımlı; sonuçtan sonra değiştirme)

| No | Kriter | Ölçüm | Başarı kuralı | Hipotez |
| --- | --- | --- | --- | --- |
| K1 | Doğruluk | Referansla eşleşme | Soar %100 (eğitim konfigürasyonları); ACT-R ≥ %95 | İç kontrol |
| K2 | Pratik etkisi | Blok başına göreli maliyet (1. blok = %100) | -on: 10. blok ≤ %60; -off: değişim ±%10 içinde | H1 |
| K3 | Otomatikleşme hızı (birincil) | Konfigürasyon başına, otomatik karara (Soar: impasse yok; ACT-R: hiç olgu erişimi yok) kaçıncı karşılaşmada geçildiği | ACT-R medyanı > Soar medyanı ise H2 desteklenir | H2 |
| K4 | Değişkenlik | Son blokta aynı konfigürasyonun maliyet standart sapması | Soar 0; ACT-R > 0 | H3 |
| K5 | Aktarım | Wet bloğun göreli maliyeti; ACT-R'da ıslak ve kuru olguların ilk erişim süresi | Betimleyici | H4 |
| K6 | İncelenebilirlik | Öğrenilen kural sayısı, okunabilir ipucu → eylem oranı | Betimleyici | Karşılaştırma |
| K7 | Eğri biçimi (opsiyonel) | Kuvvet ve üstel eğrinin nitel karşılaştırması | Yalnızca nitel; insan verisine uyum olarak sunulmaz | Tartışma |
| KH | highway (betimleyici) | Varış ve çarpışma oranı (aktif/pasif ayrı), referansla uyum, bölümler boyunca karar maliyeti | Betimleyici | Ekolojik test |

**Gerekli grafikler:** (1) dört koşulun blok başına göreli maliyeti; (2) tek bir sarı
ışık konfigürasyonu için karşılaşma numarasına göre maliyet, Soar ve ACT-R yan yana
(basamak ve rampa); (3) highway: bölüm numarasına göre karar maliyeti ve varış oranı.

---

## 9. Kurulum ve komutlar

```bash
python -m venv .venv && source .venv/bin/activate
pip install soar-sml highway-env gymnasium pandas matplotlib pytest moviepy
brew install sbcl
python -m tools.setup_actr              # ACT-R'ı kaynak koddan derler (D14)

python -m tools.gen_knowledge          # olgu dosyalarını üret
pytest -q                               # testler
python -m env.runner --arch actr --condition both --seeds 0-9
python -m env.runner --arch soar --condition both --seeds 0-4
python -m analysis.criteria             # K1–K6 → results/summary/
python -m analysis.sensitivity          # keşif koşuları (D19)
python -m analysis.traces               # rapor için örnek izler
python -m analysis.plots                # → results/figures/
python -m highway.runner_highway --arch reference --runs 1 --episodes 100   # eşik ayarı
```

Ortam: Python 3.10+, macOS (MacBook Pro). Soar'ın Java debugger'ı ve ACT-R
Environment'ı trace ve hata ayıklama için kullanılır; deney koşuları başsız (headless)
çalışır.

---

## 10. Geliştirme sırası ve takvim

> Güncel takvim ve görev listesi `PROGRESS.md`'dedir (D20). Aşağıdaki tarihler eski plandır.

Önerilen sıra; highway katmanı paylaşılan çekirdeğe dayandığı için önce çekirdek gelir.
26 Aralık'ta başka bir dersin (CSE 3123) teslimi var; 1. hafta hafif tutuldu.

- [ ] **M0 (22–27 Ara):** Depo iskeleti, kurulum, `actr.py` bağlantısı ve basit
  bir Soar ajanının Python'dan çalıştırılması. Hocaya onay notu: "Ana mimari Soar,
  karşılaştırma ACT-R ile aynı görevde."
- [x] **M1 (22–27 Ara):** `knowledge.py`, `scenarios.py`, `agent_api.py`,
  `gen_knowledge.py` ve testler (§5.1'deki tablolar kilitli).
- [ ] **M2 (28 Ara–3 Oca):** Soar ajanı, öğrenme kapalı, K1 sağlanıyor.
- [x] **M3 (28 Ara–3 Oca):** ACT-R ajanı, öğrenme kapalı, K1 sağlanıyor.
- [ ] **M4 (4–10 Oca):** Öğrenme açık, tüm sembolik koşular, wet blok, grafikler 1–2,
  K1–K6 tablosu. *(ACT-R tarafı bitti: `report/actr_results.md`. Soar koşuları ve
  karşılaştırma bekliyor.)*
- [ ] **M5 (4–10 Oca, M4'ten sonra):** highway adaptörü, referans ajan ve eşik
  dondurma, iki ajanın koşuları, grafik 3, sunum videosu.
- [ ] **M6 (11–17 Oca):** Rapor ve 10–12 dakikalık sunum.

**Zaman daralırsa en küçük uygulanabilir sürüm:** yalnızca sarı ışık ailesi, iki
mimari, off/on koşulları. highway katmanı ve opsiyonel kriterler bırakılır; H2 yine
test edilebilir.

---

## 11. Kodlama kuralları

- Python 3.10+, tip ipuçları, `ruff` ile biçim ve lint, `pytest`.
- Sabit dosya yolu yok; yollar depo köküne göre.
- Her koşu, kullandığı parametreleri, seed'leri ve kütüphane sürümlerini
  `results/run_meta_*.json` dosyasına yazar.
- Soar ve ACT-R oturumları `try/finally` ile kapatılır (`close()`).
- Büyük ham CSV'ler git'e girmez; özet tablolar ve grafikler girer.

---

## 12. Bilinen tuzaklar

**Soar**
- Chunking varsayılan olarak kapalıdır; `chunk always` gerekir.
- Alt durumda operatör olasılıksal seçilirse (rastgele, sayısal tercih, RL) chunk
  eklenmez. Sıralamayı `>` tercihleriyle yap.
- Go ve stop arasında `=` (indifferent) tercihi tie impasse'i engeller.
- Sayısal girdiler chunk'ları aşırı özel yapar; yalnızca sembolik bölmeler kullan.
- `init-soar` chunk'ları korur; `excise` siler.
- Chunk oluşmuyorsa `chunk stats` ve `explain` ile nedenini oku.

**ACT-R**
- `reset` öğrenilen her şeyi siler; denemeler arasında kullanma.
- Production compilation için ilk kuralın istediği bellek erişimini ikinci kuralın
  kullanması gerekir; `:epl t` ve `:ul t` açık olmalı. Derlenen kural düşük faydayla
  başlar ve tekrarlarla devralır; bu beklenen davranıştır, hata değildir.
- Alt-sembolik hesaplama için `:esc t` şart.
- `actr.py`, çalışan ACT-R sürümüyle aynı dağıtımdan gelmeli.
- Toplu koşularda trace'i kapat (`:v nil`), yoksa çok yavaşlar.

**highway-env**
- Ortamlar `import highway_env` olmadan kayıtlı değildir.
- Config değişikliği `reset()` sonrası geçerli olur.
- Eylem indekslerini adla al; sabit sayı yazma.
- Diğer araçların kendi aralarındaki kazaları ego aracın önünü kapatabilir; pasif
  çarpışmaları ayrı say.
- Görüntü üretmek koşuları yavaşlatır; yalnızca video koşularında aç.

**Genel**
- İki model aynı bilgiyi kullanmıyorsa karşılaştırma geçersizdir; `gen_knowledge`
  testini atlama.
- Eşikleri değerlendirme setinin sonuçlarına bakarak değiştirme.

---

## 13. Akademik kurallar (guideline)

- İnsan katılımcıdan veri yok. Sonuçlar "bu mekanizma bu davranışı üretebilir" diye
  ifade edilir; "insanlar böyle yapar" veya "ampirik olarak doğrulandı" denmez.
- Üretken yapay zekâ kullanımı (bu dosya ve Claude Code dahil) hocanın talimatına göre
  raporda beyan edilir.
- Ekipteki herkes kodun tamamını anlayıp sunumda cevap verebilmelidir; anlaşılmayan
  kod eklenmez.
- Rapor: 10–15 sayfa ana metin, referanslarla en çok 20 sayfa, APA kaynakça.

---

## 14. Temel kaynaklar

- Gazis, D., Herman, R., & Maradudin, A. (1960). The problem of the amber signal
  light in traffic flow. *Operations Research, 8*(1), 112–132.
- Laird, J. E. (2022a). *Introduction to Soar*. arXiv:2205.03854.
- Laird, J. E. (2022b). *An analysis and comparison of ACT-R and Soar*. arXiv:2201.09305.
- Laird, J. E., Rosenbloom, P. S., & Newell, A. (1986). Chunking in Soar. *Machine
  Learning, 1*(1), 11–46.
- Anderson, J. R., et al. (2004). An integrated theory of the mind. *Psychological
  Review, 111*(4), 1036–1060.
- Taatgen, N. A., & Lee, F. J. (2003). Production compilation. *Human Factors, 45*(1), 61–76.
- Newell, A., & Rosenbloom, P. S. (1981). Mechanisms of skill acquisition and the law
  of practice.
- Salvucci, D. D. (2006). Modeling driver behavior in a cognitive architecture.
  *Human Factors, 48*(2), 362–380.
- Sumers, T. R., et al. (2024). Cognitive architectures for language agents. *TMLR*.
- Soar manual (procedural learning): https://soar.eecs.umich.edu/soar_manual/04_ProceduralKnowledgeLearning
- ACT-R yazılımı: http://act-r.psy.cmu.edu/software/
- highway-env: https://highway-env.farama.org/

Ayrıntılı gerekçeler iki tasarım dokümanındadır: *SOAR ile otonom araç karar alma:
proje tasarımı* ve *ACT-R entegrasyonu ve SOAR karşılaştırması: proje tasarımı*.
