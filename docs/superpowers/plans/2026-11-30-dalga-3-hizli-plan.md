# Dalga 3 Hızlı Yürütme Planı

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development. Steps use checkbox (`- [ ]`) syntax.

**Goal:** Dalga 3'ü (DÜŞÜK satırlar ve dalga 1-2'de açılan parklar) kalite ve güvenlik kaybı olmadan, kısmen turundan belirgin hızlı bitirmek.

**Architecture:** Önce test aracı hızlanır ve kapının ölçümleri görev içine alınır (Hazırlık). Sonra işler dosyaya göre ayrık dört kulvarda koşar. Kapı küçülür, çünkü birleştirmeler CI'dan önceden geçmiş olur.

**Tech Stack:** `AI-DND-TOOLS/slot*.sh` (repo dışı), WSL Ubuntu-24.04, GitHub CI, Workflow betikleri.

**Spec:** `docs/superpowers/plans/2026-11-26-borc-sifirlama-plani.md` (Dalga 3 blokları G3.1-G3.12, Global Constraints, Tek koşu kuralı). Bu plan sırayı, kulvarı, test aracını ve kapının bayrak kapalı koşusunu değiştirir; G3 satırlarının kırmızı testleri spec'tedir, park satırlarınınki defterdeki satır metnindedir.

**Durum:** yalnız plan. Uygulama Kadir "başla" deyince. Oynayış (PR 179, 180, 181) bekliyor.

## Ölçüm: zaman nereye gitti

Kısmen turunun etiketi okunabilen ajanları (kayıtların hepsi değil; paralel komutlar üst üste sayılır):

| İş | Ajan | Toplam dk | Komut süresi (çoğu test ya da test beklemesi) |
|---|---|---|---|
| İlk yazım | 18 | 838 | 721 |
| Düzeltme turu | 13 | 553 | 506 |
| İnceleme | 29 | 296 | 327 |
| Birleştirme | 11 | 11 | 4 |

- `exit=3` (540 sn sınırına takılma) gören koşular baştan koşuldu. K11 201 dk, K12 153 + 158 dk sürdü.
- 13 düzeltme turunun bir kısmı kapıda çıkan pyright, radon, vulture ve boyut büyümesiydi. Kapı dört tur sürdü: 127, 87, 67, 67 dk (son üçünde düzeltme görevleri de var).
- Yuva denemesi (2026-11-30, yuva 9, c4e5c49f, bayrak açık): 634 test 5 işlemde 247 sn; işlemlerin tek tek toplamı 456 sn. Hepsi exit 0. En uzun modül `test_persistence_idempotency` 247 sn. WSL bellek en çok 1,3 GB; 12 işlemci.
- CI tam paket (bayrak kapalı, altı parça) yaklaşık 12 dk; her PR push'unda kendiliğinden koşar.
- Doğrulanmadı: asyncio hata ayıklama kipinin maliyeti (D-647); deneme kurulamadı.

## Global Constraints

Spec'in Global Constraints'i ve Tek koşu kuralı aynen geçerlidir. Ek kurallar:

- Yuvalar: A = 9, B = 2, C = 1, D = 6 (yeni). 3, 4, 5 asla. Her yuvada tek sürücü; paralellik yuvanın içinde.
- Aynı anda en çok 12 test işlemi (4 kulvar x 3). Boş Windows belleği 2 GB altına inerse kulvar D durur.
- İki kulvar aynı dosyaya dokunmaz. `turn_front.py`, `routes_turn.py`, `dialogue.py` ve `game.py` yalnız kulvar A'nın. Başka kulvarın satırı bunlara ihtiyaç duyarsa satır A'nın kuyruğuna gider; ajan dosyaya dokunmaz.
- Test sayısı azaltılmaz, iddia gevşetilmez. Para, kayıt, Geri Al için bağımsız Opus incelemesi, kırmızı test ve bozma kanıtı aynen.
- Tarayıcı testi yok. Kadir en az 10 dakika oynayana kadar main'e birleştirme yok. Haftalık %88'de yeni aşama yok (bugün %20).

## Review Focus

1. Paralel koşuda bir işlem çöker, özet yazmaz: çıkış kodu sıfır olamaz (T1 testi).
2. Paralel koşuda bir modül hiç koşmaz: her modül en az bir test koşmuş olmalı, yoksa kırmızı (T1 testi).
3. Modül sırası değişince gizli bağımlılık çıkar: kırmızı gerçek sayılır, kökeni izlenir; seri koşuya sessizce dönülmez.
4. Aynı kilit dosyası (`size_budget.json`, `surface.json`, `patch_census.json`) iki kulvarda değişir: elle birleştirilmez, araçla yeniden üretilir.
5. Bayrak kapalı hata görevde görünmez: birleştirme sonrası CI yakalar; CI kırmızıysa o kulvara yeni görev verilmez.

## Hazırlık (bitmeden kulvar açılmaz; T4 ötekilerle aynı anda koşar)

