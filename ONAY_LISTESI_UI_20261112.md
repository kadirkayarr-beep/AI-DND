# Onay listesi: sınırı değiştiren testler (12 Kasım 2026)

Kural: eski davranışı sabitleyen test ancak eşit sıkılıkta yeniden yazılır ve buraya girer. Hiçbiri atlanmadı ya da silinmedi.

## 1. A5, ana ekran (commit 0c3a980a)
- Dosya: `artifacts/ai-dnd-experience/tests/dilim0-ui.test.mjs`
- Eskisi: ana ekranda "HESABIN VE KAMPANYALARIN" kartı olmalıydı.
- Yenisi: kart, slogan, şerit ve "i" kutusu ana ekranda OLMAMALI; iki düğme ve motor durumunun yalnız hata varken görünmesi zorunlu.
- Neden: sen ana ekranda yalnız logo ve iki düğme istedin. Gevşetme değil, sınır yön değiştirdi.

## 2. A8, kurulum başlığı (commit 58c58671)
- Dosya: `artifacts/ai-dnd-experience/tests/owner-play1-ui.test.mjs`
- Eskisi: başlıkta "Karakter Defteri · Seviye N" yazmalıydı.
- Yenisi: başlık yalnız "Karakter Defteri"; "Seviye N" etiketi ve üst başlık yazısı OLMAMALI.
- Neden: planda "Seviye 1 etiketi kalkar" kararı var; seviye 1. adımda seçiliyor, başlıkta tekrar etmesine gerek yok.

## 3. Ek (ben ekledim, sana sorulmadan karar verdim): fa522fbd senaryo 21
- Dosya: `scenarios/21_spell_target_in_melee.json` (motor oturumunda silinen 6 satır). Bağımsız inceleme yapıldı: "bilinen kırık" işaretinin kalkması gevşetme değil, doğru düzeltme (beklenti aynı kaldı). Birleşmeden önce dört eksik test ekleniyor (ters yönde pair, sözlük biçimli invisible/hidden/uzak hedef, bilinçsiz hedef, yanlış yorum).

## 4. Test sahte ortamlarına eklenen satırlar (gevşetme değil)
Oyun ekranı işleyicisini yazıldığı gibi çalıştıran testlerin sahte ortamına yeni arayüz durumlarının boş karşılığı eklendi; hiçbir kontrol gevşemedi:
- `setLevelUpCard() {}`: roadmap-r02, turn-reconciliation (2 yer), undo-race. Neden: turn işleyicisi seviye atlama kartını açıyor.
- `XpBar: blank`: roadmap-c06-barbarian4-ui. Neden: karakter paneline XP çubuğu eklendi.

## 5. Ruling: XP eşikleri (kararımı sen bil)
XP çubuğu için eşikleri (300, 900, 2700, 6500) arayüzde ayna tablo olarak tuttum; motorun `ai-dnd/xp.py` tablosuyla aynı olduğunu bir test denetliyor (kayma olursa kırılır). Alternatif: motor eşiği state'e eklesin. Yanlışsa maliyeti: bir alan eklemek (küçük). "Arayüz yalnızca motor verisini okur" ilkesine kısmen aykırı; istersen motora taşırım.

## 6. B, adım sırası (commit sonrası bu dalda)
- Dosya: `artifacts/ai-dnd-experience/tests/character-creation.test.mjs` (üç test).
- Eskisi: ilk adım Sınıf; etiketler "1. Sınıf, 2. Geçmiş, 3. Tür".
- Yenisi: ilk adım Tür; etiketler "1. Tür, 2. Sınıf, 3. Geçmiş". Sınıf kartı ve "bir sınıf seçin" ipucu testleri aynı sıkılıkta Sınıf adımında (`initialStep: 'class'`) sınanır; yeni ilk adım için "boş, hiçbir şey seçili değil, 'bir tür seçin' ipucu" kontrolü eklendi.
- Neden: sen sırayı Tür → Sınıf → Geçmiş istedin. İnsanın ek hüneri artık Geçmiş adımında seçilir (geçmişin hünerinden farklı olması için).
- Ek (B2): `tests/play-screen-ui-regression.test.mjs` kurulum sınaması: "Sonraki → Geçmişini Seç; Önceki → Sınıfını Seç" yerine yeni sırayla "Sonraki → Sınıfını Seç; Önceki → Türünü Seç". Aynı sıkılık. Bu test gerçek bir hatayı yakaladı ("Önceki adım" düğmesi hâlâ eski ilk adımda gizleniyordu); düzeltildi.

