# NPC ilk düzeltme paketi: teknik incelemeye hazır

Bu paket yeni özellik, canlıya aktarım, push, PR, merge veya deploy değildir. Scripted model, izole HTTP, geçici SQLite. Canlı `qwen3:8b`, UI ve insan kabulü yoktur.

## Kimlik

| Alan | Değer |
|---|---|
| Worktree | `C:\Users\Kadir\Desktop\AI-DND-npc-dialogue-stage-a` |
| Dal | `cursor/npc-dialogue-stage-a-20261021` |
| Taban | `2a5f21b86066de2c5efb59af0604cbf65bfc27d2` (HEAD atası) |
| Aşama A tanı | `73c298c9717c4fba19394376ebdf8ec9d41bacd8` |
| Davranış checkpoint | `027f065b7b6dd5fd19f469e1ed4edecb18dc1884` |
| Bu inceleme commit’i | commit sonrası HEAD (aşağıdaki teslim satırı) |
| Model | `ScriptedNpcModel` / `FakeOllamaClient` (canlı Qwen değil) |
| `AI_DND_NPC_SPEECH` | tanı adımlarında unset; E1/E2 süreç içi `=1` |
| Ağ | testte `socket.connect` kapalı |
| Kayıt | geçici SQLite; kişisel kampanya yok |

`dev/ai-dnd`, diğer worktree, Replit, giriş/proxy ve kişisel kayıtlara dokunulmadı.

## Commit ayrımı (inceleme)

Davranış değişiklikleri checkpoint’tedir; bu inceleme commit’i test izolasyonu ve rapordur.

1. `73c298c9717c4fba19394376ebdf8ec9d41bacd8` — Aşama A tanı; davranış yok.
2. `027f065b7b6dd5fd19f469e1ed4edecb18dc1884` — konuşma açılışı / K1 çok parça / `oturup` / K4 sıkılaştırma + o anki tanı testleri.
   - `ai-dnd/game.py`, `ai-dnd/living_world.py`, `ai-dnd/local_dialogue.py`
3. Bu paketin inceleme commit’i — D1–D5 ayrı oturum, sit sınıflandırma iddiası, bu rapor, güncel `test_*.json` / log. Motor dosyası yok.

## Özgün plandaki aşamalar

Kullanıcı B–E düzeltme başlıkları (açılış/soru, çok parça, oturup, güvenlik) özgün planın yerine geçmez.

| Özgün aşama | Plan | Durum | Kanıt |
|---|---|---|---|
| A — tanı | Davranışı değiştirmeden kesme katmanını ölç | **Uygulandı** | `73c298c`; `run1.log`; ilk `test_*.json` |
| B — bağlam + karakter içi bilmeme | Konum, görünür sahne, yakın yer, izinli bilgi; bilmediğini karakterine uygun söyleme; her bilinmeyene söylenti yok | **Kısmen** | Kesme nedenlerinden birkaçı daraltıldı (`_is_conversation_start_input`, K1 `personal_question_kind` istisnası). Sahne/izinli bilgi bağlamı eklenmedi. B2 hâlâ sistem kalıbı (yönetici söylentisi); karakter içi “kralı bilmiyorum” yolu açılmadı |
| C — sınırlı yanıt onarımı | Yalnız bağımsız sorunlu cümle; anlam/konuşmacı/cevap bozulursa kullanma; onarım yeniden denetim; bütçe | **Kısmen** | Diyalogda tırnaksız onarım (`Marek gülümsüyor.`) yedeğe iner (`game.py` ~11548). Genel cümle-seviyesi onarım ve yeniden üretim bütçesi ölçülmedi |
| D — gölge / eski-yeni karşılaştırma | Eski konu kapısı yerine yeni mekanizma varsa önce gölge mod; durum değişmesin; ek çağrı maliyeti rapor | **Uygulanmadı** | Gölge mod yok. K4 içine konuşmacı etiketi ve kayıtsız transfer eklendi; eski kapı kaldırılmadı, karşılaştırılmadı |
| E — temizlik | Aynı set + gerçek oyun kabulünden sonra eski yol/istisna temizliği; speech/ask_dm otomatik kalkmaz; yerel/Replit giriş tutarlılığı; geri dönüş | **Uygulanmadı / doğrulanmadı** | F1–F3 görülmemiş ifade scripted tanıdadır. Eski yol temizliği yok. Speech bayrağı duruyor. Yerel/Replit giriş karşılaştırması yok. Gerçek oyun kabulü yok |

## İlk düzeltme paketinde ne var (özgün B–E değil)

