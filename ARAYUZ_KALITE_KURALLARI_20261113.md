# Arayüz kalite kuralları ve hazır istemler (2026-11-13)

Durum: Kadir altı tavsiyeyi onayladı (2026-11-13, 01:58). Bu dosya depo dışındadır. Bölüm 1 depoya Claude Code tarafından, kendi dalında eklenir; push ve merge Kadir'in onayıyla.

Amaç: arayüz işinde "kolaya kaçma"yı kural ve kanıtla önlemek. Sorunun kaynağı (Kadir'in 13 Kasım notları): temaya uymayan paneller, düz yazı büyü listesi, tarayıcının ham açılır listesi, okunmayan son sayfa.

---

## 1. `CLAUDE.md`'ye eklenecek bölüm (aynen)

```markdown
## Arayüz işi (Kadir, 2026-11-13)

Bu bölüm `artifacts/ai-dnd-experience` altındaki her görsel değişiklik için geçerlidir. "En az kod" kuralı burada gereksiz soyutlama yazmamak demektir; eksik durum, ham tarayıcı bileşeni ya da yarım görsel bırakmak demek değildir.

- **[Kalite] Hedef resimdir:** her ekran işi bir hedefle başlar: onaylı prototip (`UI_PROTOTIP_V4_20261111`), `PROTOTIP_ENVANTERI_20261113.md` satırı ya da Kadir'in ekran görüntüsü. Hedef yoksa önce Kadir'e taslak gösterilir, kod yazılmaz.
- **[Kalite] Gör, sonra "bitti" de:** iş, çalışan oyunun 1440 ve 390 piksel genişlikte ekran görüntüsü alınıp hedefin yanına konmadan bitmez. Görüntüler rapora dosya adıyla yazılır. Ekran görüntüsü alınamıyorsa durulur ve Kadir'e söylenir; görmeden "bitti" denmez.
- **[Kalite] Bitti tanımı:** (1) hedefle yan yana karşılaştırma ve kalan farkların listesi; (2) boş, yükleniyor, hata ve uzun içerik durumları; (3) gece ve gündüz teması; (4) 390 pikselde yatay kaydırma yok; (5) klavyeyle gezinme ve odak görünür; (6) renk, yazı tipi ve boşluk yalnız `src/index.css` değişkenlerinden gelir, elle renk kodu yazılmaz; (7) ham tarayıcı `select`, `checkbox`, `alert` kullanılmaz, depodaki hazır bileşenler (`src/components/ui`) kullanılır; (8) bütün arayüz testleri yeşil.
- **[Kalite] Kısayolu söyle:** bir şey basit yoldan yapıldıysa ya da bırakıldıysa raporun ilk satırına "Kısayol: <ne, neden>" yazılır. Söylenmemiş kısayol, işaretsiz gevşetme sayılır ve işi durdurur.
- **[Kalite] Tek ekran, tek oturum:** bir oturum bir ekranı (ya da bir paneli) bitirir. Sıradaki ekran yeni oturumda başlar.
- **[Kalite] Ayrı göz:** ekran görüntüleri, kodu yazmamış ayrı bir oturumda `ui-design-review:review` ile incelenir. Bulgular önem sırasıyla Kadir'e gider; hangilerinin düzeltileceğine Kadir karar verir.
- **[Kalite] Model:** tasarım dilini kuran iş (ilk ekran, ortak görsel kurallar, yeni gösterge) en güçlü modelle yapılır. O kurallara uyan tekrar işleri ucuz modelle yapılabilir. Bu, "Token tasarrufu ve model seçimi" kuralının arayüz istisnasıdır.
- **[Kalite] Kabul:** bir ekranı yalnız Kadir kabul eder. Test yeşili ve inceleme raporu kabul değildir.
```

## 2. Claude Code'a yapıştırılacak istem: kuralı depoya ekle

```text
C:\Users\Kadir\Desktop\AI-DND-b01-isolated\ARAYUZ_KALITE_KURALLARI_20261113.md dosyasını oku.
Bölüm 1'deki markdown bloğunu CLAUDE.md'ye, "İçerik kapsamı ve açık kapı" bölümünden hemen önce, aynen ekle. Başka satıra dokunma.
Şu an üzerinde çalıştığın arayüz dalında yap ve commit et. Push etme; bana sor.
Sonra bu kuralın bugünkü ortamda uygulanabilir olduğunu doğrula ve tek tek cevapla:
1. Çalışan oyunun ekran görüntüsünü 1440 ve 390 piksel genişlikte hangi araçla alacaksın? Bir tane al ve dosya adını yaz. Alamıyorsan söyle.
2. src/components/ui altında hazır açılır liste, onay kutusu ve pencere bileşeni var mı? Adlarını yaz.
3. Karakter kurma ekranlarında ham tarayıcı select ya da elle yazılmış renk kodu kaç yerde var? Dosya adlarıyla say; düzeltme.
Kod değiştirme. Yalnız CLAUDE.md eklemesi ve bu üç cevap.
```

## 3. İstem şablonu: tek ekran

```text
Ekran: <ör. Karakter kurma, 6. adım: büyü seçimi>
Hedef: <prototip dosyası / PROTOTIP_ENVANTERI satır no / Kadir'in ekran görüntüsü SSx>
Kadir'in şikâyeti (aynen): <13 Kasım notundan madde>

Sıra:
1. frontend-design skill'ini yükle.
2. Bugünkü ekranın 1440 ve 390 piksel görüntüsünü al. Hedefle farkları madde madde yaz. Kod yazma.
3. Farklar listesini ve yapacağın düzeni bana göster; onayımı bekle.
4. Onaydan sonra uygula. Önce kırmızı test, sonra kod.
5. Yeni görüntüleri al, hedefin yanına koy, CLAUDE.md "Arayüz işi" bitti tanımının 8 maddesini tek tek cevapla.
6. Raporun ilk satırı: "Kısayol: yok" ya da "Kısayol: <ne, neden>".
Bu oturumda yalnız bu ekran. Başka ekrana geçme.
```

## 4. İstem: ayrı gözle inceleme (yeni oturum)

```text
Bu oturumda kod yazma ve kod okuma. Yalnız şu ekran görüntülerine bak:
<yeni görüntülerin dosya adları> ve hedef: <hedef dosya>
ui-design-review:review skill'ini kullan. Çıktı: en önemliden başlayarak en çok 10 bulgu.
Her bulgu: nerede, ne yanlış, hedefte nasıl, önem (yüksek/orta/düşük).
"Sorun yok" diyeceksen, baktığın her bölgeyi tek tek say.
Düzeltme yapma; listeyi Kadir'e ver.
```

## 5. İstem: iki modelle karşılaştırma (bir kez, ölçmek için)

Amaç: kolaya kaçmanın ne kadarının modelden geldiğini görmek. Tek ekran seçilir; öneri: büyü seçimi (Kadir'in "rezil" dediği ekran).

```text
Aynı işi iki ayrı worktree'de, iki ayrı oturumda yap: biri şu an kullandığın modelle, biri en güçlü modelle (fable).
İkisine de Bölüm 3'teki şablonu, aynı hedef ve aynı şikâyetle ver. Adım 3'teki onayı bekleme; ikisi de kendi düzenini uygulasın.
Bitince ikisinin 1440 ve 390 piksel görüntülerini yan yana koy; hangisinin hangi model olduğunu YAZMA (A ve B de).
Kadir seçtikten sonra hangisinin hangi model olduğunu ve her birinin harcadığı tokeni söyle.
Hiçbirini main'e ya da ortak dala alma; Kadir seçer.
```

## 6. Doğrulanmayanlar

- Claude Code'un Kadir'in bilgisayarında ekran görüntüsü alabildiği (Bölüm 2'deki 1. soru bunu ölçer).
- `src/components/ui` içeriği: depoda `components.json` ve Radix paketleri var; hangi bileşenlerin hazır olduğu sayılmadı.
- Bu kuralların kolaya kaçmayı ne kadar azalttığı. Ölçü: Kadir'in bir sonraki ekranı kabul edip etmemesi.
