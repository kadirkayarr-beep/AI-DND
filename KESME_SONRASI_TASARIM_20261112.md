# KESME ÇİZGİSİNDEN SONRASI: TASARIM (2026-11-12)

Durum: Kadir onayladı (2026-11-12, 23:37). **13 Kasım'da güncellendi: önce §10'u oku.** §1 sırası ve §3 ön incelemesi §10'daki hâliyle geçerlidir.
Kapsam: `UI_KURULUM_AKISI_TASARIM_20261112.md` §0'daki kesme çizgisinin altı ve `YOL_HARITASI_20261112.md` Faz 2-3'ün yerine geçen sıra. Faz 4-6 değişmez.
Bölümlerin altısı sohbette tek tek onaylandı (Kadir, 2026-11-12).

## 0. Girdiler

Kadir'in söyledikleri:
- Hedef: Kadir ve yakınları. Yakınlar D&D bilir, kendi cihazlarından Kadir'in bilgisayarına bağlanır.
- Model: bulut zinciri, Kadir'in anahtarları, sınırlı. Sınır dolunca yerel model.
- Yaklaşım: iki kapılı yol (önce Kadir, sonra bir yakın, sonra herkes).
- Kural içeriği değişmez (karar 10). Varlık lisansı incelemesi satışa kadar yok.

Benim varsayımlarım (Kadir düzeltebilir):
- 2-5 kişi, aynı anda en çok iki oyuncu.
- Kapı 2 süreleri: 45 dakikalık oturum, en az 20 dakika oynama.

Başarı ölçüsü (değişmedi, dördü birden şart): Kadir 30 dakika oynar, en az 2 gerçek iz bulur, birinin peşine düşer, bir seçiminin sonucunu görür ve "şimdi ne olacak?" der.

## 1. Aşamalar ve kapılar

Bir kapı geçilmeden sonraki aşama başlamaz.

| Sıra | Ne | Bitiş ölçütü |
|---|---|---|
| Aşama 0 | Kesme çizgisinin üstü (süren arayüz işi) | Claude Code "oynamaya hazır" der |
| Ön inceleme | 29 satırın gerçek oyunda denenmesi (§3) | Güncel tablo ve en çok beş maddelik düzeltme listesi; Kadir onayladı |
| **Kapı 1** | Kadir 30 dakika oynar | Dört kutunun dördü ve hüküm "devam ederdim" |
| Aşama 1 | Kadir'in oynayışının gösterdiği eksikler | Kapı 2'ye kadarki satırlarda "bozuk" ya da "sahipsiz" yok |
| **Kapı 2** | Tek bir yakın, Kadir'in bilgisayarında, Kadir yalnız izler | Yardımsız karakter kurdu, en az 20 dakika oynadı, "yarın oynardım" dedi |
| Aşama 2 | O oturumun bulguları ve ilk izlenim paketi (portre seti, simgeler) | Bulgu listesinde açık kalan yok |
| Aşama 3 | Uzaktan erişim, oyuncu başına sınır, kayıt ayrımı (§5) | Ayrım ve sınır testleri yeşil, bağımsız inceleme geçti |
| **Kapı 3** | 2-5 yakın kendi cihazından oynar | En az yarısı ikinci oturumu kendi isteğiyle açtı; harcama oyuncu başına ölçüldü; kimse başkasının kaydını görmedi |
| Sonrası | Faz 4-6 | `YOL_HARITASI_20261112.md` |

Kurallar:
1. **Havuz.** Altı alt proje havuzda durur: ekranlar, kimlik, dünya, pazar, atmosfer, uzaktan erişim. Bir aşamaya yalnız son kapının gösterdiği işler alınır.
2. **Tavan.** Bir aşamada en çok beş parça. Altıncı için biri havuza döner ya da Kadir açıkça onaylar.
3. **Kapı 1 geçilmezse** Aşama 1 başlamaz; yalnız çekirdek onarılır (izler, anlatım, seçimlerin sonucu) ve Kapı 1 tekrarlanır. İki denemede tutmazsa yön yeniden konuşulur (31 Ekim kararı).
4. **Pazar** bir kapı açıkça göstermedikçe havuzda kalır.
5. Kapı yalnız Kadir'in ya da yakınının oynayışıyla geçilir. Test yeşili ve ajanın oynayışı kapı geçirmez.

