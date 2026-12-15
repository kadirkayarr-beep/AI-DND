Bu oturumda ürün kodu, test ve ayar dosyası DEĞİŞMEZ. Tek çıktın bir plan dosyasıdır. Commit, push, merge, silme yok. Dal açma, worktree kurma, sunucu başlatma ya da durdurma yok. Anahtar dosyalarını açma.

Başka bir oturum şu an iki iş yapıyor: PR #34'ü main'e birleştiriyor ve narration_source işini C:\Users\Kadir\Desktop\AI-DND-narration-source klasöründe (dal: task/narration-source-20261113) yürütüyor. İkisine de dokunma.

Bu bir üst plandır. Kadir'in açık talimatı: writing-plans ve brainstorming skill'lerinin biçimi bu belgede KULLANILMAZ; biçim aşağıda verilmiştir. O skill'ler, her kalem başlamadan önce yazılacak kalem planlarında kullanılır.

## 1. Oku (bu sırayla)
Plan klasörü: C:\Users\Kadir\Desktop\AI-DND-b01-isolated\ (aşağıda "PLAN\").
1. Açıldığın klasördeki CLAUDE.md ve C:\Users\Kadir\Desktop\AI-DND-ui-a\CLAUDE.md. İkincisinde "Arayüz işi (Kadir, 2026-11-13)" bölümü var (commit 7d61ee5e); main'de yok. Aynı metin PLAN\ARAYUZ_KALITE_KURALLARI_20261113.md bölüm 1'de de durur.
2. PLAN\ANA_ENVANTER_20261113.md
3. PLAN\OYNAYIS_NOTLARI_20261113.md (baştan sona: A-V, L-sonuç, W, X ve içindeki "X-ek", L-sonuç TEKRAR)
4. PLAN\OYNAYIS_HAMLE_KAYDI_20261113_drago.txt
5. PLAN\PROTOTIP_ENVANTERI_20261113.md (33 madde)
6. PLAN\KESME_SONRASI_TASARIM_20261112.md: bölüm 1, 2, 5, 6 ve bölüm 10'un tamamı (10.1-10.8; 10.3b ve 10.3c dahil)
7. PLAN\MOTOR_HAKEM_MODEL_YAZAR_TASARIM_20261113.md (tamamı; 4b dahil)
8. PLAN\ARAYUZ_KALITE_KURALLARI_20261113.md
9. PLAN\ON_INCELEME_PLANI_20261112.md (baştaki güncelleme notu ve Görev 0, 1, 8)
10. PLAN\KARAR_LISTESI_20261112.md, PLAN\ONAY_LISTESI_UI_20261112.md, PLAN\UI_BILINEN_KIRIKLAR_20261111.md
11. PLAN\UI_KURULUM_AKISI_TASARIM_20261112.md (bölüm 0 kesme çizgisi ve parça listesi A0-M) ve PLAN\OYNAYIS_NOTLARI_20261112.md bölüm 6-8
Bir dosya ya da bölüm bulunamazsa durma; planın "Doğrulanmayanlar" bölümüne yaz.

Geçerlilik sırası (çelişkide): Kadir'in en yeni tarihli kararı; sonra KESME_SONRASI bölüm 10 (içinde 10.3b, 10.3'ün önündedir); sonra MOTOR_HAKEM tasarımı; sonra ANA_ENVANTER; sonra eski belgeler. Çelişkiyi sessizce çözme; "Çelişkiler" bölümüne yaz.
Bilinen iki çelişki: (1) ANA_ENVANTER bölüm 0 ilke 6 "üç iş aynı anda yürümez" der; KESME_SONRASI 10.3b bunu değiştirdi: arayüz ve motor ayrı worktree'de aynı anda yürür, motor hattında aynı anda tek iş olur. 10.3b geçerlidir. (2) ANA_ENVANTER bölüm 10'daki "yeni oturumun ilk mesajı" satırının yerine bu istem geçer.