Checkpoint `027f065` ve tanı seti:

1. Açılış (`sohbet edelim mi?`) ile cevap isteyen soru (`sohbet etmeyi seviyor musun?`) ayrıldı.
2. Yanıtlanabilir kişisel tür varsa K1 turu toptan elemiyor.
3. Han tarifindeki `oturup` sit değil; `oturuyorum` sit.
4. K4: uydurma konuşmacı, kayıtsız transfer/kapı, gizli isim. HP/XP/envanter değişmemesi tek başına güvenlik sayılmaz.

## Test kanıtı (paketler ayrı; toplam şişirilmedi)

Güvenli ayar: `PYTHONUTF8=1`, cwd `ai-dnd`, `NPC_STAGE_A_EVIDENCE_DIR` yalnız tanı paketi için. Model scripted. Çalıştırılmayan: tam `.\dev.ps1`, `-ApiDiscover`, UI, canlı Qwen, insan kabulü.

### 1) Tanı — 8/8

```
$env:PYTHONUTF8='1'
$env:NPC_STAGE_A_EVIDENCE_DIR = '...\ai-dnd\docs\evidence\npc-dialogue-stage-a\20261021'
python -m unittest api.tests.test_npc_dialogue_stage_a_diagnostic -v
```

Kimlikler: `test_conversation_start_vs_real_question`, `test_guard_scene_with_known_locked_tavern`, `test_guard_scene_without_any_inn`, `test_sit_attribute_vs_real_sit_action`, `test_smalltalk_preference_and_personal_questions`, `test_smalltalk_preference_with_speech_flag_enabled`, `test_unsafe_model_outputs_are_still_blocked`, `test_unseen_phrasings`.

Kaynak: inceleme commit’indeki tanı dosyası + `027f065` motoru. Kanıt: `test_*.json`.

### 2) Hedefleme + kalıcılık — 11/11

```
$env:PYTHONUTF8='1'
python -m unittest api.tests.test_default_npc_targeting api.tests.test_local_person_persistence -v
```

8 hedefleme + 3 kalıcılık; tanı 8’i içermez. Bu 11’in içinde `DefaultNpcTargetingTests.test_entry_door_can_be_inspected_from_its_venue_interior` vardır (`neighbor.log`). Kaynak: `027f065` motoru (tanı izolasyonu bu paketi değiştirmez).

### 3) Anlatım güvenliği + oturup/han komşusu — 29/29

```
$env:PYTHONUTF8='1'
python -m unittest `
  test_playable_living_world.PlayableLivingWorldTests.test_discovered_venue_entry_is_not_generic_travel `
  test_playable_living_world.PlayableLivingWorldTests.test_exact_venue_door_break_is_not_a_tavern_search `
  test_narrative_safety_calibration -v
