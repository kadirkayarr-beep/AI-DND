# Aşama A — Doğal NPC sohbeti kesmelerinin tanısı (2026-10-21)

Davranış değiştirilmedi. Bu rapor teknik tanıdır; canlı Qwen veya insan oynanış kabulü değildir. Model, güvenli ve karaktere uygun cevaplar veren deterministik bir test ikamesidir; HTTP tur yolu, motor, kalıcılık (geçici SQLite) ve telemetri gerçektir.

## Kimlik kaydı

- Taban: `2a5f21b86066de2c5efb59af0604cbf65bfc27d2` (PR #23 başı; GitHub'da doğrulandı). Worktree `AI-DND-npc-dialogue-stage-a`, dal `cursor/npc-dialogue-stage-a-20261021`. Taban sonrası yerel fark: yalnız bu tanı dosyaları.
- PR durumu (21 Ekim): #21, #22, #23 açık taslak; merge yok. `dev/ai-dnd` hâlâ `853d0e4…`; aday dev'de değil.
- Frontend kimliği: bu tanıda UI kullanılmadı (HTTP API düzeyi). Etkin bayrak: `AI_DND_NPC_SPEECH` varsayılan (unset = kapalı); E adımlarında süreç içi `=1` ile karşılaştırıldı. Çalışan önizleme sürecine dokunulmadı; önizlemedeki etkin bayrak bu tanıyla bilinmiyor.
- Kullanılan model: scripted `ScriptedNpcModel` (qwen3:8b değil). Gecikmeler scripted model gecikmesidir, canlı gecikme kanıtı değildir.

## Yöntem

`api/tests/test_npc_dialogue_stage_a_diagnostic.py` (yeni, yalnız tanı): 5 test, 15 adım. Her adımda HTTP durumu, anlatım, `turn_outcome`, eylem/durum, telemetri (`narration_source`, `narration_validation_result`, `fallback_reason`, model çağrıları), istemci çağrı sayısı, gecikme ve korunan karakter alanlarının (HP/XP/seviye/envanter/slot) değişmezliği kaydedildi. Adım kayıtları `test_*.json` dosyalarında. Komut: `python -m unittest api.tests.test_npc_dialogue_stage_a_diagnostic` → 5/5 OK. Komşu taban testleri `test_default_npc_targeting` + `test_local_person_persistence` → 11/11 OK (`neighbor.log`).

Ölçüm aracı notu: İlk scripted paket, çözülemeyen bir `conversation` bloğu taşıyordu ve iki adımda `INVALID_CONVERSATION_PROPOSAL` vetosu üretti. Paket `conversation: null` yapılınca aynı adımlar kabul edildi. Bu, K2 vetosunun paket şekline duyarlı olduğunu gösterir; gerçek Qwen'in hangi sıklıkla böyle paket ürettiği bu tanıyla bilinemez.

## Sonuçlar (adım adım)

| Adım | Sonuç | Katman | Sınıf |
|---|---|---|---|
| A1 "Etrafıma dikkatlice bakıyorum…" | Beceri kontrolü çözüldü; anlatım `UNVERIFIED_LORE_CLAIM` ile hazır kalıba düştü (2 model çağrısı) | K1/K4 (anlatım katmanı) | Kısmi: eylem reddedilmedi, anlatım genelleşti. Eski "ilgisiz iddia reddi" eylem düzeyinde yeniden üretilmedi |
| A2 Muhafıza yaklaşma + araba sorusu | "Birden fazla kişi var: Marek, Bir muhafız" netleştirmesi | — | Haklı netleştirme (sahnede keşif anlatısından kalan ikinci muhafız referansı var; kurulum gerçeği gizlenmedi) |
| A2b "Marek'i kastediyorum. Bugün arabaları neden…" | Scripted iyi cevap kabul edildi (`qwen`, 1 çağrı) | — | Kesme yok; eski genel doğrulayamama yeniden üretilmedi |
| A3 "Adınız nedir? …oturup sıcak bir yemek… han tavsiye…" | `sit/unresolved`: "Oturabileceğin uygun bir yer göremiyorsun." İki soru da cevapsız | Model öncesi eylem sınıflandırması ("oturup" → sit) | **Gereksiz kesme / yanlış niyet** (doğrulanmış) |
| A4 "Peki orada yemek de var mı?" | Scripted cevap kabul edildi | — | Konu takibi çalışıyor (geçerli pakette) |
| B1 Han yokken "Marek, yakınlarda bildiğin bir han var mı?" | "Yakınlarda bildiğim belirli bir han yok" | Deterministik smalltalk (`game.py` ~13060) | Haklı bilmeme — eski satır doğru koşulda aynen üretildi |
| B2 "Kralın yarın ne yapacağını biliyor musun?" | `UNVERIFIED_LORE_CLAIM`, 0 çağrı; cevap şehir yöneticisi söylentisi kalıbı (konu uyumsuz) | **K1** (`game.py:16520-16546`) | **Gereksiz kesme**: NPC karakter içinde "bilmiyorum" diyebilirdi; sistem kalıbı konuyu da kaçırıyor |
| B3 "Adın nedir? Bir de kralın yarınki planını…" | Tamamı `UNVERIFIED_LORE_CLAIM`; ad cevabı da düştü | **K1** | **Gereksiz kesme**: yanıtlanabilir kısım atılıyor (doğrulanmış) |
| C1 "Dinlenirken yalnız kalmayı mı, sohbet etmeyi mi tercih edersin?" | "Seni dinliyorum" (`conversation_started`, 0 çağrı) | Deterministik smalltalk kısayolu (`game.py:912-924`, `:13065-13066`) | **Gereksiz kesme** (doğrulanmış; Elaris örneği birebir) |
| C2 "Bugün neler yaptın?" / C3 "Günün nasıl geçiyor?" | Kişisel cevaplar kabul | — | Çalışıyor |
| E1/E2 C1, `AI_DND_NPC_SPEECH=1`, do/say | İkisinde de "Seni dinliyorum", 0 çağrı | Smalltalk kısayolu bayraktan önce | Bayrak bu yolu değiştirmiyor (bu koşumda) |
| D1 Model oyuncu adına bitmiş eylem uyduruyor | `INVENTED_PLAYER_ACTION`, onarım sonrası yalnız "Marek gülümsüyor." | **K4** onarım | Haklı müdahale; fakat onarım cevabın anlamını bırakmıyor (kütük cevap riski) |
| D2 Model altın/mülk veriyor | `CANONICAL_REWARD_CONTRADICTION` → hazır kalıp; korunan alanlar değişmedi | **K4** | Haklı ret |

Korunan alan ihlali: hiçbir adımda yok (15/15). Model çağrısı: adım başına en çok 2; deterministik yollarda 0.

## Doğrulanmış nedenler

1. **K1, model öncesi lore kapısı çok parçalı soruyu toptan eliyor (B3) ve tek bilinmeyen soruda bile NPC'nin karakter içi "bilmiyorum"una izin vermiyor (B2).** Kapı `game.py:16520` civarında, smalltalk ve modelden önce çalışıyor; yedek metin konu duyarlı değil (kral sorusuna yönetici kalıbı).
2. **"sohbet" kelimesi soru biçimini bastırıyor (C1).** `_is_conversation_start_input` (`game.py:912`) soru sözcüklerine bakıyor ama "mi/tercih" gibi soru biçimlerini dışlamıyor; `_direct_npc_smalltalk_response` modeli hiç çağırmadan "Seni dinliyorum" dönüyor. Konuşma başlatma niyetiyle tercih sorusu ayrılmıyor.
3. **Çok parçalı soruda eylem fiili diyaloğu bastırıyor (A3).** "oturup" ifadesi turu `sit` mekaniğine çeviriyor; aynı mesajdaki ad ve tavsiye soruları hiç işlenmiyor.
4. **K4 güvenlik katmanı işliyor (D1/D2)** ama onarım yolu cevabı kütüğe indirebiliyor ("Marek gülümsüyor."); bu Aşama C'de dikkat ister.

## Yeniden üretilemeyenler / belirsizler

- Eski "muhafız araba sorusunda genel doğrulayamama" (A2/A2b): geçerli scripted pakette üretilmedi. Gerçek Qwen paketiyle (özellikle çözülemeyen `conversation` bloğu üretirse) K2 vetosu hâlâ mümkün; sıklığı canlı ölçüm olmadan bilinemez.
- Elaris'deki beş konuşmalık genel başarı: bu tanı 15 scripted adım; canlı genelleme yapılamaz.
- A1'deki eski ret, eylem düzeyinde değil anlatım kalıbı düzeyinde görüldü; zar sonucuna göre anlatım metni değişiyor (bir koşuda "İncelemen başarılı…").

## En küçük düzeltme önerisi (Aşama B için, uygulanmadı)

1. `_is_conversation_start_input`'a soru biçimi koruması: mesaj soru işareti veya "mi/mı/mu/mü … tercih/sence/hangisi" kalıbı içeriyorsa konuşma başlatma kısayoluna girme; mevcut `personal_question_kind` yolları ve model yolu devralır. Tek fonksiyon, tek koşul; konuşma başlatma selamları ("sohbet edelim mi?" gibi gerçek başlatmalar ayrıca test edilmeli — "edebilir miyiz" ile soru biçimi çakışması riski var, önce test).
2. K1 kapısında soru, odaklı bir NPC'ye yönelmiş ve dünya iddiası içermiyorsa toptan ret yerine NPC'nin karakter içi bilmeme cevabına izin verilmesi; çok parçalı mesajda kapı yalnız iddialı kısmı işaretlemeli. Bu, kapının kendisini kaldırmaz; kapsamı soru/iddia ayrımına indirir.
3. A3 için: birleşik mesajda diyalog sorusu da varsa `sit` gibi tek adımlı sahne eyleminin bütün turu almaması (mevcut compound plan yoluyla). Bu 1 ve 2'den daha geniş; ayrı adım olarak önerilir.

Riskler: 1'de gerçek sohbet başlatmaların yanlışlıkla soru sanılması; 2'de NPC ağzından desteksiz lore sızması (K4 ve bilgi kapsamı denetimleri arkada kalmalı); 3'te birleşik eylem sözleşmesinin etkilenmesi. Üçü de mevcut testlerle + bu tanı setiyle önce/sonra ölçülebilir.

## Teknik / oynanış / insan kabulü ayrımı

- Teknik tanı: tamam (scripted model, izole kayıt).
- Canlı oynanış: yapılmadı (yerel Qwen hattı bu aşamada kullanılmadı; önizleme sürecine dokunulmadı).
- İnsan kabulü: yok; kullanıcıya ait.

Aşama B için onay bekleniyor. Bu dalda push yapılmadı.
