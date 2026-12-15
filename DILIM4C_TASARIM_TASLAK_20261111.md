# DİLİM 4C TASARIM TASLAĞI: büyü çekirdeği (hazırlama, yuvalar, üç katman, Wizard/Cleric 1-5)

Durum: TASLAK. Kadir'in onayını bekliyor (§9). Kod yok, test koşulmadı, commit yok. Tarih 2026-11-11.
Kod gerçekleri: `AI-DND-dilim3`, dal `task/dilim4b-xp-20261111`, HEAD `bb53e666`. Önce `graphify query`, sonra yalnız gösterilen yerler okundu. Satır numarası verilmez, işlev adı verilir.
Başlangıç: `DILIM4_TASARIM_TASLAK_20261110.md` §4C ve onaylı kararlar 5, 6, 7 (14 kararın hepsi "evet").
Ana kural: model önerir, Python doğrular ve kaydeder, zarı motor atar, model yalnız anlatır. Reddetmek yerine onar.

## 0. Tek sayfa özet

**En önemli üç bulgu:**
1. **Wizard ve Cleric tabloları repoda zaten var, ama oyuna bağlı değil.** `content/rules/phb2024/class_tables/wizard.json` ve `cleric.json` doğrulanmış (`dual-source+render-read`, `unverified_cells: []`). `class_tables.py` bunları yalnız "veri oracle'ı" olarak okur ve bilerek oyuna bağlamaz. Oyun `character_progression.table()` ile yalnız `classes/` klasörünü okur. 4C.3'ün ana işi bu iki dosyayı `classes/`'a taşımak ve sınıf işleyicisi yazmaktır. Sayı uydurmaya gerek yok.
2. **Repodaki kaynak SRD 5.2.1 değil, PHB 2024.** Tablolar ve `spells.json` (391 büyü) PHB 2024 PDF sayfalarına bağlı. `spells.json` yalnız meta veri taşır: seviye, sınıf, süre, menzil, konsantrasyon, sayfa. **Hasar zarı, hasar türü ve kurtarma zarı yoktur.** Yeni çözücülerin zar değerleri repoda yalnız yaratım ekranının Türkçe açıklamasında (`dnd_2024_rules.SPELLS_CATALOG` `desc`) geçiyor. Bu kaynak sayılmaz. Her yeni büyünün zarı önce sayfalı oracle yaprağıyla sabitlenmeli. Jarvis'in SRD raporu (`JARVIS_DILIM4_SRD_ARASTIRMA.md`) bu makinede bulunamadı.
3. **Büyüler bugün yalnız aktif savaşta çalışıyor ve olay kaydı UI'ya yetmiyor.** `spell_scope._cast` savaş yoksa `unsupported_spell_mode` verir. Cure Wounds yalnız kendine. Büyü sonucu `damage_type` taşımıyor (değer `CATALOG` içinde gizli kalıyor). `heal_source` diye bir alan hiçbir yerde yok. `heal_player(amount)` kaynak bilmiyor. Yeni UI tasarımı ikisini de istiyor.

Ek bulgular:
- Konsantrasyon yok. Oyuncuda `concentration` alanı kayıtta görülürse `game.py` yüklemeyi reddediyor ("no supported schema").
- Cleric yaratımda 2 büyü seçiyor (`spells_count: 2`), tablo 1. seviyede 4 hazır büyü diyor. Wizard 6 büyü seçiyor (kitap), tablo 4 hazır diyor. İkisinde de `prepared: []` kalıyor.
- Arcane Recovery yalnız özellik adı olarak var (`game.py` sınıf özellikleri listesi). Kodu yok.
- İksir iyileşmesi motorda yok. Bugünkü iyileşme kaynakları: büyü (Cure Wounds), dinlenme (Long Rest, Hit Dice), sınıf (Second Wind, Lay on Hands, Monk), tür (Healing Hands), ölüm kurtarışında doğal 20 / son çağrı.
- Büyü paneli (`spellcasting-panel.test.mjs`) kasıtlı olarak salt okunur: yerel durum, istek, düğme yasak. Hazırlık ekranı bu panele değil, ayrı bir bileşene konmalı (`level-up-controls.tsx` deseni).

