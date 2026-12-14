# Defter dilimi: Kadir'in onay listesi

Bu dilimde yeniden yazılan testler ve kendi kararımla yaptığım değişiklikler. "Gevşetme olabilir" yazan yerde eski test bugünkünden daha sıkıydı ya da başka bir şeyi denetliyordu. Hiçbiri gizlice yapılmadı; istemediğini söyle, geri alınır.

## A. Ekranda göreceğin, senin sözünle yazılmamış kararlar

1. **Eski satırları okurken** yeni cevap gelirse sayfa seni sona atmaz; olduğun yerde kalırsın. Sondaysan sayfa takip eder.
2. **Başka yer imine gidip dönünce** hikâye bıraktığın yerde durur.
3. **Masaüstünde yazı alanının altındaki "Enter ile gönder" ipucu** kalktı. Bunun yazılı bir kararı yoktu. İstersen geri gelir.
4. **Gece temasında** sayfanın alt köşeleri biraz açıldı (gölge 0,18'den 0,06'ya). Nedeni: köşelerde yazı hedef okunurluğun altındaydı (5,7; hedef 7). Şimdi 7,05.
5. **Satır aralığı ayarı** kalktı; yazı boyu, yazı tipi ve kontrast duruyor.
6. **Süren iş sayısı** üst çubuktan kalktı, Günlük'te duruyor.
7. **Kabul düğmesi** Karakter sayfasında; Günlük'te oraya götüren düğme var.
8. **Dinlenme düğmeleri** yalnız Karakter sayfasında (K26), yanında Can zarı harcama.
9. **Çatışma sayfasına** giden kısayol düğmesi kalktı; artık Dünya, sonra Çatışma (iki tık).
10. **Yere ve saate göre renk, ışık ve toz efekti** defterin arkasında kaldığı için oyunda görünmüyor; yalnız hava durumu perdesi görünüyor. Kod okunarak bulundu, ekranda ayrıca denetlenmedi.
11. **Yazı alanı** artık kapatılamıyor; hep sayfada duruyor.

## B. "Gevşetme olabilir" işaretli testler

| Test | Ne değişti | Neden |
|---|---|---|
| appearance-provider | Tema seçimi Okuma panelinden kalktı; çekmecenin odak testleri silindi | Çekmece yok, tema Ayarlar'da; odak dönüşünü tarayıcı testi denetliyor |
| dilim0-ui | Çekmece ve "Süren görevler" yazısı aranmıyor; seviye başka testte | Öğeler taşındı |
| quest-log-counter | Sayı üst çubuk yerine Günlük'te aranıyor | Taşındı |
| play-viewport | Escape artık çekmecenin değil, yazı alanının | Çekmece yok |
| reading-preferences | Dosya silindi | Satır aralığı ayarı yok; yazı boyu kitap-ayar testinde |
| combat-panel, quest-journal-trails | Kabul düğmesi Günlük'te aranmıyor, yerine tek geçiş düğmesi | Kabul Karakter sayfasında, gerçek istekle sınanıyor |
| character-identity-panel | 9rem yükseklik sınırı aranmıyor | Sayfanın kendisi kayıyor |
| kitap-karakter K26 | Dinlenme düğmesi testi gönderilen eylemi arıyor | Aynı sözcük artık başka dosyada da geçiyor |
| d154-hit-dice-ui | Ekranın "pencere açık mı" tahmini silindi | Kararı motor veriyor, aynı durumlar motor testinde |
| test_contract_parity | İsteğe bağlı alan listesine `hit_dice` eklendi | Yeni alan, kendi şeması ayrıca sabit |
| serialize_skill_check_result (kod) | Zarın toplamı, atıldığı andaki kayıtlı bonusla denetleniyor; karakterin tur sonundaki hâliyle değil. Kaydı olmayan zar eski sıkı kuralda | Tükenmişlik ya da seviye değişince doğru zar hata veriyordu (D-684) |
| test_roll_visibility (düz kontrol) | Tek test ikiye ayrıldı: kaydı olan zar kaydıyla, olmayan karakterle denetleniyor | Yukarıdaki değişiklik |
| test_spell_presentation, test_roadmap_c19_quickened_http | Cevapta bir alan daha bekleniyor: en yüksek büyü yuvası sayısı (`slot_maximums`) | Yeni alan ekranda gösteriliyor |
| test_roadmap_c10_weapon_proficiency_http, test_roadmap_c10_berserker_http | `economy_steps` içindeki hasar zarları artık düz sayı listesi; zarın kaynağı cevapta yazmıyor, motorun kendi kaydından okunuyor | Cevap biçimi değişti, ekran yeni biçimi okuyor |
| play-screen-ui-regression (kontrast) | Kitap sayfasının kendi ışığı ve kâğıt dokusu hesaba katılmıyor; yerine gerçek ekran pikseliyle ölçen yeni denetim var | Eski ölçüm sayfanın orta gölgesini yazının altında sanıyordu |
| play-screen-ui-regression (bekleyen tur) | Okuma yeri, "az hareket" ayarı değiştikten sonra ölçülüyor | Ayar açılınca satırlar uzuyor, yer 233 piksel kayıyor |
| play-screen-ui-regression (çatışma, resimler) | Çatışma ekranı taranırken tema Ayarlar penceresinden değil doğrudan veriliyor; resimler yalnız istenince çekiliyor | Pencere zaten düz oyun ekranında taranıyor; test 300 saniyelik sınıra sığmalı |
| roadmap-c10-composer-layout | Hikâyenin en az yüksekliği uzun telefonda 220 pikselden 120 piksele indi; "düğme alanının kendi kaydırması var" iddiası değişti | Düzen tek akışlı sayfa oldu |
| roadmap-c10-primal-ui | "Yazı alanını kapatmak İlkel Bilgi onayını geri alır" iddiası kalktı | Kapatma düğmesi yok |
| appearance-panel-style | Dosya silindi (vurgu rengi, sıkışık ızgara ve dolu seçim) | Konusu olan eski panel silindi |

## C. Davranışı aynı kalan yeniden yazımlar

Dosya yolu ya da öğe yeri değiştiği için yeniden yazılan, iddiası aynı ya da daha sıkı olan testler: spellcasting-panel, rest-controls, reading-theme-s3, scene-atmosphere, g221-ui-small, g222-shadcn-cleanup, roadmap-c06-barbarian4, roadmap-c10-rage, roadmap-c19-font, roadmap-r02, roadmap-r03, conditional-renderers, turn-reconciliation, story-scroll-follow, ambient-event-actions, kitap-oyun-ekrani, action-suggestions, campaign-presentation, character-identity-suggestion, courtyard-help, death-tally, economic-recovery, menu-logo-music, min-text-size, no-legacy-ui, owner-play1-ui, roadmap-r02-species-recovery, standard-wiring, test_roll_visibility, test_quest_reward_units (yalnız yeni test), test_species_trait_action_characterization ("Hit Point Dice" yerine "can zarı"), engine_split_locks/surface.json, main_openapi_golden.json.
