# OTURUM DEVRİ (2026-11-12)

**main:** `a3ff9828` (PR #33). Bu klasör (`AI-DND-b01-isolated`) eski dalda (main'in 832 commit gerisinde); işe yaramaz, yalnızca belgeler burada.
**Yapıldı:** UI dilim 3 (#31) ve rc18 düzeltmesi (#32) main'de. `AI - DND` klasörü main'e getirildi, oyun açık (:8008 API, :22785 arayüz, yeni boş kayıt veritabanı `%LOCALAPPDATA%\AI-DND\faz0-20261112`). Duman testi geçti. Notlar: `OYNAYIS_NOTLARI_20261112.md` 6. bölüm.
**Portre P1** (`AI-DND-portre`, dal `task/portre-p1-20261112`, 5 push edilmemiş commit): Görev 1 ve 2 onaylı (son `d3fd6932`). Görev 3-9 ve P0 deneyi (Türkçe istem) bekliyor.
**Dilim 4D** (`AI-DND-4d`): plan yazıldı; 4D.0 ölçümü bitti (taban 86 geçti/3 bilinen kırık, 4D.4 NO-GO; ledger ve rapor `.superpowers/sdd/dilim4d/`). 4D.1+ başlamadı.
**Bekleyen:** borç defteri güncellemesi (D-020, D-056, D-062 Faz 2'ye; D-061 tek satır + kalıcı düşürme); oynayış sonrası çağrı sayısı ve harcama (sayaç başlangıcı `model-usage.jsonl` 1194 satır).
**Kural:** Faz 0 bitmeden yeni dilim yok. Push, merge, PR yalnız Kadir'in taze onayıyla.
**Sıradaki iş:** Faz 0 oynayış hazırlığı (`YOL_HARITASI_20261112.md`).

---

# GÜNCEL DURUM — Dilim 4B (2026-11-11)

**Dal:** `task/dilim4b-xp-20261111` (klasör `C:\Users\Kadir\Desktop\AI-DND-dilim3`), taban `8dc5c18b` (main, 4A birleşmiş), uç `72983bd0`.
**Birleştirildi:** Kadir onayıyla main 72983bd0 (ileri sarma), CI yeşil, 2026-11-11.
**Tam paket:** ara kapı (357cdac1): 9315 test, 166 atlandı, 0 başarısız. Son tam paket (72983bd0, D4BFULL3): 9323 test, 166 atlandı, 0 başarısız, PAR_EXIT=0.
**Gerçek zincir:** rc16 (savaş XP'si) 3/3; rc17 (iş XP'si) 3/3. Sıfır tolerans ihlali yok. Model çağrısı: rc16 3, rc17 15; limit 100.

## Commitler (`8dc5c18b..HEAD`, en yenisi üstte)
- 72983bd0 Seviye atlama testi: iki seviyeli sıçrama 3→5, +16 HP, ustalık bonusu 3
- 2def5c9d Görev 8: savaş dışı bayılan yaratık XP'yi bir kez `combat:foe` makbuzuyla öder (fable ONAYLI)
- 357cdac1 Gerçek zincir ikizleri rc16 (savaş XP'si) ve rc17 (iş XP'si)
- 4f554af1 İngilizce iş kabulü: 'Of course' ve açık İngilizce evetler teklifi kabul eder; ret ve soru etmez; Türkçe değişmedi
- 4c5597f8 Seviye atlama satırı: seçimlerin gerçek yerini adlandırır (hikâyenin üstündeki düğme)
- 29965c9d Seviye atlama anı: Python XP ve seviye satırını yazar; Carius 3→4; yolculuk 46
- cd626316 Seviye 5 geçişi: biçim 1..3 kayıt, XP ödül sınırında biçim 6'ya taşınır (doğrulayıcı reddederse eski biçimle geri alınır)
- 047d4967 Macera XP'si oturum sınırından geçer; seviye duyurusu ve seviye 5 kabulü; altın ve XP birlikte geri alınır
- cc71c492 Kayıt yüklemesi, makbuz listesi dize listesi değilse reddeder (sessizce boş liste yapmaz)
- 1b05178a İş XP'si (errand 25, hiring 50, trouble 50) tek sefer; teşekkür habercisi; yolculuk 45
- 65ca146c Savaş XP'si: teslim olan düşman da yenilmiş sayılır; her sonda yenilenler ödenir; kaçan ödemez
- 1355e915 Savaş XP'si: yaratık başına, kampanya boyunca bir kez; stat bloğu yoksa rol tablosu; yolculuk 44

## İncelemeler
- Bütün dal incelemesi (fable): ONAYLI, 357cdac1 üzerinde; beş LOW/INFO bulgu: `.superpowers\sdd\DILIM4B_PLAN_20261111\branch-review.md`.
- Görev 8 incelemesi (fable): ONAYLI, `task-8-review.md`.

## Kadir kararları (2026-11-11)
- Savaş dışı bayıltma XP verir: **Task 8** (yeni görev; yapıldı, 2def5c9d).
- Lockout bulgusu B1: **4C sonuna park.**
- İngilizce iş teklifindeki "?" ile biten satır (T6): **dokunulmaz**, İngilizce dil desteği gelene kadar.

## Onay listesi
### [GEVŞETME OLABİLİR] (ayrı; Kadir onayı bekliyor)
- `test_xp_v1` "…without_a_server_reward_pays_nothing" → "…pays_its_table_value" (R2 sınırı; Task 1)
- `test_xp_v1` "…for_target_defeated_once": eski test çifte ödemeyi sabitliyordu; yeni: 600→300, ikinci yaratık 600 (Task 1)
- `test_roadmap_c06_level5` eski seviye-5 reddi testi → kabul + sürüm başına geri alma (Task 5)
- `test_thread_errand` "…pays_no_xp…" → "…pays_its_table_xp_once…" (Task 3)
- `test_threats_come_due` "…sends_nobody" → "…sends_thanks_and_nobody_for_a_kept_one" (Task 3)
- Journey 36 (haberci zamanlaması ve metni; her kontrol aynı, farklı tohum) (Task 3)

### Diğer onay kalemleri (gevşetme değil)
- `test_xp_receipt_regression` "…grant_once_with_bounded_receipt": sınır "bir savaş" yerine "yaratık başına" olarak yeniden tanımlandı (R4, B4; "sınır yeniden tanımlandı" olarak listelenir)
- `town_threads.json` teşekkür metni düzeltildi (mühür yok) (Task 3)
- `test_adventure_session._FixedDie` get/setstate: yalnız test altyapısı, assert değişmedi (Task 4)
- Yeni journey 44, 45, 46 ve rc16/rc17 dosyaları: eklemeler

## Ruling'ler R1-R12 (plan: `DILIM4B_PLAN_20261111.md`, satır 326-339)
- **R1** Bayıltma "yenildi" sayılır; teslim ve kaçış kayıtlı karardan okunur, `_DEFEATED`'e yeni durum yok. Yanlışsa: iki okuyucu işlev.
- **R2** Stat bloğu olmayan kişi rol türüyle SRD CR alır (armed 25, diğer 10), "masa kuralı" etiketli. Yanlışsa: tablo satırı.
- **R3** Ödül ödeme anında çözülür, savaş girişinde yazılmaz. Yanlışsa: küçük iş.
- **R4** Makbuz `combat:foe:<npc_id>`: yaratık kampanyada bir kez öder. Yanlışsa: yeniden yenilen rakip ikinci kez XP verir.
- **R5** Macera XP'si `_receive_xp_award`'dan geçer. Yanlışsa: yok.
- **R6** İş XP'si türe göre, hiring işin tamamında bir kez. Yanlışsa: `JOB_XP_BY_TYPE` satırı.
- **R7** Haberci para taşımaz; teşekkür habercisi her teslim edilen errand'a. Yanlışsa: ayrı para görevi (MONEY, fable).
- **R8** XP/seviye cümlesini Python yazar, model rakam söylemez. Yanlışsa: küçük görev.
- **R9** İngilizce iş kabulü önce yalnız test; kırmızıysa yalnız cevap tablosunun İngilizce eşi. Yanlışsa: tek veri satırı.
- **R10** Eski kayıttaki bitmiş işler geriye dönük XP almaz (yalnız `xp_due` yazılmış işler öder). Yanlışsa: eski oyuncu birkaç XP kaybeder.
- **R11** XP tablosu manifeste değil düz teste girer (PHB/SRD sayfası doğrulanmadı). Yanlışsa: rapor gelince tek yaprak.
- **R12** Task 5 incelemesi sonnet; Geri Al/yükleme zinciri testle sabit. Yanlışsa: Task 7 fable bütün dal incelemesi kapsar.

**İnceleme ruling'leri (fable, bütün dal):** B1 park kalır; B2-B5 kapıyı engellemez.

## Parklar ve sahipleri (sahip, ledger'da yazılı değilse önerilen)
| Park | Sahip | Not |
|---|---|---|
| B1 (LOW): kaydı yazılamayan ödül her turda reddedilir (10 000 makbuz, XP tavanı, v6 reddi, kayıp işaret). Dilim 4 boyunca T1 F2, T3 F2, T4 F1, T5 F2 aynı sınıf | Kadir, 4C sonu | Kalıcı kilit için tek karar |
| B2: `settle_session` tam anlık görüntü, ölçülmedi | Dilim 4 sonu | Yavaşlık görülürse ölç |
| B3: seviye duyurusu bir tur geç, geri alınca iki kez satır | Dilim 4 sonu | Kozmetik |
| B5: `world_threads.validate` `100 000` literal; `xp.MAX_GRANT` ile eşit | Dosyaya ilk dokunuşta | Kilit riski |
| T2 G1: teslim olan yaratık aktif düşman sayılır, yeniden saldırabilir | Dilim 4C | Yeni "teslim" durumu |
| T2 G2: taşınan yaratık kabulleri `invalid_combat_target` ile düşürür (önceden var) | Dilim 4 sonu | |
| T2 G3: `player_stable` / `participants_left` sonlarında ölü yaratık ödenmez (eksik ödeme; ürün çağrısı yok) | Dilim 4 sonu | |
| T2 G4: elle düzenlenmiş kayıtta `monster_combat` sözlük değil | Düşük | |
| T1 F1: CR XP tablosu dışındaysa rol tablosuna düşer (henüz canavar yok) | Canavar eklenince | |
| T4 F2 (INFO): `models._identity` boşluk / 120 karakter kabul eder, makbuz reddeder | Düşük | Ürün kimlikleri hash'li |
| T3 F5: `_trim_history(world=None)` varsayılanı; `_thread_gate` sessiz yutma (önceden var) | Dilim 4 sonu | |
| T5 F3: Python satırı modelin kendi mesajında; model yankısı XP çelişkisi tetikleyebilir (durum güvenli) | Dilim 4 sonu | |
| T6: İngilizce teklif "?" ile biten satır tanınmıyor | Kadir, İngilizce dil desteği | Dokunulmaz |
| Vuruş anında ödül yazımı hatası bayıltmayı yarım bırakır, API altında (T1 F2 sınıfı) | Kadir, 4C sonu (B1 ile) | |
| YENİ: Savaş ortasında bayıltma ödülünden sonra oyuncu aynı turda ölürse eski seviye atlama duyurusu kalır. Düzeltme: `_restore_combat_death_checkpoint` içinde `_xp_level_up` temizlenir; önce kırmızı test | 4C başı | Ölüm kontrol noktası |
| Savaş dışı bayıltılan düşman, oyuncu kaçsa da XP öder | Dilim 4 sonu (önerilen) | Kaçış kuralı |
| XP=0 / CR0 notu | Düşük | J-099/J-100 |

## Sıradaki
1. Kadir: 4B'yi main/dev'e almak için taze evet (henüz verilmedi). Kadir 4B'yi oynamadan atladı.
2. 4C (büyüler) başında: ölüm sonrası eski seviye atlama duyurusu için önce kırmızı test, sonra `_xp_level_up` temizliği (`_restore_combat_death_checkpoint`).
3. 4C sonunda B1 kararı. Jarvis C-036 gönderildi.

**Push/merge yok.** 4B main/dev'e alınmaz; Kadir onayı olmadan dal yalnız task dalında kalır.

---

# DILIM 4A DURUMU (2026-11-11 sabah) — EN ÜSTTE

**Dal:** `task/dilim4a-fights-20261111` (AI-DND-dilim3 worktree), tabanı `c6f28b2c`, tepe `6b950eeb`. Push/merge YOK; main'e alma Kadir onayıyla.
**Tam paket (6b950eeb):** 9240 test / 166 atlandı / 0 başarısız. Gerçek zincir: rc15 (kalkan) 3/3 geçti; rc14 (İngilizce savaş) 1/3 (model değişkenliği, park).
**Commitler:** 19ed20cf (T1 sokak haberi, yolculuk 41), 75daf70d + c7618594 (T2 İngilizce savaş, yolculuk 42), 6e5157ab (T3 Dodge), 7cc22fef (T4 ölüm denetimi, motor değişmedi), 6a49613c + 9f0fbf66 (T5 kalkanı geri takma, yolculuk 43), 7f93a9ea + 5b686492 (rc14/rc15), d2a3bb39 + 3ecc7b99 + 6b950eeb (bütün dal incelemesi düzeltmeleri: İngilizce "evet" izin listesi, gizlenmiş oyuncu okuması).
**CI:** PR #25 main'e birleşti (2f280de7), main CI yeşil.
**Onay listesi [GEVŞETME OLABİLİR]:** Dodge testi (target_dodging artık düz kavgada var); CI PR'ındaki telefon/ekran test yeniden yazımları; "Evet, tell me about the guard" artık tabandaki gibi savaşı başlatır.
**Parklar:** gerçek modelde "I shove the guard" her zaman kavga sorusunu tetiklemiyor (model strike_to vermiyor; motor güvenli); Türkçe eşi aynı; Healer's Kit (kod yok); PHB s.376 doğrulanmadı (K07 Unconscious yaprağı); him/her/them cinsiyet kontrolü yok, "guard" sözcüğü aramasız; Türkçe "ok" ile başlayan satır İngilizce evet sayılmıyor artık; Fighter oluşturma main_hand longsword bırakıyor (Longsword'lu senaryo çantası setup testini bozar); yaşlı kayıtta no_action reddi turn_resources'a yazar (draw yolu ile aynı); Dodge "aynı konum" yaklaşık; test adı "…only the dexterity save advantage" bayat.
**Sıradaki:** 4A'yı main/dev'e alma onayı → 4B (XP, seviye) → 4C (büyüler) → 4D (han odası, nesne durumu, Neverwinter Wood).
Ledger: AI-DND-dilim3\.superpowers\sdd\DILIM4A_PLAN_20261111\progress.md.

---

Eski bölümler (3-11 Kasım devir notları, 1-10. bölümler, Jarvis kılavuzu) 12 Kasım 2026'da `HANDOFF_ARSIV_20261112.md` dosyasına taşındı; metin değişmedi. Güncel yol haritası: `YOL_HARITASI_20261112.md` (şu an Faz 0: önce oynayış).