## 2. Yaz
Dosya: C:\Users\Kadir\Desktop\AI-DND-b01-isolated\YENIDEN_TASARIM_PLANI_20261113.md (bugün yok; yeni oluştur).
Üst plan: kalemleri, sırayı, bağımlılıkları, kapıları ve kanıtı tanımlar. Görev düzeyinde adım adım plan burada yazılmaz.
Dil: kısa, açık, sade Türkçe; Kadir programcı değil. Süre tahmini yazma; boyut yaz (S, M, L).

## 3. Planın bölümleri (hepsi zorunlu, bu sırayla)

### 3.1 Bugünkü durum (yalnız okuma komutlarıyla doğrula; git fetch serbest)
Her dal ve worktree için: adı, klasörü, uç commit, uzak depodaki uç, main'e göre önde ve geride commit sayısı, açık PR ve CI durumu.
Bulut oturumunun 13 Kasım 03:45'te gördüğü (yeniden doğrula, değişmiş olabilir):
- main ve origin/main: a3ff9828. C:\Users\Kadir\Desktop\AI - DND klasörü main dalında değil, dev/ai-dnd dalında ve aynı commit'te.
- PR #34: claude/ui-l-motor-a-0bbf39, dd398b16, main'den 5 commit önde, açık, CI yeşil; Kadir birleştirme talimatını verdi.
- task/ui-a-gorsel-20261112: yerel 7d61ee5e, uzak 885f4447 (bir commit push edilmedi), main'den 31 commit önde, 0 geride.
- task/portre-p1-20261112: d3fd6932, uzakta aynı.
- task/dilim4d-places-20261112: a566212a, uzak depoda yok.
- task/narration-source-20261113: a3ff9828 (henüz commit yok), klasör AI-DND-narration-source.
- İnceleme kopyası sunucuları 8009 ve 22786; Kadir'in sunucuları 8008 ve 22785.
Her dal için bu planda ne olacağını yaz: temel alınır, birleştirilir, bekler ya da bırakılır (bırakmak silmek değildir). Yeni arayüz işinin ve yeni motor işinin hangi daldan çıkacağını, ui-a dalındaki 31 commit'in akıbetini ve "Arayüz işi" bölümünün main'e nasıl gireceğini yaz.

### 3.2 Dört sayım (kod değiştirmeden; sonucu rakamla ve hangi commit'te saydığınla yaz)
PR #34 birleştiyse güncel origin/main üzerinde say (çalışma klasörü eski kalmış olabilir; git grep ve git show ile origin/main'i oku).
(a) ai-dnd/game.py içindeki finish_turn çıkışlarından kaçı MOTOR_HAKEM Dilim 1 kapsamına giriyor; yüzeye göre say (varış ve gezinme, kimler var, inceleme, arama, konuşmayı bitirme, savaş sonucu, diğer). Para içerenleri ayrı say. Karşılaştırma için: a3ff9828'de 56 "finish_turn(" ve 132 "direct_response" geçişi sayıldı.
(b) Hazır cümleyi sabitleyen testler: kaç dosya, kaç test. Dilim 1'de eşit sıkılıkla yeniden yazılacak ve onay listesine "[GEVŞETME OLABİLİR]" işaretiyle girecekler.
(c) Yerel Gemma ile bugünkü ortanca tur süresi; model çağıran ve çağırmayan turlar ayrı. Yalnız var olan kayıtlardan çıkar (harcama kaydındaki süre alanı, sunucu günlükleri, hamle kaydı). Kayıtlar yetmiyorsa ölçme; nasıl ölçüleceğini yaz ve Kadir'den beklenen kararlara ekle.
(d) 13 Kasım oynayışının 67 turunda model hangi öneri türünde (kişi, sahne ayrıntısı, dükkân, yer, eşya isteği) kaç öneri yaptı, kaçı kabul edildi, kaçı hangi nedenle reddedildi; her öneri türü hangi tur türünde açık (ör. _scene_detail_proposals_allowed hangi koşulda doğru dönüyor). Kayıt bunu tutmuyorsa söyle ve hangi alanın eklenmesi gerektiğini yaz.
Yapamadığın sayım için nedeni ve "tahmin" diye işaretli en yakın tahmini yaz.