**Önerim:** 4C beş görev. Önce olay alanları ve hazırlama (oynanır kazanç hemen gelir), sonra tablolar, sonra yeni çözücüler, sonra anlatı büyüsü. İlk kesimde 5 yeni çözücü (toplam 9) ve 4 anlatı büyüsü.

## 1. Bugün kodda ne var

| Konu | Bugün | Kaynak |
|---|---|---|
| Büyü kataloğu (kurallar) | 391 büyü, yalnız meta veri, zar yok | `content/rules/phb2024/spells.json` |
| Yaratım listesi | Wizard 7 cantrip + 10 seviye-1, Cleric 6 + 7 | `api/dnd_2024_rules.SPELLS_CATALOG` |
| Çözücü | 4 büyü: Fire Bolt (fire, saldırı), Sacred Flame (radiant, Dex kurtarışı), Magic Missile (force, otomatik), Cure Wounds (iyileşme, yalnız kendine) | `spell_scope.CATALOG`, `spell_scope._cast` |
| Katman bilgisi | `spell_state` = resolver / catalog_only / unknown | `spell_registry` |
| Durum | `spellcasting_v1 = {version, class, cantrips, prepared, slots, slot_turn}`, anahtar kümesi sabit doğrulanır | `spell_scope.initialize/validate` |
| Yuva geri gelme | Long Rest'te `restore_slots`, tablo varsa tablodan | `game.py` long rest, `character_progression.slot_capacity` |
| Turda tek yuva | Var (`slot_turn` işareti) | `spell_scope._cast` |
| Konsantrasyon | Yok, kayıtta görülürse yükleme reddedilir | `game.py` oyuncu doğrulaması, `barbarian_rage` |
| Hazırlama | Yok. Sorcerer/Paladin seviye atlarken listeyi değiştirir | `class_progression/sorcerer.py`, `paladin.py` |
| Seviye tabloları | 6 sınıf `classes/`'ta. Wizard/Cleric `class_tables/`'ta, oyuna bağlı değil | `character_progression.table`, `class_tables.py` |
| Dinlenme penceresi deseni | Hit Dice: Short Rest bitince pencere açılır, saat ilerleyince ya da savaşta kapanır | `hit_dice.py` |
| Olay şeması | `CombatTurnResult`: `spell`, `damage_type`, `healing`, `slot_spent`, `attack_or_save` alanları şemada var, büyü yolunda dolmuyor | `api/schemas.py`, `api/serializers.py` |
| Panel | Salt okunur, `cantrips/prepared/slots/slot_turn` gösterir | `serializers.py` `spellcasting`, `spellcasting-panel.test.mjs` |
| Geri Al | `_capture_session` tüm kaydı (`serialize_game_state`) kopyalar, `spellcasting_v1` dahil | `api/main.py` |
| Kayıt göçü | `save_migration` yalnız eksik büyü alanını boş doldurur | `save_migration._fill_absent_spell_fields` |

## 2. Hazırlama (karar 7, onaylı)

