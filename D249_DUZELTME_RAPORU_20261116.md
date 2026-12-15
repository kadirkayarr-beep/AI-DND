# D-249/D-250 düzeltme raporu (2026-11-16)

Dal: `task/d249-duzeltme-20261116`, worktree `C:\Users\Kadir\Desktop\AI-DND-k2-d249-duzeltme`. Push, merge, dal silme yapılmadı. Tarayıcı testi koşulmadı. Oynayış yapılmadı: "oynayış bekliyor".

Dosya adları `ai-dnd/` altındadır. Test kodları yerine kısa adlar yazdım.

## Sorun sorun

| Kod | Ne değişti | Dosya | Test | Doğrulandı mı |
|---|---|---|---|---|
| X1 söylenti iddiası kayboluyordu | Var olan bir yer hakkındaki iddia artık saklanıyor. Mekanik kelime süzgeci tam kelimeyle çalışıyor ("altında" artık atılmıyor). Süzgeç yalnız söylenti iddiasında gevşedi; modelin önerdiği yer tanımları eski sıkı süzgeçte kaldı. | `heard_rumours.py`, `game.py` (clean_location_description) | `test_heard_rumours`, `test_heard_rumours_turn` | Evet, hedefli testler yeşil. |
| X2 ikinci konuşan saklanmıyordu | Söylentiyi ikinci söyleyen kişi de `speakers` listesine giriyor. Geri Al listeyi geri alıyor. | `heard_rumours.py`, `town_rumours.py` | `test_heard_rumours_turn` | Evet. Geri Al'ın tam kopya döndürdüğünü kodda okudum, ayrı test yok (P5). |
| F1 çıplak "bilmiyorum" | Güvenlik kontrolü konuşmayı reddedince kişinin kendi ipucu geliyor, ama yalnız satır bir şey sorduysa. Selamlama kendi cevabını koruyor. | `game.py` | `test_npc_never_bare_unknown`, `test_f04_greeting_agency_quality` | Evet. |
| F2 satıcı kendi söylentisini inkâr ediyordu | Kanıtsız bilgi sorusu kişinin kendi konuşmasına gidiyor. Model cevabı kullanılamazsa kişi kendi söylentisini Python yedeğiyle söylüyor (`own_line`). | `interaction_adventure.py`, `game.py`, `heard_rumours.py` | `test_heard_rumours_turn` (biri gerçek HTTP turu) | Evet. Model çağrısı sınırı (2) testle sabit. |
| F3 varış çok uzun | Varışın toplamı ilk ziyarette en çok 6, dönüşte 4 cümle. İş haberi satırı artık kesilmiyor (kayıt sorunu, düzeltildi). | `arrival_narration.py`, `local_places.py`, `grounded_action.py` | `test_arrival_narration`, `test_arrival_wiring` | Evet. |
| E11 tek cümlelik dönüş | Dönüş 2 cümleden kısaysa ya da yeri anmıyorsa Python "geri döndün" satırı ekleniyor. | `arrival_narration.py` | `test_arrival_narration` | Evet. Satır gövdeden sonra geliyor, planda "önce" yazıyordu (küçük sapma). |
| F4 dükkân satırı | Dükkân sorusu yalnız kimse muhatap alınmadıysa ya da muhatap dükkânın sahibiyse cevaplanıyor. İki kez basılma giderildi. "Çavuş" gibi tek rol kelimesiyle seslenme tanınıyor. | `game.py`, `local_dialogue.py` | `test_dilim3d_small`, `test_npc_compound_dialogue_regression` | Evet. |
| E9 ad söylendi, soru düşüyordu | "Adım X; ..." satırı konuşmaya gidiyor, ad hatırlanıyor. Konuşma kapalıyken yalnız Python'un cevaplayamayacağı soru konuşmaya gider. | `game.py`, `interaction_adventure.py` | `test_stage10a_gameplay_repairs`, `test_f04_creation_authority` | Evet. |
| E4/E6 yol sonu | Dışarıda yol biterse satır "yol burada bitiyor" deyip bilinen yerleşimi söylüyor. Yeni kasaba yok (Phandalin A). | `grounded_action.py`, `game.py` | `test_road_lines` | Evet. Yeni kasaba olmadığı için asıl sorun açık. |
| E5 "takip" yürüyüşü | Ön okumanın `go_to` kararı doğrulamadan geçemezse başarısız yolculuk satırı veriyor, takip zincirine düşmüyor. | `game.py`, `front_proposal.py` | `test_road_lines` | Kısmen. Ön okuma listede olmayan yeri "attempt" işaretlerse yine takibe düşebilir; doğrulamadım. |
| E7 "Dışarı, Neverwinter..." | "Dışarı" yalnız bir iç mekândan gelince söyleniyor. Dışarıdan: "Kent kapısından geçip yeniden ... sokaklarına giriyorsun." | `grounded_action.py` | `test_arrival_wiring`, `test_road_lines` | Evet. |
| X3 başlangıç kasabası metni yok | Kasabanın portresi/açıklaması yoksa motor verisinden Python satırı (ad ve tür). Kayda yazılmıyor. | `town_knowledge.py` | `test_town_knowledge`, `test_start_local_debug` | Evet. |
| Hata ayıklama izi | LocalPlay `AI_DND_SPEECH_DEBUG` ayarlıyor: `%LOCALAPPDATA%\AI-DND\speech-debug.jsonl`. | `start_local.ps1` | statik test | Kısmen. Betiği çalıştırmadım; gerçek koşuda iz dosyası oluşur mu doğrulamadım. |
| E1 ulak | Bu dilimde yapılmadı. Borç D-308. | - | - | Hayır. |
| F5 yer Geri Al | Kod incelemesinde sorun görünmedi. Oynayışta bakılacak. | - | - | Doğrulanmadı. |