### 3.3 Hat A: Arayüz
A0. Tasarım konuşması: tema kontrol setinden önce Kadir'le kapatılması gereken tasarım soruları, numaralı. Kapanmış kararları yeniden sorma; kapanmış kararların kaynakları: ANA_ENVANTER bölüm 8b, OYNAYIS_NOTLARI bölüm G (14 karar) ve X-ek, KESME_SONRASI 10.7 (mikrofon) ve 10.8 (savaş: dört karar ve tasarım kuralları).
A1. Tema kontrol seti ve tek galeri sayfası; gece ve gündüz; 1440 ve 390 piksel. İçinde en az: düğme, açılır liste, onay kutusu, seçim kartı, sayaç, rozet, bölüm başlığı, sayı kutusu, kendiliğinden kapanan bildirim, pencere ve yapışkan kapatma, ayar çarkı, mikrofon düğmesi, can göstergesi (mühür; şişe seçenek), büyü yuvası (mum), zar. Kadir galeriyi ekran görüntüsünden onaylamadan A2 başlamaz. En güçlü model.
A2. Ekranlar. Bir turda en çok beş ekran; her ekran ayrı oturum; her turun sonunda Kadir bakar. Önerilen ilk tur: savaş ekranı, büyü seçimi, kimlik, karakter sayfası özeti, yazı kutusu (mikrofon dahil). Ana menü, ses, logo ve ayar çarkının hangi turda olduğunu sen yerleştir; OYNAYIS_NOTLARI bölüm U'daki sırayla (önce çark, müzik, logo) çelişiyorsa "Çelişkiler"e yaz ve gerekçeli öneri ver. Kalan bütün ekranları sonraki turlara böl; ANA_ENVANTER bölüm 1-4'teki hiçbir satır açıkta kalmasın.
İlk ekranda bir kez: ARAYUZ_KALITE_KURALLARI bölüm 5'teki iki modelli kör karşılaştırma.
Her ekran için yaz: hedef (prototip dosyası, PROTOTIP_ENVANTERI satırı ya da Kadir'in ekran görüntüsü numarası), Kadir'in şikâyeti (not bölümü), boyut, model, kullanılacak hazır bileşenler (artifacts/ai-dnd-experience/src/components/ui; adlarını doğrula), "Arayüz işi" bitti tanımının sekiz maddesinin her biri için kanıt, ayrı gözle inceleme oturumu, Hat B'ye bağımlılık, Kadir'den beklenen karar.

### 3.4 Hat B: Motor (aynı anda tek iş; game.py tek yazıcı; dokunulan bölge önce ayrı modüle taşınır, davranış değişmez)
B0. narration_source alanı tur kaydına yazılır (tasarım Dilim 0). Kadir onayladı (13 Kasım 03:17), başka oturumda sürüyor; durumunu 3.1'e yaz. Değerler kodda var olanlardır; tam listeyi koddan çıkar ve MOTOR_HAKEM bölüm 6'daki "en az %80 modelden" ölçütünde hangi değerlerin model sayılacağını yaz. (d) sayımı ek alan gerektiriyorsa B0'ın devamı olarak ayrı kalem yaz.
B1. İş ücreti hatası (OYNAYIS_NOTLARI H; envanter 5.1) ve genel sözcükle hana girememe (I; 5.2).
B2. Tasarım Dilim 1: parasız sonuçları model anlatır; savaşta en çok üç cümle; para ve zar satırı motor cümlesi kalır.
B3. Tasarım 2a (nedenli ret, hata kodu tablosu), 2b (yazı ile düğme aynı yol, bonus eylem listesi), 2c (konuşma hamleyi yutmaz, savaş onayı tutarlı).
B4. Kapı 1'den sonra: 2d, Dilim 3 (model iş önerir), Dilim 4 (üslup), öneri şeritleri Ş2-Ş8 ((d)'nin sonucuna göre sıralı), cinayet XP kuralı (ai-dnd/xp.py: award_defeated_combat, award_downed; savaşı kimin başlattığını tutan alan bugün yok).
Ayrıca yerleştir: ANA_ENVANTER 5.1-5.16'nın her biri; X-ek'teki M1-M4; açılış cümlesine ham köken metninin girmesi; peynir evinin sokak pazarı gibi anlatılması; "Prone" gibi İngilizce sözcükler.
Tek Türkçe ad tablosu (tür, sınıf, alt sınıf, özellik, hüner, büyü): bugün iki ayrı yerde. PR #34'te content/names/tr_names.json ve ai-dnd/tr_names.py; ui-a dalında artifacts/ai-dnd-experience/src/lib/tr-names.ts; main'de yalnız src/lib/spell-names.ts. Tek kaynağın hangisi olacağını, diğerinin ondan nasıl üretileceğini ve hangi hattın yazıcı olduğunu yaz.
Her kalem için yaz: dokunulan dosya ve işlevler, önce ayrılacak bölge, kırmızı testin adı ve neyi kanıtladığı, bağlanacağı yolculuk senaryosu, para / kayıt / XP / Geri Al'a dokunur mu, inceleme seviyesi ve model, boyut, geri alma yolu (bozulursa nasıl kapatılır), Kadir'in oynayarak neyi kontrol edeceği.