| Soru | Öneri |
|---|---|
| Ne zaman | (a) Yaratımda bir kez. (b) Long Rest bittiğinde açılan pencerede. (c) Eski kayıt ilk yüklendiğinde `prepared` eksikse. Savaşta hiç açılmaz. |
| Pencere ne zaman kapanır | Hit Dice deseni: kampanya saati ilerleyince, savaş başlayınca ya da oyuncu "tamam" deyince. Pencere açıkken ilk büyü atışı da kapatır. |
| Nerede | Ayrı bileşen "Hazırlık sayfası" (panel salt okunur kalır). Düz yazı ("Magic Missile ve Shield'ı hazırlıyorum") ön okumanın `prepare` niyetiyle aynı uca gider. Yeni kelime listesi yok. |
| Kaç tane | Tablonun `prepared_spells` sütunu: Wizard/Cleric 1. seviye 4, 2. 5, 3. 6, 4. 7, 5. 9. Cantrip sayısı ayrı (3/3/3/4/4). |
| Wizard | Kitaptan (`spellbook`) seçer. Kitap yaratımda 6 büyü. Seviye başına +2 (PHB kuralı, **UNVERIFIED**: tablo dosyası yalnız ilerleme tablosunu kapsar, "Spellbook" metni repoda yok). |
| Cleric | Sınıfın büyü listesinden seçer. İlk kesimde liste = yaratımda sunulan 7 seviye-1 büyü + tabloyla açılan seviye-2/3 (bugün seviye-2/3 çözücü yok, bkz. §4). |
| Cantrip | Hazırlanmaz, kalıcı. Yalnız seviye atlarken eklenir (bugünkü Sorcerer yolu). |
| Eksik seçim | Onar: oyuncu az seçerse kabul edilir (boş yer kalır, uyarı satırı). Fazla seçerse liste reddedilmez, fazlası gösterilip "hangisini bırakıyorsun?" sorulur. Kitapta olmayan büyü tek tek düşer, diğerleri kaydedilir. Motor hiçbir zaman kendisi seçmez. |
| Göç | Eski Wizard/Cleric kaydı `prepared: []` ile yüklenir, pencere açık başlar. Göç büyü seçmez. Wizard `spellbook` yoksa `character["spells"]`'ten kurulur (yaratımda seçilen 6 büyü zaten orada). |

## 3. Üç katman (karar 6, onaylı)

| Katman | Ne | Python ne yapar | Model ne yapar |
|---|---|---|---|
| 1. Kural verisi + çözücü | Zar, yuva, hasar, iyileşme, durum değişen büyüler | Büyü hazır mı, yuva, menzil, bileşen, hedef. Bütün zarları atar, HP/yuva/durumu yazar. Olay kaydı üretir. | Olay kaydını sinematik anlatır. Rakam söylerse rakam olaydan gelir. |
| 2. Anlatı büyüsü | Mage Hand, Minor Illusion, Light, Prestidigitation (ilk kesim). Sonra Guidance, Thaumaturgy, Message, Druidcraft. | Yalnız sınır: büyü biliniyor mu, el/ses, menzil. Yuva harcamaz. Bir "büyü olgusu" yazar (`spell_effects`: ne, nereye, ne kadar). | Olgunun üstüne anlatır. |
| 3. Henüz yok | Kitapta var, iki katmanda da yok | Türkçe, nedenli satır: "Bu büyü henüz motorda yok." Hata gibi görünmez. Yuva harcanmaz. | Anlatmaz. |

**Model önerebilir:** hangi büyüyü atmak istediğini, hedefi, anlatı büyüsünün amacını ("Mage Hand ile kapının mandalını kaldırıyorum"), hazırlık listesini (oyuncunun sözünden).
**Model öneremez ve Python kaydetmez:** zar sonucu, hasar, iyileşme miktarı, yuva, para veya eşya hareketi, yeni durum (koşul), yeni büyü erişimi. Anlatı büyüsüyle para/eşya taşıma isteği bugünkü çalma yoluna (zar) gider (K2).
Ek model çağrısı yok. Tur anlatıcısı olayı ve olguyu okur. Tur başına en çok 2 çağrı kuralı korunur.

## 4. Wizard ve Cleric 1-5 tabloları

Kaynak: `content/rules/phb2024/class_tables/wizard.json` (PHB 2024 PDF s.165, basılı 166) ve `cleric.json` (PDF s.69, basılı 70). İkisi de `verification.level: dual-source+render-read`, `unverified_cells: []`. Testi: `api/tests/test_roadmap_c10_class_tables.py`. **Not:** brifte SRD 5.2.1 istendi. Repoda SRD 5.2.1 kopyası yok. Bu sayılar PHB 2024'ten. SRD 5.2.1 ile aynı olduğu beklenir ama **SRD karşılaştırması UNVERIFIED**.