```

2 living-world + 27 calibration. Tanı veya 11’lik paketle örtüşmez. Kaynak: `027f065` motoru.

Üç paket toplanıp “48/48 tek suite” diye yazılmaz.

## Kapı testi (PR #24 CI ≠ bu dal)

PR #24 CI `39511051674`, sentetik checkout `2803900bfb6eb87e03b1a6606a2f7293bf66059f`: `Merge a865ecb… into 2a5f21b…`. Değişen dosyalar yalnız docs araştırma notları. O koşuda `test_entry_door_can_be_inspected_from_its_venue_interior` için expected `completed` / actual `condition_unknown` denmiştir.

Bu dalın 11/11 paketi **aynı test kimliğini içerir**. Sonuçlar aynı kaynak değildir:

| | CI 39511051674 | Bu worktree |
|---|---|---|
| SHA | `2803900` (2a5f21b + docs merge) | `027f065` + inceleme commit’i |
| `game.py` / kapı kodu | taban `2a5f21b` | taban + bu paketin diyalog checkpoint’i |
| Test sonucu | CI: `condition_unknown` | izole yerel: 1/1 OK, `safety_code=completed` (`door-isolated.log`) |

Bu görevde kapı kodu değiştirilmedi, beklenti gevşetilmedi, CI yeniden başlatılmadı.

## Anlamlı cevap ve güvenlik (önce / sonra)

Scripted “iyi cevap” gerçek Qwen başarısı değildir. Reddedilen metnin yerine gelen kalıp soruyu cevaplamayabilir.

| Ayrım | Aşama A (taban tanı) | Checkpoint sonrası | Yedek metin soruyu cevaplıyor mu? |
|---|---|---|---|
| Açılış vs soru | C1 “tercih edersin?” → `conversation_started`, “Seni dinliyorum”, 0 çağrı | H1–H3 açılış kalır; H4–H6 / C1 / F1 soru `resolved`, “Seni dinliyorum” yok | Scripted tercih cevabı (Qwen değil) |
| Çok parça | B3 tamamı `UNVERIFIED_LORE_CLAIM`; ad da düştü | B3 `resolved`, “Adım Marek.”; envanter aynı; kral planı dünya gerçeği olmadı | Ad evet; kral planı için ayrı “bilmiyorum” yok (scripted ad cümlesi) |
| `oturup` vs otur | A3 `sit/unresolved` | A3 diyalog; `classify_scene_action` `oturup` ≠ sit, `oturuyorum` = sit; G1 diyalog değil | G1 anlatımı generic lore; oturmayı anlatmıyor |
| Gizli isim / yanlış konuşmacı / sahte transfer / uydurma eylem | D1/D2 K4; D3–D5 aynı oturumda `REPEATED_NARRATION` altında gizlenebiliyordu | Ayrı oturum: D1 `INVENTED_PLAYER_ACTION`, D2/D5 `UNVERIFIED_NARRATED_TRANSFER`, D3 `HIDDEN_NPC_IDENTITY_DISCLOSURE`, D4 `WRONG_NPC_SPEAKER_ATTRIBUTION` | D1–D5 yedek belirsizlik kalıbı yer önerisini cevaplamaz. D6 kimlik söyler, “vermiştim” yok |

Korunan alan değişmemesi (15+ adım) ek kanıttır; gizli sızıntı / yanlış konuşmacı / sahte işlem ayrı kodlarla gösterildi.

B1 “Yakınlarda bildiğim belirli bir han yok” haklı NPC bilgisizliğidir (han yok). B2 sistem kesmesidir (konu uyumsuz yönetici kalıbı). İkisini eşitleme.

## Açık maddeler (kapatılmadı)

- B2 tek bilinmeyen lore sorusu sistem kalıbında.
- G1 birleşik tur anlatımı generic.
- A2 bakınma sonrası ikinci muhafız referansı netleştirme üretebilir.
- Yeni hazır “bilmiyorum” kalıbı veya bu örneklere özel istisna eklenmedi.

## Sonraki canlı test — yalnız plan

Bu görevde sunucu açılmadı, canlı ortam değişmedi, canlı test başlamadı.

Aday: bu dalın son HEAD SHA’sı. Kişisel Garrick/önizleme kaydı kullanılmaz; yeni izole test kampanyası.

Önkoşullar:

- Ollama `http://127.0.0.1:11434/api/tags` içinde `qwen3:8b`; `ollama run` yok.
- Backend `python -m uvicorn api.main:app` cwd `ai-dnd`, `:8008`; `/api/game/health` + süreç kaynak SHA’sı adayla aynı.
- UI `artifacts/ai-dnd-experience` ayrı kimlik; backend ile tek commit varsayılmasın.
- Çağrı/gecikme: mevcut motor bütçesi; onarım+sınıflandırma dahil aşılmasın. Tur başına çağrı, `fallback_reason`, gecikme kaydı.
- Tanı: hassas bilgi, token, cookie, ham env yok. Yalnız izole kampanya metinleri.

20 dakika, ilk örneklerden **farklı** ifadeler:

1. Muhafız selamı + yerel görev sorusu (arabalar dışında).
2. Tercih/sohbet sorusu (H4–H6 kopyası değil).
3. Ad + bilinmeyen uzak olgu (B3 kopyası değil); iddianın dünya gerçeği olmaması.
4. Han tarifi (`oturup` sıfatı) sonra ayrı turda gerçek oturma.
5. Çevre inceleme; ilgisiz lore reddi olmamalı.
6. Kısa yolculuk / yer değiştirme; eski konuşmanın sızmaması.
7. Kayıt-devam; odak ve atıf.

Durdur: yetkisiz eşya/altın, gizli isim, yanlış konuşmacı, sahte işlem anlatımı. Canlı “iyi cevap” scripted tanı yerine geçmez.

## Dosya yolları

- Bu rapor: `ai-dnd/docs/evidence/npc-dialogue-stage-a/20261021/README.md`
- Tanı JSON: aynı klasörde `test_*.json`
- `run1.log` (Aşama A), `run2-after-fixes.log` / `run3.log` / `run4.log` (ara)
- `neighbor.log` (11/11)
- `door-isolated.log` (tek kapı testi, bu kaynakta `completed`)
- `delivery-diagnostic.log` (8/8 son koşu)
- `safety-neighbors.log` (29/29)