## 7. C, adım zarları (bu dalda)
Eski "Rastgele Karakterle Macera Oluştur" düğmesi planın kararıyla kalktı; bu yüzden onu sabitleyen testler yön değiştirdi (gevşetme değil, özellik silindi; yerine zar testleri `tests/step-dice.test.mjs` geldi):
- `character-creation.test.mjs`: "Rastgele düğmesi var" → "düğme yok, Sınıf zarı var"; "rastgele oluşturma kaydı açıklıyor" → "tüm karakteri rastgele başlatan açıklama kalmadı".
- `touch-targets.test.mjs`: rastgele düğmesi 44 px → zar düğmesi 44 px.
- `creation-mobile-layout.test.mjs`: "rastgele blok telefonda alt alta" → "zar telefonda 44 px, başlıkla çakışmaz".
- `play-screen-ui-regression.test.mjs`: tarayıcıda "Rastgele'ye tıkla → motora {mode:'random'} gider" adımı silindi (düğme yok). Not: motorun `mode: 'random'` yolu motorda duruyor, arayüzden çağrılmıyor.

## 8. D, logo ve müzik (bu dalda)
Ayar kayıt şekline yeni bir alan eklendi (`menuMusic`, ana menü müziği, varsayılan açık); bunu sayan testler aynı sıkılıkta güncellendi, hiçbir kontrol gevşemedi:
- `appearance-settings.test.mjs`: gidiş-dönüş testi artık `menuMusic: false` değerini de gidip dönmeli (varsayılandan farklı değerle, yani daha sıkı).
- `appearance-provider.test.mjs` (4 yer): "Ses" grubu eklendi; onay kutusu sayısı 2 → 3; varsayılanda işaretli kutu 0 → 1 (yalnız müzik kutusu işaretli olmalı); kayıtlı ayarla üç kutu da işaretli.
- `play-screen-ui-regression.test.mjs`: ana ekran logosunun alt yazısı "ejderha" → "yılan" (logo değişti; resmin yüklendiği ve ölçülerin tuttuğu kontrolleri aynı).

## 9. L, Türkçe ad tablosu arayüze bağlandı (bu dalda)
Büyü kapsülleri artık Türkçe gösteriliyor (Fire Bolt → Ateş Oku, Magic Missile → Sihirli Füze); eskiden İngilizce adı bekleyen testler Türkçeyi bekliyor ve İngilizcenin görünmemesini de zorunlu kılıyor (daha sıkı):
- `spellcasting-panel.test.mjs` (3 yer): "Fire Bolt / Magic Missile görünür" → "Ateş Oku / Sihirli Füze görünür, İngilizce adlar görünmez". Yeni test: tabloda olmayan büyü özgün adıyla ve `lang="en"` ile görünür.
- `turkish-uppercase.test.mjs`: "büyü kapsülleri hep lang=en" → "tabloda adı olmayanlar lang=en, çevrilmişler Türkçe (`nameLang`)". Büyük harf (noktalı İ) koruması aynı mantıkla sürüyor.
Not: envanter satırlarına `lang` eklemedim (sunucu bazı eşyaları zaten Türkçe veriyor, yanlış işaretlenirdi).

## 10. Yazı tipleri depoya alındı (task/yazi-tipleri-yerel-20261114, 2026-11-14; push bekliyor)
Bir değişiklik "gevşetme olabilir" diye işaretlidir (waitFor maddesi iptal edildi, PR #43'te plan oturumu yaptı):
- `unw-theme.test.mjs`, "reading faces ..." testi: Google adresini arıyordu (`@import url(...)`, `family=Spectral:`, `family=Atkinson+Hyperlegible:`). Yerel `@font-face` kurallarını arar: Spectral (normal 400, 600; italik 400) ve Atkinson Hyperlegible (normal 400, 700; italik 400) için latin ve latin-ext kuralı tek tek var mı; `IM Fell` yok; `--unw-font-read` ve `--unw-font-display` denetimleri aynı. Gevşeme yeri: artık "stil dosyası Google'dan istiyor" denetimi yok, yerine "dış adres yok" denetimi geldi (yeni test).
Sıkılaşma (gevşetme sayılmaz): aynı dosyadaki "ağ yoksa atla" bloğu kalktı (yazı tipi testi artık her koşuda koşar); yeni "fonts come from the repository" testi: dış adres yok, 36 kural, 20 dosya, dosyalar woff2 imzalı, 5 OFL metni yerinde.