## Doğrulama

- Görev başına hedefli koşular yeşil (222 ile 803 test).
- Birleşik koşu: 1057 testte 1 kırık; test t4 davranışına uyduruldu.
- Tam paket (düzeltmeden önce): 10594 test, 17 kırık. 8 bilinen (D-304 x7, D-294 x1). 9 yeni kırık; 9'u da düzeltildi.
- Düzeltme sonrası son koşu: 38 modül, 1084 test, hepsi geçti.
- Tam paket düzeltmeden sonra yeniden koşulmadı. Tarayıcı paketi hiç koşulmadı (D-078 bilinen).

## Opus bütün dal incelemesi

Dört önemli bulgunun üçü kodda düzeldi: iş haberi kesilmesi, F2 yolu, süzgeç kapsamı. Dördüncüsü onay listesi, defterde yazıldı.

## Açık kalanlar

- Yeni kasaba yok: yol sonunda gidecek ikinci yer bulunmuyor (Phandalin A).
- E1 ulak (D-308), E5 kısmi.
- "Çavuş, ... kim var?" satırı hâlâ sahne listesine düşüyor.
- P2: borç defteri satırı yazılmadı. P3-P6: küçük, defterde.
- Eski ölü kod `game._with_job_news` silinmedi.
- Onay listesi (gevşetme olabilir), Kadir'in onayı gerekir:
  1. `test_first_visit_keeps_six_sentences_return_keeps_four` yeniden yazıldı.
  2. Kervan durağı testi "Dışarı," yerine "Kent kapısından geçip" bekliyor.
  3. Söylenti iddiasında tam kelime süzgeci.
  4. `test_story_links` sıralamasına "town" eklendi.
  5. `test_mechanical_words_match_whole_words_only` tam kelime parametresiyle.

## Tekrar oynarken dene

1. Bir kişiden söylenti duy, sonra aynı kişiye "ne biliyorsun?" de. Söylentiyi inkâr etmemeli.
2. Başka bir kişiye aynı söylentiyi sor. İkisi de bilmeli.
3. Çıplak "bilmiyorum" gelen bir kişiye kişisel soru sor. Ipucu ya da iş satırı gelmeli.
4. Bir yere ilk gir. Anlatım en çok 6 cümle olmalı.
5. Aynı yere dön. En çok 4 cümle olmalı, yer adı geçmeli, iş haberi kaybolmamalı.
6. "Burada dükkân var mı?" diye dükkâncıya sor, sonra kimseye değil.
7. "Çavuş, çizelgeyi neden bozdular?" de. "Çavuş" tanınmalı.
8. "Adım X, sen kimsin?" de. Hem ad hem soru cevaplanmalı.
9. Yolu sonuna kadar yürü. Satır yol bittiğini ve geri dönülecek yeri söylemeli.
10. Oyundan sonra `%LOCALAPPDATA%\AI-DND\speech-debug.jsonl` dosyasına bak.
