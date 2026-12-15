# YOL HARİTASI (2026-11-12, onaylı)

Durum: Kadir onayladı (2026-11-12). Bu belge `YOL_HARITASI_REVIZYON_20261104.md` belgesinin yerine geçer. Şu an Faz 0.

Kaynaklar: `OYUN_TARIFI_KADIR_20261031.md`, `YOL_HARITASI_ONERI_20261031.md`, `YOL_HARITASI_REVIZYON_20261104.md`, `HANDOFF.md` (4A ve 4B bölümleri, §7, §8), `DILIM4_TASARIM_TASLAK_20261110.md`, `UI_TASARIM_PLANI_20261111.md`, `UI_DILIM1_PLAN_20261111.md`, Dilim 4C ledger'ı, `docs/agents/debt-register.md`, `main` dalının 12 Kasım commit geçmişi.

## 1. Başarı ölçüsü (değişmedi)

Testler değil: Kadir 30 dakika oynar, en az 2 gerçek iz bulur, birinin peşine düşer, bir seçiminin sonucunu görür ve "şimdi ne olacak?" der. Ürünü yalnız Kadir kabul eder.

## 2. Neredeyiz

**Bitti ve `main`'de**
- Dilim 0 (arayüz turu), Dilim 1 (para ve kişisel hafıza), Dilim 2 (görevler ve izler), Dilim 3 (dünya davranışları; 3B, 3C, 3D).
- Dilim 4A (savaşın kapısı, ölüm denetimi), 4B (XP ve seviye), 4C (büyü çekirdeği; PR #30).
- Arayüz: temel (PR #26, #27), dilim 2 (PR #29), dilim 3 (PR #31). Metin düzeltmesi rc18 (PR #32).
- 4B sonundaki tam paket: 9323 test, 0 başarısız.

**Planlanmış, başlamamış**
- Dilim 4D: han odası, nesne durumu, Neverwinter Wood yolu, bayat sahne.
- Dilim 5 adayları: zanaat, yeniden yüklemeden sonra Geri Al, bellek ve dil cilası, kalan 6 sınıfın seviye tablosu.
- Eski sıranın sonu: ön zinciri sadeleştirme, motor defteri, üç oturumluk oyun testi, ilk sürüm.

**Asıl bulgu**
- Hiçbir dilim Kadir tarafından kabul edilmedi; hepsi "oynayış bekliyor" (`HANDOFF.md` §8.5).
- Dilim kapısındaki "Kadir 30 dakika oynar" maddesi 4 Kasım'da gevşetildi. 4B oynanmadan geçildi (`HANDOFF.md`, 11 Kasım).
- Kayıtlı son oynayış notu 3 Kasım tarihli. Kadir sonra da oynadı (12 Kasım beyanı; tarih ve not kayıtlı değil). Başarı ölçüsü kayıtlı bir oynayışla hiç sınanmadı.
- 31 Ekim'de dondurulanlar listesinde "yalnız test sayısıyla ilerleme ölçmek" vardı. Bugünkü durum buna yaklaştı.

Bu yüzden yeni sıranın ilk işi yeni özellik değil, oynayıştır.

## 3. Yeni sıra

Her fazın bir bitiş kapısı var. Kapı geçilmeden sonraki faz başlamaz. Süre tahmini yazılmaz. Boyutlar: S küçük, M orta, L büyük.

### Faz 0: Dur ve oyna (S)

Amaç: başarı ölçüsünü `main`'in bugünkü hâliyle sınamak.

- Hazırlık (ajan): tek tıkla açılan güncel sürüm, temiz kampanya, Carius (Fighter, seviye 3), not şablonu. Yeni motor işi yok.
- Kadir 30 dakika oynar. Notlar `CANLI_OYUN_NOTLARI` biçiminde yazılır.
- Çıktı: kırık listesi (en çok rahatsız eden 10 madde, sıralı) ve tek cümlelik hüküm: "devam ederdim" ya da "etmezdim".

Bitiş kapısı: oynayış yapıldı ve notlar yazıldı. Sonuç ne olursa olsun Faz 1 başlar; sonuç yalnızca Faz 2'nin içeriğini belirler.

### Faz 1: Bekleyen kararlar ve temizlik (S)

Amaç: Kadir'i bekleyen her şeyi kapatmak ki ajanlar boşa beklemesin.

- Onay listesi: 4A, 4B ve 4C'deki `[GEVŞETME OLABİLİR]` test değişiklikleri.
- Borç defterinde Kadir'i bekleyen 9 karar: D-014, D-020, D-021, D-023, D-034, D-039, D-056, D-061, D-062.
- Depo görünürlüğü: özele çevrildi (2026-11-12).
- Bayat belgeler: `AGENTS.md`, `START_HERE.md` sadeleştirildi; `replit.md`, `DEVELOPER_RECOMMENDATIONS.md` ve Cursor kural dosyası arşive taşındı (PR #33).
- `HANDOFF.md` 92 KB'tan 10 KB'a indi; eski bölümler `HANDOFF_ARSIV_20261112.md` içinde.

Bitiş kapısı: listedeki her kalem "onaylandı", "reddedildi" ya da "ertelendi (neden)" olarak işaretli.

### Faz 2: Oynayışın gösterdiği kırıklar + 4D (M-L)

Amaç: Faz 0'da Kadir'i rahatsız eden şeyleri düzeltmek.

- Önce Faz 0 kırık listesi, sıfır tolerans olanlar en başta.
- Dilim 4D'den yalnızca oynayışta karşılaşılanlar: han odası (M), nesne durumu (M-L), Neverwinter Wood yolu (S-M), bayat sahne (S). Oynayışta hiç değmeyen kalem Faz 6'ya park edilir.
- Arayüzde oynanan yolun eksik ekranları. Kalan ekranlar sonraya.
- Kural: "yama döngüsü yok" sürer. Her şikâyete yeni kalıp eklenmez; model önerir, Python doğrular.

Bitiş kapısı: Kadir yeniden 30 dakika oynar; en fazla 3 kırık ve "devam ederdim". Bu, eski planın "Adım 4" kapısıdır. İki denemede tutmazsa yön ve mimari yeniden konuşulur (31 Ekim kararı).

### Faz 3: Üç oturum (M)

Amaç: oyunun ilk yarım saatten sonra da tuttuğunu görmek.

- Kadir aynı kampanyada üç ayrı oturum oynar.
- Sınanan: hafıza (2 oturum sonra doğru hatırlama), izlerin birbirine bağlanması, seçimlerin kalıcı sonucu, kayıt ve Geri Al.
- Gerekirse: motor defteri, ön zincirin sadeleştirilmesi (eski adım 5 ve 6). Yalnızca oturumlar sorun gösterirse yapılır.

Bitiş kapısı: Kadir ikinci ve üçüncü oturumu kendi isteğiyle açar.

### Faz 4: Kendi dünyan ve lisans (L)

Amaç: oyunu başkasına gösterilebilir hâle getirmek.

- Forgotten Realms içeriği satışa uygun değil (Kadir kararı). Yerine kendi dünya ya da yalnız SRD 5.2 (CC-BY) içeriği.
- `content/rules/phb2024` içindeki kural verisi SRD 5.2 ile karşılaştırılır; SRD dışı her şey çıkarılır ya da yeniden yazılır.
- Oyun adı, yer ve kişi adları, atıf metni.
- Bu faz bir hukuk incelemesi ister; ajan hukuki onay veremez.

Bitiş kapısı: depoda ve oyunda lisanssız içerik kalmadı; inceleme yazılı.

### Faz 5: Yabancı oyuncular, kapalı test (L)

Amaç: Kadir dışında 3-5 kişinin oynaması.

- Barındırma kararı: oyun nerede çalışacak, model zinciri ne olacak (bugün: Gemini, Haiku, yerel Gemma).
- Tur başına çağrı, token ve sağlayıcı kaydı; oyuncu başına aylık maliyet ölçümü.
- Prompt caching.
- İçerik sınırları belgesi: oyun 18+ (Kadir kararı, 1 Kasım). Neyin asla üretilmeyeceği yazılı olur.
- Hesap, kayıt gizliliği, iki oyuncunun birbirinin kaydını görememesi (`TwoPlayerIsolationTests` içindeki iki test 22 Ekim'de kırıktı; bugünkü durumu doğrulanmadı).
- Geri bildirim toplama yolu.

Bitiş kapısı: 3-5 kişi en az birer oturum oynadı; maliyet ölçüldü; güvenlik kapısı yeşil.

### Faz 6: Satış (L)

Amaç: ücretli sürüm.

- Platform kararı (web, mobil, PC), abonelik ve ödeme, kullanım koşulları, KVKK.
- İngilizce dil desteği (bekleyen parklar: D-014, D-021).
- Kalan sınıflar, 5. seviyenin üstü, zanaat, yeniden yüklemeden sonra Geri Al, bellek ve dil cilası. Her biri yalnızca oyuncular isterse.
- Medya, mikrofon, ses.

Bitiş kapısı: Faz 5 oyuncularının ölçülen maliyeti abonelik fiyatının altında ve ödeme uçtan uca çalışıyor.

## 4. Şimdilik yapılmayacaklar

- Faz 0 bitmeden yeni sınıf, yeni büyü, yeni kural ya da yeni dilim.
- Abonelik altyapısı (Kadir kararı: 30 dakika eşiği geçilmeden yok).
- Kiralık GPU ya da ikinci bir "yönetici model".
- Yalnız test sayısıyla ilerleme ölçmek.

## 5. Kadir'in kararları (2026-11-12)

1. Sıra onaylandı: 4D ve Dilim 5 beklenmeden önce oynanır. Faz 0 bitene kadar yeni dilim başlamaz.
2. Faz 0 oynayışı bulut zinciriyle yapılır (Gemini, sonra Haiku). Harcama günlük kayda yazılır.
3. Depo özele çevrildi (2026-11-12, doğrulandı: girişsiz erişim kapalı).
4. İlk sürümde "kendi anahtarını getir" yok kararı (1 Kasım) sürer; hukuk incelemesi olmadan eklenmez.
5. Faz 4 yönü: kural verisi için yalnız SRD 5.2, dünya için kendi dünya. Hukuk incelemesi şart.
6. Oynayış kapısı geri geldi: Kadir en az 10 dakika oynamadan hiçbir dilim "bitti" sayılmaz (`CLAUDE.md`, Sahibin kuralları).
7. Sabah özeti: Kadir yokken yapılan her çalışmanın sonunda en çok beş satırlık sade özet (`CLAUDE.md`).
8. Ekran kartı alınmaz, kiralık GPU ve ikinci "yönetici model" kurulmaz.
9. İçerik sınırları belgesi yabancı oyunculardan önce (Faz 5) yazılır.

**Faz 0 oynayışı:** 12 Kasım 2026 (Kadir: "bugün"). Notlar: `OYNAYIS_NOTLARI_20261112.md`.

**Akşam kararları (Kadir, 2026-11-12, 20:57)**

10. Kural içeriği (büyü, feat, geçmiş, tür) değişmez: Kadir lisans başvurusu yapacak; açık bir ret gelmeden SRD 5.2 dışı içerik oyundan çıkarılmaz. Son karardır. Sonuç: Faz 4'ün "lisanssız içerik kalmadı" kapısı, başvurunun cevabına bağlıdır. Fark listesi: proje belgesi `claude/SRD52_FARK_VE_API_ADAYLARI_2026-11-12.md` (52 büyü + 17 ad farkı, 58 feat, 12 geçmiş, 1 tür).
11. "SRD kapısı" testi yazılmaz (10. karar gereği).
12. Anadolu/Türk folkloru dünyası: hayır. Kadir ileride kendi özgün fantastik dünyasını kuracak.
13. Onaylandı (Faz 2 sonrası, derleme zamanında alınır, motorun tur yolundan dış çağrı yok): CC0 müze görselleri (Met Open Access), game-icons simgeleri, CC0 ortam sesi paketi. Her biri için önce lisans ve atıf şartı doğrulanır.
14. 12 Kasım oynayışı (yaklaşık 30 tur) yalnızca arayüze odaklandı; başarı ölçüsü sınanmadı (Kadir beyanı, 21:01). Faz 0 kapısı AÇIK. Arayüz bulguları `OYNAYIS_NOTLARI_20261112.md` 6-8. bölümlerde; arayüz planı `UI_KURULUM_AKISI_TASARIM_20261112.md` (A ve L başladı).

15. Arayüz planı kesme çizgisi (Kadir, 21:03): `UI_KURULUM_AKISI_TASARIM_20261112.md` §0. A, B, C, D ve L-küçük biter; sonra durulur ve Kadir 30 dakika oynar. E, F, G, H, I, J ve beş panel oynayıştan sonra kararla.
16. Yerel dalların yedek için origin'e gönderilmesi onaylandı (main'e dokunmadan).

17. Varlık kaynakları (Kadir beyanı, 21:06): ana menü müziği `Nordisk Ritual.mp3` Suno ile, Premier abonelik sırasında üretildi (Suno'nun yardım sayfasına göre abonelik sırasında yapılan şarkılara ticari kullanım hakkı verilir). Logo ve animasyon Google Flow ile, Google AI Ultra planında üretildi. Google Flow yardım sayfası (12 Kasım 2026): "Google won't claim ownership over that content"; ticari kullanım için açık izin ya da yasak cümlesi yok, Hizmet Şartları'na yönlendiriyor; tüm çıktılarda görünmez SynthID filigranı var. Ticari kullanımın açık dayanağı ve kullanılan modelin ön izleme durumu doğrulanmadı; satıştan önce kapanacak madde.

Bekleyen onaylar ve borç kararları: `KARAR_LISTESI_20261112.md`.

## 6. Doğrulanmayanlar

- 4C'nin dilim sonu tam paket sonucu ve 4C devir notu okunmadı; "4C bitti" bilgisi PR #30'un `main`'e birleşmiş olmasına dayanır.
- Arayüz planındaki 15 ekrandan hangilerinin bittiği sayılmadı.
- Borç defterindeki açık kalem sayısı yaklaşık 54 (73 satırın); tek tek okunmadı.
- `content/` içindeki kitap metninin kapsamı ölçülmedi.
- `task/ui-slice3-20261112` dalında `main`'de görünmeyen 5 commit var. PR #31 tek commit olarak birleştirildiyse bu beklenir; içerik farkı karşılaştırılmadı.
- Dilim 0-4C dallarının `main`'de olduğu git ile doğrulandı.
- Hiçbir test bu oturumda koşulmadı.