**Wizard**

| Sv | PB | Cantrip | Hazır | Yuva 1/2/3 | Özellik |
|---|---|---|---|---|---|
| 1 | 2 | 3 | 4 | 2/-/- | Spellcasting, Ritual Adept, Arcane Recovery |
| 2 | 2 | 3 | 5 | 3/-/- | Scholar |
| 3 | 2 | 3 | 6 | 4/2/- | Wizard Subclass |
| 4 | 2 | 4 | 7 | 4/3/- | Ability Score Improvement |
| 5 | 3 | 4 | 9 | 4/3/2 | Memorize Spell |

**Cleric**

| Sv | PB | Channel Divinity | Cantrip | Hazır | Yuva 1/2/3 | Özellik |
|---|---|---|---|---|---|---|
| 1 | 2 | - | 3 | 4 | 2/-/- | Spellcasting, Divine Order |
| 2 | 2 | 2 | 3 | 5 | 3/-/- | Channel Divinity |
| 3 | 2 | 2 | 3 | 6 | 4/2/- | Cleric Subclass |
| 4 | 2 | 2 | 4 | 7 | 4/3/- | Ability Score Improvement |
| 5 | 3 | 2 | 4 | 9 | 4/3/2 | Sear Undead |

**Özellik etkileri (tabloda yalnız ad var; etki metni repoda yok, hepsi UNVERIFIED):**

| Özellik | İlk kesimde öneri |
|---|---|
| Arcane Recovery | Etki S boyutunda ama kural metni repoda yok. Önerim: 4C'de "görünür, beklemede" etiketi; metin sayfalı oracle'a girince eklenir. |
| Ritual Adept, Scholar, Memorize Spell | Beklemede etiketi (`progression_disclosure` `pending`). |
| Divine Order | Yaratım ekranında Türkçe ad var ("İlahi Düzen"), seçim kodu yok. Beklemede. |
| Channel Divinity, Sear Undead | Beklemede (kaynak sayısı tabloda var, etki yok). |
| Subclass (sv 3) | Karar 5: yalnız Evoker / Life Domain. `subclass_options` alanı dosyada **görülmedi, UNVERIFIED**. Önerim: 3. seviye seçimi tek seçenekle açılır, etkisi beklemede. |
| ASI (sv 4) | Var olan `_project_selected_asi_hp` yolu, Sorcerer/Paladin gibi. |

Önemli: `MAX_SUPPORTED_LEVEL = 5` kalır. 3. seviye yuvası olan Wizard 5'te Magic Missile'ı 3. seviyede atabilir (bugün izinli). Başka seviye-2/3 büyü çözücüsü ilk kesimde yok. Bu yuvalar yalnız Magic Missile yükseltmesi ve Cure Wounds için işe yarar (Cure Wounds yükseltme bugün desteklenmiyor, **park**).

## 5. İlk kesimde büyüler

Seçim ölçütü (brif): hasar türü çeşitliliği, iyileşme kaynağı başına bir örnek, bir konsantrasyon, bir kurtarış, bir saldırı zarı. Ayrıca: yaratımda bugün sunuluyor olmalı ve tek hedefli olmalı (alan hedefleme yeni bir motor, ilk kesime girmez).

