# Ön İnceleme Uygulama Planı (Kapı 1'den önce)

> **13 Kasım güncellemesi:** Görev 3-5 ertelendi (yeni arayüzle, Kapı 1'den hemen önce koşulur). Görev 0, 1 ve 8 geçerli. Ayrıntı: `KESME_SONRASI_TASARIM_20261112.md` §10.4.

> **Ajan için:** Bu planı görev görev uygula (superpowers:executing-plans). Adımlar işaret kutusuyla (`- [ ]`) izlenir. Görev 1-7'de ürün kodu DEĞİŞMEZ; yalnız belge yazılır.

**Hedef:** 29 satırlık oyuncu yolculuğu tablosunu gerçek oyunda deneyerek tahminden kanıta çevirmek ve Kadir'e en çok beş maddelik "Kapı 1'den önce düzeltilecekler" listesi sunmak.

**Yaklaşım:** Oyunun ayrı bir kopyası ayrı kayıt dosyası ve ayrı portlarla açılır. İki karakterle (savaşçı, büyücü) her satır denenir, cevaplar aynen yazılır. 5, 6 ve 8. satırların kök nedeni kod okunarak bulunur. Düzeltme yapılmaz.

**Araçlar:** `start_local.ps1 -LocalPlay`, tarayıcı, `graphify query`, git worktree.

**Tasarım belgesi:** `C:\Users\Kadir\Desktop\AI-DND-b01-isolated\KESME_SONRASI_TASARIM_20261112.md` (Kadir onayladı). Bu plan o belgenin §3'ünü uygular. Aşama 1, 2 ve 3'ün planları kendi kapılarından sonra yazılır.

**Ön koşul:** Aşama 0 bitti; Claude Code "oynamaya hazır" dedi ve oynanacak commit belli (aşağıda `<OYNANACAK_COMMIT>`). Bu koşul yoksa Görev 1 başlamaz.

## Değişmez kurallar

- Ürün kodu, testler ve Kadir'in kayıt dosyası değişmez. Kadir'in çalışan oyunu kapatılmaz, yeniden başlatılmaz.
- Anahtar dosyaları okunmaz, yazdırılmaz (`.aidnd-gemini-key`, masaüstündeki `apikeys.txt`, `AI-DND-TOOLS`).
- Harcama tavanı 2 USD (kayıttaki bilinen tutar). Haiku satırları toplamı 1,50 USD'yi geçerse durulur ve Kadir'e sorulur.
- "Eksik" ya da "yok" yazmadan önce kodda aranır (`graphify query`, sonra dosya). Arama sorgusu rapora yazılır.
- Oyunun cevapları aynen kopyalanır; özetlenmez, düzeltilmez.
- Her turda cevabı hangi modelin verdiği yazılır (Gemini, Haiku, yerel). Yerel modele düşen tur ayrıca işaretlenir.
- Push, merge, silme yok. Görev 0 ve Görev 8 dışında commit yok.
- Çıktılar `C:\Users\Kadir\Desktop\AI-DND-b01-isolated\` klasörüne yazılır.

## İnceleme odağı (planın kendiliğinden yakalamadığı beş tuzak)

1. Bulut zinciri sessizce yerel modele düşer; inceleme Gemini yerine Gemma'yı ölçer. Beklenen: her turda model adı kayıtlı, yerel turlar ayrı sayılı. (Görev 2, adım 4; Görev 3-5 kayıt biçimi.)
2. Ayrı kopya yanlışlıkla Kadir'in kayıt dosyasını açar. Beklenen: `AI_DND_CAMPAIGN_DB` ayrı yolu gösterir ve Kadir'in dosyasının değişme zamanı inceleme boyunca aynı kalır. (Görev 2, adım 2 ve 5; Görev 7, adım 1.)
3. Harcama kaydı başka dosyaya yazıldığı için 2 USD tavanı körleşir. Beklenen: Görev 1 bitmeden oyun turu atılmaz. (Görev 1.)
4. Ajan bir özelliği büyücü olmayan karakterle arar ve "yok" der. Beklenen: 10. satır yalnız büyücüyle değerlendirilir. (Görev 4.)
5. Bir satır "çalışıyor" yazılır ama yalnız bir kez denenmiştir ve cevap rastlantıdır. Beklenen: 5, 6 ve 8. satırlar üçer kez, farklı sahnelerde denenir. (Görev 3, adım 3-5.)

## Dosyalar

- Oluştur: `ON_INCELEME_RAPORU_20261112.md` (her satırın kanıtı, kök nedenler, harcama).
- Değiştir: `KESME_SONRASI_TASARIM_20261112.md` §2 tablosunun "Durum" sütunu ve §8 (yalnız Görev 7'de).
- Oluştur: `KAPI1_ONCESI_DUZELTME_LISTESI_20261112.md` (en çok beş madde).
- Değiştir (Görev 8, ayrı dal): `docs/agents/debt-register.md`.

---

### Görev 0: 4D dalını yedekle

Kadir onayladı (2026-11-12, 23:37). İzin dosyası yine de soracaktır; bu beklenen davranıştır.

- [ ] **Adım 1:** Dalın ucunu doğrula. Koş: `git rev-parse --short=8 task/dilim4d-places-20261112`. Beklenen: `a566212a` (farklıysa yeni ucu rapora yaz, devam et).
- [ ] **Adım 2:** `git push -u origin task/dilim4d-places-20261112`. Beklenen: "new branch". Zorla push yok.
- [ ] **Adım 3:** `git ls-remote origin refs/heads/task/dilim4d-places-20261112`. Beklenen: Adım 1'deki commit.

### Görev 1: Harcama kaydı nereye yazılıyor

Soru: 12 Kasım'daki 30 turluk ajan oynayışı neden `model-usage.jsonl` kaydında yok?

Bilinen: kayıt yolu `ai-dnd/api/model_chain.py` içindeki `_spend_path()` ve `_usage_path()` ile belirlenir: `%LOCALAPPDATA%\AI-DND\`; `LOCALAPPDATA` yoksa ev klasörü.

- [ ] **Adım 1:** Windows yolunu listele: `%LOCALAPPDATA%\AI-DND\` içindeki dosya adları, satır sayıları, son değişme zamanları. İçerikte anahtar yoktur; yine de yalnız sayı ve tarih yaz.
- [ ] **Adım 2:** Aynısını WSL ev klasöründe yap: `~/AI-DND/`.
- [ ] **Adım 3:** 12 Kasım oynayışının nasıl başlatıldığını bul (o oturumun ledger'ı ya da devir notu): `-LocalPlay` ile mi, WSL'den mi, hangi `AI_DND_MODEL_CHAIN` değeriyle.
- [ ] **Adım 4:** Sonucu tek cümleyle rapora yaz: "Kayıt şuraya yazıldı: <yol>" ya da "Zincir kapalıydı, oynayış yerel modelle yapıldı" ya da "bulunamadı: <bakılan yerler>".
- [ ] **Adım 5:** Aylık Haiku sayacının iki ayrı dosyada tutulup tutulmadığını yaz (evet/hayır, yollar). Evetse bu bir bulgudur; düzeltilmez, listeye aday olur.

Bitiş ölçütü: inceleme sırasında harcamanın hangi dosyadan okunacağı tek bir yol olarak yazılı.

### Görev 2: Ayrı kopyayı aç ve başlangıç ölçümünü al

- [ ] **Adım 1:** `<OYNANACAK_COMMIT>` için ayrı worktree aç: `git worktree add ../AI-DND-on-inceleme <OYNANACAK_COMMIT>` (ayrık HEAD).
- [ ] **Adım 2:** O worktree'de, yeni bir PowerShell penceresinde ayrı kayıt dosyası ve ayrı portlarla başlat:
  `$env:AI_DND_CAMPAIGN_DB = "C:\Users\Kadir\Desktop\AI-DND-on-inceleme-kayit\on-inceleme.sqlite3"; .\start_local.ps1 -LocalPlay -ApiPort 8018 -UiPort 22795`
  Beklenen: betik "NOT READY" yazmadan biter.
- [ ] **Adım 3:** Sağlık kontrolü: `Invoke-RestMethod http://127.0.0.1:8018/api/game/health`. Beklenen: `model_chain` alanı dolu (zincir açık). Boşsa dur; zinciri açmak için anahtar gerekir ve anahtarı yalnız Kadir girer.
- [ ] **Adım 4:** Görev 1'de bulunan kayıt dosyasının satır sayısını yaz (başlangıç). Tek bir deneme turu at, satır sayısının arttığını ve satırdaki `provider` değerini doğrula.
- [ ] **Adım 5:** Kadir'in kayıt dosyasının yolunu ve son değişme zamanını yaz (`start_local.ps1` içindeki varsayılan `local-play.sqlite3`). Bu zaman Görev 7'de yeniden okunacak.

### Görev 3: Savaşçı ile tur (masaüstü genişliği, 1440 px)

Karakter: Fighter, seviye 1, yeni macera. Her satır için rapora şu blok yazılır:

```
### Satır <no>: <adım>
Yazılan / yapılan: <aynen>
Oyunun cevabı: <aynen>
Model: <gemini | haiku | yerel>
Durum: çalışıyor | bozuk | zayıf | eksik
Kanıt: <ekran görüntüsü dosya adı ya da kayıt satırı>
```

- [ ] **Adım 1:** Satır 1, 25, 3, 4: açılış, macera başlangıcı seçimi, karakter kurma (cinsiyet seçeneği var mı, portre tutarlı mı), ilk sahne.
- [ ] **Adım 2:** Satır 23: yardım bileşenini aç; "Yap", "Söyle", "Anlatıcıya Sor" ayrımını anlatıyor mu, aynen kopyala.
- [ ] **Adım 3:** Satır 5, üç ayrı sahnede. Önce anlatıcının bir kişiden söz ettiği anı bekle, sonra "Söyle" modunda yaz: `Merhaba, buralarda neler oluyor?` Her denemede anlatıcının söz ettiği kişiyi ve oyunun cevabını yaz. "Burada konuşabileceğin kimse yok." çıkarsa o andaki sahne kişilerini arayüzden (varsa kişi listesi) not et.
- [ ] **Adım 4:** Satır 6, üç ayrı yerde. "Yap" modunda: `Etrafa dikkatle bakıyorum, işe yarar bir iz var mı?` ve "Anlatıcıya Sor" modunda: `Burada hangi söylentiler dolaşıyor?` Bulunan her izi say; başarı ölçüsü "en az 2 gerçek iz" ister. "söylentiler belirsiz" cevabını ayrıca işaretle.
- [ ] **Adım 5:** Satır 8, üç kez. Önce panelden bir eşya al. Sonra yazıyla: `Bir meşale satın almak istiyorum.` Döngüye girerse (aynı soru ya da aynı cevap iki kez) tur sayısını ve metni yaz. Her alışverişten sonra para ve çanta değerini yaz.
- [ ] **Adım 6:** Satır 24: `Kapıyı dinliyorum, içeride biri var mı?` Zar ve sonuç kartı görünüyor mu.
- [ ] **Adım 7:** Satır 26, 17: bir görevi kabul et, görev defterinde ve günlükte gör, görevi bırak.
- [ ] **Adım 8:** Satır 7, 13: savaşa gir; bir tur saldır; mümkünse karakteri ölüme kadar götür ve ölüm ekranını kaydet.
- [ ] **Adım 9:** Satır 11, 9, 12: savaş dışında dinlenme düğmesini ara (nerede bulundu, kaç tıkla); çantaya bak; seviye atlama olursa ekranı kaydet (olmazsa "denenemedi: XP yetmedi" yaz).
- [ ] **Adım 10:** Satır 15, 14, 27, 28: Geri Al'ı bir kez kullan ve para ile çantanın geri döndüğünü doğrula; kaydet; bir ortam olayına karşılık ver; yarım bir hamleyi bir kez sürdür, bir kez bırak.
- [ ] **Adım 11:** Satır 29, 16: oturumu kapat, uygulamayı yeniden aç, "Maceraya devam et" ile dön. Sor: `Az önce kiminle konuşmuştum ve ne öğrenmiştim?` Cevabı Adım 3'teki kayıtla karşılaştır.

Bitiş ölçütü: 21 satırın her biri için dolu blok. "Denenemedi" bir durumdur ama nedeni yazılır.

### Görev 4: Büyücü ile tur

Karakter: Wizard, seviye 1, yeni macera.

- [ ] **Adım 1:** Satır 10: büyü hazırlama ekranını aç, bir büyüyü değiştir, kaydet. Ekran bulunamazsa `spell-preparation-screen.tsx` dosyasının hangi koşulda gösterildiğini koddan yaz.
- [ ] **Adım 2:** Satır 7: savaşta bir hasar büyüsü ve bir hedefsiz büyü kullan. Reddedilirse ret metnini aynen yaz (ilgili düzeltme: `fa522fbd`).
- [ ] **Adım 3:** Satır 11: büyü yuvası harca, uzun dinlen, yuvanın geri geldiğini doğrula.
- [ ] **Adım 4:** Satır 5 ve 6'yı birer kez daha dene (dördüncü örnek).

### Görev 5: Telefon genişliği (390 × 844)

Tarayıcı penceresi 390 px genişliğe alınır; savaşçı kaydıyla devam edilir.

- [ ] **Adım 1:** Satır 22: açılış, karakter paneli, anlatı alanı, giriş kutusu, Dünya paneli, Çatışma sekmesi. Her biri için ekran görüntüsü ve "yatay kaydırma var mı", "anlatıda kaç satır görünüyor".
- [ ] **Adım 2:** Satır 5, 8 ve 11'i bu genişlikte birer kez tekrar et.

Tasarımdan bilinçli sapma: tasarım "her satır iki genişlikte" diyor. Burada telefonda yalnız ekran düzeni ve üç satır denenir, çünkü motorun cevabı ekran genişliğine bağlı değildir; tümünü tekrarlamak harcamayı iki katına çıkarır. Kadir isterse tam tekrar yapılır.

### Görev 6: Kök neden (kod okunur, kod değişmez)

Her soru için önce `graphify query "<soru>"`, sonra yalnız grafiğin gösterdiği yerler okunur.

- [ ] **Adım 1 (satır 5):** `game.py` içinde `"Burada konuşabileceğin kimse yok."` cümlesinin üretildiği yer ve `active_npcs()`. Görev 3 Adım 3'teki başarısız örnekte anlatıcının söz ettiği kişi `world_state["npcs"]` içinde var mıydı? Yoksa: `create_npc_from_ai` ve `validate_npc_proposal` o turda çağrıldı mı, öneri neden reddedildi ya da hiç gelmedi mi.
- [ ] **Adım 2 (satır 6):** `"söylentiler belirsiz"` cümlesinin üretildiği yer; hangi veri boşken çıkıyor.
- [ ] **Adım 3:** Tasarım belgesindeki tahmini karara bağla: "5 ve 6 aynı kök nedenden gelir: doğru / yanlış / kısmen" ve tek cümle gerekçe.
- [ ] **Adım 4 (satır 8):** Yazıyla alışverişte döngünün oluştuğu yer: hangi işlev aynı soruyu yeniden soruyor ve neden.
- [ ] **Adım 5 (satır 18):** Canlıda denenmez. Model cevap vermediğinde ne olduğunu sınayan mevcut testleri bul (`graphify query "model zinciri cevap vermezse oyuncu ne görür"`), test adlarını ve neyi doğruladıklarını yaz. Oyuncunun gördüğü metni sınayan test yoksa durum "zayıf: test yok" olur.
- [ ] **Adım 6:** Üç kök neden için rapora şu blok:

```
Satır: <no>
Yer: <dosya>, <işlev adı>
Neden (tek cümle): <...>
Düzeltme boyutu: S | M | L
Para / kayıt / Geri Al'a dokunur mu: evet | hayır
`_run_player_turn_internal` içinde mi: evet | hayır
```

Satır 8 para yüzeyidir: düzeltmesi bağımsız inceleme ister; bunu blokta "evet" olarak işaretle.

### Görev 7: Kapat ve Kadir'e sun

- [ ] **Adım 1:** Kadir'in kayıt dosyasının son değişme zamanını yeniden oku. Beklenen: Görev 2 Adım 5'teki değerle aynı. Farklıysa bunu özetin ilk satırına yaz.
- [ ] **Adım 2:** Harcama: kayıt dosyasında başlangıçtan bu yana eklenen satırların sayısı, model başına dağılımı, bilinen tutar (USD), yerel modele düşen tur sayısı.
- [ ] **Adım 3:** `KESME_SONRASI_TASARIM_20261112.md` §2 tablosunda her satırın "Durum" hücresini "denendi: <durum>" olarak güncelle; §8'de kapanan maddeleri "Doğrulandı" altına taşı.
- [ ] **Adım 4:** `KAPI1_ONCESI_DUZELTME_LISTESI_20261112.md` yaz: en çok beş madde. Sıralama ölçütü: başarı ölçüsünün dört kutusundan birini doğrudan engelleyen önce gelir. Her madde: satır no, tek cümle sorun, boyut, inceleme seviyesi. Beşi aşan her şey "havuz" başlığı altında.
- [ ] **Adım 5:** Ayrı kopyanın API ve arayüz süreçlerini kapat; açık `bash`/`sleep` süreci kalmadığını kontrol et. Worktree ve inceleme kayıt dosyası silinmez.
- [ ] **Adım 6:** Kadir'e en çok beş satırlık özet: ne denendi, kaç satır çalışıyor/bozuk/zayıf/eksik, harcama, düzeltme listesi nerede, Kadir'den ne bekleniyor (listenin onayı). Onay gelmeden düzeltme başlamaz.

### Görev 8: Borç defterini güncelle (ayrı dal, yalnız belge)

Kontrol (2026-11-12): beş dalda da defterde kırılgan arayüz testi ve 12 Kasım kararları yok.

- [ ] **Adım 1:** `main`'den `task/borc-defteri-20261112` dalını ve ayrı worktree'yi aç.
- [ ] **Adım 2:** `docs/agents/debt-register.md` içine, defterin mevcut satır biçimiyle ekle: (a) PR #33 birleşmesinden sonra `main` CI'ında bir kez kırılıp yeniden koşuda geçen arayüz testi; test adı o koşunun kaydından alınır (`gh run view`), bulunamazsa "adı bulunamadı, koşu: 43197798403 öncesi başarısız deneme" yazılır; (b) `KARAR_LISTESI_20261112.md` D bölümündeki kararlar: D-020, D-056, D-062 Faz 2'ye; D-061 tek satır göster, vazgeçme kalıcı; D-021 oynayışta denenecek; D-014, D-023, D-039 bekliyor; D-034 değişmedi.
- [ ] **Adım 3:** Commit: `git commit -m "docs: debt register, 12 Kasim kararlari ve kirilgan arayuz testi"`.
- [ ] **Adım 4:** Push ve PR için Kadir'e sor. Onaysız push yok.