### 3.5 Hatlar arası bağımlılık ve ortak dosyalar
İki hattın birlikte dokunduğu her dosyayı listele (API sözleşmesi, lib/api-spec/openapi.yaml ve üretilen istemci, ad tablosu, kayıt şeması) ve her biri için tek yazıcıyı ve sırayı yaz. Arayüzün motordan beklediği her şeyi listele; en az: düşman canının durum olarak verilmesi, "Yaklaş / Uzaklaş" eylemi, eylem haklarının (Eylem, Bonus eylem, Tepki, hareket) doğru listesi, yapılamayan eylemin Türkçe nedeni, seviye atlama ve ölüm kurtarma verisi. Motor verisi hazır olmayan ekran o veriyi uydurmaz; ya bekler ya da o parça olmadan teslim edilir ve bu açıkça yazılır.

### 3.6 Kapılar ve kayıt
- Galeri kapısı (A1 sonu).
- Her arayüz turunun sonu: Kadir en az 10 dakika oynar.
- Her motor kaleminin sonu: Kadir'in oynayarak kontrol edeceği tek şey.
- Tam paket ve bütün dal incelemesinin koşulacağı ara kapıları işaretle.
- Kapı 1: Kadir 30 dakika, bulut zinciriyle oynar. Koşulları: arayüzün ilk turu kabul edildi; B0-B3 bitti. Geçme ölçütü: dört kutunun dördü (en az iki iz, birinin peşine düşme, bir seçimin sonucunu görme, "şimdi ne olacak?") ve "devam ederdim". Ek ölçütler MOTOR_HAKEM bölüm 6'dadır. Kapı 1'den önce ayrıca: harcama kaydının hangi dosyaya yazıldığı (ON_INCELEME Görev 1) ve ertelenen ön inceleme turları (Görev 3-5; yeni arayüzle bir kez).
- Kapı 1 geçilmezse ne olur (KESME_SONRASI bölüm 1 kural 3 ve 10.2).
- Kapı 1'den sonrası değişmedi; yalnız başlık olarak yaz: Kapı 2, Aşama 2, Aşama 3 (uzaktan erişim, oyuncu başına sınır, kayıt ayrımı), Kapı 3, Faz 4-6.
- Uygulama sırasında kararların ve parkların yazılacağı ledger dosyasının adı (.superpowers/sdd/<plan>/progress.md).

### 3.7 Tavan denetimi
Kapı 1'den önceki bütün kalemleri say (arayüz ekranları ve motor kalemleri ayrı). Kural: bir aşamada en çok beş parça; fazlası için ya bir parça havuza döner ya da Kadir açıkça onaylar. Sayı beşi aşıyorsa gizleme: neyin ertelenebileceğini gerekçesiyle öner ve Kadir'e karar olarak sor.