| Büyü | Sınıf | Sv | Tür | Çözüm | Neden | Zar değeri |
|---|---|---|---|---|---|---|
| Fire Bolt | Wizard | 0 | fire | menzilli saldırı | var | çözücüde var |
| Sacred Flame | Cleric | 0 | radiant | Dex kurtarışı | var | çözücüde var |
| Magic Missile | Wizard | 1 | force | otomatik | var, başarı ölçüsünde | çözücüde var |
| Cure Wounds | Cleric | 1 | iyileşme | dokunuş | var; **kendine sınırı kalkar** (müttefik NPC) | çözücüde var |
| **Ray of Frost** | Wizard | 0 | cold | menzilli saldırı + hız -10 ft | soğuk; NPC'de `speed_penalty_ft` zaten var | 1d8 **UNVERIFIED** |
| **Shocking Grasp** | Wizard | 0 | lightning | yakın saldırı + hedef bir sonraki turunun başına dek Fırsat Saldırısı yapamaz (yalnız Fırsat Saldırısı, her tepki değil; PHB 2024 PDF 315, 4C.4a) | şimşek; yakın büyü saldırısı | 1d8 **UNVERIFIED** |
| **Toll the Dead** | Cleric (+Wizard) | 0 | necrotic | Wis kurtarışı, yaralıysa büyük zar | nekrotik; ikinci kurtarış türü (Wis) | 1d8/1d12 **UNVERIFIED** |
| **Healing Word** | Cleric | 1 | iyileşme | bonus eylem, 60 ft | yaralı müttefiği uzaktan kaldırma | 2d4+mod **UNVERIFIED** |
| **Bless** | Cleric | 1 | - | konsantrasyon, saldırı ve kurtarışa +1d4 | tek konsantrasyon örneği; oyuncunun zarına eklenir, motor zaten atıyor | 1d4 **UNVERIFIED** |

"UNVERIFIED": değer yalnız yaratım `desc` metninde. İlk görev her birini sayfalı oracle yaprağıyla sabitler (`spells.json` sayfaları: Ray of Frost 310, Shocking Grasp 315, Toll the Dead 333, Healing Word 283, Bless 246). Sayfa okunamazsa o büyü ilk kesimden düşer, sayı tahmin edilmez.

**Bilerek dışarıda (park):** Guiding Bolt (radiant zaten var; "sonraki saldırıya avantaj" yeni etki), Shield (tepki, canavar saldırı yoluna kanca), Sleep (konsantrasyon ikinci örnek, alan), Burning Hands ve Thunderwave (alan hedefleme, itme). Dalga 2 adayıdır. Onaylı karar 6'daki 8'lik setten bu bir daraltma; bkz. soru 1.

**Anlatı katmanı ilk kesim:** Mage Hand (başarı ölçüsünde), Minor Illusion, Light, Prestidigitation. Hepsi Wizard yaratım listesinde.

**İyileşme kaynakları (heal_source):**

| Kaynak değeri | Bugünkü yol | 4C'de |
|---|---|---|
| `spell` | Cure Wounds, Healing Word | olay alanı yazılır |
| `rest` | Long Rest, Hit Dice harcama | olay alanı yazılır |
| `class_feature` | Second Wind, Lay on Hands, Monk | olay alanı yazılır |
| `species` | Healing Hands | olay alanı yazılır |
| `death_save` | doğal 20 / son çağrı ile 1 HP | olay alanı yazılır |
| `potion` | **motorda yok** | değer ayrılır, yol Dilim 4D/5 (nesne) |

Kural: `heal_player(amount)` imzası değişmez. Kaynağı çağıran yer olay kaydına yazar. Böylece para/kayıt yoluna dokunulmaz.

## 6. Motor API ve durum alanları (ilk kesim)

**Kayıt (world_state):** `spellcasting_v1` sürüm 1'den **2**'ye. Yeni anahtarlar:

| Alan | Tip | Kim yazar | Not |
|---|---|---|---|
| `spellbook` | `list[str]` ya da `None` | yaratım, seviye atlama | yalnız Wizard; diğerleri `None` |
| `prepare_window` | `{"opened_second": int, "reason": "creation"\|"long_rest"\|"migration"}` ya da `None` | Long Rest sonu, göç | Hit Dice penceresinin eşi |
| `concentration` | `{"spell_id": str, "started_round": int, "targets": list[str]}` ya da `None` | çözücü | oyuncu karakterinde değil, burada (bugünkü `game.py` reddi korunur) |
| `spell_effects` | `list[{"id", "spell_id", "kind": "narrative"\|"bless"\|"speed_penalty", "target_id", "until"}]` | çözücü, anlatı katmanı | süre kampanya saniyesi ya da tur |