### T1 Paralel yuva koşusu (D-647, D-645, D-636)
- **Dosyalar (repo dışı, önce `.bak-20261130` kopyası):** `slot.sh` (yeni komut `ptest LABEL TIMEOUT JOBS MODULES...`), yeni `slot_ptest.sh`, `slot_sync.sh` (kök `pyproject.toml`, `uv.lock`, `package.json` kopyası; pnpm kilit dosyası hiçbir git komutunda adıyla geçmez).
- **Davranış:** modülleri `AI-DND-TOOLS/sure-tablosu.json` sürelerine göre JOBS işleme böler. 120 sn'yi geçen modül test sınıfına göre bölünür. Etiket `<LABEL>-p<j>`; `fon` belirteci ayrık kalır. Bayrak açıkta `api.tests.gate_boot` her işlemin ilk modülüdür. Tek satır sonuç: `RESULT exit=E tests=N failing=F skipped=S wall=W`. E en kötü çıkış kodudur.
- [ ] Kırmızı: düşen modül, çöken modül (özet yok), boş modül. Üçünde de exit sıfır değil.
- [ ] Eşitlik: aynı liste seri ve `ptest 3` ile; koşan test kimlikleri aynı.
- [ ] Süreler her koşuda tabloya yazılır.
- [ ] D-636: `slot.sh` geçici `GIT_INDEX_FILE` kullanır; koşu sonrası worktree'nin git dizini değişmemiş olur.
- [ ] D-647: hata ayıklama kipi açık ve kapalı ölçülür, yalnız sayı yazılır.

### T2 Yuva 6 ve worktree D
- [ ] `slot_setup.sh 6`; `git worktree add` ile `AI-DND-borc-D`; komşu set `ptest` ile yeşil.

### T3 Görev içi kapı betiği
- **Dosya (repo dışı):** `AI-DND-TOOLS/gorev_kapisi.sh <worktree> <taban>`.
- **Davranış:** taban ile karşılaştırma: ruff ratchet ve `ruff_extra`, radon, vulture 60 ve 80, pyright (`gate-20261126-dalga1/pyright-method.md`), boyut kilitleri, `surface`/`patch_census` tazeliği. Web dosyası varsa `typecheck`, knip ve fallow. Büyüyen her anahtarı yazar, exit 1.
- [ ] Kırmızı: kısmen turunun ilk kapısında kırmızı çıkan ağaçta, `kapi-report.md`'deki bilinen büyümeleri bulur. Yeşil: c4e5c49f kendi tabanına karşı exit 0.
- [ ] İmplementer DONE demeden koşar; çıktı rapora girer.

### T4 Kanıtla kapanabilecek satırlar (Opus, kod yok)
Ajan satırın bugün de doğru olup olmadığını kod, CI günlüğü ya da ölçümle sınar. Doğruysa satır kulvarına kalır. Değilse ikinci bir ajan çürütmeye çalışır; çürütemezse kanıtla kapanır.
- [ ] D-583, D-609, D-614, D-620, D-649, D-628, D-644, D-604 (D-618 ile aynı hata mı), D-222, D-164 (bugünkü `<select>` araması 57 satır), D-310 (`start_local.ps1` günlüğü zaten açıyor; kalan oynayış).

## Kulvarlar

| Kulvar, yuva | Sıra | Satırlar | Dosyalar | İnceleme |
|---|---|---|---|---|
| A, 9 | A1 (G3.1) | D-285, D-287, D-288, D-289, D-291; D-286 ertelendi (S30 b) | pocket, front_proposal | Opus |
| | A2 (G3.2) | D-334, D-253, D-275, D-265, D-412 | economic_actions, equipment_economy, coin, turn_front | Opus |
| | A3 | D-618, D-604, D-656, D-625, D-635 | routes_turn, turn_front, dialogue, interaction_adventure | Opus |
| | A4 | D-622, D-639, D-641, D-643, D-621 | turn_front, equipment_ops, equipment_economy, game.py | Opus |
| B, 2 | B1 (G3.3 + G3.7) | D-277, D-284, D-293, D-596, D-597 | world_threads, world_happenings | Opus |
| | B2 (G3.4) | D-295, D-298, D-321, D-322, D-323 | heard_rumours | Opus (Geri Al) |
| | B3 | D-278, D-318 | bold_acts, local_dialogue | Opus |
| | B4 | D-627, D-648, D-655 | api/main.py, capabilities, weapon_attack | Opus |
| C, 1 (yalnız Python) | C1 (G3.5) | D-222, D-381, D-382, D-392, D-330, D-652 | grounded_action, town_knowledge | Sonnet |
| | C2 (G3.6) | D-582, D-290, D-406, D-407, D-409, D-310 | action_economy, refusals, adventure/director, adventure/followup, incidents/bridge | Sonnet |
| | C3 (G3.12) | D-279, D-221 | adventure/templates, evidence, dungeon, projection | Opus (görev ödülü) |
| D, 6 | D1 | D-642, D-628, D-644, D-629, D-624, D-633, D-637 | testler, move_check, yolculuk tohumları | Sonnet |
| | D2 (G3.8) | D-453, D-454, D-462, D-476, D-356, D-388, D-076 | yalnız motor testleri | Sonnet |
| | D3 (G3.9) | D-357, D-439, D-441, D-442, D-455, D-457, D-460, D-479, D-481, D-482, D-491, D-493, D-650, D-623, D-626 | belgeler, üretilmiş dosyalar (yuva istemez) | Sonnet |
| | D4 (G3.10) | D-164, D-640, D-615, D-617 | web, tarayıcısız node testi (yuva 9 ya da 2 boşken) | Sonnet |