### 3.8 İzlenebilirlik tablosu (eksik kalmaması için en önemli bölüm)
Kaynak başına bir tablo; her satırda kaynak satırı ve karşılığı.
Kaynaklar: ANA_ENVANTER'in her satırı (bölüm 0-11); PROTOTIP_ENVANTERI'nin 33 maddesi; OYNAYIS_NOTLARI_20261113'ün her bölümündeki her istek ve hata; OYNAYIS_NOTLARI_20261112 bölüm 6-8'in her bulgusu; KESME_SONRASI yolculuk tablosunun 35 satırı (bölüm 2 ve 10.5); UI_KURULUM_AKISI parçaları A0-M; KARAR_LISTESI ve ONAY_LISTESI'ndeki açık kalemler; UI_BILINEN_KIRIKLAR.
Karşılık tam olarak biri: plan kalemi numarası; "Kapı 1 sonrası" ve kalem numarası; "havuz"; "donuk (Kadir)"; "bitti" ve kanıtı (commit ya da dosya); "yapılmayacak" ve neden.
Karşılığı olmayan satır kalırsa plan bitmemiştir. Her tablonun altına say: kaç satır, kaçı hangi sınıfta.

### 3.9 Bütçe ve model
Her kalem için model ve kaba token bütçesi (düşük, orta, yüksek). En güçlü modeli isteyen kalemleri topla ve haftalık limite sığıp sığmadığını söyle; sığmıyorsa sıra öner. Bilmiyorsan "bilmiyorum" de.

### 3.10 Bekleyen küçük işler
PR #34 birleştirmesinin sonucu ve main CI'ı; ui-a dalındaki 7d61ee5e commit'inin push'u; 4D dalının yedek push'u (ON_INCELEME Görev 0); borç defteri güncellemesi (Görev 8); onay listesine eklenecek maddeler; docs/design/INDEX.md güncellemesi; bu planın yerine geçtiği eski plan belgelerinin listesi; inceleme kopyası sunucularının kapatılması. Her biri için: kim, ne zaman, Kadir'in onayı gerekir mi.

### 3.11 Riskler, Çelişkiler, İtirazlar, Doğrulanmayanlar
- Riskler: en çok on; her birinin belirtisi ve karşılığı.
- Çelişkiler: belgeler arasında bulduğun her çelişki ve önerin (yukarıdaki iki bilinen çelişki dahil).
- İtirazlar: tasarım belgelerinde ya da bu istemde yanlış ya da uygulanamaz bulduğun her şey. Belgeyi değiştirme; itirazı gerekçesiyle yaz. Yoksa "yok" yaz.
- Doğrulanmayanlar: koda ya da çalışan oyuna bakarak doğrulamadığın her iddia.

### 3.12 Kadir'den beklenen kararlar
Numaralı, her biri tek cümle, önerinle birlikte. İçermesi gerekenler: ANA_ENVANTER'de durumu KARAR olan her satır (ör. 5.12, 5.14); tavan aşımı; ilk arayüz turunun ekranları; hangi dalın temel alınacağı ve ui-a'daki 31 commit; tek ad tablosunun kaynağı; eklenecek iki tür (hangileri; o zamana kadar 10 tür); dinlenme düğmelerinin tek yeri; model iş üretmeden önce Kapı 1'in yapılması; yakınlar için ücretsiz Gemini katmanının veri kullanımı; (c) ölçülemediyse tur süresi ölçümü.

## 4. Kurallar
- Tahminle yazma. Bir dosya ya da işlev adını yazmadan önce var olduğunu doğrula (önce graphify query, sonra dosya).
- Kapanmış kararı yeniden açma; yalnız "İtirazlar"da gerekçeyle itiraz et.
- Yeni özellik ekleme. Belgelerde olmayan bir iş gerekli görünüyorsa "İtirazlar"a öneri olarak yaz.
- Kalite hızdan önce gelir (ANA_ENVANTER ilke 3). Güvenlik kuralları ve CLAUDE.md'deki "Dokunulmaz" listesi aynen geçerlidir.
- Emin olmadığın her şeye "doğrulamadım" de.
- Planın ve raporun ilk satırı: "Kısayol: yok" ya da "Kısayol: <ne, neden>".
- Bitince bana yalnız şunları yaz: dosya adı; 3.2'deki dört sayımın sonucu; 3.7'deki iki sayı; 3.8'deki toplam satır sayısı ve karşılıksız kalan satır sayısı (sıfır olmalı); 3.12'deki karar sayısı. En çok on satır.
- Plan, bulut oturumunda bağımsız incelenecek ve sonra Kadir onaylayacak. İkisi de bitmeden uygulamaya başlama.
