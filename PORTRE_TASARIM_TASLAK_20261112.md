# Karakter portresi: tasarım taslağı (2026-11-12)

Durum: taslak, Kadir onayı bekliyor. Kod yok. İşaretler: **[DOĞRULANDI]** bu oturumda denendi, **[DOĞRULANMADI]** denenmedi.

## 1. Ne yapıyoruz, ne yapmıyoruz
- **Yapıyoruz:** oyuncunun karakteri için bir kez, isteğe bağlı, bir portre üretmek. Kitap sayfası tasarımındaki karakter sayfasında ve yaratım sonunda gösterilir.
- **Yapmıyoruz:** yer, sahne, NPC, savaş resmi. Tutarlılık ve maliyet ayrı bir karar olur.

## 2. Ölçümden çıkan seçim
Üç uydurma yetişkin karakterle denendi, her biri gerçek çağrı, sonuçları Kadir gördü.
- **Ana model:** OpenRouter `black-forest-labs/flux-3-image-klein`: 3/3 resim, yaklaşık 8,7 sn, yaklaşık 0,009 dolar (OpenRouter'ın bildirdiği rakam, fatura ayrıca kontrol edilmeli). **[DOĞRULANDI]**
- **Yedek:** `flux.2-klein-4b` (yaklaşık 0,014 dolar, 5,5 sn). **[DOĞRULANDI]**
- **Elenenler:** `flux.2-flex` (pahalı, yavaş), NVIDIA schnell (4/4 zaman aşımı), Gemini 2.5 flash image (kota hatası). Pro (0,03 dolar) çok iyi ama gerek yok.
- Filtre sert görünümlü karakteri (yara, kan lekeli zırh) reddetmedi. **[DOĞRULANDI, 9/9 ve 3/3]**
- Bilinen kusur: bir resimde imza benzeri karalama çıktı.

## 3. Değişmez ilkeler
1. **Resim oyun gerçeği değildir.** Motor resmi hiç okumaz. Kese, eşya, HP, makbuz, Geri Al, tekrar oynatma ve kayıt biçimi aynı kalır. Portre yoksa oyun aynen oynanır.
2. **Anahtar yalnızca sunucuda durur.** Tarayıcı ve istemci hiç dış hizmetle konuşmaz. Kadir anahtarı kendi ortam değişkenine girer, ben okumam.
3. **Dışarı yalnızca bizim kurduğumuz istem gider.** İstem Python'da kurulur ve doğrulanır; modelin ya da oyuncunun ham metni doğrudan gönderilmez (bölüm 5).
4. **Başarısızlık oyunu durdurmaz.** Hata, zaman aşımı, reddetme, limit: portre yerine boş çerçeve ve düz bir Türkçe satır.
5. **Sınır ve maliyet görünürdür.** Her çağrı mevcut harcama defterine yazılır, sınır aşılırsa üretim durur, oyun durmaz.

## 4. Akış
1. Yaratımda oyuncu karakterini yazar (görünüş alanı zaten motorda var: `appearance`, en çok 1000 karakter). **[DOĞRULANDI: kodda]**
2. Yaratım sonunda ya da karakter sayfasında **"Portre oluştur"** düğmesi (varsayılan kapalı, oyuncu ister). Düğmenin yanında kısa uyarı: "Karakterinin görünüş tarifi bir dış resim hizmetine gönderilir."
3. Sunucu istemi kurar, resmi üretir, doğrular, saklar, oyuncuya gösterir.
4. Oyuncu beğenmezse **kampanya başına en çok 3 üretim** hakkı (öneri) ile yeniden dener; biri seçilir, diğerleri silinir.

## 5. İstem kurma (kritik güvenlik noktası)
- Oyuncunun görünüş metni (Türkçe, serbest) ile ırk, sınıf, yaş aralığı alanlarından, **sabit bir İngilizce şablona** yerleştirilir: sabit stil ekleri (parşömen, elle mürekkep çizim, baş-omuz, yazı yok, imza yok, kenarlık yok) ve sabit "yetişkin karakter" ifadesi bizdendir.
- Serbest metin: uzunluk sınırı, kontrol karakteri ayıklama, açık yasak liste (çocuk/reşit olmayan, cinsel içerik, gerçek kişi adı, marka). Eşleşirse istem kurulmaz, oyuncuya "bu tarif kullanılamadı" denir; neden ayrıntısı gösterilmez.
- Türkçe metni İngilizceye çevirmek: seçenekler (a) Flux'a Türkçe doğrudan vermek, (b) yerel `gemma4-12b-dm` ile kısa İngilizce görsel özet çıkarmak (ücretsiz, ama çıktısı yine doğrulanır). **[DOĞRULANMADI: Flux'un Türkçe istemi ne kadar anladığı denenmedi]**. Önerim: önce (a) ile küçük bir deneme, kötüyse (b).
- Oyuncu adı, hesap bilgisi, kampanya içeriği ve konuşma geçmişi **hiç gönderilmez**.