Kesme çizgisinin altındaki parçalar (E, F, G1, G2, H, I, J, M, L'nin beş paneli) sıralı iş değildir; havuzdadır.

## 2. Oyuncu yolculuğu tablosu

Durumlar ajan notlarından ve kod okumasından gelir. Hiçbiri gerçek oyunda denenmedi. "Kodda var" çalıştığı anlamına gelmez.

| # | Adım | Durum (2026-11-12) | Nerede çözülür |
|---|---|---|---|
| 1 | Açılış ekranı | Var | Aşama 0 |
| 2 | Giriş ve hesap | Var; uzaktan denenmedi | Aşama 3 |
| 3 | Karakter kurma | Var; cinsiyet eksik, portreler tutarsız | Aşama 0, kalanı havuz |
| 4 | İlk sahne ve anlatım | Var | - |
| 5 | Biriyle konuşma | Bozuk: "Burada konuşabileceğin kimse yok" | Sahipsiz; ön inceleme |
| 6 | Etrafa bakma, iz bulma | Zayıf: "söylentiler belirsiz"; anlatıdaki kişi gerçek kişi değil | Sahipsiz; ön inceleme |
| 7 | Savaş | Var; büyü hedefi düzeltmesi (fa522fbd) incelemede | Aşama 0 |
| 8 | Alışveriş | Panelden çalışıyor; yazıyla döngüye giriyor | Sahipsiz; ön inceleme |
| 9 | Çantaya bakma | Karakter panelinde düz liste; ayrı panel yok | Havuz |
| 10 | Büyü hazırlama | Kodda var (`spell-preparation-screen.tsx`) | Ön inceleme (büyücüyle) |
| 11 | Dinlenme | Düğmeler var ama yalnız Çatışma sekmesinde; han yok | Taşıma Aşama 0, han havuz |
| 12 | Seviye atlama | Seçim ekranı var; duyuru kartı ve XP çubuğu eksik | Aşama 0 |
| 13 | Ölüm | Çalışıyor; ekran zayıf | Aşama 0 |
| 14 | Kaydetme ve yükleme | Macera listesi var; aynı macerada çok kayıt noktası yok | Havuz |
| 15 | Geri Al | Var | - |
| 16 | Ertesi gün geri dönme | "Maceraya devam et" var; hafıza sürekliliği sınanmadı | Kapı 1'den sonra |
| 17 | Sıkışınca yön bulma | Görev defteri ve günlük var; harita yok | Havuz |
| 18 | Model cevap vermezse | "Yeniden dene" düğmeleri kodda var; canlıda denenmedi | Mevcut testlere bakılır |
| 19 | Uzaktan bağlanma | Yok | Aşama 3 |
| 20 | Harcama sınırı | Ortak aylık Haiku sınırı var (`HaikuSpend`); oyuncu başına yok | Aşama 3 |
| 21 | Kayıtların ayrılması | Testler var; bugünkü sonucu doğrulanmadı | Aşama 3 |
| 22 | Telefondan oynama | Zayıf: anlatı alanı dar | Ön inceleme |
| 23 | Oyunun kullanımını öğrenme | Belirsiz: yardım bileşeni var, yeterliliği bilinmiyor | Kapı 2 gösterir |
| 24 | Zar ve kural sonucunu görme | Zayıf: bir Algı denemesi zar göstermedi | Ön inceleme |
| 25 | Macera başlangıcını seçme | Kodda var, denenmedi | Ön inceleme |
| 26 | Görev kabul etme ve bırakma | Kodda var, denenmedi | Ön inceleme |
| 27 | Ortam olaylarına karşılık verme | Kodda var, denenmedi | Ön inceleme |
| 28 | Yarım kalan hamleyi sürdürme ya da bırakma | Kodda var, denenmedi | Ön inceleme |
| 29 | Oturumu kapatma | Kodda var, denenmedi | Ön inceleme |

Kullanım:
- Tablo bu belgede yaşar ve her kapıdan sonra güncellenir.
- Tabloda satırı olmayan iş yapılmaz. Yeni eksik önce satır olur, sonra havuza girer.
- Tahmin (doğrulanmadı): 5 ve 6. satırlar tek kök nedenden gelir; anlatıcı, motorda kayıtlı olmayan bir kişiyi anlatıyor.

## 3. Ön inceleme (Kapı 1'den önce, kod değişmez)

Yöntem:
- Oyunun ayrı bir kopyası açılır; Kadir'in oyununa dokunulmaz. Bulut zinciri, harcama tavanı 2 USD. Aşacaksa durulur ve sorulur.
- İki karakter: bir savaşçı, bir büyücü.
- Her satır masaüstü ve telefon genişliğinde denenir. 19-21. satırlar hariç (Aşama 3).
- 18. satır canlıda denenmez (anahtarlarla oynamayı gerektirir); mevcut testlere bakılır.

İlk madde: 12 Kasım'daki ajan oynayışı neden `model-usage.jsonl` kaydına yazılmadı? (Yerel modelle mi oynandı, test yolundan mı girildi, kayıt başka dosyada mı.) Bu çözülmeden ölçülen harcamaya güvenilmez.

Her satır için: ne yazıldı, oyun aynen ne cevap verdi, durum (çalışıyor, bozuk, zayıf, eksik). "Eksik" denmeden önce kodda aranır.

Kök neden: 5, 6 ve 8. satırlar için koddaki yer, tek cümlelik neden, düzeltmenin boyutu (S, M, L).

Çıktı: güncel tablo ve "Kapı 1'den önce düzeltilecekler" listesi (en çok beş madde, fazlası havuza). Kadir onaylamadan düzeltme başlamaz.

## 4. Kapıların ayrıntısı

- **Kapı 1:** Kadir oyuna bakarak 30 dakika oynar (arayüze değil). `OYNAYIS_NOTLARI` şablonu doldurulur: dört kutu ve tek cümlelik hüküm.
- **Kapı 2:** D&D bilen ve dürüst konuşacak bir yakın. 45 dakika. Kadir yardım etmez, yalnız izler ve takıldığı yerleri yazar. Ölçü söz değil davranıştır.
- **Aşama 2 paketi:** portre seti (sayı doğrulanacak: plan 36 diyor, veri dosyasındaki 10 türle 32 eder), simgeler, Kapı 2 bulguları. Tavan kuralı geçerli.
- **Kapı 3:** §1'deki ölçüt.

## 5. Aşama 3: uzaktan erişim, sınır, kayıt ayrımı

Kodda görülen (2026-11-12, `main`):
- `-LocalPlay` tek sabit oyuncu içindir ve yalnız aynı bilgisayardan gelen isteği kabul eder (`ai-dnd/api/local_play.py`).
- Bulut zinciri yalnız bu yolda açıktır; `start_local.ps1` diğer yolda zincir açıksa başlamaz.
- Clerk girişi kodda var (`auth.py`, `clerk_auth.py`). İki oyunculu ayrım testleri var (`api/tests/test_http_two_player_isolation.py`); bugünkü sonucu doğrulanmadı.
- `HaikuSpend` ortak ve aylıktır. `UsageLedger` kaydında oyuncu alanı yok. Gemini 0 fiyatla kayıtlıdır; dolar sınırı Gemini'yi durdurmaz.

Karar: **A yolu, özel ağ (Tailscale).** Oyun internete açılmaz, davetli listesi kodu gerekmez. Bedel: her yakın bir kez kurulum yapar. Tailscale'i Kadir kurar. Reddedilenler: açık tünel (oyunu herkese açar, davetli listesi gerektirir), buluta taşıma (Faz 5 işi).

İşler, sırayla:
1. Deneme, kod yok: Clerk girişi Tailscale adresi üzerinden çalışıyor mu? `clerk_auth.py` izinli adres listesini zorunlu tutar ve listede olmayan adresten gelen oturumu reddeder; Tailscale adresi bu listeye ayar olarak eklenir (liste Kadir'in ayarıdır). Çalışmazsa durulur ve Kadir'e sorulur (seçenek: açık tünel ve davetli listesi).
2. Kayıt ayrımı: iki oyunculu testler koşulur, kırık varsa onarılır.
3. Oyuncu başına günlük sınır: kapı `HaikuSpend` içinde durur ve oyuncu kimliğiyle sayar (aynı dosya düzeni, aynı "şüphede bulutu durdur" davranışı). Sınır çağrı sayısıdır; Gemini de sayılır. Ortak aylık Haiku sınırı dış tavan olarak kalır. `UsageLedger` kaydına oyuncu alanı yalnız ölçüm için eklenir; kapı ondan okumaz, çünkü o kayıt bilerek "yazamazsa da çağrıyı durdurma" diye yazılmıştır (2026-11-12 ikinci kontrol düzeltmesi).
4. Zincirin Clerk yolunda açılması: yalnız 2 ve 3 yeşilken.
5. Sınır dolunca oyuncu yerel modele düşer ve ekranda tek satır görür. Sessiz düşüş yok.

2, 3 ve 4. işler para ve kayıt sınıfındadır: önce kırmızı test, sonra bağımsız inceleme, en güçlü model.

Sınır testleri: oyuncu A'nın sınırı dolunca oyuncu B etkilenmez; sınırın altı, tam sınır, üstü, bozuk ya da okunamayan kayıt dosyası (şüphede bulut kapanır), ay ve gün dönümü.

Bilerek kabul edilen zayıflıklar:
- Aynı oyuncunun eşzamanlı iki isteğinde sınır en çok bir çağrı aşılır.
- Yerel model aynı anda tek isteğe cevap verir; iki oyuncu yerele düşerse tur süresi yaklaşık iki katına çıkar. Kapı 3'te ölçülür.
- Kadir'in bilgisayarı kapalıysa kimse oynayamaz.
- Ücretsiz Gemini katmanında yakınların yazdıkları Google'ın ürün geliştirmesinde kullanılır. Kapı 3'ten önce Kadir karar verir: yakınlara söylemek ya da ücretli katmana geçmek.
- Sınır rakamları Kapı 2'deki ölçümden sonra konur. Haiku fiyat sabitleri doğrulanmadı (kod yorumu da böyle diyor); bu yüzden kapı dolarla değil çağrı sayısıyla çalışır.

## 6. Çalışma kuralları, riskler, doğrulama

`CLAUDE.md` geçerlidir. Bu plana özgü ekler:
- Motor işleri sırayla yürür; aynı anda iki iş `game.py`'ye dokunmaz.
- **Dokunduğun yeri önce ayır:** bir iş `game.py`'nin bir bölgesine dokunacaksa o bölge önce ayrı modüle taşınır. Taşıma davranış değiştirmez; `game.py` eski adları dışarı vermeye devam eder. Ayrı bir bölme projesi açılmaz.
- Ölü kod: bir sonraki planlı tam pakette kapsam ölçümü alınır; çalışmayan satırlar aday listesidir. Silme kararı Kadir'indir.
- Her kapıdan sonra tablo güncellenir ve en çok beş satırlık özet yazılır.

| Risk | Karşılığı |
|---|---|
| Kapı 1 yapılmadan iş birikir | Kapı 1'den önce yalnız ön inceleme ve onaylı en çok beş düzeltme |
| Tablo yeşil, oyun sıkıcı | Hüküm tablodan üstündür; iki başarısız kapıda yön konuşulur |
| 5, 6, 8'in kökü `_run_player_turn_internal`'a yayılır | Kök neden önce yazılır; beş parçaya sığmazsa durulur |
| Yakın nezaketen "güzel" der | Ölçü davranıştır |
| Gemini ücretsiz katmanı iki oyuncuya yetmez | Kapı 3 öncesi iki eşzamanlı oyuncuyla ölçülür |
| Clerk özel ağda çalışmaz | Aşama 3'ün ilk işi bu denemedir |
| `task/dilim4d-places-20261112` yalnız Kadir'in bilgisayarında | Push için Kadir'in onayı istenir |

Doğrulama:
- Ön inceleme: her satır için "denendi, sonuç, kanıt" ve harcama toplamı.
- Aşama 1 ve 2: her düzeltme için kırmızı-yeşil test, sabit komşu seti, aşama sonunda tam paket ve bütün dal incelemesi.
- Aşama 3: ayrım testleri, §5'teki sınır testleri, sınır satırının arayüz testi.
- Kapılar: doldurulmuş not ve tek cümlelik hüküm.

## 7. Kapsam dışı

Faz 4-6 işleri, pazar, İngilizce, kural içeriği değişikliği, `game.py` için ayrı yeniden yazım, buluta taşıma, dış API'lerin tur yolunda çağrılması.

## 8. Doğrulananlar ve açık kalanlar (2026-11-12, 22:30 kontrolü)

Doğrulandı:
- 12 Kasım'daki 30 turluk oynayışı Claude yaptı (Kadir söyledi). Kadir'in kendi oynayışı yok; Kapı 1 açık.
- Haiku fiyatı: Anthropic fiyat sayfasında Claude Haiku 5.5 için girdi 0,10 ve çıktı 0,50 USD (milyon token, 100.000 tokene kadar istem). Koddaki sabitlerle aynı. 100.000 tokeni aşan istemde fiyat beş katıdır; kod bunu saymaz.
- Kayıt ayrımı testi CI'ın koştuğu listededir (`development_checks.json`, `regression_selectors`) ve `main`'in son CI koşusu yeşildir. Testi ayrıca tek başına koşamadım (bulut kopyamda bağımlılıklar kurulu değil).
- Yedek: `task/ui-a-gorsel-20261112` (885f4447), `claude/ui-l-motor-a-0bbf39` (dd398b16), `task/portre-p1-20261112` (d3fd6932) uzak depoda ve yerelle aynı commit'te. `task/dilim4d-places-20261112` (a566212a) uzak depoda yok.
- Borç defteri: bakılan beş dalın hiçbirinde kırılgan arayüz testi ya da 12 Kasım kararları yok. İş yapılmamış.
- Portre: veri dosyasında 10 tür var (`origins.json`). Planın 12 sayısı veriyle uyuşmuyor; 10 türle 32 görsel eder. Karar Kadir'in.
- Gemini: sınırlar anahtar başına değil proje başınadır (Google belgesi). Ücretsiz katmanda içerik Google'ın ürünlerini geliştirmek için kullanılır (fiyat sayfasında 3.1 Flash-Lite satırı; 3.5 Flash-Lite satırını göremedim).

Açık:
- Gemini 3.5 Flash-Lite ücretsiz katmanının sayısal sınırı: Google belgesi rakam vermiyor, "AI Studio'da gör" diyor. Kadir kendi AI Studio hesabından bakar.
- Ajan oynayışının harcama kaydına neden yazılmadığı. Tahmin: kayıt `%LOCALAPPDATA%\AI-DND\model-usage.jsonl` yolundadır; oyun WSL içinde açıldıysa bu değişken yoktur ve kayıt WSL ev klasörüne yazılır. Aynı nedenle aylık Haiku sayacı da iki ayrı dosyada tutuluyor olabilir. Doğrulanmadı; ön incelemenin ilk maddesi.
- 5 ve 6. satırların ortak kök nedeni. Motor yalnız `world_state["npcs"]` içindeki kişileri konuşulabilir sayar (`active_npcs`); anlatıcının kişi önerme yolu da var (`create_npc_from_ai`). Önerinin hangi durumda kaydedilmediği oyun çalıştırılmadan bulunamaz.
- Clerk girişinin Tailscale adresinde çalışması (Aşama 3'ün ilk işi).
- Bu tasarım için oyun çalıştırılmadı.

## 9. Onayla gelen kararlar (Kadir, 2026-11-12, 23:37)

- Tasarım onaylandı.
- `task/dilim4d-places-20261112` yedek için push edilecek (Claude Code yapar; ana dala birleştirme değildir).
- Portre: oyuna iki tür daha eklenecek, hedef 12 tür ve 36 görsel. Hangi iki tür olduğu belirlenmedi. Tür eklemek yalnız görsel işi değildir: kural verisi, karakter kurma ekranı ve testler değişir. Bu yüzden tabloya yeni satır olarak girer ve havuzda durur; Kapı 1'den önce yapılmaz. O zamana kadar portre seti mevcut 10 tür için hazırlanır.

## 10. 13 Kasım güncellemesi (Kadir'in oynayışından sonra)

Kaynak: `OYNAYIS_NOTLARI_20261113.md` (A-V), `ANA_ENVANTER_20261113.md`, `PROTOTIP_ENVANTERI_20261113.md`, Kadir'in 20 ekran görüntüsü ve videosu. Bu bölüm önceki bölümlerle çelişirse bu bölüm geçerlidir.

### 10.1 Ne oldu
- Kadir oynadı (5. seviye Şövalye, en az 24 tur, commit 885f4447, inceleme kopyası). Hüküm: **arayüz için NO-GO.**
- Kapı 1 geçilmedi. Başarı ölçüsünün dört kutusu yine sınanmadı; oynayış arayüzde takıldı.
- Anlatıcı o oynayışta yalnız yerel Gemma'ydı (notlar, J). 12 Kasım kararı bulut zinciriydi. "Anlatım kuru" hükmü Gemini için verilmedi.
- Yeni üst ilke (Kadir): **motor hakem, model yazar.** Kural, zar, para, zaman, kayıt, denetim motorda; iş, söylenti, NPC cevabı, sahne metni modelden gelir, motor doğrular ve kaydeder.
- Arayüz kalite kuralı `CLAUDE.md`'ye girdi (arayüz dalı, commit 7d61ee5e, push bekliyor). Claude Code 1440 ve 390 pikselde ekran görüntüsü alabildiğini kanıtladı; 390 pikselde ana ekranda yatay taşma var.

### 10.2 §1'deki kuralın uygulanışı
§1 kural 3: "Kapı 1 geçilmezse yalnız çekirdek onarılır ve Kapı 1 tekrarlanır." Çekirdek tanımı genişler: Kadir'in oynayışını durduran şey arayüzdü, öyleyse onarılacak ilk şey arayüzdür. Bu, kuralın gevşetilmesi değil uygulanmasıdır; ama kapsam büyüdüğü için tavan kuralı aşağıdaki gibi korunur.

### 10.3 Yeni sıra (üç iş aynı anda yürümez)

| Sıra | İş | Bitiş ölçütü | Model / inceleme |
|---|---|---|---|
| 1 | Tema kontrol seti (düğme, açılır liste, onay kutusu, kart, başlık, sayı kutusu, bildirim, pencere, ayar çarkı; mühür, mum, zar göstergeleri bu setin parçası) | Tek galeri sayfası, gece ve gündüz; Kadir ekran görüntüsünden onayladı | En güçlü model |
| 2 | Ekranlar, Kadir'in şikâyet sırasıyla, her biri ayrı oturum: büyü seçimi, kimlik, karakter sayfası özeti, sonra kalan kurulum adımları, sonra oyun içi paneller | Her ekran için `CLAUDE.md` "Arayüz işi" bitti tanımı + ayrı gözle inceleme + Kadir'in kabulü | Tasarım dilini kuran ilk ekran güçlü model; tekrar işleri ucuz model |
| 3 | Bulut zinciriyle 10 dakikalık anlatım denemesi (kod yok) | Kadir "anlatım yeterli" ya da "değil" der | - |
| 4 | İki oyun hatası: iş ücreti ve teklif onayı (notlar H), genel sözcükle hana girememe (notlar I) | Kırmızı-yeşil test; her biri gerçek yolculuk senaryosuna bağlı | H para yüzeyidir: bağımsız inceleme, en güçlü model |
| **Kapı 1** | Kadir 30 dakika oynar, bulut zinciriyle | Dört kutunun dördü ve "devam ederdim" | - |
| 5 | "Motor hakem, model yazar" | Ayrı tasarım belgesi, Kadir onayı, sonra kendi planı | Para ve kayda dokunur: bağımsız inceleme |
| 6 | Kalan efektler ve atmosfer (prototip envanterinin 1. sıra dışındaki maddeleri) | Havuz kuralı: bir kapı göstermedikçe çekilmez | - |

Tavan kuralı sıra 2'de şöyle uygulanır: aynı anda en çok bir ekran açık; bir aşamada (iki kabul arası) en çok beş ekran. 12 kurulum ve oyun içi ekranı bu yüzden en az üç tura bölünür ve her tur sonunda Kadir bakar.

Sıra 5, Kapı 1'den sonradır. Gerekçe: önce bugünkü motorla, iyi arayüz ve bulut anlatımıyla başarı ölçüsü sınanır. Ölçü tutarsa "motor hakem, model yazar" bir iyileştirmedir; tutmazsa ve neden hazır metinlerse, sıra 5 çekirdek onarımı olur ve Kapı 1'in tekrarından önce yapılır. Bu karar Kapı 1'in notlarından çıkar, şimdiden verilmez.

### 10.3b Düzeltme (2026-11-13, 02:28; Kadir'in itirazı üzerine yeniden gözden geçirildi)

Üç iş de yapılacak; itiraz içeriğe değil, aynı anda yürütmeye idi. 10.3'teki sıranın iki hatası düzeltildi. Çelişkide bu bölüm geçerlidir.

1. **"Üç iş aynı anda yürümez" fazla kabaydı.** Arayüz kodu (`artifacts/ai-dnd-experience`) ile motor kodu (`ai-dnd/`) ayrı dosyalardır; ayrı worktree'de aynı anda yürüyebilir (`CLAUDE.md` paralel çalışma kuralı). Gerçek sınırlar: aynı anda tek motor işi (`game.py` tek yazıcı), para işinde bağımsız inceleme, haftalık model limiti ve Kadir'in bakabileceği iş sayısı.
2. **"Motor hakem, model yazar" kararını Kapı 1'in sonrasına ertelemek yanlıştı.** Kadir mekanik hissi zaten yaşadı. Hazır cümleler (`game.py` içinde 115 `direct_response`, içerikte yaklaşık 3800 satır) bulut modeline geçince değişmez. Arayüz düzelse bile Kapı 1 aynı nedenle yeniden düşebilir ve bir tur boşa gider. Kararı ucuz bir ölçüm verir, bir kapı beklenmez.

Düzeltilmiş düzen, üç hat:

| Hat | İş | Sıra ve koşul |
|---|---|---|
| Arayüz | Tema kontrol seti → galeri onayı → ekranlar (turda en çok beş) | Hemen; değişmedi |
| Motor | (a) Hamle kaynağı sayımı (notlar L): Kadir'in turlarından kaçını motor hazır cümleyle, kaçını model cevapladı. Kod değişmez. (b) İş ücreti hatası (H) ve han girişi (I). (c) "Motor hakem, model yazar" uygulaması | (a) hemen. (b) arayüzle aynı anda, ayrı worktree. (c) kendi tasarım belgesi onaylanınca ve (b)'deki para düzeltmesi bitince; aynı para koduna dokunur |
| Tasarım | "Motor hakem, model yazar" tasarım belgesi (Kadir ile, bulut oturumunda) | Arayüz işi sürerken yazılır; kod değildir, kimseyle çakışmaz. Girdisi (a)'nın sayımıdır |

Bulut zinciriyle anlatım denemesi bir "sıra" değildir; Kadir'in bir sonraki oynayışı bulut zinciriyle yapılır.

Kapı 1'in yeri: arayüzün ilk turu kabul edildi, H ve I düzeltildi, ve (a)'nın sayımı "çoğunluk modelden" diyorsa Kapı 1 hemen yapılır. Sayım "çoğunluk hazır cümleden" diyorsa (c)'nin ilk dilimi (en çok hissedilen bir yüzey; ör. NPC cevapları) Kapı 1'den önce yapılır. Eşik (öneri, Kadir değiştirebilir): hazır cümleyle cevaplanan turların oranı yüzde 40'ın üstündeyse "çoğunluk hazır" sayılır.

Değişmeyenler: efektlerin kalanı en sonda; turda en çok beş ekran; kapıyı yalnız Kadir'in oynayışı geçirir.

### 10.3c Hamle sayımının sonucu (2026-11-13, Claude Code; çıkarım, ölçüm değil)

67 tur, anlatıcı yalnız yerel Gemma: motorun hazır cümlesi 41 (%61), model 22 (%33), ikisi birden 4 (%6). 17 tur belirsiz; motorun payı en iyimser okumada bile yaklaşık %42. Eşik (%40) her okumada aşıldı. **Sonuç: "motor hakem, model yazar"ın ilk dilimi Kapı 1'den önce yapılır.**

Tablonun gösterdiği iki ayrı kusur sınıfı:
- Sınıf 1, motor çözdü ama düz yazdı (41 tur): varış ve gezinme, "kimler var", ilan panosu, arama ve yağma, satın alma, savaş sonuçları. NPC konuşmaları zaten çoğunlukla modelden geliyor.
- Sınıf 2, model yazdı ama motor yapmadı: tur 33 (kısa dinlenme anlatıldı, motor çalıştırmadı), tur 58 (zarsız itme), tur 61 (İlahi Darbe). Bu, uydurmanın kendisidir.

İkisi tek sözleşmenin iki ihlalidir: her turun bir motor sonucu olur ve anlatım yalnız o sonucu söyler. İlk dilim için öneri: parasız yüzeylerde (varış, kimler var, arama, savaş sonucu) motor sonucu veri olarak modele verilir, model anlatır, motor anlatımı denetler (motorun verdiği ad ve sayılar yerinde mi; yeni para, eşya, hasar eklenmiş mi). Denetim düşerse bugünkü hazır cümle yedek olarak kullanılır. İş üretimi (Q kararı) ikinci dilimdir; para ve kayda dokunur.

Bedel: bu turlar bugün model çağırmıyor; ilk dilimden sonra çağıracak. Yerel Gemma'da tur başına birkaç saniye, bulutta çağrı sayısı artar. Ölçülmedi.

Kesin ölçüm için tur kaydına `narration_source` alanının yazılması önerildi (kodda var, kayda yazılmıyor). Kayıt şemasına dokunur: eski kayıtlar alan olmadan yüklenmeli, bağımsız inceleme gerekir.

### 10.4 Ön inceleme planının durumu (`ON_INCELEME_PLANI_20261112.md`)
- Görev 0 (4D yedek push) ve Görev 8 (borç defteri): geçerli, yapılmadı.
- Görev 1 (harcama kaydı yolu): geçerli; sıra 3'ten önce yapılır, çünkü bulut denemesinin harcaması o kayıttan okunacak.
- Görev 3-5 (her satırı oyunda denemek): **ertelendi.** Arayüz baştan kurulurken bugünkü ekranları satır satır denemek israftır. Kapı 1'den hemen önce, yeni arayüzle bir kez koşulur.
- Görev 6 (kök neden): satır 8 için notların H bölümü, han için I bölümü bu işi büyük ölçüde yaptı (hipotez düzeyinde; kayıtla doğrulanmadı). Satır 5 ("konuşacak kimse yok"): Kadir'in oynayışında barmenle konuşma çalıştı; hata her durumda oluşmuyor, koşulu bilinmiyor.

### 10.5 §2 tablosuna eklenen satırlar

| # | Adım | Durum (2026-11-13) | Nerede çözülür |
|---|---|---|---|
| 30 | Yapılan işin ücretini almak | Bozuk: "parayı alıyorum" bahşiş teklifi açıyor, onay sebepsiz reddediliyor; anlatıcı parayı motordan önce yazıyor (SS14) | Sıra 4 |
| 31 | Anlatıcının söylediği yere girmek | Bozuk: "hana giriyorum" olmuyor, hanın adıyla oluyor | Sıra 4 |
| 32 | Sesi ve temayı ayarlamak | Eksik: ses düzeyi müziği etkilemiyor, ayar çarkı yok | Sıra 1 ve 2 |
| 33 | Bir işin ne olduğunu anlamak | Zayıf: "nemli paketler" gibi anlaşılmaz hazır satırlar | Sıra 5 (içerik düzeltmesi ayrı ve küçük) |
| 34 | Oyunu Türkçe okumak | Zayıf: özellik, alt sınıf ve büyü adlarında İngilizce; aynı tür için iki ad (Ejderhasoyu / Ejderdoğan) | Sıra 2 (tek ad tablosu) |

| 35 | Konuşarak hamle yazmak | Yok | Sıra 2, yazı kutusu ekranı (§10.7) |

Değişen satırlar: 3, 9, 10, 11, 12, 13, 22, 23 artık "Sıra 2"dedir. 5: "bazı durumlarda bozuk; koşul bilinmiyor". 8: satır 30 ile birlikte okunur.

### 10.7 Mikrofonla yazma (Kadir, 2026-11-13, 02:23)

Karar: tarayıcının kendi ses tanıması (A) ve telefon klavyesinin mikrofonu (C). Yerel Whisper (B) yapılmaz.
- Yazı kutusunun yanına mikrofon düğmesi; basınca Türkçe (`tr-TR`) dinler, metni kutuya yazar. **Kendiliğinden göndermez;** oyuncu okur ve Gönder'e basar (yanlış duyulan hamle geri alınamaz bir tur harcar).
- Tarayıcı desteklemiyorsa düğme hiç görünmez; hata kutusu çıkmaz. Mikrofon izni reddedilirse tek satır açıklama.
- Ayrı proje değildir: sıra 2'de yazı kutusu ekranının bir parçasıdır ve tema kontrol setindeki düğmeyi kullanır.
- Telefonda ek iş yok: uzaktan erişim (Aşama 3) kurulunca klavye mikrofonu kendiliğinden çalışır.
- Gizlilik: Chrome'da ses Google'a gider. Kadir kendisi için onayladı. Yakınlar oynamadan önce onlara söylenir (Kapı 3 öncesi, Gemini veri notuyla birlikte).
- Web kaynaklarından kontrol edildi (Claude Code, 2026-11-13; hiçbir tarayıcıda elle denenmedi): Chrome çalışıyor, Firefox desteklemiyor, Edge ve Safari için kaynaklar çelişiyor. Güvenli bağlam şart: `127.0.0.1` çalışır, başka adreste HTTPS olmadan çalışmaz. Sonuç: düğme bilgisayarda Chrome'da çalışır; telefonda düğme ancak HTTPS ile görünür, klavye mikrofonu ise HTTPS istemez. Aşama 3'ün ilk denemesine eklendi: Tailscale adresi HTTPS ile sunulabiliyor mu.
- İş başlamadan Kadir Chrome'da elle dener; Edge ve Safari'de düğmenin görünüp görünmediğine bakılır.

### 10.8 Savaş ekranı (Kadir, 2026-11-13; Screenshot 21-23)

Hüküm: sıfırdan tasarlanacak. Ayrıntılı bulgular: `OYNAYIS_NOTLARI_20261113.md` bölüm X; envanter 4.3. Yolculuk tablosu satır 7: "çalışıyor ama kullanılamıyor". Tema kontrol seti onaylanınca kendi oturumunda tek ekran.

Kadir'in kararları (2026-11-13, 03:01):
1. Savunmasız ve suçsuz kişiyi öldürmek XP vermez. Oyuncuya saldıran ya da savaşa hazır düşman XP verir. Muhafız: oyuncuyu tutuklamaya çalışırken dövüşüyorsa verir, oyuncu durup dururken saldırdıysa vermez. Kuralı motor uygular. Dünyanın tepkisi (tanık, muhafız) sürer.
2. Düşmanın canı sayıyla gösterilmez; yalnız durum (sağlam, yaralı, ağır yaralı). Oyuncunun kendi canı sayıyla kalır.
3. "Hareket et · mesafe (fit)" kalkar; konum sistemi gelene kadar "Yaklaş / Uzaklaş".
4. Ad: "Savaş turu". Oyun turu sayacı savaşta ayrı durur.

Tasarım kuralları (tasarım konuşmasının girdisi):
1. Üstte ince sıra şeridi, sağda eylem sayfası; özellik dökümü Karakter sayfasında kalır.
2. Katılımcı kartlarında can göstergesi tema setindeki mühür.
3. Eylem hakları üç işaret: Eylem, Bonus eylem, Tepki; yanında hareket. Harcanan söner.
4. Yalnız o an yapılabilen düğme olur; yapılamayan soluk durur, yanında sade Türkçe neden. İç kod gösterilmez.
5. "Turu bitir" her zaman görünür.
6. 390 pikselde eylemler alttan açılan sayfa.
7. Serbest yazma savaşta kalır; düğmeler kısayoldur. Koşul: yazıyla söylenen yetenek ile düğmesi aynı motor yolundan geçer.
8. Zar anlatı sütununun içinde, sonucun yazıldığı yerde.

Motor hattı, ayrı kalemler (hepsi kırmızı testle; XP kuralı inceleme ister): XP kuralı; iç hata kodlarının Türkçe tablosu; yanlış "Bonus eylem: uygun yetenek yok" satırı; İlahi Darbe'nin yazıyla çözülmemesi; itmenin üç ayrı yolla çözülmesi (D-021); büyüyle kese almanın sebepsiz reddi (C4).

### 10.9 Denenecek: ikinci model ailesiyle bağımsız inceleme (Kadir, 2026-11-13, 04:16)

Kadir'in OpenAI aboneliği var. Codex, Claude Code'a alt ajan olarak değil, araç olarak bağlanabilir (etkileşimsiz komut ya da MCP sunucusu; komut adları resmi belgeden doğrulanmadı).
- Kullanım yeri yalnız inceleme; kod yazmaz. Tek deneme: para ya da kayda dokunan ilk motor işinin (iş ücreti hatası) bağımsız incelemesi. Claude'un ve Codex'in inceleme raporları yan yana konur.
- Kalıcı olma koşulu: Codex, Claude incelemesinin kaçırdığı en az bir gerçek kusur bulur. Bulmazsa bırakılır.
- Zamanı: yeniden tasarım planı onaylandıktan sonra, o iş başlamadan önce. Şimdi kurulmaz.
- Koşullar: kod OpenAI'a gider; kurulumdan önce Kadir'in ayrıca onayı. Anahtarı yalnız Kadir girer. Yalnız OpenAI'ın kendi aracı; üçüncü taraf köprü paketi kurulmaz.
- Beklenti: hız kazandırmaz; kazanç kalite tarafındadır.

### 10.10 Düzeltme: kodda harcama sınırı yok (2026-11-13)

Bölüm 5'teki ve 12 Kasım'daki "ortak aylık Haiku sınırı var (HaikuSpend)" bilgisi yanlıştır. Koddan doğrulandı (ai-dnd/api/model_chain.py, origin/main 10ffd8cb): aylık dolar sınırı 3 Kasım'da sahibin kararıyla kaldırılmış; HaikuSpend yalnız token sayar ve yalnız sayaç dosyası okunamıyor ya da yazılamıyorsa Haiku'yu durdurur. Sayaç çalışıyor: Kasım için girdi 9.344.320, çıktı 296.505 token; yaklaşık 1,1 USD. Bölüm 5 iş 3 şöyle okunur: ortak tavan yeniden eklenir ve oyuncu başına sınır onun içinde durur; ikisi de Aşama 3'tedir. O zamana kadar koruma kod dışındadır: sağlayıcı panelindeki sınır ve her oynayıştan önce ve sonra sayacın okunması. Üst plan: YENIDEN_TASARIM_PLANI_20261113.md; incelemesi: PLAN_INCELEMESI_20261113.md. Kadir planı onayladı; bu belgenin bölüm 10'undaki sıra ile plan çelişirse plan geçerlidir.

### 10.6 Açık kalanlar
- Dinlenme düğmelerinin yeri: Kadir Çatışma sekmesindekileri beğendi; hangi düğmeleri kastettiği notlarda belirsiz (T). Savaş dışında kimse Çatışma sekmesine bakmaz; yakınlar için bulunabilirlik Kapı 2'de ölçülür.
- Eklenecek iki tür hangileri: belirtilmedi. Portre sayısı o zamana kadar 10 tür üzerinden hesaplanır.
- Hazır `select` ve elle yazılmış renk kodu sayımı yapılmadı.
- H ve I bölümlerinin kök nedenleri kod okumasına dayanır; kayıtla doğrulanmadı.
- Arayüz dalındaki `CLAUDE.md` eklemesi `main`'de değil; diğer worktree'ler kuralı görmez.
