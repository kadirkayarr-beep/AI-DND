# Araştırma: oyun neden istekleri modele göndermiyor, nerede tutarsızlaşıyor, neden yaratıcı değil (2026-11-15)

İsteyen: KOD 2 (Kadir'in onayıyla). Yazan: KOD 1. Yalnız okuma: kod, test ve defter değişmedi; ücretli model ve Gemma çağrılmadı.
Kod: origin/main `1d6b7c89`. Kanıt: Kadir'in 2026-11-15 oynayışı (Zack, Human Rogue; Arven, Dragonborn Cleric; main `b0679483`, Haiku), oyun kaydı ve ölçüm kayıtlarının kopyası. Tur tablosu (100 tur): `ARASTIRMA_MODEL_YARATICILIK_20261115_TUR_TABLOSU.md`.

## Özet (sade)

1. "Bilmiyorum" cevaplarının bir kısmı modelin değil, Python'un hazır satırları. NPC konuşmasının yaklaşık beşte biri (27 turdan 6'sı) böyle geldi.
2. En büyük neden: NPC cevabı en çok 240 token olabiliyor; uzun cevap yarıda kesilince atılıyor ve yerine hazır "bilmiyorum" satırı geliyor (4 turda). Kesilmenin nedeni kayıtta yok, doğrulamadım.
3. Önemli not: bu oynayışta Gemma'yı ben kapatmıştım (Kadir'in isteği). Normalde kesilen Haiku cevabından sonra Gemma denenirdi; burada denenemedi ve doğrudan hazır satıra düşüldü. Bu dört turun bir kısmı bu düzenden kaynaklanıyor olabilir.
4. Modele verilen talimatlar "bilmiyorsan bilmediğini söyle" diyor, "tahmin et, yönlendir" demiyor. NPC'ye giden dünya bilgisi de çok dar (en çok 5 madde).
5. Merak ettiğin "kaybolan iki kervan" ve "mahzen" motorun bildiği şeyler değil; model uydurdu, motor takip edemedi, sonraki sorular çıkmaz sokağa girdi.
6. Ciddi tutarsızlık: "Ruvçina'ya 1 bakır bahşiş veriyorum" görev mektubunu teslim etti, 14 bakır ödendi ve görev bitti (Zack seq 36). Para ve kayıt değişti; bağımsız inceleme gerekir.
7. Zar sonucu konuşma anlatısına ulaşmıyor: korkutma başarılı da olsa başarısız da olsa muhafız aynı sözü söylüyor (D-226'nın genişlemesi).
8. Ön okuma 4 turda kullanılamaz cevap verdi; bir görev kabulü ve bir şehir dışı yürüyüşü kayboldu.
9. Kelime kuralları satırları yanlış okuyor (ör. "kesesini inceliyorum" bir turda "kapı yok", bir turda hırsızlık).
10. Defterdeki D-237 satırında yanlış var: Zack seq 5-7 modele gitmişti; yalnız seq 4 ve 12 kullanılamaz cevapla düştü. KOD 2 bunu düzeltmeli.

Paralel dal uyarısı: bulguların çoğu D-172, D-177 ve D-109 dallarının değiştirdiği yollarda (game.py konuşma ve okuma yolları, grounded_action.py, local_dialogue.py); düzeltmeden önce o dallarla karşılaştırılmalı.

Öneri satırları: AB tablosunda 13, C tablosunda 8, toplam 21; ikisi tekrar (AB "240 token" = C "240 token"; AB "`reached_model` etiketi yanıltıcı" = C "D-237 yanlış okuma"), tekil öneri 19. "240 token" için AB YÜKSEK, C KRİTİK diyor; Gemma kapalıyken ölçüldüğü için KOD 1 önerisi YÜKSEK.

KOD 1 kendi denetimi: 240 token sınırı (`game.py` `num_predict: 240`) ve kesilen cevabın atılması (`api/model_chain.py` `_for_the_game`), `interaction_adventure.py` `_UNKNOWN_LINES` ve Zack seq 36 bahşiş/mektup turu koddan ve kayıttan görüldü. Öbür bulgular araştırma ajanlarının; tek tek denetlemedim.

---

# Araştırma A + B: 15 Kasım oynayışı (yalnız okuma; kod, test, belge değişmedi)

Kod: `C:\Users\Kadir\Desktop\AI-DND-oynayis-notlari` (origin/main 1d6b7c89). Kanıt: scratchpad `oynayis-20261115\`.
Tam tur tablosu: `...\oynayis-20261115\arastirma_A_tablo.md` (100 satır: 95 rota satırı + 5 rotasız).

Nasıl okudum: tur kaydı (`zack_turlar.jsonl`, `arven_turlar.jsonl`) ile rota günlüğünü saat farkı en çok 3 sn ile eşleştirdim (100 tur, 95 rota satırı, 95'i de eşleşti; 5 rotasız tur aşağıda). Oyuncu satırı ve anlatıyı `local-play.sqlite3` `campaign_history` tablosundan saatle aldım. Yazanı `campaign_history_sources.narration_source` alanından aldım (yalnız 55 satırda kayıt var). Model çağrı sayısı `route-log.usage.jsonl`'dan. `model-usage.jsonl`'da saat yok (yalnız gün), tura doğrudan eşlenemedi; aşağıda sıra ile eşleştirdim ve bunu işaretledim.

Seq notu: Kadir ve defter "geçmiş seq" kullanıyor (D-225 "seq 39" gibi). Tabloda iki sütun var: `seq(rev)` (turlar.jsonl, geri al yüzünden kayar) ve `gecmis-seq`. Aşağıda "Zack s12" gibi yazdıklarım geçmiş-seq'tir.

Önemli uyarılar:
- Bulgularımın bir kısmı `game.py` konuşma/okuma yollarına, `grounded_action.py` ve `local_dialogue.py`'a değiyor. Bunlarda birleştirilmemiş paralel dallar var (D-172, D-177, D-109). Çakışabilecek bulguları "PARALEL DAL" diye işaretledim.
- İstek gövdesi (`interaction_mode`, `target_id`) kanıtta yok. "Oyuncu kişi seçti" çıkarımı kod koşulundan; istek kaydıyla doğrulamadım.
- Modelin ham cevabı hiçbir yerde kayıtlı değil. "Model şunu okudu" dediğim yerler çıkarımdır ve öyle yazdım.
- graphify kullanmadım (görev metni grafiğin bu klasörde olmadığını söyledi).

---

## A. Hangi istekler modele gitmiyor, neden?

### A.0 Özet sayılar (95 rotalı tur)

| Sınıf | Tur | `reached_model` | Gerçek model çağrısı |
|---|---|---|---|
| `front:*` (ön okuma modele gitti) | 48 | True | 0-2 |
| `fallback:invalid` (okuma geldi, Python geçersiz saydı) | 3 | True | 1 |
| `skipped:typed` | 15 | False | 12 turda 1, 3 turda 0 |
| `skipped:empty` (eğik çizgi komutu) | 13 | False | 12 turda 0, 1 turda 1 |
| `skipped:journey` | 8 | False | 0 |
| `skipped:combat` | 2 | False | 0 ve 1 |
| `owner_first` | 2 | False | 0 |
| `fallback:failed` | 4 | False | 3 turda 1 (+1 başarısız), 1 turda 0 (+1 başarısız) |
| Rotasız (rota günlüğüne yazılmayan uç noktalar) | 5 | - | bilinmiyor |

Toplam: 87 başarılı çağrı, 8 başarısız çağrı (hepsi Haiku; `model-usage` 11-15: 91 cevaplı, 8 "skipped" ile uyumlu).
`reached_model=False` 44 tur. Bunların yalnız 28'inde hiç başarılı çağrı yok. Yani 16'sında model çağrıldı.

**Ana bulgu A-1 (ORTA, doğrulandı): `reached_model` yalnız "ön okuma modele gitti mi" demek. Turun modele gidip gitmediğini göstermiyor.**
- Kanıt: `front_proposal.begin()` varsayılanı `skipped:typed` yazıyor (front_proposal.py:554-555). `reached` yalnız `_front_step` içinde `note(..., reached=True)` ile açılıyor (game.py:19228-19359).
- `skipped:typed` 15 turun 12'sinde 1 Haiku çağrısı var (NPC konuşma cevabı). Defter D-237 "Zack seq 4-7 ve 12 modele hiç gitmedi (`skipped:typed`)" diyor. Bu yanlış. Zack s5, s6, s7 için 1'er başarılı Haiku çağrısı var, anlatı model yazısı (`narration_source=qwen`). Zack s4 ve s12'de model çağrısı yapıldı ve BAŞARISIZ oldu (A-2).
- `front_proposal.share()` (front_proposal.py:605-609) `skipped:` satırlarını zaten dışarıda bırakıyor. Yani ölçü "serbest satırların ne kadarı okundu" ölçüsü, bu doğru kullanılırsa sorun yok; ama D-237 gibi yanlış okunmaya açık.

### A.1 Sınıflar, kod yolu, koşul, "tasarım mı yanlış eşleşme mi"

**Sınıf 1: `skipped:typed` (15 tur) , TASARIM GEREĞİ, ama iki alt sorun var**
- Kod: `game._front_step` (game.py:19189-19193) şu koşullardan biri doğruysa `skipped:typed` yazıp çıkıyor: `combat_action` dolu; `check_feature` dolu; `interaction_mode` "say" veya "ask_dm" ve satır para yazmıyor/tezgâh kişisi değil; ya da `target_id` dolu (savaş dışı). Varsayılan etiket ise `front_proposal.begin(typed=...)` (front_proposal.py:528-555; çağrı: game.py:18525 ve 19690).
- Gerekçe (kodda yorum): "typed speech never enters general movement/strike/person-repair routes" (game.py:19262). Oyuncu konuşmayı kişiye bağlamış, motor satırı kişiye veriyor, ön okumaya gerek yok.
- Konuşma cevabı ayrı bir model çağrısıyla yazılıyor: `game._run_player_turn_internal` içinde `npc_dialogue_route` dalı (game.py:22997-23033), `parse_player_intent(..., experimental_npc_dialogue=True)`, çıktı sınırı 240 token (`_EXPERIMENTAL_NPC_SPEECH_OPTIONS`, game.py:8327; fiyat hedefi varsa 400, game.py:9924).
- Alt sorun A-2 (aşağıda): bu çağrı 4 turda 240 token sınırında kesildi.
- Alt sorun A-3b (DÜŞÜK, doğrulanmadı): aynı kişiyle aynı konuşma içinde bazı satırlar `skipped:typed`, bazıları `front:speak_to`. Örn. Arven s4 (`front:speak_to`, 1 çağrı + 1 başarısız), s5 (`front:speak_to`, 2 çağrı), s6 (`front:economic`), s7 (`skipped:typed`) hepsi Cuvnim ile. Kararı satırın içeriği değil isteğin türü (konuşma düğmesi/kişi seçimi) veriyor. İstek gövdesi kanıtta yok, o yüzden nedenini kesin söyleyemem.
- Özel durum, Arven s48 (`skipped:typed`, 0 çağrı, 0 başarısız): "Kurtarılacak bir kişinin... görevini nereden alabilirim?" Cevap "Bu konudaki söylentiler belirsiz; kulağına çalınan her ağız başka konuşuyor." Bu metin `_UNVERIFIED_LORE_RESPONSE` sabitiyle birebir aynı (game.py:12748-12750, doğrulandı). Yani motor "doğrulanamayan bilgi" sayıp modele hiç sormadı. Tasarım gereği (motor kanonda olmayan bilgiyi söylemiyor), ama oyuncu için kör nokta: aynı oturumda ilan panosunda iş vardı (Arven s8 panoyu okudu). Hangi dalın bu satırı `unverified` saydığını bulmadım (doğrulanmadı).

**Sınıf 2: `skipped:empty` (13 tur) , TASARIM GEREĞİ**
- Kod: game.py:19198: satır boş ya da `/` ile başlıyorsa. Tüm 13'ü `/travel`, `/explore` düğme komutları (Arven s15, 16, 18, 20, 23, 26, 27, 31, 40, 41, 43, 45, 46). Motor sahipli (exploration.py, travel).
- Etiket adı yanıltıcı: "empty" boş demek ama bunlar komut. DÜŞÜK.
- 1 turda model çağrısı var (Arven s46, `/explore exit`, 1 çağrı): anlatı çağrısı; kaynak kaydı yok.

**Sınıf 3: `skipped:journey` (8 tur) , TASARIM GEREĞİ**
- Kod: game.py:19194-19197: yolculuk var ve durumu "ARRIVED" değil. Hepsi `travel`, 0 çağrı. Serbest metin ("Yolculuğa devam ediyorum.") da buraya düşüyor, kural yolculuk sahibine veriyor. Risk: yolculukta yazılan başka bir serbest satır okunmaz (bu oynayışta görülmedi).

**Sınıf 4: `skipped:combat` (2 tur) , TASARIM, bir not**
- Kod: `front_proposal.begin` savaş varsa varsayılanı `skipped:combat` yapıyor (front_proposal.py:554). `_front_step` savaşın kendi sözcükleri için (saldırı, kaçış, teslim) okumayı atlıyor (game.py:19170-19174).
- Arven s33 "Bir büyü yapıyorum." `skipped:combat` ama 1 çağrı yapılmış, `owner=None`. Eski zincirin sınıflandırıcısı çalışmış (`reached_model=False` iken çağrı var, A-1 ile aynı). Cevap "Tek bir büyünün adını açıkça söylemelisin" motorun sabit satırı. Tasarım gereği.
- Arven s35 "İtiyorum." `skipped:combat`, 0 çağrı, motor kendi çözdü. Tasarım gereği.

**Sınıf 5: `owner_first` (2 tur) , TASARIM GEREĞİ**
- Zack s9, s23 "Konuşmayı bitiriyorum.": motor konuşmayı kendi bitiriyor, `conversation_ended`, 0 çağrı. Motorun kesin cevabı olduğu durum.

**Sınıf 6: `fallback:failed` (4 tur) , MODEL/ALTYAPI ARIZASI, tasarım değil (A-3, aşağıda)**
- Kod: game.py:19225-19229: cevapta `front` anahtarı yok. "Ölü sağlayıcı yalnız çıplak unknown niyet bırakır" yorumu var. Eski zincir devralıyor.
- Turlar: Zack s14, Zack s27, Zack s52, Arven s47.

**Sınıf 7: `fallback:invalid` (3 tur) , KARMA**
- Kod: game.py:19305-19307: okuma geldi ama `front_proposal.validate` Python'un arkasında duracağı bir rota üretemedi. Eski zincir devralıyor.
- Arven s14 "Ormana doğru yürüyorum." sonuç "Oraya giden bir yol bilmiyorsun." (`timed_gameplay.NO_ROUTE_LINE`, timed_gameplay.py:448): tasarım (bilinmeyen çıkış), ama oyuncu için sert; çıkış yalnız eğik çizgi komutuyla açıldı (B-8).
- Arven s38 ceset arama: eski zincir doğru çözdü (`loot searched`), sorun yok.
- Arven s44: B-8'de.

**Sınıf 8: Rotasız 5 tur (ölçüm deliği, DÜŞÜK, doğrulandı)**
- Zack s19 (Geri Al), Zack s37 (Geri Al), Zack s48 ("Teklif hazırla", `economic_prepare`), Arven s1 (`spell_prepare`), Arven s25 (`long_rest`). Bu uç noktalar `run_player_turn` dışında (api/main.py:1224, 2212, 2470, 2616; hepsi `narration_source="deterministic_system"`) ve `front_proposal.log_turn` hiç çalışmıyor. Zack s48'de turlar.jsonl'da kaynak `deterministic_system`. Bu turların model çağrısı sayısı kayıtta yok (doğrulanmadı).

**Sınıf 9: `front:*` , modele gitti (48 tur)**
- Dağılım: attempt 12, speak_to 10, go_to 8, unclear 5, bag 2, economic 2, hand_over 2, look 2, offer_answer 2, which_move 2, strike 1.
- Bunların bir kısmında Python etiketi sonradan değiştiriyor (B-11).

### A.2 Zack s4-7 ve s12: ne oldu? (kullanıcı örneği)

| Zack seq | Satır (kısa) | Rota | Çağrı | Yazan | Ne oldu |
|---|---|---|---|---|---|
| 4 | "Bu nasıl şehir bana anlatır mısın?" | `skipped:typed` | 0 başarılı + 1 BAŞARISIZ | `deterministic_fallback` | Model cevabı kesildi, Python hazır satırı: "Benim işim değil, bilmiyorum." |
| 5 | "Çevrede bir bar var mı?" | `skipped:typed` | 1 | model | Model yazdı ("...ne olduğunu bilmiyorum") |
| 6 | "Şehirde hiç ilginç bir şeyler duydun mu?" | `skipped:typed` | 1 | model | Model yazdı, ipucu verdi |
| 7 | "puzrek arşivi nerededir biliyor musun?" | `skipped:typed` | 1 | model | Model yazdı ("Tam sokağını bilmem") |
| 12 | "Merhabalar sanırım bir mektup için Birini arıyor musunuz?" | `skipped:typed` | 0 + 1 BAŞARISIZ | `deterministic_fallback` | Hazır satır "Duymadım, bilmiyorum." + Python'un iş şartları |

Sonuç: s5, s6, s7 modele gitti. s4 ve s12'de çağrı yapıldı, kesildi, Python yedek satırı konuştu (A-2).

### A.3 Bulgular (A)

**A-2 (YÜKSEK, doğrulandı kod+kayıt; neden çıkarımı güçlü ama kesin değil): NPC konuşma çağrısı 240 token sınırında kesiliyor, kesilen cevap atılıp "bilmiyorum" hazır satırı konuşuyor.**
- Kanıt 1: `model-usage.jsonl` 11-15'te 8 "skipped" Haiku satırı var; hepsinde jeton sayısı sıfırdan büyük (faturalanmış). Kodda faturalanmış jeton yalnız `_Skipped("unusable_reply", reply)` ile gelir (model_chain.py:493-495, 520-524); 429/HTTP hatalarında 0 olur. Yani cevap geldi ama kullanılamadı.
- Kanıt 2: 8 satırın 4'ünün çıktısı tam 240 jeton (4962/240, 4806/240, 5306/240, 4438/240). 240 = konuşma çağrısının sınırı (`num_predict: 240`, game.py:8327). Sınıra tam yapışık çıktı = kesilmiş cevap; `_for_the_game` kesilmiş cevabı kullanılamaz sayıyor (model_chain.py:380-383, "done_reason == length").
- Kanıt 3: 8 başarısız çağrı ile `route-log.usage` içinde `failed=1` olan 8 tur sıra ile eşleşti: 18:24:12 (Zack s4), 18:26:50 (Zack s12), 18:27:43, 18:38:07 (Zack s22), 18:39:44, 19:00:32 (Arven s4), 19:26:09, 19:34:44. Sıra eşleşmesi, doğrulanmadı (jeton toplamlarıyla birebir doğrulama tutmadı; 8=8 sayı ve sıra uyumu var). 240 jetonluk 4 satır = konuşma turları (Zack s4, s12, s22, Arven s4).
- Sonuç: bu 4 turda motor kendi hazır satırını verdi: Zack s4 "Benim işim değil, bilmiyorum.", Zack s12 "Duymadım, bilmiyorum.", Zack s22 "Sen bilirsin.", Arven s4 "Bilmem. Başka bir şey var mı?". Kaynak: `interaction_adventure._UNKNOWN_LINES` / `_HEARD_LINES` (interaction_adventure.py:979-1005), `immersive_unknown` (1016-1030), çağrı yeri game.py:23304-23311.
- D-237 ("bilmiyorum" cevapları) ile ilişki: Zack 6 + Arven 1 "bilmiyorum" türü cevabın 3'ü hazır satır (Zack s4, s12, Arven s4). Diğerleri (Zack s5, s7, s26) model yazısı.
- Etki: 26 konuşma turunun 4'ü (≈%15) bu yüzden hazır satıra düştü. Kadir'in "bilmiyorum cevapları oynama isteğini düşürdü" notu (madde 29) bununla örtüşüyor.
- PARALEL DAL: game.py konuşma yolu ve D-172/D-177 dalları aynı bölgeye dokunuyor.

**A-3 (YÜKSEK, doğrulandı rota+çağrı; neden doğrulanmadı): ön okuma 4 turda kullanılamaz cevap verdi, eski zincir devraldı ve bir görev kabulü kayboldu.**
- Turlar: Zack s14, s27, s52 ve Arven s47. İlgili 4 "skipped" satırı: girdi 8.7-12.0 bin, çıktı 397, 519, 400, 523 jeton. 400 sınırına yapışık olan (Arven s47, 8758/400) kesilmiş; 397/519/523 sınıra yapışık değil, yani şema uyumsuz JSON olabilir (neden doğrulanmadı).
- Zack s52: oyuncu az önce teklif edilen görevi kabul etti: "Zivanel'e iade eşyasını teslim etme görevini kabul ediyorum ve teslim edilecek eşyayı alıyorum." Ön okuma başarısız → eski zincir `interaction/recorded` → "Bir an durup bunu tartıyorsun; çevrede herkes işine devam ediyor." Görev kabul edilmedi (`quest_log.active` yalnız eski mektup işi). Aynı türde istek (Zack s16, "...görevini kabul ediyorum") ön okuma çalışınca `front:offer_answer` ile doğru işlendi. Aynı istek türü farklı sonuç (B-6).
- Zack s27: "Karakoldan çıkıp şehrin dışına gidiyorum; yol kenarında ceset..." ön okuma yok, eski zincir yalnız binadan sokağa çıkardı (`grounded_action completed`, 0 çağrı). Arven s11 "Şehir kapısından dışarı çıkıp orman yoluna gidiyorum" ön okumayla `go_to` şehir dışına gitti. Şehir dışı yürüyüş kararı ön okumadan sonra (`heads_on_past_the_town`, game.py:19354-19356) yapılıyor.
- PARALEL DAL: `grounded_action.py` ve `game._front_step`.

**A-4 (DÜŞÜK, doğrulandı): konuşma düğmesi turlarında "serbest satır" ölçüsü ve oyuncu deneyimi ayrışıyor.**
- Aynı kişi, aynı konuşma, farklı yol: örn. Zack s12-13 `skipped:typed`, s15-16 `front:offer_answer`. Oyuncu farkı görmüyor, ama motor "tanımadığı iş" satırını yalnız ön okumalı turda yakalıyor.

**A-5 (DÜŞÜK, doğrulandı): 5 rotasız tur (ölçüm deliği).** Yukarıda sınıf 8.

---

## B. Tutarsızlıklar

Her bulgu: tur, beklenen, gerçek, kod yolu, kök neden varsayımı, doğrulama.

**B-1 (YÜKSEK, doğrulandı veri + kod; kök neden kısmen varsayım): zar BAŞARILI, anlatı geri adım atmıyor (D-226).**
- Tur: Zack s32, "Muhafızı korkutmaya çalışıyorum: Önümden çekil, yoksa başın belaya girer!" Intimidation d20=19, toplam 18, DC 15, `success`. Rota `front:speak_to`, durum `experimental_attributed_speech`, 2 çağrı.
- Beklenen: muhafız geri adım atar/çekinir. Gerçek: "Tehdit mi? Burada işim var... Git başka kapıdan dene." (direniyor).
- Karşı kanıt, başarılı/başarısız aynı cümle: Zack s21 (Deception 8/15 BAŞARISIZ) ve Zack s42 (Persuasion 16/15 BAŞARILI) için muhafız neredeyse aynı cümleyi söylüyor ("Bana bir şey iletilmedi. Önce bakayım, sonra gelirim." / "Mektup mu? Önce bakayım, sonra gelirim."). Başarı anlatıya yansımıyor.
- Kod: konuşma cevabı `_experimental_speech_note` (game.py:9013-9115) ile yazılıyor. Okuduğum kadarıyla bu not ve `truth_card.npc_view(this_turn=_turn_notes)` zar sonucunu içermiyor (`_turn_notes`'a yalnız para, ret, kuşanma, "burada kimse yok" notları giriyor; zar notu gördüğüm hiçbir yerde yok). Model cevabı zarı bilmeden yazıyor. Anlatıyı sonuçla karşılaştıran tek denetim `_states_the_failed_check` (game.py:14717-14727): yalnız başarısızlığa ve yalnız `resolved` durumuna bakıyor; başarıyı ters anlatan metin denetlenmiyor. Konuşma dalındaki (game.py:22997+) çıkışta `_states_the_failed_check` çağrısını görmedim.
- Doğrulanmayan: `_experimental_speech_note` fonksiyonunun tamamını ve `truth_card.npc_view` içini satır satır okumadım. "Zar sonucu hiçbir yoldan konuşma çağrısına girmiyor" demiyorum, "gördüğüm yerlerde yok" diyorum. Ham model cevabı kayıtta yok.
- PARALEL DAL: D-172, D-226 aynı yol; çakışma riski yüksek.

**B-2 (YÜKSEK, doğrulandı kayıt + kod; model etiketi varsayım): "1 bakır bahşiş veriyorum" mektubu teslim etti ve görevi bitirdi.**
- Tur: Zack s36 (geçmiş-seq), 18:51:15. Satır: "Ruvçina'ya 1 bakır bahşiş veriyorum." Beklenen: 1 bakırlık bahşiş kartı (ya da para hareketi). Gerçek: rota `front:hand_over`, sahip `item_transfer completed`; envanterden "Mektup [parcel:job:...]" gitti; `quest_outcomes` içinde `objective_completed` ve `completed`; cüzdan 2407 -> 2421 (+14 bakır, mektup ücreti); anlatı "Mektup artık Ruvçina elinde. Bedeli anlaşıldığı gibi sayılıp...". Kadir bunu Geri Al ile geri aldı (sonraki tur Geri Al; mektup envantere döndü).
- Kod: ön okumanın rehberi çantada `parcel:` varken "'al', 'buyur', 'işte', 'getirdim', 'veriyorum' diyorsa kind hand_over ve item_id o parcel" diyor (front_proposal.py:197-199). `_front_hand_over` (game.py:19828-19870): `item_id is None`, soru yok ve o kişiye vadesi gelmiş koli (`dialogue_jobs.due_parcel`) varsa koliyi `give` ile teslim ediyor (satır 19841, 19852, 19865). Ekonomik rota (`economic_route`) yalnız model `economic_intent` verirse çalışıyor (front_proposal.py:169-185); model burada `hand_over` demiş.
- Kök neden varsayımı: model "veriyorum" kelimesi + çantada koli nedeniyle `hand_over` etiketledi. Python "kişiye vadesi gelmiş koli var" diye bu etiketi teslim saydı; satırda para (1 bakır) olması teslimi engellemiyor. Ham model cevabı kayıtta yok (doğrulanmadı). Bu D-109 ("nötr söz yanlış etiket alınca iş/envanter/kayıt değişir") ailesi, yeni bir tür.
- Para/kayıt/Geri Al'a dokunuyor: bağımsız inceleme gerekir (CLAUDE.md). PARALEL DAL: D-109.

**B-3 (YÜKSEK, doğrulandı kayıt + kod): aynı tür istek farklı sonuç: "kesesi var mı diye inceliyorum".**
- Zack s28 "Şapkalı esnafın kesesi var mı diye inceliyorum." Rota `front:bag`, sonuç `grounded_action blocked`, anlatı "Yakınında incelenecek bir kapı yok." (grounded_action.py:2046 `_inspect_door`): kese sorusuna kapı cevabı.
- Zack s30 "Muhafızın kesesi var mı diye inceliyorum." Rota `front:bag`, sonuç `theft stolen`, Sleight of Hand 26/20, cüzdan 2400 -> 2407, anlatı "Parmakların sessizce işini görüyor: kesende 7 bakır daha var." (D-224).
- İki satırın etiketi aynı (`front:bag`), sonuçlar zıt: biri sahte "kapı yok", biri gerçek hırsızlık. Kod: `bag` + `_SOMEONE_ELSES_PURSE` regex (game.py:1289-1290, 20129-20135) kendi çantanı gösterme yolunu kesiyor, satır başka yollara düşüyor. Hangi yola düştüğü kişinin sahnede/konuşmada olmasına bağlı görünüyor (Ruvçina konuşma içindeydi). Neden çıkarımı doğrulanmadı.
- PARALEL DAL: `grounded_action.py`, D-177.

**B-4 (ORTA, doğrulandı kayıt + kod): "başarısız olur" cümlesi ile akıcı başarı anlatısı yan yana.**
- Zack s34, Sleight of Hand 5 + 7 = 12 / DC 15, `failure`. Satır: "Kendi hançerimi pelerinimin içine gizleyip gözden saklamaya çalışıyorum." Anlatı: "El becerisi girişimin başarısız olur. Hançerini pelerinin kıvrımına kaydırıyorsun; parmakların hızlı ama gürültüsüz çalışıyor."
- Kod: `_roll_line` öneki ("El becerisi girişimin başarısız olur.", game.py:14701-14711) ve `_states_the_failed_check` (14717-14727): model metni `_TELLS_FAILURE` kalıbıyla "başarısızlık" saymazsa önek başa ekleniyor; model metni başarıyı anlatıyorsa metin çelişiyor. Kadir bunu geçti saydı (madde 7); metin çelişkisi görülmedi.

**B-5 (ORTA, doğrulandı kayıt + kod): hazır "bilmiyorum" satırının yanına Python iş şartlarını ekliyor.**
- Zack s12: "Bir arşivci sana şöyle bir bakıyor. 'Duymadım, bilmiyorum.' 'Mektup Ruvçina eline gidecek, Fezlok Karakolu içinde. Mührü açılmamış olmalı. Ücret 14 bakır.'" Önce bilmiyorum, hemen ardından tam teklif.
- Zack s51: model "Burada kimse kurtarılmayı beklemiyor" diyor, hemen ardından "Zivanel... Teslim edene 30 bakır." ekleniyor.
- Kod: `_offer_terms_shown` / `town_knowledge.terms_to_add` (game.py:8673-8680, 23457 ve 23498; town_knowledge.py:673-679): iş sorulduysa gerçek şartlar her zaman gösterilir; NPC cevabı ile uyumuna bakılmıyor. Tasarım gereği (şartlar kayıt gerçeği) ama iki cümle birbirini yalanlıyor.

**B-6 (YÜKSEK, doğrulandı kayıt; neden A-3): aynı istek türü, farklı sonuç: "görevi kabul ediyorum".**
- Zack s16 ön okuma çalıştı: `front:offer_answer`, görev kabul edildi. Zack s52 ön okuma başarısız: `fallback:failed`, "Bir an durup bunu tartıyorsun", kabul kayboldu. Bkz. A-3.

**B-7 (ORTA, doğrulandı kayıt + kod): para sorusu "kime vermek istiyorsun?" diye cevaplanıyor.**
- Arven s6, "Bir günlük bu işin ücreti kaç altın?" Rota `front:economic`, anlatı "Kime vermek istediğini tam anlayamadım; kişiyi seçer misin?" (`economic_actions._CLARIFY["npc_unknown"]`, economic_actions.py:53). Satır para vermiyor, ücret soruyor. Kod: `economic_route` model herhangi bir `economic_intent` ve `kind=speak_to` verdiyse, alıcı geçerli değilse bile "kime?" sorusuna yönlendiriyor (front_proposal.py:179-185; game.py:19424-19427). Hangi `economic_intent` okunduğu kayıtta yok. Aynı soru bir tur sonra (Arven s7, konuşma düğmesiyle, `skipped:typed`) NPC tarafından normal cevaplandı ("Ödeme mi? Bu dert için ücret konuşmadık...").
- Zack s35, "Ruvçina'ya yardımın için sana 1 bakır bahşiş vereyim mi diye soruyorum": anlatı "Ne kadar vermek istediğini yazar mısın?" ama satırda 1 bakır yazıyor. Kod: soru olduğu için `coin_in` 0 döner ("söz, teklif, soru... 0", front_proposal.py:240-241, 391-402); `economic_actions._well_formed` `amount_required` döner (economic_actions.py:279-283). Tasarım gereği ama metin satırla çelişiyor.

**B-8 (ORTA, doğrulandı kod): kapı adı satırda yazılı, "hangi kapı?" diye soruluyor.**
- Arven s42: "Gizli Taş Kapının kilidini yeniden açmayı deniyorum." Anlatı "Hangi kapı veya nesneyle ne yapmak istediğini belirt."
- Arven s44: "Açtığım gizli taş kapıdan içeri giriyorum." aynı cevap.
- Kod: `exploration.py:769-799`: serbest satırda fiil kalıbı `kilidi ac\w*` ("kilidini" eşleşmez) ve `\b(?:aciyorum|ac|open\w*)\b` ("açmayı" eşleşmez); "içeri giriyorum" için fiil kalıbı yok. Fiil bulunmayınca kapı adı satırda olsa bile genel soru dönüyor. Kod okuması, çalıştırılmadı. Oyuncu her seferinde `/explore door ...` komutuna döndü (Arven s43, s45). Rota etiketi `front:attempt` / `fallback:invalid`; asıl karar `exploration.py` kelime kurallarında.

**B-9 (ORTA, doğrulandı kayıt + kod): "tekerlek izlerini takip ediyorum" bir kişi takibi gibi cevaplandı.**
- Arven s13: "Kaybolan kervanları aramak için yola devam edip tekerlek izlerini takip ediyorum." Rota `front:unclear`, sahip `everyday_action`. Anlatı "Kalabalığın içinde gözünü bir an ayırınca izini kaybediyorsun; kimin peşinde olduğunu artık seçemiyorsun." Zar yok, model yazısı değil (kaynak kaydı yok, metin sabit).
- Kod: `everyday_actions._FOLLOW = \b(?:pesin|pesine|arkasindan|takip)\b` (everyday_actions.py:31); `follow` türü kişi bulamazsa sabit "izini kaybediyorsun" satırı (142-144). "takip" kelimesi izi de, kişiyi de eşliyor. Kadir'in "kaybolan kervanlar" merak izini bozan satır (madde 28-29); oyuncunun yanlış anlaşılan hamle şikâyetiyle örtüşüyor.
- Model "unclear" dedi, kelime kuralı karar verdi: etiket ile motor kararı ayrıştı.

**B-10 (ORTA, doğrulandı kayıt; kod önceki defterde): anlatıdaki eşya motorda yok (D-229, D-227).**
- Zack s45 "askıdaki kalkanı gizlice çalmaya çalışıyorum" zar başarılı (16/15) ama "para eden bir şey bulamıyorsun." (defter D-229). Kayıttan doğruladım: sahip `theft empty`, cevap `bold_acts.py:82` sabit satırı.
- Arven s2 "Işık (Light) büyüsü yapıyorum": Acrobatics 18+2=20/15 `success` zarı; anlatı "Işık sabit kalıyor ve gün ışığında bile fark edilir biçimde..." büyünün etkisini modelin uydurduğu (defter D-227). Kayıttan doğruladım: rota `front:unclear`, sahip `skill_check`, anlatı kaynağı `qwen`.
- Bunlar defterde var, tekrar araştırmadım; yalnız kayıtla doğruladım.

**B-11 (DÜŞÜK, doğrulandı kayıt + kod): aynı satır, farklı ön okuma etiketi; Python düzeltiyor.**
- "Silah askısındaki bir kalkanı gizlice çalmaya çalışıyorum." Zack s41, s44, s46 `front:attempt`; s50 `front:speak_to`; s25 benzer satırda `front:unclear`; hepsinin sahibi `theft`. Etiket farklı, motor kararı aynı: game.py:19178 ve `bold_acts.is_act_not_talk` ("an act stays an act", D-098/D-099), ayrıca game.py:19336-19341. Tasarım gereği çalışıyor; oyuncu etkisi yok. Etiketin tek başına güvenilmez olduğunu gösteriyor.

**B-12 (ORTA, doğrulandı kayıt + kod; defterde D-225): açık alanda saklanma.**
- Zack s38 (`skipped:typed`, Stealth 12/15 başarısız, anlatıda hazır "Saklanma girişimin başarısız olur; Ruvçina seni fark eder."), s39 (`front:attempt`, 9/15 başarısız), s49 (`front:attempt`, 23/15 BAŞARILI "Gizlenme girişimin tutar."). Siper şartı yok sayıldı. Kaynak: `_roll_line` (game.py:14693-14696). Defterde D-225, yalnız kayıtla doğruladım.

**B-13 (DÜŞÜK, doğrulandı kayıt): Zack s14 `fallback:failed` + `skill_check` + NPC konuşması.**
- Pazarlık satırı: Persuasion 3+1=4/15 başarısız; arşivci "on dört bakırın üstüne tek kuruş koymam" dedi: zar ile anlatı uyumlu. Not: ön okuma başarısızken zar yine de atıldı (kelime kuralları), sorun yok.

### Tutarsız olmayan, doğruladıklarım (kapı kapama)
- Zack s30 hırsızlık (D-224): cüzdan 2400 -> 2407, kayıtla doğrulandı (rota `front:bag`, `theft stolen`).
- Zack s43 `Intimidation` başarısız 7/15: anlatı uyumlu (başarısızlık).
- Zack s14, s21, s22, s31, s43: başarısız zarlar, anlatı başarısızlıkla uyumlu.
- Arven yolculuk turları (`/travel`): motor sahipli, zar sonucu ile metin uyumlu (Survival 7/15 başarısız -> "Yönünü karıştırdın").

---

### Öneri satırları (A, B)

| Başlık | Önem | Kök neden | Çözüm yönü (kod yok) |
|---|---|---|---|
| NPC konuşma cevabı 240 token sınırında kesiliyor, hazır "bilmiyorum" satırı konuşuyor | YÜKSEK | Konuşma çağrısı `num_predict` 240 (game.py:8327); kesilen cevap atılıyor (model_chain.py:380-383); fallback `immersive_unknown` (interaction_adventure.py:979-1030). 26 konuşma turunun 4'ü | Sınırı artırmayı ya da kesilen cevabı tek kez daha yüksek sınırla yeniden istemeyi ölç; kesilme nedenini günlüğe yaz (`reason`); hazır satırın "bilmiyorum" değil sahneye uygun bir satır olması. PARALEL DAL (konuşma yolu) |
| Tahmin: "bahşiş veriyorum" mektubu teslim edip görevi bitiriyor | YÜKSEK | Ön okuma rehberi (front_proposal.py:197-199) + `_front_hand_over` item boş ve vadesi gelmiş koli (game.py:19841-19870) | Satırda para/bahşiş geçiyorsa ve koli adı geçmiyorsa teslimi atla ya da kullanıcıya sor; item boşken koli seçimi için ek koşul. Para/kayıt/Geri Al'a dokunur: bağımsız inceleme. PARALEL DAL (D-109) |
| Zar başarısı konuşma anlatısına ulaşmıyor, başarı/başarısızlık aynı cümle | YÜKSEK | Konuşma cevabı zarı bilmeden yazılıyor; `_states_the_failed_check` yalnız başarısızlık, yalnız genel yol (game.py:14717; 9013-9115) | Zar sonucunu konuşma çağrısına ya da sonrasına bağla; başarıyı ters anlatan metni de denetle. PARALEL DAL (D-172, D-226) |
| Ön okuma kullanılamaz cevap verince görev kabulü ve şehir dışı yürüyüşü kayboluyor | YÜKSEK | `fallback:failed` (game.py:19225-19229); eski zincir daha az yetenekli; 4 turda 397-523 jeton, girdi 8.7-12 bin | Neden günlüğe (şema mı, kesilme mi) yazılsın; ön okuma başarısızsa teklif kabulü için yedek (açık teklif var + "kabul" kelimesi) düşünülsün. PARALEL DAL (game._front_step) |
| Aynı "kesesini inceliyorum" etiketi biri "kapı yok", biri hırsızlık | YÜKSEK | `bag` etiketi + `_SOMEONE_ELSES_PURSE` sonrası satır başka yollara düşüyor (game.py:20129-20135, grounded_action.py:2046) | Başkasının kesesi + "inceliyorum" için tek, açık bir yol (betimle, para el değiştirme); "kapı yok" cevabı kaldırılsın. PARALEL DAL (D-177, grounded_action) |
| `reached_model` etiketi yanıltıcı (D-237 yanlış okuma) | ORTA | `front_proposal.begin` varsayılanı `skipped:typed`; çağrı sayısı ayrı dosyada | Günlüğe "konuşma çağrısı yapıldı/başarısız" alanı; D-237 satırı düzeltilsin (s5-7 modele gitti, s4 ve s12 kesildi) |
| "Başarısız olur" öneki ile akıcı başarı anlatısı çelişiyor | ORTA | `_roll_line` önek + model metni (game.py:14701-14727) | Önek ekliyorsan model metnini başarısızlıkla uyumlu yeniden yazdır ya da yalnız önek göster |
| Hazır "bilmiyorum" + Python iş şartları çelişiyor | ORTA | `terms_to_add` her zaman ekliyor (game.py:23457, 23498; town_knowledge.py:673) | NPC cevabı şartları reddediyorsa ekleme yerine cevabı şartlara uyduracak tek çağrı |
| "Takip ediyorum" izi de kişi gibi okunuyor | ORTA | `_FOLLOW` kalıbı (everyday_actions.py:31, 142-144) | Kişi bulunamazsa sabit "izini kaybediyorsun" satırı yerine ön okumanın etiketine ya da model anlatısına bırak |
| Para sorusu "kime vermek istiyorsun?" diye cevaplanıyor | ORTA | `economic_route` geçersiz alıcıyla `npc_unknown` (front_proposal.py:179-185; economic_actions.py:53) | Soru işareti/ücret sorusu için ekonomik rotaya girme; "ne kadar" sorusunu satırda tutar varsa sorma |
| Kapı adı yazılı, "hangi kapı?" soruluyor | ORTA | `exploration.py:769-799` fiil kalıbı dar ("kilidini", "açmayı"); "içeri giriyorum" yok | Fiil köklerini genişlet; kapı adı tek ve görünürse fiil yoksa sor ya da geçişe yönlendir |
| Etiket adı: `skipped:empty` aslında eğik çizgi komutu; 5 rotasız uç nokta günlük dışı | DÜŞÜK | front_proposal.py:19198 adı; api/main.py uç noktaları `log_turn` çağırmıyor | Etiket adı netleşsin; rotasız uç noktalar günlüğe kısa kayıt |
| Arven s48 "söylentiler belirsiz" kör nokta | DÜŞÜK | `_UNVERIFIED_LORE_RESPONSE` (game.py:12748) | İlan panosu/iş listesi varsa söylenti yerine oraya yönlendir (Kadir kararı) |

---

## C

Soru: oyun neden yaratıcı değil? Yalnız okuma yapıldı; kod, test, belge değişmedi; Haiku/Gemma çağrılmadı; anahtar dosyaları açılmadı.
Kod: `C:\Users\Kadir\Desktop\AI-DND-oynayis-notlari` (origin/main 1d6b7c89). Kanıt: 2026-11-15 oynayışı, Zack 52 + Arven 48 = 100 tur.
Kısaltma: z = Zack seq, a = Arven seq. Tur başına model çağrısı `route-log.usage.jsonl`dan (calls/failed/providers), turun yazarı `local-play.sqlite3` içindeki `campaign_history_sources.narration_source`tan alındı (100 turun 100'ü zamanla eşleşti). Ara tablolar: `w\joined2.json`, `w\src.json` (aynı klasörde).
Not (paralel dallar): D-172, D-177, D-109 dalları game.py'nin konuşma/okuma yollarını, grounded_action.py ve local_dialogue.py'yi değiştiriyor. Aşağıda game.py:23155-23440 (konuşma sonrası temizlik + yedek zinciri) ve local_dialogue.py'ye değen bulguları ayrıca işaretledim; çakışma riski var, doğrulamadım.

### Ölçüm özeti
- 100 turdan 27'si NPC konuşması (`experimental_attributed_speech`/`unverified`). Bunların 6'sı (%22) Python yedek satırıdır: z4, z12, z22, z38, a4, a48. (narration_source = `deterministic_fallback`; 8 yedekten 6'sı konuşma, 2'si z39/z49 saklanma satırı.)
- Konuşma yedeklerinin metinleri Python tablolarında birebir bulundu: z4 "Benim işim değil, bilmiyorum.", z12 "Duymadım, bilmiyorum.", a4 "Bilmem. Başka bir şey var mı?" = `interaction_adventure.py` `_UNKNOWN_LINES` (12 satır); z22 "Sen bilirsin.", z38 "Peki." = `_HEARD_LINES` (8 satır); a48 = `game.py:12749` `_UNVERIFIED_LORE_RESPONSE`.
- Aynı oyunda modelin yazdığı "bilmem" türü cevaplar da var: z5, z6, z7, z26, a5, a7, a12 (model çağrısı başarılı, Haiku).
- Haiku: 99 çağrı kaydı (91 cevap, 8 "skipped"). Gemma kaydı bu günde 0.
- Yedek sayımı tam değil: 54 turun narration_source'u boş (arıza değil, bu yollar kaynak yazmıyor: varış anlatımı, hırsızlık/gizlenme sonuçları vb.). doğrulandı (sayı), neden boş: doğrulanmadı.

### C-1 [KRİTİK] NPC cevabı 240 token sınırında kesilip atılıyor, yerine Python "bilmiyorum" geliyor
Kanıt:
- Konuşma çağrısı `num_predict: 240` ile gidiyor (`game.py:8316-8328` `_EXPERIMENTAL_NPC_SPEECH_OPTIONS`; fiyat pazarlığı varsa 400, `game.py:9924`). Haiku'ya aynı sayı `max_tokens` olarak geçiyor (`api/model_chain.py:102-103` `_max_tokens`, `haiku_body`).
- Yanıt sınırda kesilirse "asla cevap sayılmaz", sonraki sağlayıcıya geçilir (`model_chain.py:377-383` `_for_the_game`, D-141).
- `model-usage.jsonl` 2026-11-15: 8 "skipped" kaydı; bunlardan dördü tam 240 çıktı token'ı (sıra 8, 16, 31, 64). route-log.usage'ta aynı sayıda 8 `failed`. Zaman/sıra eşlemesiyle bu dördü z4, z12, z22, a4 turlarına denk geliyor; yani NPC yedek satırının geldiği 4 turun 4'ü.
- Bu 4 turda Gemma kaydı yok (yerel model ya cevap vermedi ya da çalışmıyordu); sonuçta `game.py:23299-23311` yedek zinciri devreye girdi: `_job_fallback` / `_town_fallback` / `interaction_adventure.immersive_unknown`.
- Kod yorumu: "The model is never retried" (`game.py:7430`). Yeniden deneme yok.
Sonuç: Kadir'in "bilmiyorum" şikâyetinin en az 4 turluk kısmı modelin bilgisizliği değil, kesilen JSON. doğrulandı (240 = 240 eşleşmesi, 4/4 zaman eşleşmesi). Kesilmenin Haiku'nun fazla konuşkan olmasından mı, JSON alanlarının (spoken_text + stage_direction + threat + commitment) birikmesinden mi geldiği: doğrulanmadı (ham yanıt kaydedilmiyor). Yerel Gemma'nın neden cevap vermediği: doğrulanmadı.
Dal çakışması: yedek zinciri game.py:23299-23440 (D-172/D-177/D-109 yolu); `model_chain.py`, `ollama_adapter.py` bu dallarda anılmadı.

### C-2 [YÜKSEK] Python "bilmiyorum" tabloları genel, bilgiden bağımsız ve bazen çelişkili
Kanıt:
- `immersive_unknown` (`interaction_adventure.py:1016-1035`): soru ise 12 satırlık tablodan, soru değilse 8 satırlık "duydum" tablosundan seçer; seçim `npc id|oyuncu metni` özetiyle; NPC'nin bildiği hiçbir şeye bakmaz.
- `_town_fallback` (`game.py:8917-8926`) yalnız "iş arıyorum" ya da "ne var ne yok" sorularında kasaba ipucu verir; "şehir nasıl", "görev nereden alırım" gibi sorularda None döner ve düz "bilmiyorum" gider.
- z4 "Bu nasıl şehir, anlatır mısın?" -> "Benim işim değil, bilmiyorum." (D-101'in aynısı, z4'te model hiç yazmadı).
- z12 çelişki: "Duymadım, bilmiyorum." hemen ardından "Mektup Ruvçina eline gidecek... Ücret 14 bakır." Model çağrısı 0; iki parça Python'dan (ikinci parça iş-şartı eki; tam kaynağı: doğrulanmadı, `town_knowledge.terms_to_add`/`job_reply` şüphesi).
- z22 "Sen bilirsin." ve z38 "Peki." sorudan bağımsız canlı konuşma yerine kalıp.
- Aynı NPC'ye iki kez aynı satır verilmemesi `memory` metninde arama ile yapılıyor (`immersive_unknown` son satırı); çeşitlilik 12/8 ile sınırlı.
doğrulandı.

### C-3 [YÜKSEK] Prompt modeli birçok yerden "bilmiyorsan bilmediğini söyle" diye yönlendiriyor
Kanıt (hepsi dosya:işlev):
1. `game.py:8611` `_SPEECH_ANSWER_RULES`: "Biliyorsan söyle, bilmiyorsan bilmediğini ... tam bir cümleyle söyle"; "Kısa cevap yeterlidir"; "yeni kişi, yer veya olgu uydurmadan"; "yeni kilit, şart veya ücret uydurma".
2. `game.py:9013` `_experimental_speech_note`: "Sıradan birisin, herkese yardım etmek zorunda değilsin"; "Reddetmek için ... nedenin olsun"; iş arayana "yoksa bilmediğini söyle".
3. `town_knowledge.py:403` `role_note`: her NPC için `npc_roles.json` "Bilmediğin konular: ..." (2 tane) + "Bunlar sorulursa bilmediğini söyle; ayrıntı uydurma". Örn. ROLE003 bilinmeyen: "Kent genelindeki bütün erzak fiyatları". 30 rolün 30'unda `unknown_topics` var. Yani "şehir nasıl" gibi kent geneli sorular rol tarafından zaten "bilmediğin konu".
4. `town_knowledge.py:415-453` `speech_note`: bilinen şey yoksa "bilmediğini söyle" (satır 447); sonuna "Bunların dışında kişi, yer veya iş adı uydurma" (satır 450).
5. Dar `is_closed_mouthed` (`town_knowledge.py:71`, %15): NPC "yabancılarla konuşmak istemiyorsun ... kısa kes" talimatı alır.
6. Anlatıcı prompt'u (`game.py:14231`): "bilmediğini sade biçimde söyle".
Yani yönlendirme çoğunlukla "uydurma" tarafında; "tahmin et, makul bir şey söyle, bir yere yönlendir" yönünde hiçbir cümle yok (yalnız `_SPEECH_ANSWER_RULES` içinde "bir insani dokunuş", "esprili" var).
doğrulandı (metinler okundu). Etkisinin ne kadar olduğu: doğrulanmadı (model çağrısı yapılmadı).

### C-4 [YÜKSEK] Modelin dünyadan aldığı bilgi çok az; iki iz oyunda hiç motor verisi değildi
Model NPC cevabında şunları alır (`game.py:9120-9199`, `town_knowledge.py:178-221`):
- En çok 5 madde ve 600 bayt (`MAX_ITEMS=5`, `MAX_BYTES=600`): açık iş/dert ipuçları (`public_line`), son kapanan olaylar, en çok 1 söylenti (`town_rumours.rumour_for`, yalnız açık "trouble" kayıtlarından), mekan adı + türü ("Ad (han)"). Mekan açıklaması, kişi listesi, kent tarifi yok.
- Kimin ne bildiği kampanya tohumundan hash ile (`_coverage`, `place_coverage` 80%); yani bazı NPC'ler bir şey bilmez; %15'i kapalıdır.
- Sahne: yalnız `visible_scene_facts`; son 4 konuşma çifti (`_NPC_SPEECH_KEEP = 4`), son 4 oyuncu cümlesi, "az önce söylediklerin" son 3 satır (120 karakter).
Kervan ve mahzen izleri:
- "Bu sabah yolun kenarında iki kervan kaybolmuş diyorlar" (a12) motor verisinde yok: `content`/`ai-dnd` içinde "iki kervan"/"kaybolmuş kervan" metni bulunmadı (yalnızca ambient bir "kervan duraklamış" satırı var). Yani cümleyi model üretti. Bu, modelin yaratıcılık yaptığı bir tur; hemen sonrasında oyun bunu takip edemedi: a13 "izleri takip ediyorum" -> `everyday_actions.py:143` sabit satır ("izini kaybediyorsun"), a14 "Ormana yürüyorum" -> `timed_gameplay.py:448` "Oraya giden bir yol bilmiyorsun." Model uydurdu, motor yok saydı.
- Mahzen: yalnız `local_adventure_catalog.py:21` / `local_exploration.py:29` içinde (VAULT "Eski Mahzen"). `content/world/town_threads.json` içinde "mahzen" 0 kez geçiyor; hiçbir NPC söylentisi gizli kapıdan söz edemiyor. Kadir kapıya `/explore` düğmeleriyle ulaştı (a40-a46), NPC'lerden duyarak değil. doğrulandı (grep).
Sonuç: NPC'nin "bilmediği" şeylerin çoğu gerçekten kendisine verilmeyen şeyler.

### C-5 [ORTA] Anlatıcı ve varış anlatımı sıkı sınırlı; uzunluk ve konu kesiliyor
Anlatıcı (`game.py:15646` `system_prompt` + `NARRATOR_VOICE` 15638; kullanıcı prompt'u `game.py:14255-14322`):
- Yalnız şimdiki zaman (-dı, -mıştı yasak), oyuncu adına his/söz yok, "Önce oyuncunun denediği şeyin sonucunu anlat; sahneyi baştan tarif etme", "Sahne verisinde geçmeyen koku veya yiyecek ekleme", "sıradan turları uzatma", "yeni NPC/konum yalnız izinle", "Events çoğu turda boş", "Her yeni öneri kategori anahtarı + Python reddederse cümle düşer".
- Uzunluk: "doğrudan sorulara özlü; küçük eylemde 1-2 paragraf; olağan 2-5 paragraf".
- Ayar: `temperature 0.35, num_predict 700, repeat_penalty 1.15` (`game.py:14333`). Bu değerler yerel Qwen/Gemma içindir. Haiku yolunda sıcaklık hiç gönderilmiyor ("Haiku 5.5 non-default value 400 verir", `model_chain.py:185`), `effort: low`, `thinking: disabled` (`haiku_body`). Haiku'nun varsayılan sıcaklığı: doğrulanmadı.
- Geçmiş: `recent_dm_narrations[-8:]`, her biri 240 karakter ("yalnız tekrar etmemek için").
Varış (`arrival_narration.py:24-28` `RULES`, `_shaped` 97-103): ilk ziyarette en çok 4, dönüşte 3 cümle; "Havadan söz etme"; yeni kişi/eşya/çıkış ekleme; tırnak içi konuşma yazılırsa cümle silinir; modele yalnız yer adı + tarif + özellik + oradakiler + önceki anlatımın son 400 karakteri verilir; `num_predict 250, temperature 0.6`. Model beşinci cümleyi yazsa bile `sentences[:limit]` kırpar.
Oyunda ölçüm: model yazılı konuşma cevaplarının medyanı 172 karakter, tırnak içi söz medyanı 92 karakter; 21 cevaptan 6'sında söz 60 karakter altında, 2'sinde tek cümle. Varış/bakış anlatımları 1-6 cümle (a10 yalnız 64 karakter).
doğrulandı (kod okundu, sayılar oyundan).

### C-6 [ORTA] Şablon sonuç satırları ve tekrarlar
- Hırsızlık yakalandı: `bold_acts.py:74` `_CAUGHT` 3 satır; "eli boş": `_NOTHING_THERE` 3 satır. Oyunda aynı satır z25, z41, z46, z50 (4 kez "Ne yaptığını sanıyorsun sen?"), z24/z44 (2), z40/z45 (2). Bu turlarda model yalnız sınıflayıcıydı (calls=1), anlatıyı yazmadı.
- Tam aynı metin gruplarına giren tur: 20/100 (8 grup): hırsızlık 3 grup, yolculuk sistem satırları 3 grup (a16/a20/a28, a17/a22/a24, a21/a29), "Hangi kapı veya nesneyle..." (a42/a44), "Gizli Taş Kapı: girişimin sonuç verdi" (a43/a45). Yakın tekrar (benzerlik >= 0.8): z9/z23, z19/z37, a41/a43, a41/a45.
- Oyuncu da aynı eylemi tekrarladı (hırsızlık 4 kez, `/travel continue` 5 kez); tekrarın bir kısmı oyuncudan, bir kısmı tabloların küçüklüğünden. Oranı ayırmak: doğrulanmadı.
- Üç tura "Sen: “...”" oyuncu yankısı önek olarak eklendi (z43, a2, a47; `game.py:20938`); anlatıyı uzatan ama bilgi katmayan satır.

### C-7 [ORTA] Modelin yazdığını sonradan silen/kısaltan/değiştiren denetimler (konuşma yolu)
Sırayla (`game.py:23155-23440`): `normalize_bound_speech_label` -> `_clean_npc_speech` -> `_ground_local_place_recommendation_reply` -> `strip_player_echo` -> `drop_ungrounded_prop_sentences` (sahnede olmayan eşya cümlesi düşer) -> `without_no_name_claim` -> `without_false_presence` -> `_is_explicit_name_led_gesture_line` (bütün söz boşalabilir) -> `_without_lines_already_said` -> `only_what_recognition_backs` -> `_settle_spoken_commitment` / `_with_only_backed_money` (para/söz iddiası temizlenir; temizlik para dışı iş cümlesini silebilir) -> `unverified_history_echo`, `world_updates`/`lore_claims` varlığı, `safe_narration` (`interaction_adventure.py:1038`) -> `finalize_narration` (`game.py:15079`) -> `_is_stock` ile "stok satır" ise `_person_fallback`.
- Şema/şekil hatasında (`valid_speech_packet` False: uzunluk > 600, fazladan anahtar) tüm cevap atılıp yedek zincire gidiyor (satır 23287-23290).
- Para/eşya iddiası temizleyicisi: `town_knowledge.without_unbacked_money` (`town_knowledge.py:544`); varış anlatımında da çalışır (`arrival_narration._shaped`).
- Bu denetimlerin oyunda kaç turda tetiklendiği ölçülemez: kayıt `AI_DND_SPEECH_DEBUG` ortam değişkeniyle yazılıyor (`game.py:8333`), bu oynayışa ait iz dosyası kanıt klasöründe yok; ham model yanıtı hiçbir yerde saklanmıyor. Ölçülebilen tek alt sınır: yedeğe düşen tur = 8 (konuşmada 6). z22 ve z38 turlarında model çağrısı başarılıydı (calls=1, failed=0 / z22'de failed=1 ayrı) ve yine de Python satırı gösterildi; hangi denetimin attığı: doğrulanmadı.
- Kırpılma değil "tam red" olduğuna dikkat: bu zincir cümle bazında düzeltmekten çok, bir şey tutmazsa bütün cevabı `immersive_unknown` ile değiştiriyor (`game.py:23336-23348`).

### C-8 [DÜŞÜK] Borç satırlarında düzeltme
- D-237 satırı "Zack seq 4-7 ve 12 modele hiç gitmedi (`skipped:typed`)" diyor. `skipped:typed` ön-sınıflayıcının atlandığını gösteriyor, konuşma çağrısının değil (`front_proposal.py:554-555`, `game.py:19192`). route-log.usage'a göre z5, z6, z7 Haiku'ya gitti ve cevap aldı (calls=1, giriş 5073-5565 token, çıkış 145-194); modele gitmeyen yalnız z4 ve z12 (ikisi de 240 sınırı, bkz. C-1). doğrulandı.
- D-101 (2026-11-14 oynayışı) bu kanıt klasöründe yok; yalnız aynı kalıbı (z4) gördüm. D-101 için ham kayıt: doğrulanmadı.

### Cevaplar (kısa)
1. "bilmiyorum" cevaplarının yazarı: 3 Python (z4, z12, a4) + 1 Python lore satırı (a48); 7 model (z5, z6, z7, z26, a5, a7, a12). Prompt "bilmiyorsan söyle" yönlendiriyor (C-3). Modele verilen: en çok 5 madde/600 bayt iş/dert/söylenti/mekan adı (C-4); gizli tutulan: kent tarifi, mekan açıklamaları, kervan/mahzen izleri, rastgele %15 kapalı NPC.
2. Prompt'lar: NPC konuşması `game.py:8611`, `9013`, `town_knowledge.py:415`; anlatıcı `game.py:15646`; varış `arrival_narration.py:24`. Ayarlar: konuşma 0.7/top_p 0.8/num_predict 240; anlatıcı 0.35/700; varış 0.6/250 (yerel); Haiku: sıcaklık yok, effort low, thinking disabled, aynı num_predict (C-5). Geçmiş: 4 konuşma çifti, 8 anlatım x 240 karakter, varışta 400 karakter.
3. Python satırı oyuncuya ulaşma: 100 turda 8 yedek + 11 sistem + 9 şablon (hırsızlık/boş) ; NPC konuşmasında 6/27 (%22). Tam aynı metinli 20 tur.
4. D-101 türü kısa cevap: önce yedek satır (C-1/C-2), sonra "kısa cevap yeterlidir" + role_note, sonra varış/anlatıcı cümle sınırı (C-5).
5. Denetim sayısı: ölçülemez (C-7); alt sınır 8.

### Öneri satırları (C)
| Başlık | Önem | Kök neden | Çözüm yönü |
|---|---|---|---|
| NPC cevabı 240 token sınırında kesilip "bilmiyorum"a dönüşüyor | KRİTİK | `_EXPERIMENTAL_NPC_SPEECH_OPTIONS.num_predict=240` Haiku `max_tokens`ına da gidiyor; kesik cevap atılıyor, yeniden deneme yok, yerel model yok/yanıtsız | Haiku konuşma çağrısına ayrı, geniş token sınırı; kesik cevapta bir kez daha dene; ham yanıtı/yedek nedenini kaydet; yedek satır son çare olsun |
| Python yedek "bilmiyorum/Peki" tabloları bilgiden bağımsız, z12'de çelişkili | YÜKSEK | `immersive_unknown` 12+8 sabit satır; `_town_fallback` yalnız iş/ne var ne yok sorusunda çalışıyor | Yedek önce NPC'nin bildiği maddeden ya da kent ipucundan kurulsun; "bilmiyorum" ile iş şartı aynı cevapta birleşmesin |
| Prompt'lar "bilmediğini söyle" der, "makul tahmin et/yönlendir" demez | YÜKSEK | `_SPEECH_ANSWER_RULES`, `role_note` (30 rolün hepsinde bilinmeyen konu), `speech_note` | Kent geneli sorular rolün "bilmediği" sayılmasın; bilmiyorsa bir sonraki kişiye/yere yönlendirme istensin; Kadir onayı gerekir (içerik kararı) |
| NPC'ye verilen dünya bilgisi çok dar; kervan/mahzen izleri motor verisi değil | YÜKSEK | 5 madde/600 bayt, mekan yalnız ad+tür, söylentiler yalnız açık "trouble"dan; mahzen hiçbir söylentide yok; modelin uydurduğu iz için motor karşılığı yok | Kent tarifi ve gizli yer/olay söylentisi tabloları; modelin önerdiği izi kayda alıp sonraki turda takip edilebilir kılmak (tasarım kararı) |
| Anlatıcı ve varış kuralları kısa ve çekingen | ORTA | 4/3 cümle sınırı + "havadan söz etme" + tırnak cümlesi silme + 400 karakter geçmiş; Haiku'da sıcaklık ayarlanamıyor | Varış sınırını ve yasakları gevşetmeyi değerlendir; Haiku için ayrı prompt/ayar (qwen3:8b için yazılmış kurallar bire bir taşınmış) |
| Şablon sonuç satırları az ve tekrarlı (hırsızlık 3 satır, yolculuk sistem satırları) | ORTA | `bold_acts._CAUGHT/_NOTHING_THERE`, yolculuk sistem mesajları sabit | Tabloları genişlet ya da bu sonuçları model anlatımına aç; tekrar sayacı ekle |
| Konuşma temizlik zinciri hangi cümleyi sildiğini kaydetmiyor | ORTA | `AI_DND_SPEECH_DEBUG` varsayılan kapalı, ham yanıt yok | Oynayış sırasında hafif sayaç/iz (hangi denetim tetikledi); yoksa yaratıcılık kaybı ölçülemez |
| D-237 satırındaki "modele hiç gitmedi" yanlış okuma | DÜŞÜK | `skipped:typed` ön-sınıflayıcı etiketi | D-237 metni düzeltilsin (z5-z7 modele gitti; yalnız z4, z12 gitmedi) |