## 6. Saklama (kayıt ve Geri Al'a dokunmaz)
- Resim dosyası **oyun kaydının dışında** durur: kampanyanın veri klasöründe, ayrı alanda. Oyun kaydına (kampanya JSON'u) hiçbir alan eklenmez; ayrı bir küçük kayıt tutulur (kampanya kimliği, dosya adı, üretim sayısı, tarih).
- Bu yüzden Geri Al, makbuz tekrarı ve yedekten dönüş portreyi değiştirmez; kampanya silinince portre de silinir.
- Sunucudan **kimlik doğrulamalı bir uç nokta** ile sunulur; başka kampanyanın portresine erişilemez.
- Boyut üst sınırı (8 MB'tan çok altı, hedef 1 MB altı), yalnızca PNG/JPEG/WEBP (dosya başı baytları kontrol edilir), yanıttaki bağlantılar indirilmez. (Aracımızda zaten böyle çalışıyor.) **[DOĞRULANDI: araç testleri]**

## 7. Sınırlar ve maliyet
- Varsayılan **kapalı**; Kadir ortam bayrağıyla açar.
- Kampanya başına 3 üretim (öneri); günlük genel tavan ve toplam harcama tavanı mevcut harcama defterine bağlanır. Bir portre yaklaşık 0,009 dolar, 1000 üretim yaklaşık 9 dolar.
- 429 ve geçici hatalarda en çok 3 deneme, sonra düzgün hata.

## 8. Gizlilik ve içerik
- Dışarı gidenler: yalnızca kurulmuş istem. Ücretsiz ve ücretli hizmetler girdiyi eğitimde kullanabilir; OpenRouter/Flux sağlayıcısının tam politikası **[DOĞRULANMADI]**. Oyuncuya düğme yanında söylenir.
- 18+ sınırı geçerli: portre her zaman yetişkin karakterdir; ayrıca istem ve yasak liste bizde, modelin kendi filtresine tek başına güvenilmez.
- Reddedilen istemler günlüğe ham metinle değil yalnızca kodla yazılır; anahtar hiçbir yerde yazılmaz.

## 9. Arayüz
- Karakter sayfasında kare portre; kenarları parşömen zemine soldurulur (maske). İmza benzeri karalamalar için alt kenarı hafifçe kırpma (park: gerçek resimlerle denenmeli).
- Reddetme ve hata metinleri `combat-ui-contract.ts` biçiminde Türkçe sabitlere girer; yeniden dene ve seç düğmeleri.
- Portre ayarı oyun kaydına girmez (yalnız tarayıcı ayarları tarafı değil, ayrı portre kaydı, bölüm 6).

## 10. Dilimler
- **P1 sunucu:** istem kurucu + doğrulama, üretim servisi (sahte sunucuyla test), saklama, uç noktalar, sınırlar, harcama defteri. Sıfır tolerans testleri: portre kese/eşya/HP/makbuz/Geri Al'ı değiştirmez; anahtar günlükte yok; resim olmayan yanıt reddedilir; sınır aşılınca üretim durur.
- **P2 arayüz:** düğme, uyarı, gösterim, hata durumları, ekran görüntüleriyle doğrulama.
- **P3 gerçek koşu:** gerçek modelle birkaç uydurma karakter, Kadir bakar.
- Bağımsız inceleme: P1 harcama ve saklama yoluna dokunduğu için en güçlü model; P2 sonu dar inceleme.

## 11. Alternatifler (reddedilen)
- **İstemciden doğrudan dış çağrı:** anahtar sızar. Reddedildi.
- **Yerel resim modeli:** 8 GB kartı `gemma4-12b-dm` ile paylaşır, Ollama katman çıkarır. Reddedildi.
- **Resmi motor gerçeği yapmak (kayıt alanı):** Geri Al ve makbuz karmaşası, değer yok. Reddedildi.

## 12. Kadir'in vereceği kararlar
1. Varsayılan kapalı mı (öneri: evet)?
2. Kampanya başına kaç üretim hakkı (öneri: 3)?
3. Günlük/aylık harcama tavanı (öneri: ilk dönemde günde 1 dolar uyarı, 5 dolar durdur)?
4. Yasak liste ve gizlilik uyarısı metni onayı.
5. Türkçe istemi doğrudan mı, yerel modelle İngilizceye mi (önce küçük deneme, sonra karar)?
