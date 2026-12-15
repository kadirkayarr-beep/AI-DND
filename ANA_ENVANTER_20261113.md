# ANA ENVANTER (2026-11-13): onaylanan ya da istenen her iş, tek listede

Amaç: Kadir'in "eksik bir şey olmasın" isteği. Planlar arasında düşen iş kalmasın. Bu liste yeni oturumun tasarım konuşmasına resmi girdidir.
Durum kodları: VAR = oyunda çalışıyor; KODDA = kod var, oyunda görünürlük doğrulanmadı; YOK = hiç yok; KARAR = Kadir'in cevabı bekleniyor; DONUK = Kadir yeniden tasarım bitene kadar dondurdu.
Kaynaklar: `OYNAYIS_NOTLARI_20261113.md` (A–V), `OYNAYIS_NOTLARI_20261112.md` (6–8), `PROTOTIP_ENVANTERI_20261113.md` (33 madde), `UI_KURULUM_AKISI_TASARIM_20261112.md`, `KESME_SONRASI_TASARIM_20261112.md`, `YOL_HARITASI_20261112.md`, `KARAR_LISTESI_20261112.md`, `UI_BILINEN_KIRIKLAR_20261111.md`, `ON_INCELEME_PLANI_20261112.md`, `ARAYUZ_KALITE_KURALLARI_20261113.md` (bölüm 1 ui-a dalında CLAUDE.md'ye eklendi, commit 7d61ee5e, push edilmedi). `KESME_SONRASI_TASARIM_20261112.md` içinde iki kural geçerli: "havuz" (altı alt proje havuzda durur: ekranlar, kimlik, dünya, pazar, atmosfer, uzaktan erişim; aşamaya yalnız son kapının gösterdiği işler girer) ve "tavan" (bir aşamada en çok beş parça; altıncı için biri havuza döner ya da Kadir onaylar).
Doğrulama notu: bu liste belgelerden derlendi; yalnız ★ işaretli satırlar koda bakılarak kontrol edildi. Gerisi belge iddiasıdır, yeniden tasarım oturumu başlamadan koddan teyit edilmelidir.

## 0. Üst ilkeler (Kadir)
1. Motor hakem, model yazar: motor kural, zar, para, zaman, kayıt, doğrulama; model iş, söylenti, NPC cevabı, sahne metni önerir, motor doğrular ve kaydeder. Hazır metin yalnız yedek ve örnek.
2. Ana fikir tüm arayüze uygulanır; her örnek tek tek söylenmez.
3. Hız kuralları askıda; kalite önde. Güvenlik ve "Dokunulmaz" listesi sürer.
4. Çizgi altı işler (E–J, beş panel) yeniden tasarım bitene kadar dondurulmuş.
5. Motor dalı PR #34: CI yeşil olunca birleşir. ui-a ve portre dalları yeniden tasarımdan sonra.
6. Üç ayrı iş, aynı anda yürümez: (a) yeniden tasarım, (b) atmosfer/efektler, (c) "motor hakem, model yazar". Sıra: tema kontrol seti ve ekranlar → para hatası (H, madde 5.1) ve han girişi (I, madde 5.2) → "motor hakem, model yazar" için ayrı tasarım belgesi → en son efektler.
7. Tema kontrol seti tek bir galeri sayfasında, gece ve gündüz temasında gösterilir. Kadir ekran görüntüsünden onaylamadan hiçbir ekrana geçilmez.
8. Her ekran `CLAUDE.md` "Arayüz işi" bölümünün bitti tanımına göre biter (hedef resim, 1440 ve 390 px görüntü, 8 madde, "Kısayol:" satırı, tek ekran tek oturum, ayrı göz, Kadir kabulü).

## 1. Yeniden tasarım (yeni oturum, ilk iş tasarım konuşması)
| # | İş | Durum |
|---|---|---|
| 1.1 | Tek tema kontrol seti: seçici, kart seçimi, sayaç, rozet | YOK |
| 1.2 | Karakter yaratma SS1–SS12 baştan (Kadir: "slop") | YOK |
| 1.3 | Karakter/Dünya/Görünüm modalları: kitap sayfası çerçevesi, gerçek başlık, yapışkan ✕ | YOK |
| 1.4 | Kayıt bildirimi: küçük, sağ üst, solarak kaybolan | YOK |
| 1.5 | Dinlen düğmeleri yalnız Dünya → Çatışma → "Karakterinin kökeni" (SS20); sağ paneldeki yinelenenler kalkar | YOK |
| 1.6 | Faz 0 mevcut haliyle "no-go" | DURUM |

## 2. Ana menü ve giriş
| # | İş | Durum |
|---|---|---|
| 2.1 | Kapak girişi ("Aç"/"Dokun") müziği başlatır, yaratımda sürer | YOK |
| 2.2 | Logo yavaş sürekli döngü (hareketi azalt, gizli sekme, pil tasarrufunda durur) | YOK |
| 2.3 | "UNWRITTEN GERÇEK OYUN" → "Unwritten"; "GERÇEK KAMPANYA", slogan, "Defter numarası/Yolculuk sürüyor" şeridi kalkar; yer adı büyür | YOK |
| 2.4 | Eski GateSoundControl kalkar | YOK |
| 2.5 | Ayar dişlisi (sağ alt): ana menü, yaratım, oyun içi | YOK |
| 2.6 | Dişli içeriği: arayüz tuş sesi, müzik açık/kapalı, müzik sesi, renk teması | YOK |
| 2.7 | Ana ekran siyah açılıyor (SS13) | YOK, hata |
| 2.8 | Ana ekran durumları: kampanya yok / tek / çok (kitap rafı listesi) | KODDA? (belge) |
| 2.9 | Macerayı sil: `window.confirm` → temalı onay (Vazgeç varsayılan, Esc, alertdialog) | YOK |
| 2.10 | KARAR VERİLDİ (Kadir, 2026-11-13): ana menüden çıkınca ve karakter yaratma bitince müzik kapanır; oyun içinde varsayılan kapalı, dişliden açılır | YOK |
| 2.11 | Ana menü müziği dosyası Kadir'in `Nordisk Ritual.mp3` (sıkıştırılacak, kaynak notu) | KODDA? |
| 2.12 | Yeni macera basınca müzik kesiliyordu (A bulgusu) | YOK, hata |
| 2.13 | Logo animasyon döngü dikişi, WebM/Safari yolu | KODDA? |

## 3. Karakter yaratma (kesme çizgisi üstü, hâlâ geçerli kararlar)
| # | İş | Durum |
|---|---|---|
| 3.1 | Adım sırası Tür → Sınıf → Geçmiş (İnsan ek hüner kuralı, sıfırlamalar) | YOK |
| 3.2 | Adım zarları (zar simgesi, yalnız o adımı doldurur; kilitli adımda yeniden atar) | YOK |
| 3.3 | Seviye 1–5 seçici sadeleşir; bilgi kutuları tıklayınca açılır | YOK |
| 3.4 | Cinsiyet Erkek/Kadın (Tür adımında), motor alanı | DONUK (F) |
| 3.5 | Portre seti G1 (36 görsel) / G2 kişiye özel | DONUK |
| 3.6 | Yapışkan alt çubuk kalkar; ileri/geri içeriğin sonunda | YOK |
| 3.7 | Adım 7 sekme stilleri, boş alan metni tek tip, özet envanter tam (6 kalem) | YOK |
| 3.8 | Puan satın alma +/− düğmeleri 44 px | YOK |
| 3.9 | Köken önerisi: giriş cümlesi/yıldız temizliği (sunucu), panel stili | YOK |
| 3.10 | Beyaz kaydırma çubuğu her temada | YOK |
| 3.11 | Metin ≥ 12 px, kontrast ≥ 4,5:1, İngilizce sözcükte noktalı İ yok | YOK |
| 3.12 | Mobil (375 px) yaratım: tek sütun, 44 px hedefler | YOK |

## 4. Oyun içi ekran
| # | İş | Durum |
|---|---|---|
| 4.1 | Seviye atlama kartı + XP çubuğu + sonraki eşik (motor `level_up` döndürüyor, arayüz kullanmıyor) | YOK |
| 4.2 | Ölüm kurtarma sayacı 3+3, ölüm ekranı ("Yeni karakterle başla"/"Karanlığa son bir kez seslen") | YOK |
| 4.3 | **Savaş ekranı baştan tasarım** (Kadir kararları 2026-11-13 03:01, kapatıldı: düşman canı sayı değil durum [sağlam/yaralı/ağır yaralı], oyuncu canı sayı; "Hareket et · mesafe" kalkar, yerine "Yaklaş / Uzaklaş"; savaş sayacı "Savaş turu" adını alır, oyun turundan ayrı; ek bulgular ve tasarım girdileri notlar bölüm X-ek) (Kadir: "rezalet", 3 ekran görüntüsü; `OYNAYIS_NOTLARI_20261113.md` bölüm X, 12 bulgu: kaydırmalı dar panel, ham İngilizce ve noktalı İ, ham hata anahtarı `DIVINE_SMITE_REQUIRES_A_MELEE_…`, bozuk etiket/düğme eşleşmesi, ham select/checkbox, 11 px büyük harf duvarı, düşman canı küçük metin, zar yok). Hedef (Kadir): eylem seçimi, inisiyatif/tur sırası, düşman ve karakter durumu, büyü/saldırı düğmeleri ve savaş günlüğü tek temiz, taktiksel, Kitap/Parşömen temalı arayüzde, sıfırdan. Tema kontrol setinden sonra, kendi oturumunda tek ekran | YOK, ÖNCELİKLİ |
| 4.4 | Magic Missile hedef reddi: hata mı kural mı (hedef yanımda) | İNCELENECEK |
| 4.5 | İngilizce büyü/eşya adları Türkçe: `tr-names.ts` tek tablo kodda ★; feat/özellik/alt sınıf adları tabloda YOK | KISMEN |
| 4.6 | "Söyle" modu konuşma açılmadan çalışmıyor | YOK, hata |
| 4.7 | Metinle satın alma döngüsü | YOK, hata |
| 4.8 | Sağ panel ve üst çubuk düzeni (SS15 geri bildirimi) | YENİDEN TASARIM |
| 4.9 | Çanta, Büyü hazırlama, Defter, Harita, Kaydet/Yükle panelleri | DONUK (L) |
| 4.10 | Pazar ekranı | DONUK (J) |
| 4.11 | Mikrofonla yazma: yazı kutusunun yanında mikrofon düğmesi, tarayıcının kendi ses tanımasıyla (tr-TR) metni kutuya yazar, kendiliğinden göndermez; desteklemeyen tarayıcıda düğme görünmez; izin reddinde tek satır açıklama | YOK |
|  | Ayrıntı: `KESME_SONRASI_TASARIM_20261112.md` bölüm 10.7. Yeniden tasarımda ayrı parça değil, yazı kutusu ekranının içindedir ve tema kontrol setindeki düğmeyi kullanır. | |
|  | **Doğrulama (2026-11-13, yalnız web kaynakları, bizde denenmedi):** Chrome: destekliyor, `webkitSpeechRecognition` önekiyle (caniuse "kısmi", v25+). Edge: kaynaklar çelişiyor (bir caniuse görüntüsü Edge 79–123 desteksiz diyor, bir rehber 87+ destekli diyor, bir kaynak olay tetiklenmiyor diyor). Safari: çelişki (rehber macOS 14.1+/iOS 14.5+ destekli diyor, web-features explorer desteksiz diyor). Firefox: desteklemiyor. Güvenli bağlam: Chromium (blink-dev, 2017) ve W3C spec PR #31 ile WebKit 292941 sonrası kurucu yalnız güvenli bağlamda çalışır; `localhost`/`127.0.0.1` güvenli sayılır, başka adreste HTTPS'siz çalışmaz (özellikle telefonda LAN adresi). Karar: düğme `SpeechRecognition \|\| webkitSpeechRecognition` varlığına göre görünür, yoksa gizlenir (zaten planda var). Plana girmeden önce Chrome, Edge ve Safari'de elle denenmeli. Uzaktan erişim için HTTPS şart. | |

## 5. Oyun/motor hataları ve kararlar (Kadir'in oyunda bulduğu)
| # | İş | Durum |
|---|---|---|
| 5.1 | İş ücreti: "10 bakırı alıp teşekkür ediyorum" bahşiş teklifi açıyor, onay genel mesajla reddediliyor; anlatıcı "eline sayılıyor" yazıyor motor ödemeden önce | HATA (hipotez, kayıtla doğrulanmadı) |
| 5.2 | Han: "hana gir" genel ifade girmiyor, han adı giriyor (üst-konum kuralı) | HATA |
| 5.3 | Gemma düz/anlamsız cümle; hazır `direct_response` (115) ve ~3800 hazır metin. **Not:** 13 Kasım oynayışında anlatıcı yalnız yerel Gemma'ydı; anlatım istemi değişmeden önce aynı sahne bulut zinciriyle (Gemini→Haiku) denenecek, böylece sorunun modelden mi istemden mi geldiği ayrılır | KARAR (tasarım) |
| 5.4 | İşler hazır şablondan (60 şablon); model iş önerebilmeli, motor doğrulamalı | YENİDEN TASARIM (ilke 1) |
| 5.5 | "Nemli paketler" elle yazılmış şablondan | İLKE 1 kapsamı |
| 5.6 | Hamle kaynağı sayımı TEKRARLANDI, tam kayıt (2026-11-13, 67 giriş, Drago): Motor 41 (%61), Model 22 (%33), İkisi 4 (%6). Kayıtta kaynak alanı yok; metinler koda karşı eşlenip elle gözden geçirildi (çıkarım, ölçüm değil); emin olunmayan 17 tur listelendi. Tablo: `OYNAYIS_NOTLARI_20261113.md` "L-sonuç (TEKRAR)". Öneri: `narration_source` kayıt alanı (ayrı onay) | KISMEN KAPANDI |
| 5.7 | KARAR VERİLDİ (Kadir, 2026-11-13): Katip adı DEĞİŞMEZ, olduğu gibi kalır (D-034 kapandı; önceki "değişsin" cevabı yanlışlıkla verilmişti) | KAPANDI |
| 5.8 | Keluvarel "Drago" notu | NOT |
| 5.9 | Açılış cümlesinde ham köken metni ("…Bir Savaşçı. uzakta kaldı.") | HATA (W-1) |
| 5.10 | İlahi darbe: motor sonucu yok (hasar, yuva, isabet); yalnız model sahnesi | HATA, "motor hakem" ihlali (W) |
| 5.11 | İtme eylemi üç farklı yolla çözülüyor (onay+zar / zarsız model / sonuçsuz "Öyle olsun"); tekrarda aynı cevap | HATA (D-021 sonucu) |
| 5.12 | "Büyüyle keseyi alıyorum" sessiz ret: neden söylenmiyor | KARAR (C4 sonucu) |
| 5.13 | KARAR VERİLDİ (Kadir, 2026-11-13 03:01): savunmasız ve suçsuz kişiyi öldürmek XP vermez; saldıran/savaşa hazır düşman verir; muhafız tutuklarken dövüşüyorsa verir, oyuncu durup dururken saldırdıysa vermez; kuralı motor uygular. Dünya tepkisi sürer. Motor işi M1 (aşağıda 5.16) | KARAR KAPANDI, MOTOR İŞİ YOK |
| 5.14 | Şifa Eli miktarı oyuncuya sorulmuyor (1 can sonra 8) | KARAR |
| 5.16 | MOTOR HATTI (arayüzden ayrı, kırmızı testle, XP/para bağımsız inceleme): M1 XP kuralı (`xp.py` `award_defeated_combat`/`award_downed`; "kim başlattı" verisi motorda yok, M-L); M2 "Bonus eylem: uygun yetenek yok" (`action_economy.py` `bonus_rules` yalnız tür bonus eylemlerini sayar, S-M); M3 iç hata kodları (~111 kod, arayüz yalnız 19'unu anıyor, çoğu ham basılıyor, M); M4 İlahi Darbe yazıyla çözülmüyor (yazı yolunda sınıf özelliği eşlemesi yok, M). Ayrıntı: notlar bölüm X-ek | BULUNDU, DÜZELTME YOK |
| 5.15 | Model muhafıza uydurma geçmiş yazıyor, motor kaydetmiyor | İLKE 1 kapsamı |
| 5.17 | `narration_source` kaydı: bu dalda yapıldı (commit 7bd49a27, push yok). AYRI KALEM (bu dalda yapılmaz): telemetri döndürmeyen motor çıkışlarına kaynak verilmesi. Envanter: `_dispatch_player_turn` içinde kanıtsız 43 `return` + dışında 4 çıkış (`combat_refusal_turn`, `player_cannot_act_turn` dahil). Çoğu saf Python (S–M, dağıtıcıdan sonra tek etiketleme noktası); karışık çıkışlar (yürüme/varış anlatımı `arrival_narration`, yerel yer, `exploration.resolve_command`) M ve test ister; bileşik hamleler (`_the_rest_of_the_line`, `_person_answers_stock`, kapı metinleri) M–L ve tasarım kararı (beşinci değer "mixed" mı?) ister. Para/kayıt/Geri Al'a dokunmaz | ÖNERİ |
| 5.18 | **KARAR VERİLDİ (Kadir, 2026-11-13): beşinci kaynak değeri ONAYLANDI, ama `narration_source` dalında değil; ayrı kalem, tasarımda Dilim 0b (`MOTOR_HAKEM_MODEL_YAZAR_TASARIM_20261113.md`).** Kaynak, turun bittiği TEK noktada, metnin SON haliyle birlikte etiketlenir; telemetri döndürmeyen 47 çıkış (43 `return` + 4 dış çıkış) ve metni sonradan değiştiren üç adım (`_person_answers_stock`, `_the_rest_of_the_line`, kapı metinleri) bu yolla kapanır; son metin model anlatımı ile motor satırının birleşimiyse değer "karışık" olur. Önerilen kod adı: `mixed_engine_model` (mevcut dört değer: `qwen` = model, `python_memory_response`, `deterministic_fallback`, `deterministic_system`; `qwen` adı geçmişten kalma, her sağlayıcı için model demek, yeniden adlandırma ayrı karar). Kaynak listesi ve kayıt beyaz listesi (`campaign_store._NARRATION_SOURCES`) aynı değeri alır; küme testi (5.19) kırmızı olur ve eklemeyi zorlar | KARAR KAPANDI, İŞ AYRI |
| 5.19 | Küme testi: `_NARRATION_SOURCES` ile motorun ürettiği `narration_source` değerleri aynı küme olmalı (liste dışı değer bugün sessizce kaynaksız kaydediliyor). `narration_source` dalında eklenecek | SIRADA |

## 6. Prototip öğeleri: yeni faz "Atmosfer ve efektler" (hepsi YOK, atmosfer KODDA)
Ayrıntı: `PROTOTIP_ENVANTERI_20261113.md` (33 madde).
Sıra: (1) göstergeler + zar → tema kontrol seti [mühür, şişe, mum/hazne, el yazısı sayılar, 3B d20, zar seti seçici]; (2) hikâye içi öğeler [bilgi kutuları, Notlar]; (3) efektler + motor alanları [5 büyü efekti, şifa, vuruş, hasar türü, şifa kaynağı]; (4) atmosfer doğrulaması [★ `scene-atmosphere.ts` + `EnvironmentAtmosphere` oyuna bağlı, hava tablosu var; gerçekten görünüp görünmediği ve motorun `world.weather` doldurup doldurmadığı doğrulanacak].
Ek: mürekkep şişesi ayarda seçilebilir gösterge (mühür varsayılan), yalnız can; portre ayrı.
Eksik kalan prototip öğeleri: kâğıt dokusu, mum ışığı havuzu, sayfa çevirme, düğme basma hissi (1.4–1.7 maddeleri).
KARAR VERİLDİ (Kadir, 2026-11-13): 3B zar her atışta çıkar, kısa sürer, kapatılabilir.

## 7. Çizgi altı (donuk, yeniden tasarımdan sonra Kadir kararıyla)
E mekân/sahne verisi, F cinsiyet, G1/G2 portre, H durum/ayrıntı verisi, I görünüm kaydı, J pazar, M dış varlıklar (game-icons, Met CC0 görselleri, CC0 ortam sesi). L'nin beş paneli. Lisans doğrulamaları her biri için ilk görev.

## 8. Yol haritası fazları (YOL_HARITASI)
Faz 0 kapısı AÇIK (başarı ölçüsü: 30 dk oyun, 2 iz, sonuç, "şimdi ne olacak"; hiç sınanmadı). Faz 1 bekleyen kararlar, Faz 2 oynayışın kırıkları + 4D, Faz 3 üç oturum, Faz 4 kendi dünya/lisans (SRD 5.2, hukuk incelemesi), Faz 5 kapalı test, Faz 6 satış. 4D: han odası, nesne durumu, Neverwinter Wood yolu, bayat sahne.
KARAR VERİLDİ (Kadir, 2026-11-13): telefon desteği evet, dar ekran öncelikli. Not: 390 px ana ekranda yatay taşma görüldü (`UI_EKRAN_GORUNTULERI_20261113/ana_ekran_390.png`).

## 8b. Kapatılan kararlar (2026-11-13)
Müzik ana menüden/yaratımdan çıkınca kapanır; 3B zar her atışta; telefon desteği evet; Katip adı değişmez; cinayet XP'si (5.13); düşman canı durumla gösterilir; "Hareket et · mesafe" yerine "Yaklaş / Uzaklaş"; savaş sayacı "Savaş turu".

## 9. Bekleyen karar ve borçlar (`KARAR_LISTESI_20261112.md`)
- Kaydet-çık-dön: Kadir daha önce denedi, çalışıyor, sorun yok (2026-11-13). Kalan denemeler Kadir'de (kabul etti, 2026-11-13): A3 ("Evet, tell me about the guard"), C4 ("büyüyle kesesini alıyorum"), D-021 ("Muhafızı itiyorum"); savaş, büyü, kaydet-çık-dön (soru 4).
- Faz 2'de: D-020, D-056, D-062; D-061 oyuncuya tek satır; bekleyen D-014, D-023, D-039; D-034 Katip adı.
- Borç defteri `docs/agents/debt-register.md` güncellenmedi (D-020, D-056, D-061, D-062 + kırılgan test satırı), ayrı dalda, push/PR öncesi sorulur.
- Onay listesine eklenecek: dinlenme ifadesi düzeltmesi, ölü composer testi, yaratım özeti testleri; A5 ve A8 sınır testleri onaylandı.
- `UI_BILINEN_KIRIKLAR`: iki bayat test (conditional-renderers, roadmap-r02).
- Ticari kullanım dayanağı: Suno müziği, Google Flow logosu (SynthID); satıştan önce kapanacak.
- İçerik sınırları belgesi Faz 5'ten önce. Kural içeriği değişmez (lisans başvurusu); "SRD kapısı" testi yazılmaz.

## 10. Operasyon
- PR #34 CI yeşil → birleştir (Auto-fix açık, yoklama yok).
- İnceleme kopyası sunucuları 8009 ve 22786 test bitince kapatılır; 8008/22785'e dokunulmaz.
- Oynarken kod ve sunucuya dokunulmaz.
- Yeni oturum: en güçlü model; ilk mesaj: "OYNAYIS_NOTLARI_20261113.md ve ANA_ENVANTER_20261113.md dosyalarını oku, sonra tasarım konuşmasına başlayalım."

## 11. Kapsanmayan/doğrulanmamış (dürüst)
- Bu listedeki ★ dışı satırlar belge iddiasıdır; kodla çapraz kontrol yeniden tasarım oturumunda yapılmalı.
- 2026-11-12 notlarının 7–8. bölümlerindeki bazı ince bulgular (mobil üst şerit, boş alan metinleri) burada özetlendi, tek tek yeniden sayılmadı.
- Nemotron testi kaydı bulunamadı.
