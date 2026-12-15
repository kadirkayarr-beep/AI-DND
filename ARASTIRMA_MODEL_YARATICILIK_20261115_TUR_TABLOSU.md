# Arastirma A - tur tablosu (2026-11-15 oynayis)

Kaynak: turlar.jsonl (seq=committed), route-log (zamandan eslesti +-3sn), route-log.usage (model cagri sayisi), local-play.sqlite3 campaign_history_sources (narration_source).
KOLON: gecmis-seq = Kadir ve defterin kullandigi seq (D-225 seq 39 gibi). seq(rev) = turlar.jsonl committed (geri al yuzunden kayar).
Not: seq(rev)=turlar.jsonl committed; geri al (undo) sonrasi gecmis-seq ile kayar, eslemeyi saat ile yaptim.
Yazan: qwen=model yazdi; det_fallback=motor yedek satiri (model yazisi reddedildi/yok); det_system=Python sabit satiri; '-'=kaynak kaydi yok (yazani KAYITTAN dogrulayamadim; front turlarinda 2 cagri = okuma + model anlatisi ipucu, kesin degil).
model-usage.jsonl'de saat yok (yalniz gun), tura eslemedim; cagri sayisi route-log.usage'dandir.

| kamp | seq(rev) | gecmis-seq | saat | oyuncu satiri | route | modele ulasti (on-okuma) | owner | status | model cagri (basarili; basarisiz sayisi sonda) | yazan | anlati ilk 60 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| zack | 1 | 1 | 18:12:06 | Etrafımı gözlemliyorum. | front:look | True | explore | observed | 2 (haikux2) | qwen | Gözlerini sokağa çevirip Neverwinter'ın kalabalığını süzüyor |
| zack | 2 | 2 | 18:12:41 | Ufak tefek biri ile konuşmak istiyorum. | skipped:typed | False | dialogue | experimental_attributed_speech | 1 (haikux1) | qwen | Ufak tefek biri, “Benimle mi? Pekâlâ, dinliyorum.” |
| zack | 3 | 3 | 18:23:47 | Selamlar ismin nedir? Ufak tefek biri. | skipped:typed | False | query | experimental_attributed_speech | 1 (haikux1) | qwen | Elvarunen Ufak tefek adam sokak başında biraz soluklanırken  |
| zack | 4 | 4 | 18:24:12 | Bu nasıl şehir bana anlatır mısın? Buralarda yeniyim. | skipped:typed | False | dialogue | experimental_attributed_speech | 0 +1 BASARISIZ | deterministic_fallback | Elvarunen dudak büküyor. “Benim işim değil, bilmiyorum.” |
| zack | 5 | 5 | 18:24:24 | Çevrede bir bar var mı? | skipped:typed | False | dialogue | experimental_attributed_speech | 1 (haikux1) | qwen | Elvarunen omuz silkip sokağın başına bakıyor. “Bar mı? Pazar |
| zack | 6 | 6 | 18:24:39 | Şehirde hiç ilginç bir şeyler duydun mu? | skipped:typed | False | dialogue | experimental_attributed_speech | 1 (haikux1) | qwen | Elvarunen omuz silker, sokağın başına bir göz atar. “Duydum  |
| zack | 7 | 7 | 18:25:09 | puzrek arşivi nerededir biliyor musun? | skipped:typed | False | dialogue | experimental_attributed_speech | 1 (haikux1) | qwen | Elvarunen bir an düşünüp başıyla yolun ilerisini gösterir. “ |
| zack | 8 | 8 | 18:25:32 | Teşekkür ederim, sağlıcakla kal. | skipped:typed | False | dialogue | experimental_attributed_speech | 1 (haikux1) | qwen | Elvarunen başını hafifçe sallayıp sokağın kalabalığına doğru |
| zack | 9 | 9 | 18:25:41 | Konuşmayı bitiriyorum. | owner_first | False | dialogue | conversation_ended | 0 | - | Elvarunen ile konuşmayı bitiriyorsun. |
| zack | 10 | 10 | 18:26:04 | Puzrek Arşivine gidiyorum | front:go_to | True | grounded_action | completed | 2 (haikux2) | - | Pencerelerden süzülen ışık tozu görünür kılıyor, raflar tava |
| zack | 11 | 11 | 18:26:15 | Bir arşivci ile konuşmak istiyorum. | skipped:typed | False | dialogue | experimental_attributed_speech | 1 (haikux1) | qwen | Bir arşivci Tozlu rafların arasından başını kaldırıp deftere |
| zack | 12 | 12 | 18:26:50 | Merhabalar sanırım bir mektup için Birini arıyor musunuz? | skipped:typed | False | dialogue | experimental_attributed_speech | 0 +1 BASARISIZ | deterministic_fallback | Bir arşivci sana şöyle bir bakıyor. “Duymadım, bilmiyorum.”  |
| zack | 13 | 13 | 18:27:13 | Ücret çok azmış, 20 bakıra yaparım. | skipped:typed | False | dialogue | experimental_attributed_speech | 1 (haikux1) | qwen | Bir arşivci dosyasından başını kaldırıp kaşlarını çatar, par |
| zack | 14 | 14 | 18:27:44 | Ücreti arttırmak için pazarlık yapıyorum. | fallback:failed | False | skill_check | experimental_attributed_speech | 1 (haikux1) +1 BASARISIZ | qwen | Bir arşivci deftere bakmayı sürdürüyor, başını hafifçe kaldı |
| zack | 16 | 15 | 18:34:37 | Pazarlıktan vazgeçiyorum. 14 bakıra kabul, mühürlü mektubu bana verir  | front:offer_answer | True | dialogue | experimental_attributed_speech | 2 (haikux2) | qwen | Bir arşivci Tozlu raflar arasından ağır bir zarf çıkarıp tez |
| zack | 17 | 16 | 18:35:09 | Mektubu Ruvçina’ya teslim etme görevini kabul ediyorum. Tezgâhtaki müh | front:offer_answer | True | dialogue | experimental_attributed_speech | 2 (haikux2) | qwen | Bir arşivci: “Tamam, al o zaman.” Mektup artık sende; bir ar |
| zack | 18 | 17 | 18:35:47 | Arşivciyle vedalaşıp Fezlok Karakolu’na gidiyorum. | front:go_to | True | grounded_action | completed | 2 (haikux2) | - | Dışarı, Neverwinter sokaklarına çıkıyorsun. İçeride mızrakla |
| zack | 19 | 18 | 18:36:11 | Ruvçina’ya yaklaşıp Puzrek Arşivi’nden getirdiğim mühürlü mektubu tesl | front:hand_over | True | item_transfer | completed | 1 (haikux1) | - | Mektup artık Ruvçina elinde. Bedeli anlaşıldığı gibi sayılıp |
| zack | 20 | 19 | 18:36:39 | ↶ Son turu geri al | (kayıt yok) |  | None | None |  | deterministic_system | Son tur geri alındı: “Ruvçina’ya yaklaşıp Puzrek Arşivi’nden |
| zack | 21 | 20 | 18:37:22 | Ruvçina’nın cebinden para kesesini fark ettirmeden çalmaya çalışıyorum | front:attempt | True | theft | caught | 1 (haikux1) | - | Ruvçina bileğini yakalıyor. “Elini çek! Bir daha görürsem bu |
| zack | 22 | 21 | 18:37:43 | Ruvçina’ya “Sana haber getirdim, komutan seni hemen dışarı çağırıyor”  | front:speak_to | True | skill_check | experimental_attributed_speech | 2 (haikux2) | qwen | Ruvçina çizelgeden başını kaldırır, kaşlarını çatar ve mızra |
| zack | 23 | 22 | 18:38:07 | Ruvçina’nın bana bir şey iletilmedi sözünü ve yüz ifadesini dikkatle t | front:speak_to | True | skill_check | experimental_attributed_speech | 1 (haikux1) +1 BASARISIZ | deterministic_fallback | Ruvçina dudak büküyor. “Sen bilirsin.” |
| zack | 24 | 23 | 18:38:21 | Konuşmayı bitiriyorum. | owner_first | False | dialogue | conversation_ended | 0 | - | Ruvçina ile konuşmayı bitiriyorsun. |
| zack | 25 | 24 | 18:38:32 | Ruvçina’nın cebinden para kesesini gizlice çalmaya çalışıyorum. | front:attempt | True | theft | caught | 1 (haikux1) | - | Ruvçina elini tokatlıyor. “Hırsız mısın, deli mi? Defol!” |
| zack | 26 | 25 | 18:38:52 | Duvardaki ahşap askıdan bir kalkan çalıp pelerinimin altına saklamaya  | front:unclear | True | theft | caught | 1 (haikux1) | - | Ruvçina bir anda dönüp sana bakıyor. “Ne yaptığını sanıyorsu |
| zack | 27 | 26 | 18:39:26 | Ruvçina’ya soruyorum: Yakınlarda bulunan bir ceset ya da çatışma olmuş | front:speak_to | True | dialogue | experimental_attributed_speech | 2 (haikux2) | qwen | Ruvçina kaşlarını çatıp nöbet çizelgesine bakar, kalemi masa |
| zack | 28 | 27 | 18:39:44 | Karakoldan çıkıp şehrin dışına gidiyorum; yol kenarında ceset veya çat | fallback:failed | False | grounded_action | completed | 0 +1 BASARISIZ | - | Fezlok Karakolu içinden çıkıp Neverwinter sokaklarına dönüyo |
| zack | 29 | 28 | 18:47:21 | Şapkalı esnafın kesesi var mı diye inceliyorum. | front:bag | True | grounded_action | blocked | 1 (haikux1) | - | Yakınında incelenecek bir kapı yok. |
| zack | 30 | 29 | 18:47:38 | Fezlok Karakolu’na gidiyorum. | front:go_to | True | grounded_action | completed | 1 (haikux1) | - | Yeniden Fezlok Karakolu içindesin; her şey bıraktığın gibi.  |
| zack | 31 | 30 | 18:48:06 | Muhafızın kesesi var mı diye inceliyorum. | front:bag | True | theft | stolen | 1 (haikux1) | - | Parmakların sessizce işini görüyor: kesende 7 bakır daha var |
| zack | 32 | 31 | 18:49:15 | Muhafızın üstünü inceliyorum. | front:look | True | skill_check | resolved | 2 (haikux2) | qwen | Ruvçina'nın üstünü incelemeye çalışıyorsun; bakışların kemer |
| zack | 33 | 32 | 18:49:56 | Muhafızı korkutmaya çalışıyorum: Önümden çekil, yoksa başın belaya gir | front:speak_to | True | skill_check | experimental_attributed_speech | 2 (haikux2) | qwen | Ruvçina mızrağını askıdan alıp kapının önüne doğru bir adım  |
| zack | 34 | 33 | 18:50:26 | Selam. Bana yolu gösterir misiniz? | front:speak_to | True | dialogue | experimental_attributed_speech | 2 (haikux2) | qwen | Ruvçina mızrakların asılı olduğu askıya bakıp kaşlarını çata |
| zack | 35 | 34 | 18:50:43 | Kendi hançerimi pelerinimin içine gizleyip gözden saklamaya çalışıyoru | front:unclear | True | skill_check | resolved | 2 (haikux2) | qwen | El becerisi girişimin başarısız olur. Hançerini pelerinin kı |
| zack | 36 | 35 | 18:50:57 | Ruvçina’ya yardımın için sana 1 bakır bahşiş vereyim mi diye soruyorum | front:economic | True | narrative | clarification | 1 (haikux1) | - | Ne kadar vermek istediğini yazar mısın? |
| zack | 37 | 36 | 18:51:15 | Ruvçina’ya 1 bakır bahşiş veriyorum. | front:hand_over | True | item_transfer | completed | 1 (haikux1) | - | Mektup artık Ruvçina elinde. Bedeli anlaşıldığı gibi sayılıp |
| zack | 38 | 37 | 18:51:55 | ↶ Son turu geri al | (kayıt yok) |  | None | None |  | deterministic_system | Son tur geri alındı: “Ruvçina’ya 1 bakır bahşiş veriyorum.”  |
| zack | 40 | 38 | 18:52:43 | Aydınlık odanın tam ortasında, hiçbir eşyanın arkasına geçmeden Ruvçin | skipped:typed | False | skill_check | experimental_attributed_speech | 1 (haikux1) | deterministic_fallback | Saklanma girişimin başarısız olur; Ruvçina seni fark eder. R |
| zack | 41 | 39 | 18:53:10 | Hiçbir siper ya da gölge olmayan aydınlık boş alanda saklanmaya çalışı | front:attempt | True | skill_check | resolved | 2 (haikux2) | deterministic_fallback | Gizlenme girişimin tutmaz; gizli sayılmazsın. |
| zack | 42 | 40 | 18:53:32 | Muhafızın kesesini fark ettirmeden çalmaya çalışıyorum. | front:attempt | True | theft | empty | 1 (haikux1) | - | Yokluyorsun ama para eden bir şey bulamıyorsun. |
| zack | 43 | 41 | 18:53:58 | Silah askısındaki bir kalkanı gizlice çalmaya çalışıyorum. | front:attempt | True | theft | caught | 1 (haikux1) | - | Ruvçina bir anda dönüp sana bakıyor. “Ne yaptığını sanıyorsu |
| zack | 44 | 42 | 18:54:45 | Ruvçina’yı ikna etmeye çalışıyorum: Mektubu getirdim, lütfen beni dinl | front:speak_to | True | skill_check | experimental_attributed_speech | 2 (haikux2) | qwen | Ruvçina: “Mektup mu? Önce bakayım, sonra gelirim.” |
| zack | 45 | 43 | 18:55:18 | Muhafızı korkutmaya çalışıyorum. | front:attempt | True | skill_check | resolved | 2 (haikux2) | qwen | Sen: “Muhafızı korkutmaya çalışıyorum.”  Ruvçina'nın gözleri |
| zack | 47 | 44 | 19:27:20 | Silah askısındaki bir kalkanı gizlice çalmaya çalışıyorum. | front:attempt | True | theft | caught | 1 (haikux1) | - | Ruvçina elini tokatlıyor. “Hırsız mısın, deli mi? Defol!” |
| zack | 48 | 45 | 19:27:46 | Muhafız başka tarafa bakınca askıdaki kalkanı gizlice çalmaya çalışıyo | front:attempt | True | theft | empty | 1 (haikux1) | - | Yokluyorsun ama para eden bir şey bulamıyorsun. |
| zack | 49 | 46 | 19:30:28 | Silah askısındaki bir kalkanı gizlice çalmaya çalışıyorum. | front:attempt | True | theft | caught | 1 (haikux1) | - | Ruvçina bir anda dönüp sana bakıyor. “Ne yaptığını sanıyorsu |
| zack | 50 | 47 | 19:31:27 | Ruvçina, bahşiş kabul ediyor musun? | skipped:typed | False | dialogue | experimental_attributed_speech | 1 (haikux1) | qwen | Ruvçina nöbet çizelgesinden başını kaldırıp eldivenli elini  |
| zack | 51 | 48 | 19:32:16 | Teklif hazırla | (kayıt yok) |  | economic_prepare | refused |  | deterministic_system | Ruvçina az önce parayı geri çevirdi. |
| zack | 52 | 49 | 19:32:58 | Hiçbir siper ya da gölge olmayan aydınlık boş alanda saklanmaya çalışı | front:attempt | True | skill_check | resolved | 2 (haikux2) | deterministic_fallback | Gizlenme girişimin tutar. |
| zack | 53 | 50 | 19:33:19 | Silah askısındaki bir kalkanı gizlice çalmaya çalışıyorum. | front:speak_to | True | theft | caught | 1 (haikux1) | - | Ruvçina bir anda dönüp sana bakıyor. “Ne yaptığını sanıyorsu |
| zack | 54 | 51 | 19:33:56 | Ruvçina, birini kurtarmamız gereken bir görev var mı? Kurtarma işini ü | skipped:typed | False | dialogue | experimental_attributed_speech | 1 (haikux1) | qwen | Ruvçina yazı tahtasından başını kaldırıp mızrakların asılı o |
| zack | 55 | 52 | 19:34:44 | Zivanel’e iade eşyasını teslim etme görevini kabul ediyorum ve teslim  | fallback:failed | False | interaction | recorded | 0 +1 BASARISIZ | deterministic_system | Bir an durup bunu tartıyorsun; çevrede herkes işine devam ed |
| arven | 1 | 1 | 18:59:23 | spell_prepare | (kayıt yok) |  | None | None |  | deterministic_system | Hazırlanan büyüler: Cure Wounds, Guiding Bolt, Healing Word, |
| arven | 2 | 2 | 18:59:49 | Elimdeki kalkanın üzerine Işık (Light) büyüsü yapıyorum. | front:unclear | True | skill_check | resolved | 2 (haikux2) | qwen | Sen: “Elimdeki kalkanın üzerine Işık (Light) büyüsü yapıyoru |
| arven | 3 | 3 | 19:00:10 | Pomşuna Fırını’na gidiyorum. | front:go_to | True | grounded_action | completed | 2 (haikux2) | - | Kubbeli taş fırının ağzı kızıl kızıl parlıyor ve ortada Cuvn |
| arven | 4 | 4 | 19:00:32 | Cuvnim, bir derdin olduğunu duydum. Yardım edebilir miyim, ne yapmam g | front:speak_to | True | dialogue | experimental_attributed_speech | 1 (haikux1) +1 BASARISIZ | deterministic_fallback | Cuvnim başını kaldırmadan konuşuyor. “Bilmem. Başka bir şey  |
| arven | 5 | 5 | 19:00:57 | Yapabileceğim bir iş ya da görev var mı? Fırındaki derdi çözebilirim. | front:speak_to | True | dialogue | experimental_attributed_speech | 2 (haikux2) | qwen | Cuvnim hamuru bırakıp fırının kızıl ağzına bakar, eliyle önl |
| arven | 6 | 6 | 19:01:19 | Bir günlük bu işin ücreti kaç altın? | front:economic | True | narrative | clarification | 1 (haikux1) | - | Kime vermek istediğini tam anlayamadım; kişiyi seçer misin? |
| arven | 7 | 7 | 19:01:35 | Cuvnim, bu işi tamamladığımda bana ne ödeyeceksin? | skipped:typed | False | dialogue | experimental_attributed_speech | 1 (haikux1) | qwen | Cuvnim: “Ödeme mi? Bu dert için ücret konuşmadık, ona göre b |
| arven | 8 | 8 | 19:02:00 | Fırından çıkıp sokaktaki ilan panosunu okuyorum. | front:go_to | True | read_board | resolved | 1 (haikux1) | - | Panoya çivili kâğıtlarda şunlar yazıyor: Doğu Bıçağı Dükkânı |
| arven | 9 | 9 | 19:02:44 | Fırından dışarı çıkıyorum. | front:go_to | True | grounded_action | completed | 1 (haikux1) | - | Dışarı, Neverwinter sokaklarına çıkıyorsun. Yeniden Pomşuna  |
| arven | 10 | 10 | 19:03:08 | Dışarı çıkıyorum. | front:go_to | True | grounded_action | completed | 1 (haikux1) | - | Pomşuna Fırını içinden çıkıp Neverwinter sokaklarına dönüyor |
| arven | 11 | 11 | 19:03:27 | Şehir kapısından dışarı çıkıp orman yoluna gidiyorum. | front:go_to | True | grounded_action | completed | 2 (haikux2) | - | Surların dışında, yolun kıyısına açılan tozlu alana varıyors |
| arven | 12 | 12 | 19:03:54 | Kervancıya soruyorum: Koruma ya da kurtarma işi var mı? Yolda saldırıy | front:speak_to | True | dialogue | experimental_attributed_speech | 2 (haikux2) | qwen | Bir kervancı sıralı yük arabalarının yanında sicimi sıkıştır |
| arven | 13 | 13 | 19:04:08 | Kaybolan kervanları aramak için yola devam edip tekerlek izlerini taki | front:unclear | True | everyday_action | resolved | 1 (haikux1) | - | Kalabalığın içinde gözünü bir an ayırınca izini kaybediyorsu |
| arven | 14 | 14 | 19:04:37 | Ormana doğru yürüyorum. | fallback:invalid | True | travel | unverified | 1 (haikux1) | deterministic_system | Oraya giden bir yol bilmiyorsun. |
| arven | 15 | 15 | 19:04:58 | /explore begin | skipped:empty | False | exploration_begin | resolved | 0 | - | Taş patikanın kampına uzanan altı millik yolu öğrendin. Yola |
| arven | 16 | 16 | 19:05:14 | /travel go stone_trail_camp | skipped:empty | False | travel | stage_completed | 0 | - | Yolun bu kısmını tamamladın. Devam etmek veya durmak sana ka |
| arven | 17 | 17 | 19:05:32 | Yolculuğa devam ediyorum. | skipped:journey | False | travel | completed | 0 | deterministic_system | Patika Kampı konumuna vardın. |
| arven | 18 | 18 | 19:06:11 | /travel go stone_trail_entry | skipped:empty | False | skill_check | stage_completed | 0 | - | Yönünü karıştırdın; sisli yol ayrımına uzanan patikaya saptı |
| arven | 19 | 19 | 19:06:21 | /travel continue | skipped:journey | False | travel | completed | 0 | - | Sisli Yol Ayrımı konumuna vardın. |
| arven | 20 | 20 | 19:06:33 | /travel go stone_trail_camp | skipped:empty | False | travel | stage_completed | 0 | - | Yolun bu kısmını tamamladın. Devam etmek veya durmak sana ka |
| arven | 21 | 21 | 19:06:46 | /travel continue | skipped:journey | False | travel | interrupted | 0 | - | Yol ayrımında yön arayan bir yolcuya rastlıyorsun. Devam ede |
| arven | 22 | 22 | 19:07:11 | Yolculuğa devam ediyorum. | skipped:journey | False | travel | completed | 0 | deterministic_system | Patika Kampı konumuna vardın. |
| arven | 23 | 23 | 19:07:39 | /travel go stone_trail_entry | skipped:empty | False | skill_check | interrupted | 0 | - | Yönünü karıştırdın; sisli yol ayrımına uzanan patikaya saptı |
| arven | 24 | 24 | 19:08:38 | /travel return | skipped:journey | False | travel | completed | 0 | - | Patika Kampı konumuna vardın. |
| arven | 25 | 25 | 19:08:48 | long_rest | (kayıt yok) |  | None | None |  | deterministic_system | Gözlerini kapatıyorsun; uyandığında yorgunluğun gitmiş, gücü |
| arven | 26 | 26 | 19:09:00 | /travel pace slow | skipped:empty | False | travel_pace | resolved | 0 | - | Yavaş tempoyu seçtin. |
| arven | 27 | 27 | 19:09:17 | /travel go stone_trail_entry | skipped:empty | False | skill_check | interrupted | 0 | - | Dar geçitte karşıdan gelenler yolun açılmasını bekliyor. Dev |
| arven | 28 | 28 | 19:09:28 | /travel continue | skipped:journey | False | travel | stage_completed | 0 | - | Yolun bu kısmını tamamladın. Devam etmek veya durmak sana ka |
| arven | 29 | 29 | 19:09:37 | /travel continue | skipped:journey | False | travel | interrupted | 0 | - | Yol ayrımında yön arayan bir yolcuya rastlıyorsun. Devam ede |
| arven | 30 | 30 | 19:09:46 | /travel continue | skipped:journey | False | travel | completed | 0 | - | Taş Eşik konumuna vardın. |
| arven | 31 | 31 | 19:10:05 | /explore encounter | skipped:empty | False | scenario_enter | resolved | 0 | - | Açık avlunun öte yanında, senden 60 fit uzakta Dalgın bakışl |
| arven | 32 | 32 | 19:10:49 | Avlu çatışmasını başlat | front:unclear | True | action_economy | resolved | 1 (haikux1) | - | Çatışma başlar. Dalgın bakışlı biri koşarak yer değiştirir;  |
| arven | 33 | 33 | 19:11:38 | Bir büyü yapıyorum. | skipped:combat | False | None | None | 1 (haikux1) | - | Tek bir büyünün adını açıkça söylemelisin; bu büyü şu an des |
| arven | 34 | 34 | 19:12:07 | Dalgın bakışlı birine ejderha nefes silahımı kullanıyorum. | front:which_move | True | narrative | clarification | 1 (haikux1) | - | Bu hamlenin oyunda bir karşılığı yok. Dalgın bakışlı biri il |
| arven | 35 | 35 | 19:12:40 | İtiyorum. | skipped:combat | False | attack | resolved | 0 | deterministic_system | Dalgın bakışlı biri itişine direnir (Güç kurtarma zarı 14, D |
| arven | 36 | 36 | 19:13:07 | Dalgın bakışlı birine Yol Gösteren Işın (Guiding Bolt) büyüsü yapıyoru | front:which_move | True | narrative_spell | unsupported | 1 (haikux1) | deterministic_system | Guiding Bolt büyüsü henüz motorda yok; büyü yapılmadı, yuvan |
| arven | 37 | 37 | 19:13:27 | Dalgın bakışlı birine Kutsal Alev (Sacred Flame) büyüsü yapıyorum. | front:strike | True | action_economy | resolved | 1 (haikux1) | - | Sacred Flame hedefe 4 hasar verir. +10 deneyim puanı. |
| arven | 38 | 38 | 19:13:56 | Dalgın bakışlı birinin cesedini arıyorum; kesesindeki parayı ve üzerin | fallback:invalid | True | loot | searched | 1 (haikux1) | - | Dalgın bakışlı biri üzerinde 7 bakır buluyorsun; artık senin |
| arven | 39 | 39 | 19:14:27 | Aynı cesedin kesesini yeniden arıyorum. | front:attempt | True | loot | already_searched | 1 (haikux1) | - | Dalgın bakışlı biri üzerinde alınacak başka bir şey kalmamış |
| arven | 40 | 40 | 19:17:19 | /explore search | skipped:empty | False | skill_check | completed | 0 | - | Taş duvarın çizgileri gizli bir kapının kenarlarını ortaya ç |
| arven | 41 | 41 | 19:17:50 | /explore door stone_secret_door unlock | skipped:empty | False | skill_check | resolved | 0 | - | Gizli Taş Kapı: girişimin sonuç vermedi. |
| arven | 42 | 42 | 19:18:27 | Gizli Taş Kapının kilidini yeniden açmayı deniyorum. | front:attempt | True | exploration_clarification | resolved | 1 (haikux1) | - | Hangi kapı veya nesneyle ne yapmak istediğini belirt. |
| arven | 43 | 43 | 19:19:10 | /explore door stone_secret_door unlock | skipped:empty | False | skill_check | resolved | 0 | - | Gizli Taş Kapı: girişimin sonuç verdi. |
| arven | 44 | 44 | 19:19:33 | Açtığım gizli taş kapıdan içeri giriyorum. | fallback:invalid | True | exploration_clarification | resolved | 1 (haikux1) | - | Hangi kapı veya nesneyle ne yapmak istediğini belirt. |
| arven | 45 | 45 | 19:20:00 | /explore door stone_secret_door open | skipped:empty | False | door_interaction | resolved | 0 | - | Gizli Taş Kapı: girişimin sonuç verdi. |
| arven | 46 | 46 | 19:20:31 | /explore exit entry_secret | skipped:empty | False | dungeon_traverse | resolved | 1 (haikux1) | - | Eski Mahzen konumuna geçtin. |
| arven | 47 | 47 | 19:26:09 | Mahzendeki yol işaretini inceliyorum. | fallback:failed | False | unknown | resolved | 1 (haikux1) +1 BASARISIZ | qwen | Sen: “Mahzendeki yol işaretini inceliyorum.”  Taş yüzeyde es |
| arven | 48 | 48 | 19:26:34 | Kurtarılacak bir kişinin bulunduğu, ödüllü bir kurtarma görevini nered | skipped:typed | False | dialogue | unverified | 0 | deterministic_fallback | Bu konudaki söylentiler belirsiz; kulağına çalınan her ağız  |