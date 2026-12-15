# UI motor sözleşmesi (Dilim 3 dalı okundu, 2026-11-11)

Genel kaynak: `ai-dnd/api/serializers.py` `serialize_session_state` (durum), `_COMBAT_TURN_FIELDS` (tur yanıtı).

| # | Bilgi | Durum | file:field | Notlar |
|---|---|---|---|---|
| 1 | Mekan türü (dış/iç; orman, han, zindan, liman, yol) | PARTIAL | `living_world.py` `scene_kind` -> `state.scene.kind`; `locations[id].type` (`serializers.py _LOCATION_FIELDS`) | `scene.kind` yalnız 5 değer: tavern, city, wilderness, building, quiet. Han=tavern, orman=wilderness var; zindan, liman/rıhtım, yol ayrımı YOK. Dış/iç bayrağı yok (building/tavern=iç sayılabilir ama türetme). `locations.type` serbest metin, kataloğa bağlı değil. |
| 2a | Kalabalık seviyesi | MISSING | - | Yalnız `scene.ambient_event.event_type` (ör. `city_small_crowd`, `ambient_event_catalog.py`) ve `scene.npcs` (en çok 12) var; sayısal/etiketli kalabalık alanı yok. |
| 2b | Ateş / ışık durumu | MISSING | - | Şömine yalnız `scene.features[]` içinde mobilya olarak (`living_world.py` ~L1651 tavern furnishing); yanıyor/sönük alanı yok. |
| 3 | Son vuruşun hasar türü | EXISTS (silah) / PARTIAL (büyü) | tur yanıtı `damage_type` (`_COMBAT_ATTACK_FIELDS`), `spell`, `attack_or_save` | Silah ve canavar saldırısında `damage_type` var. Büyü hasarı `spell_scope.py` CATALOG içinde türü biliyor (`mitigate(... damage_type ...)`) ama büyü yanıt şemasında ayrı alan yok, `damage_type` büyü yanıtında dolduğu test edilmeli. Durum yanıtında "son alınan hasar" kalıcı alanı yok: yalnız o turun yanıtı. |
| 4 | Son iyileşmenin kaynağı | PARTIAL | tur yanıtı `healing` (`_COMBAT_TURN_FIELDS`, `schemas.py` L468); `spell`; Lay on Hands `healing_amount` | Miktar var, `kaynak` alanı yok (iksir / büyü / dinlenme / sınıf özelliği). Büyüde `spell`, özellikte `species`/`kind` dolaylı; iksir ve dinlenme için hiçbir tür etiketi yok. |
| 5 | Ölüm kurtarmaları + bayılma | EXISTS | `death_state` {mode, status(active/unconscious/stable/dead), successes, failures, stable, dead, terminal, prone, last_call_open, last_death_save, last_resolution}; `player_combat_status`; tur yanıtında `death_save`, `death_resolution` | Tam. Şema `DeathStateProjection` (strict). |
| 6 | Günlük / not / görev kaydı | EXISTS | `journal` {discovered_locations, known_npcs, notable_events[event_id,event_type,created_at,turn_index,summary,location_id,location_name,related_npc_id,related_item,event_result], quests} (`api/campaign_journal.py`); `quest_log`, `quests`, `quest_offers`, `campaign_adventures`, `known_lore`, `known_factions` | Otomatik defter için yeterli ham madde var. `notable_events` tavanlı (MAX_EVENTS), `summary` metni motor yazımı; oyuncu notu (serbest metin) alanı yok. |
| 7 | Karakter görünümü | PARTIAL | `character.appearance` (`_PLAYER_FIELDS`), `personality`, `backstory`; NPC için `scene.npcs[].appearance` | Yalnız düz metin. Portre/görsel kimliği, yapılandırılmış alan (saç, boy, renk) yok. |
| 8 | Oyun içi saat | EXISTS | `campaign_time` {year, month, day, hour, minute, second, day_index, calendar, local_convention, time_of_day(dawn/day/evening/night), display, detail} (`campaign_time.py public_time`) | Dönem sınırları: dawn 5-7, day 7-17, evening 17-20, night. `display`/`detail` Türkçe hazır. Kampanya saatsizse `null`. Ayrıca `journey`, `expedition`, `known_scheduled_events`. |
| 9 | Pazar / dükkân verisi | PARTIAL | `shops[]` {id,name,description,location,tags,shopkeeper_id} + gezilen tezgâhlar; `economic_offer` (PublicEconomicOffer: offer_id, counterparty_label, lines[line_id,label,count,unit_cp,total_cp,optional], max_total_cp, tender_cp, may_refuse); `wallet.total_cp`; `inventory` (düz string listesi) | Açık teklif kartı ve cüzdan var. Dükkân stok/fiyat listesi durum yanıtında YOK (`_SHOP_FIELDS` fiyat/stok içermez); makbuz geçmişi/işlem listesi yok (`_receipt_fields` içeride); envanter yapılandırılmamış string (ad + [id] + "(kuşanılmış)"). |

## Motorda eklenmesi gereken (küçükten büyüğe)

1. `scene.kind` zenginleştirme: `indoor` bayrağı + liman/zindan/yol değerleri (`scene_kind` ve `_TAVERN_RE` benzeri eşleme) - küçük, çoğunlukla türetme.
2. Büyü yanıtında `damage_type` doğrulaması/doldurma + iyileşmede `healing_source` (potion/spell/rest/feature) alanı - küçük-orta, tur yanıtı şemasına alan.
3. Durum yanıtına `last_damage_taken` ({amount, damage_type, source_turn}) ve `last_healing` ({amount, source}) - orta (kalıcı alan, kayıt + Geri Al etkisi: para/kayıt/Geri Al kuralı incelemesi gerekir).
4. Yapılandırılmış envanter (id, ad, adet, kuşanılmış, fiyat) - orta; mevcut string sözleşmesini bozmamak için ek alan.
5. `scene.ambience` {crowd: empty|quiet|busy|packed, fire: none|lit|dying, light} - orta; sahne kaydında yeni durum, tohumlu üretim.
6. Dükkân stok/fiyat projeksiyonu (`shops[].stock[]`) ve oyuncuya açık makbuz/işlem geçmişi - büyük (para yüzeyi, bağımsız inceleme şart).
7. Yapılandırılmış görünüm + portre kimliği (`appearance_record`) - büyük (karakter yaratma, kayıt şeması, göç).
