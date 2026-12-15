Kısayol: var — 1440 görüntüleri 800x500 piksel (yerleşik tarayıcı panesi 1440 düzenini panenin genişliğine küçültüyor; tam 1440 çözünürlük alınamadı) ve sayfanın alt kısımları "ek-" görüntülerde sayfa kaydırılarak değil, kitap yukarı itilerek çekildi (gizli panede kaydırınca görüntü bozuluyordu).

# A2.2 taslak A (Opus) — rapor

Tarih: 16 Kasım 2026. Dal: `task/a22-taslak-a-20261116` (worktree `C:\Users\Kadir\Desktop\AI-DND-k2-a22-taslak-a`). Push, PR, merge yok.

## Ne yapıldı

- Ekran: karakter kurma 5. adım "Beceriler & Büyü", A1 kitabının üstünde. Sol sayfa karakter özeti (seçilen büyüler el yazısıyla listelenir), sağ sayfa adımın blokları.
- Yalnız `?taslak=a22` adresiyle ve yalnız geliştirme modunda açılır. Normal akış ve gerçek kurulum ekranı değişmedi.
- Seçim kartları: kağıt fiş; seçilende kırmızı balmumu damga (A1'in `secim-damgasi` çizimi) + kalın mürekkep çerçeve + ekran okuyucuya "seçildi". Sınır dolunca kalan kartlar soluk kalır, başlığın altında "Sınır doldu. Değiştirmek için seçtiğin birini kaldır." yazar; fazla tıklama sessiz kalmaz (satır kızarır, ekran okuyucuya duyurulur).
- Çakışan seçenek soluk ve nedeni kartın üstünde ("1. seviyede zaten seçtin"); geçmişten gelen beceri kilitli ve "Geçmişten" etiketli.
- "Henüz oyunda işlemiyor": blok başında bir kez açıklanır; kartta yalnız küçük kum saati + kurşun kalem notu (kutulu etiket değil).
- Uzun büyü listesi (16+): "Büyü ara" alanı, "Hepsi / Oyunda işleyenler / Seçtiklerin" süzgeci, 1440'ta 3 sütun, 390'da 1 sütun; iç kaydırma yok.
- Şövalye 5. seviye: her seviye el yazısı başlıkla ayrı bölüm. Seviye başına tek büyü seçimi, seçilince seçilen karta katlanır ("Başka büyü seç" ile açılır) — dört ayrı 27 kartlık liste sayfayı 10.200 pikselden 5.400 piksele indirdi. Dövüş Tarzı, Kutsanmış Savaşçı ise Ruhban büyü sözleri, Alt Sınıf (tek seçenek de kart), Yetenek Puanı Artışı ("KAR 16 → 18", 20 sınırı, "Karizma +2 artışını onaylıyorum."), 5. seviye tek satır, kapsam notu.
- Alt kısım: "Önceki Adım" / "Sonraki Adım"; eksikse Sonraki kapalı ve yanında "Eksik: Uzmanlık 1/2" bağı; tıklayınca o bloğa gider ve vurgular. Her blok kendi eksik mesajını kendi içinde yazar.
- Durumlar: yükleniyor (kitap tarzı iskelet kartlar), "Büyü listesi yüklenemedi." + "Yeniden dene" blok içinde (sayfanın kalanı çalışır), büyüsüz sınıf satırı (Barbar, Hırsız).
- Telefon (390): özet en üstte kapalı "Karakter özeti" açılır kutusu; adım şeridi tek satır, yatay kayar; kartlar tek sütun; alt düğmeler tam genişlik, alt alta.
- "Taslak denetimi" (yalnız taslak için, sağ üst, kapalı başlar): senaryo, tema, el yazısı, durum, örnek seçimler (Boş / Sınır dolu / Adım tamam).

Bu oturumdaki düzeltmeler (önceki koşudan kalan kod korunup üzerine):
- Taslak kapısı `app-shell.tsx`'ten `main.tsx`'e taşındı (Ruling: giriş anahtarı olmadan uygulama "Giriş şu anda kullanılamıyor" ekranında kalıyor ve taslağa hiç ulaşmıyordu; anahtar dosyasına dokunmamak için kapı girişten önceye kondu; yalnız geliştirme modunda ve yalnız `?taslak=a22` ile; yanlışsa maliyeti: bir satırlık geri alma).
- Kitap sayfaları içerikle uzamıyordu (sayfa kağıdı yalnız başlık kadardı, metin yeşil bezin üstünde okunmuyordu) — düzeltildi; kısa sayfada da sayfa kitabı doldurur, alt düğmeler sayfanın dibinde durur.
- Arama/süzgeç yalnız büyü listelerinde (beceri listesinde "Büyü ara" çıkıyordu).
- Gece temasında lamba adım şeridinin üstüne biniyordu; lamba sol sayfanın üstüne alındı (yalnız taslak CSS'inde).
- Açılışta zaten seçili olan damgalar canlandırılmaz; yalnız oyuncunun bastığı damga "basılır" (hareket azaltma açıksa hiç canlanmaz).
- Boşluklarda kalan elle yazılmış piksel değerleri `--bosluk-*` değişkenlerine çevrildi (yalnız 1-2 piksellik kenar/kıl çizgileri kaldı).

## Dosyalar

- `artifacts/ai-dnd-experience/src/taslak/a22/beceriler-buyu-adimi.tsx` — ekran bileşeni (özet, şerit, bloklar, kartlar, artış bloğu, alt kısım)
- `artifacts/ai-dnd-experience/src/taslak/a22/adim-mantigi.ts` — hangi blok, hangi seçenek, eksikler (saf işlevler, motor kuralı değil)
- `artifacts/ai-dnd-experience/src/taslak/a22/ornek-veri.ts` — örnek veri (V0_ISTEMI'ndeki veri; büyü açıklamaları taslak için yazıldı)
- `artifacts/ai-dnd-experience/src/taslak/a22/taslak-denetimi.tsx` — "Taslak denetimi" sarmalayıcısı
- `artifacts/ai-dnd-experience/src/taslak/a22/taslak-a22.css` — yalnız taslağın biçimi; renk ve yazı yalnız `index.css` değişkenleri
- `artifacts/ai-dnd-experience/src/main.tsx` — `?taslak=a22` kapısı (+9 satır, yalnız geliştirme)

Açmak için: `artifacts/ai-dnd-experience` içinde `PORT=<boş port> BASE_PATH=/ vite`, sonra `http://127.0.0.1:<port>/?taslak=a22`. Ek adres anahtarları: `senaryo=sovalye-1|sovalye-5|buyucu-1|hirsiz-1|barbar-1`, `tema=gunduz|gece|karanlik`, `el=a|b|c`, `durum=normal|yukleniyor|hata`, `secim=bos|dolu|tamam`, `denetim=acik`.

## Görüntüler (bu klasörde, 17 dosya)

İstenen 14:
- 1440 gündüz, beş senaryo ("Sınır dolu" örnek seçimleriyle): `sovalye-1-1440-gunduz.png`, `sovalye-5-1440-gunduz.png`, `buyucu-1-1440-gunduz.png`, `hirsiz-1-1440-gunduz.png`, `barbar-1-1440-gunduz.png`
- Şövalye 5. seviye gece ve karanlık: `sovalye-5-1440-gece.png`, `sovalye-5-1440-karanlik.png`
- 390 gündüz, beş senaryo: `sovalye-1-390-gunduz.png`, `sovalye-5-390-gunduz.png`, `buyucu-1-390-gunduz.png`, `hirsiz-1-390-gunduz.png`, `barbar-1-390-gunduz.png`
- Durumlar 1440 (Büyücü, büyü blokları görünsün diye kitap 480 piksel yukarı itildi): `yukleniyor-1440-gunduz.png`, `liste-yuklenemedi-1440-gunduz.png`

Ek 3 (sayfanın aşağısı; kitap yukarı itildiği için sol sayfadaki özet boş görünür — gerçek kaydırmada özet sol sayfaya yapışık kalır, bunu JavaScript ile ölçtüm, görüntüde değil):
- `ek-sovalye-1-1440-gunduz-buyu-listesi.png` (27 büyü, arama, süzgeç, sınır dolu)
- `ek-sovalye-5-1440-gunduz-2-seviye.png` (katlanmış seviye büyüsü, Dövüş Tarzı, Ruhban büyü sözleri)
- `ek-sovalye-5-1440-gunduz-4-seviye-artis.png` (Yetenek Puanı Artışı ve onay cümlesi)

Not: telefon görüntüleri ve üç 1440 gündüz görüntüsü (Şövalye 1, Şövalye 5, Büyücü) son koddan alındı. Hırsız, Barbar, gece, karanlık, iki durum görüntüsü ve büyü listesi eki, boşlukların değişkene çevrilmesinden (1-2 piksellik fark) hemen önce alındı; görünüşte fark seçilmez, ama yeniden çekmedim.

## Bitti tanımı (sekiz madde, taslak için)

1. **Hedefle karşılaştırma ve kalan farklar:** hedef resimlerle (09/10-kurulum) gözle karşılaştırdım. Kalan farklar: (a) hedefte masa üstünde "Geceye çevir / Ayarlar" var, taslakta onun yerinde "Taslak denetimi" var; (b) hedefin sağ sayfası daha seyrek, taslağın sağ sayfası 3 sütun kartla daha yoğun (1440'ta büyü adları iki satıra kırılıyor); (c) hedefte sayfa numaraları (i, ii) var, taslakta yok; (d) uzun adımda sol sayfanın alt yarısı boş kalıyor (özet yapışkan, ama sayfa kağıdı aşağı doğru boş); (e) adım şeridi 8 sekmeyle sırta kadar uzanıyor, gece lambası bu yüzden sol sayfaya kaydırıldı.
2. **Boş, yükleniyor, hata, uzun içerik:** var ve görüntülü (boş: "Boş" örnek seçimi; uzun: 27 büyülük liste, Şövalye 5). Boş durumun ayrı görüntüsü yok.
3. **Gece ve gündüz:** gündüz, gece, karanlık görüntülü (Şövalye 5).
4. **390'da yatay kaydırma yok:** beş senaryo × üç örnek seçim × üç durum = 45 birleşimde JavaScript ile ölçüldü: sayfa taşması yok, kitap içinde sağdan taşan öğe yok (adım şeridi bilerek kendi içinde kayar).
5. **Klavye ve görünür odak:** kartlar düğme ya da radyo (Boşluk/Enter ile seçilir), her kartta `:focus-visible` mürekkep çerçevesi, "Eksik" bağı odağı bloğa taşır (JavaScript ile doğruladım: odak `a22-blok-sinif`'e geçti), katlanan seviye listesinde odak "Başka büyü seç" düğmesine geçer. Odak halkasını görüntüde doğrulamadım.
6. **Renk, yazı, boşluk yalnız `index.css` değişkenlerinden:** taslak dosyalarında hex/rgb/hsl yok (grep ile baktım). Boşluklar `--bosluk-*`; kalanlar 1-2 piksellik kenar/kıl çizgileri, damga konumu ve iskelet yüksekliği gibi ölçüler (A1'in `kitap.css`'i de böyle).
7. **Ham select/checkbox/alert yok, hazır bileşenler:** grep ile yok. Kullanılanlar: `ui/toggle`, `ui/radio-group`, `ui/tabs`, `ui/input`, `ui/skeleton`, `ui/collapsible`, A1 `kitap-kabugu`, `kontroller` (SeciciGrup, KitapDugme, Rozet, BolumBasligi, Yukleniyor), `gostergeler` (CanMuhru), `cizimler/secim-damgasi`. Yeni npm paketi yok.
8. **Testler:** taslak testsiz (brif böyle diyor). tsc: aşağıda.

Ek ölçüm (madde dışı): 1440'ta 5 senaryo × 3 seçim × 3 tema × 3 durum = 135 birleşimde, 390'da 45 birleşimde: ekranda İngilizce sınıf/büyü adı, "sunucu", "undefined", "NaN", parantezli İngilizce ad yok; 12 pikselden küçük yazı yok; 44 pikselden küçük dokunma hedefi yok.

## tsc

`bash C:/Users/Kadir/Desktop/AI-DND-TOOLS/slot.sh 2 AI-DND-k2-a22-taslak-a node` çıktısı:

İki kez koşuldu (23:26 ve 23:50), sonuç aynı:

```
tsc=2 lines=35
c06=1 ℹ pass 153 ℹ fail 107
std=1 ℹ pass 484 ℹ fail 159 ℹ skipped 1
```

- 31 tsc hatası; **taslak dosyalarında ve `main.tsx`'te 0** (günlükte `taslak` ve `main.tsx` geçen satır sayısı 0).
- Hatalar taslağa dokunmayan dosyalarda: species-trait-controls 12, spell-preparation 6, quest-journal-section 4, combat-panel 3, spell-preparation-screen, spellcasting-panel, combat-history, spell-names, tr-names, world-panels 1'er. Çoğu TS2339 ("Property 'concentration_check' does not exist on type 'CombatTurnResult'" gibi): slot 2'deki `lib/api-client-react/dist` eski (30 Ekim) ve kaynakta olan alanları bilmiyor.
- Yani tsc bu slotta temiz **değil**; taslağın kendi tip hatası yok. Temiz bir slotta tsc'yi doğrulamadım.

## Açık kalanlar

- Kadir'in seçimi (taslak A mı, B mi).
- Park: slot 2'nin web kopyasında tsc, taslağa dokunmayan dosyalarda hata veriyor (yukarıda); kökü slot ortamında (eski `dist` bildirimleri), dal kodunda değil. Slot'un `lib/api-client-react/dist` klasörü yenilenmeli ya da `slot_web.sh` onu kopyalamalı — benim işim değil, dokunmadım.
- Park: `slot.sh ... node` aynı koşuda `test:c06` ve `test:standard` da çalıştırıyor; bunlar çok sayıda kırık gösterdi (c06: 153 geçti, 107 kırık; standard: 484 geçti, 159 kırık). Taslak dosyalarıyla ilgisi yok (testler taslağı içe aktarmıyor); kökenini izlemedim.
- Taslaktaki büyü açıklamaları ve "Adanmışlık Yemini" açıklaması taslak için yazıldı; gerçek veri bağlanınca değişir.
- Gece lambasının sola kayması yalnız taslakta; kazanan bu yolsa A1 kabuğunda karar gerekir.