Kulvar dışı:

- **Kod-1 (tarayıcı, G3.11):** D-083, D-087, D-091, D-273, D-236.
- **Yerel model ölçümü (harcama yok):** D-386, D-605, D-606. Kulvarlar bitince tek başına koşar; model belleği testlerle yarışmaz.
- **Dalga 4:** D-556, D-588, D-589, D-591, D-598, D-599, D-600; T4 açık bırakırsa D-583.
- **Bu dalgada kapanmaz:** D-616 (düğmenin ne yapacağı tasarım ister), D-612 (yasak yuvalar).

## Görev akışı

- [ ] Kırmızı koşu: yalnız yeni testler.
- [ ] Düzeltme, sonra `gorev_kapisi.sh` exit 0.
- [ ] Tek yeşil koşu: `ptest 3`, bayrak açık, ön planda. 9 dakikayı geçecek liste bölünür.
- [ ] Yüzlerce testlik taramayı ajan değil denetleyici arka planda koşar; ajan beklemez.
- [ ] İnceleme satır grubu bitince bir kez. Para/kayıt/Geri Al inceleyicisi yeni testleri ve bozma kanıtını yeniden koşar; uzun seti kapı ve CI koşar. Öteki inceleyiciler test koşmaz.
- [ ] En çok iki düzeltme turu; üçüncüsü gerekirse satır kulvardan çıkar, denetleyici Ruling yazar.
- [ ] 60 dakikayı geçen göreve denetleyici bakar ve gerekirse böler.
- [ ] N incelenirken N+1 yalnız dosyaları ayrıksa başlar (Hız kuralı 1); inceleme `git archive` kopyasında.
- [ ] Birleştirme sırayla, tek yazıcıyla; defter satırı aynı adımda.

## Sürekli CI ve kapı

- [ ] Dalga dalı `borc/dalga-3-20261130` (taban `borc/kismen-20261129`). İlk birleştirmede taslak PR açılır; push en çok 15 dakikada bir. CI kırmızıysa hemen bildirilir, kanıt indirilir, o kulvara yeni görev verilmez.
- [ ] Kapı: K2-K4 tam; K5 yalnız bayrak açık, yuvalara bölünmüş `ptest` (para listesi, motor kilitleri, `test_contract_parity`, uzun set dahil).
- [ ] Bütün dal incelemesi Opus. Son uçta iki CI iş akışı yeşil. "Oynayış bekliyor" ve sabah özeti.

## Rulings

- Ruling: yerel K5 bayrak kapalı koşusu kaldırılır — CI aynı commit'te bütün modülleri bayrak kapalı koşar; Tek koşu kuralının kapı maddesini yalnız bu noktada değiştirir — yanlışsa maliyeti: kırmızı 12 dk geç görünür.
- Ruling: yuva 6 açılır — yasak 3, 4, 5 içindir — yanlışsa maliyeti: diskte bir klasör.
- Ruling: ORTA parklar kendi kulvarlarında ilk uygun yere konur (D1 başı, A3 başı) — dosya sahipliği çakışmayı önler — yanlışsa maliyeti: birkaç saat gecikme.
- Ruling: asyncio hata ayıklama kipi kapatılmaz — CI ile yuva farklılaşır — yanlışsa maliyeti: daha yavaş test.

## Beklenen kazanç (tahmin, ölçülmedi)

- Test beklemesi yaklaşık yarıya iner (denemede 1,8 kat); dört kulvar üçe göre en çok 1,3 kat.
- Kapı turu hedefi: dörtten bire. Düzeltme turu hedefi: 18 görevde 13'ten 6'ya.
- Süre hedefi: 8-10 saat (kısmen turunun ölçülen kısmı en az 19 saat). İlk üç görevden sonra gerçek süre `progress.md`'ye yazılır; tutmazsa en yavaş kulvar bölünür.
- Kota: 15 görev x %0,4-0,7 ve kapı; toplam yaklaşık %12-18.

## Riskler

- Üç PR üst üste bekliyor, bu dördüncü olur. Eski bir hata geç bulunursa üstündeki iş yeniden birleştirilir. Öneri: dalga 3'ten önce 10 dakikalık oynayış.
- Yuva 1'in web kopyası bayat; C yalnız Python koşar.
- Ölçüm anında Windows'ta 3,6 GB bellek boştu ve Blender açıktı.