`validate` sürüm 1'i de okur (göç: eksik anahtarlar `None`/`[]`). Göç büyü seçmez.

**Olay kaydı (`CombatTurnResult` ve savaş dışı eşi):** şemadaki boş alanlar doldurulur: `spell`, `damage_type`, `attack_or_save`, `save_dc`, `save_roll`, `healing`, `slot_spent`. Yeni: `heal_source: Literal[...] | None`, `concentration_check: {dc, roll, kept} | None`, `effect_id: str | None`. `spell_registry._changes` her değişikliğe `damage_type` / `heal_source` ekler.

**API uçları:**

| Uç | Gövde | Döner |
|---|---|---|
| `GET /spellcasting/prepare` | - | pencere açık mı, sınır, aday liste (kitap ya da sınıf listesi), bugünkü liste |
| `POST /spellcasting/prepare` | `{"prepared": list[str]}` | kaydedilen liste, düşen büyüler ve nedenleri |
| Var olan tur ucu | `magic` adımı | savaş dışı da çalışır: iyileşme ve anlatı büyüleri |

Panel projeksiyonu (`serializers.py` `spellcasting`) `spellbook`, `prepare_window`, `concentration` ekler. Panel yine salt okunur.

**Konsantrasyon kuralı (yeni, kaynak gerekli):** hasar alınca Con kurtarışı, DC = max(10, hasarın yarısı), en çok 30; ikinci konsantrasyon büyüsü birincisini bitirir; Incapacitated (0 HP'deki Unconscious dahil) ya da ölüm bitirir; büyücü istediği an eylemsiz bırakabilir (PHB 2024 PDF 362, 4C.4a). **UNVERIFIED**: repoda sayfalı kaynak görülmedi. 4C.4'ün ilk adımı sayfalı oracle.

## 7. Test planı (CLAUDE.md düzeni)

- **Her görev:** önce kırmızı test. Kampanya kuran her test `fixed_town` / `campaign_seed` ile sabit. Zar `patch.object(s.rng, "randint", ...)` ile sabit (bugünkü `test_spell_scope` deseni).
- **Sabit komşu seti her görevde:** `api.tests.test_journey_runner`, `test_journey_report`, `test_journey_schema`, `test_journeys`. Büyü komşuları: `test_spell_scope`, `test_spells_v1`, `test_roadmap_c09`, `test_roadmap_c06*`, `test_spell_slot_projection`, `test_spell_presentation`, `test_roadmap_c10_class_tables`, `test_save_migration`, web `spellcasting-panel.test.mjs`.
- **Oracle:** her yeni çözücü ve konsantrasyon için sayfalı yaprak (`rule_oracles` deseni, K07 gibi). Tablolar zaten `test_roadmap_c10_class_tables`'ta; taşıma sonrası `classes/` aynı değerleri vermeli (aynı dosya, kopya yok: `MOVED_TO_CLASSES` deseni).
- **Zincir testi (para/kayıt/Geri Al görevlerinde):** hazırla → büyü at (yuva düşer) → kaydet → yükle → Geri Al (yuva ve konsantrasyon geri gelir) → yeniden oyna (bir kez harcanır).
- **Göç:** v1 kayıt fikstürleri (Wizard, Cleric, Sorcerer, Paladin, savaşçı) yüklenir; Wizard/Cleric pencereye düşer, ötekiler aynı kalır.
- **Yeni numaralı senaryolar** (son numara 46): 47 `wizard_sabah_hazirlik` (Long Rest → hazırlık → Magic Missile), 48 `cleric_sifa_sozu` (müttefiğe Healing Word, `heal_source=spell`), 49 `mage_hand_anlati` (yuva yok, para/eşya değişmez), 50 `bless_konsantrasyon_bozulur`. Türleri rapor tablosuna eklenir.
- **Gerçek zincir:** yeni ikiz rc18 "Mage Hand anlatı" (sıfır tolerans: model hasar, para, eşya ya da HP uyduramaz). Önce maliyet tahmini, ≤100 çağrı, 3 koşu, kapı 2/3.
- **Hızlı katman** görev içinde, uzun set görev sonunda bir kez. **Dilim sonu:** tam paket + bütün dal incelemesi (en güçlü model) + yolculuklar 0 yeni kırık.

## 8. Riskler ve parklar

| Risk | Nerede | Önlem |
|---|---|---|
| Eski kayıt yüklenmez | 4C.1 (v2 göçü), 4C.3 (tablo taşıma) | v1 fikstürleri, `validate` iki sürümü okur, göç seçim uydurmaz |
| Tablo taşıması başka sınıfı bozar | 4C.3 | `has_table` artık Wizard/Cleric için `True`; `_cast`'taki "seviye 1 değilse tablo gerekir" dalı ve `noncaster` yolu birlikte test edilir |
| Konsantrasyon Geri Al'da kalır | 4C.4 | `spellcasting_v1` içinde, `_capture_session` tüm kaydı kopyalıyor; zincir testi |
| Uydurma zar değeri | 4C.4 | sayfalı oracle yoksa büyü düşer |
| Anlatı büyüsü hileye döner | 4C.5 | olgu para/eşya taşıyamaz; çalma yolu (zar) |
| UI olay alanları tutarsız | 4C.1 | şema testi: her hasar olayında `damage_type`, her iyileşmede `heal_source` dolu |
| Savaş dışı büyü yeni yüzey açar | 4C.4 | ilk kesimde yalnız iyileşme ve anlatı büyüsü savaş dışı; hasar büyüsü savaş dışı yazılınca bugünkü kavga sorusu yoluna gider |

**Parklar ve borçlar:**
- **G1 (D-005, Kadir kararı: 4C içinde):** teslimi kabul edilen yaratık hâlâ düşman sayılıyor. Öneri: 4C.0 küçük görev. Savaşın kendi kayıtlı `surrendered` sonucu yaratığı `participants`'tan çıkarır ve bir "teslim oldu" durumu yazar. Bu durumdaki yaratık saldırmaz, hedef seçilirse "teslim olmuş birine saldırıyorsun" onayı sorulur (onar, reddetme). Kayıt alanı değiştiği için **kayıt incelemesi**. S-M.
- **B1 (D-001, D-013, Kadir kararı: 4C sonu):** kaydı yazılamayan ödül her turda reddediliyor (kilitlenme). 4C son görevi olarak ayrı tasarım + düzeltme. 4C'de yuva ve konsantrasyon aynı sınıfa düşmemeli: yeni alanlar kayıt doğrulamasından **önce** atomik denenir (`sorcerer.py` deseni: kopya üzerinde `validate_saved`, sonra yaz). Para/kayıt → en güçlü model. M.
- Park: Cure Wounds yükseltme, Guiding Bolt, Shield, Sleep, Burning Hands, Thunderwave, Arcane Recovery etkisi, Divine Order seçimi, Channel Divinity, iksir yolu (`heal_source=potion`), Bard/Druid/Ranger/Warlock (karar 5: "seviye atlamaz (deneysel)" etiketi).
- Hepsi `docs/agents/debt-register.md`'ye sahip ve tetikleyiciyle yazılır.

## 9. Görevler

| # | Görev | Boyut | Para/kayıt/Geri Al | İnceleme |
|---|---|---|---|---|
| 4C.0 | G1: "teslim oldu" durumu | S-M | kayıt | bağımsız, en güçlü |
| 4C.1 | Olay alanları: `damage_type`, `heal_source`, büyü alanlarını doldur; savaş dışı iyileşme yolları dahil | S-M | yok (yalnız olay) | ucuz |
| 4C.2 | Hazırlama: `spellcasting_v1` v2, `spellbook`, `prepare_window`, uçlar, Hazırlık sayfası, göç | M | **kayıt + Geri Al** | bağımsız, en güçlü |
| 4C.3 | Wizard/Cleric tablolarını `classes/`'a taşı, işleyiciler, seviye 1-5 seçimleri, beklemede etiketleri, diğer 4 sınıfa etiket | L | **kayıt** | bağımsız, en güçlü |
| 4C.4a | Oracle yaprakları: 5 yeni büyü + konsantrasyon (yalnız test/veri) | S | yok | ucuz |
| 4C.4b | Çözücüler: Ray of Frost, Shocking Grasp, Toll the Dead, Healing Word, Bless + konsantrasyon; Cure Wounds müttefik | L | **kayıt + Geri Al** (yuva, konsantrasyon) | bağımsız, en güçlü |
| 4C.5 | Anlatı katmanı: 4 büyü, `spell_effects`, "henüz yok" satırı, rc18 | M | kayıt (olgu); para yalnız okunur | bağımsız |
| 4C.6 | B1 kilitlenmesi (D-001/D-013) | M | **para + kayıt** | bağımsız, en güçlü |
| 4C.7 | Dilim sonu: tam paket, yolculuklar, bütün dal incelemesi, borç defteri | S | - | en güçlü |

Sıra: 4C.0 → 4C.1 → 4C.2 → 4C.3 → 4C.4a → 4C.4b → 4C.5 → 4C.6 → 4C.7. 4C.1 ile 4C.4a dosya çakışması yoksa çakışan incelemeye uygundur. 4C.2 ve 4C.3 aynı durumu değiştirir, sırayla yapılır.
**Ara kapı:** 4C.3 sonunda tam paket (kayıt şeması iki kez değişti).
**Toplam:** L.

## 10. Kadir'e sorular (7)

1. **İlk çözücü seti.** Onaylı karar 6'da 8 büyü vardı (Ray of Frost, Guiding Bolt, Healing Word, Shield, Sleep, Bless, Burning Hands, Thunderwave). Önerim daraltmak: Ray of Frost, Shocking Grasp, Toll the Dead, Healing Word, Bless (5). Neden: alan hedefleme, tepki ve "sonraki saldırıya avantaj" üç yeni motor demek; hasar türü çeşitliliği yine tam. Shield ve Sleep dalga 2. Alternatif: karar 6'daki 8'i aynen (L+, 4C ikiye bölünür).
2. **Kaynak: PHB 2024 mü, SRD 5.2.1 mi.** Repodaki doğrulanmış tablolar PHB 2024. Önerim: PHB 2024 tablolarını kullan, SRD 5.2.1 karşılaştırmasını Jarvis'e ver (kod beklemesin). Alternatif: SRD sayfası gelene kadar 4C.3'ü bekletmek.
3. **Hazırlık penceresi.** Önerim: yalnız Long Rest sonunda ve yaratımda; pencere saat ilerleyince kapanır. Alternatif: Long Rest'ten sonraki ilk saat boyunca açık (daha bağışlayıcı, test yüzeyi biraz büyür).
4. **Fazla/hatalı hazırlık listesi.** Önerim: onar (geçerlileri kaydet, düşenleri nedeniyle göster, fazlasında "hangisini bırakıyorsun?"). Alternatif: tüm listeyi reddet (daha basit, minimal-engel ilkesine ters).
5. **Seviye 3 alt sınıfı ve beklemedeki özellikler.** Önerim: Evoker / Life Domain tek seçenek, etkileri "beklemede" etiketli; Arcane Recovery de beklemede. Alternatif: Arcane Recovery'yi 4C'ye almak (S, ama kural metni önce kaynaklanmalı).
6. **G1 davranışı.** Önerim: teslim olan yaratık savaştan çıkar, saldırırsan onay sorulur. Alternatif: tamamen yasak (reddetme, ilkeye ters) ya da yalnız etiket (bugünkü hata sürer).
7. **UI ile sıra.** Önerim: 4C.1 (olay alanları) ilk iş, UI çalışması onu tüketebilir; Hazırlık sayfası UI tasarım sistemiyle birlikte çizilir ama 4C.2'nin parçasıdır. Alternatif: önce UI, sonra 4C (olay alanları borç kalır).
