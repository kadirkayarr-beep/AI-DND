# Unwritten his prototipi, ikinci tur: notlar

Dosya: index.html (tek dosya). Dış bağımlılık: Google Fonts stil bağlantısı ve three.js 0.160.0 (cdnjs, https://cdnjs.cloudflare.com/ajax/libs/three.js/0.160.0/three.module.min.js). Not: cdnjs'te yol r160 değil 0.160.0; `three.min.js` klasik derleme de aynı sürümde var ve modül yüklenmezse yedek olarak denenir. Birinci tur (UI_PROTOTIP_20261111) dokunulmadı. Jetonlar, yazı tipleri, Türkçe metin, temalar, efekt seviyesi (kapalı, az, tam) ve hareketi azalt davranışı birinci turdan korundu.

## A. Göstergeler (nokta yok)
Gösterge biçimi anahtarı: "Şişe ve mum" ile "Mühür ve hokka". Seçim localStorage'da (try/catch).
- Biçim 1: can bir mürekkep şişesi (sıvı düzeyi ve içbükey yüzey, yavaş boşalan kırmızı "alınan hasar" katmanı, vuruşta sıvı çalkalanır, büyük vuruşta şişenin altından mürekkep damlar ve leke bırakır). Büyü yuvaları mum (harcanınca alev titreyip söner, duman çizgisi, mum kısalır). Yetenek puanları kenar boşluğunda el yazısı sayı ve ince dalgalı mürekkep çizgisi (açılışta çizilir).
- Biçim 2 (kendi fikrim): can bir balmumu mührü; can düştükçe 4 çatlak sırayla çizilir (%80, %55, %30, %12), %30 altında mühür kırmızıya döner, 0'da mühür ikiye ayrılıp bir yarısı düşer. Yuvalar hokka (mürekkep boşalır, dipte leke halkası kalır). Yetenekler "kalemle çizilmiş gösterge": çizgi uzunluğu puan/20, fırça ucu lekeli.
- Sayılar (can) yukarı ve aşağı sayar (560 ms, az: 280 ms, kapalı: anında).

## B. Zar (gerçek three.js d20)
- Köşeleri düz gölgeli 20 yüzlü; sayılar canvas dokusundan (IM Fell English, 6 ve 9 altı çizili), bump haritasıyla oyma; kemik, obsidyen, altın kakmalı (rakamlar metalik harita ile). Sayfa üzerinde yumuşak temas gölgesi (doku, yükseklikle büyür ve silikleşir). Kamera yukarıdan (yaklaşık 56 derece).
- SERT KURAL: sayı yalnız "Motorun sonucu" girdisinden gelir. Animasyon anahtar kareli: rastgele eksende dönüş, sonra son yüz üste gelecek biçimde slerp, 3 sekme (yükseklik 1.7, 0.75, 0.30, 0.10) ve oturma sallanması; fizik motoru yok, karar vermez. Son kare tam hedef yönelimdir. Doğrulama: her atışta üstteki yüz hesaplanıp `window.__dieLast` içine yazılır (istenen ve üstteki sayı, denenen 14, 7, 20, 3, 12 hepsinde eşit).
- GPU bütçesi: `powerPreference: low-power`, piksel oranı en çok 2, döngü yalnız atış sırasında; bitince son kare çizilir ve requestAnimationFrame durur (boşta sıfır çizim). Malzeme ya da boyut değişince bir kez çizilir. Efekt seviyesi kapalı: anında sonuç; az: 0.9 sn ve daha az dönüş; tam: 1.7 sn.
- Yedek: WebGL ya da three yüklenemezse (çevrimdışı dahil) düz stilize zar (SVG altıgen) ve kısa dönme; konsola `console.warn` düşer.

## C. Derinlik ve canlılık (amaçlı)
- Kâğıt dokusu: tek satır SVG gürültü, maske olarak (statik). Cilt oluğu: hikâye sayfasının sağ kenarında gölge. Sayfa kenarı yığını: kitabın sağ ve alt kenarında 6 kademeli gölge.
- Mum ışığı havuzu: kalem ucunu CSS geçişiyle izler (yeni paragrafta, kaydırmada, yeniden boyutlandırmada); hafif düzensiz titreme (tek öğe). Kapalı seviyede durağan.
- Mekân katmanı (seçim kutusu, "Yeni sahne" da otomatik ayarlar): han (köz parıltısı ve yükselen 6 köz), orman (5 sis bandı), zindan (3 damla ve 3 halka, köşe karartma). CSS yalnız; az seviyede yarısı; kapalıda hareketsiz.
- Hikâyede mürekkep altı çizili anahtar kelimeler (fener, kılıç, mühür, ocak, sis, basamak, damla): fare üzerine gelince ya da odaklanınca kenar notu. Klavye: Tab ile odak, Escape kapatır, ekran sınırında sola kayar. `aria-describedby` ile.
- Kalem ucu nefes alır, mürekkep kuruma metin belirmesi duruyor (bitince animasyon düşer). "Yeni sahne": sayfa çevirme (sayfa, cilt oluğu çevresinde döner, 340 ms çıkış ve 420 ms giriş; az: çapraz geçiş). Düğmeler basılınca 2 px iner.

## D. Efektler (her biri 900 ms altı, CSS/SVG)
Ateş: iki katmanlı SVG köz dalgası ve 9 kıvılcım. Soğuk: kenarlardan stroke-dash ile büyüyen 14 dallı kristal ve iç kenar ışıması. Yıldırım: dallanan SVG yıldırım (üç çizgi kalınlığı), 2 karelik parlama (az seviyede silik) ve izli solma. Nekrotik: radyal maskelerin kesişimiyle kenardan içeri yayılan mürekkep (kayıtlı özel özellik --r) ve kısa renk giderme. Işınsal: konik ışınlar ve sıcak çiçeklenme. Vuruş: 60 ms hit-stop (çalışan tüm animasyonlar durdurulur, sonra sarsıntı ve efekt başlar), sarsıntı en çok 3 px (hasar/maks can ölçekli), hasar sayısı mürekkep lekesi olarak yükselir. Az seviyede yarı güç ve 30 ms hit-stop.

## E. Slop öz denetimi
| Madde | Bulundu mu | Düzeltme |
| --- | --- | --- |
| Başlığın üstünde etiket | Hayır | Bölüm adı başlığın altında sönük italik; defter başlığı etiketsiz |
| Aralıklı büyük harf etiket | Hayır (grep: text-transform, letter-spacing yok) | Gerek yok |
| Tek kelimesi renkli başlık | Hayır | Gerek yok |
| Aynı yuvarlak kart tekrarı | Evet, birinci turda aynı yuvarlak yuva noktaları | Noktalar kalktı; mum ve hokka; yetenekler kartsız, kenar yazısı |
| Orta nokta ayraçlı meta dize | Hayır (grep) | Gerek yok |
| Düğmede ok | Hayır (grep) | Gerek yok |
| Tek aralıklı küçük etiket | Hayır (grep: monospace yok) | Gerek yok |
| Genel gradyan yıkaması | Evet, birinci turda ateş, soğuk, ışınsal tam ekran gradyan yıkamasıydı | Ateş SVG dil, soğuk kristal, yıldırım çizgi, ışınsal konik ışın. Kalan gradyanlar bilinçli: mum ışığı havuzu (kalem ucuna bağlı), köz parıltısı ve sis (istenen mekân katmanı), cilt oluğu gölgesi, vinyet. Bunlar yine gradyan; "genel" sayılıp sayılmayacağı gözle karar verilmeli |
| Hiçbir işe yaramayan süs | Evet, ihtimal | Kâğıt dokusu, sayfa kenarı yığını ve cilt oluğu yalnız atmosfer; işlev taşımıyor, "kitap" fikrini taşıyor. Sade istenirse ilk atılacaklar bunlar. Mühür "M" harfi de süs |

Kalan zayıf nokta (dürüst): hokka SVG'si hâlâ küçük bir kese gibi okunabiliyor; gerçek hokka çizimi ya da elle çizilmiş ikon daha iyi olur.

## Doğrulandı (yerleşik tarayıcı, masaüstü 969x846 ve mobil 375 emülasyonu)
- Gece ve gündüz masaüstü, gece ve gündüz mobil (375) ekran görüntüleri alındı; yatay taşma yok (scrollWidth eşit).
- Zar: kemik (7, 14, 12), obsidyen (20), altın kakmalı (3) atıldı; üstteki yüz her seferinde istenen sayı; sayılar aynalı değil. Mobil gündüzde temas gölgesi görüldü.
- Bir vuruş (14 hasar), mühür çatlağı, mühür kırılması (0 can), vial boşalması ve damlalar görüldü.
- Beş büyü efektinin beşi de DOM'a girip belirli kareye alınarak görüldü (ateş, soğuk, yıldırım, nekrotik, ışınsal).
- Konsol: sayfadan kaynaklı hata yok. Tek `error` satırı, yerleşik tarayıcının dosyayı data: adresine sarmasından ("Not allowed to navigate top frame to data URL") ve bu prototipin kodundan gelmiyor.
- Hareketli öğe sayımı (Web Animations API, `playState === running`), tam seviyede, boşta: han 7, orman 5, zindan 6 mekân öğesi (sınır 12); sayfa toplamı 14 ile 16 (mekân, 7 mum alevi, kalem ucu, ışık havuzu). Az: mekân 4, toplam 13. Kapalı: 0.
- Hover ile kenar notu açıldı. Yeni sahne çevirmesi başladı ve bölüm adı değişti.

## Doğrulanamadı
- Gerçek zamanlı his: panel arka planda iken zamanlayıcılar ve requestAnimationFrame yavaşlıyor; zar süresi, hit-stop, sarsıntı, çalkalanma gerçek hızda izlenmedi. Efektler "durdurulmuş kare" ile görüldü, akış olarak değil.
- Gerçek 1280 genişlik denenmedi (panel yaklaşık 970 px); işletim sistemi "hareketi azalt" ayarı simüle edilmedi (kod yolu: kapalı seviye).
- Klavye ile odak açılışı bu pencerede doğrulanamadı: belge odaksız olduğundan `:focus` eşleşmedi. Kural yazıldı (`.key:focus + .pop`) ve hover ile aynı kural gövdesini kullanıyor, ama gerçek Tab ile elle denenmeli.
- Altın kakmalı zarın rakamları koyu kaplamada sönük kalabilir; ışık kutusu ayarı gözle ince ayar ister.
- Yerel LLM ile aynı anda GPU yükü ölçülmedi; yalnız atış sırasında çizim yapıldığı kodla garanti, ölçülmedi.
- Sayfa çevirmenin perspektifinde cilt oluğu kenarı gerçekte nasıl duruyor görülmedi (yalnız sınıf durumu).
- Yazı tipleri ağdan gelir; çevrimdışıysa serif yedeği. three de ağdan: çevrimdışıysa düz zar yedeği.
