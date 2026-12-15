# YENIDEN_TASARIM_PLANI_20261113.md: bağımsız inceleme (bulut oturumu, 2026-11-13)

Okunan: bölüm 1-7 ve 9-12'nin tamamı; bölüm 8'den toplam tablosu, T2'nin tamamı, "yapılmayacak" ve "havuz" satırlarının hepsi, dokuz konuda örnek satırlar. Bölüm 8'in 485 satırı kaynak belgelerle tek tek karşılaştırılmadı. Kod ve test çalıştırılmadı.

Hüküm: plan sağlam ve dürüst. Aşağıdaki sekiz düzeltmeden sonra Kadir'in onayına hazırdır.

## Planın doğru bulduğu ve tasarımı değiştiren şeyler
1. Turun iki çıkış katmanı var; hazır cümleyle biten 42 çıkış `finish_turn`'den geçmiyor. MOTOR_HAKEM bölüm 2 bunu eksik tarif ediyor. İtiraz 1 haklı.
2. Tur süresi ölçüldü: model çağıran turlarda ortanca 14,3 sn; yavaş olan anlatım değil, hamleyi okuyan ilk çağrı (10,2 sn).
3. Hamle kaynağı artık ölçüm: 67 turun 39'u (%58) motor cümlesi. Sistem ve para satırları çıkınca anlatımın %47'si modelden; Dilim 1'den sonra tahmin %78-81.
4. Hiçbir öneri şeridi 42 doğrudan çıkışta ve kesin biten çıkışlarda açılmıyor; 67 turda kabul edilen model önerisi büyük olasılıkla 0.
5. İş ücreti büyük olasılıkla ilk turda ödendi; notlardaki "para ikinci cümlede geçti" okuması kayıtla uyuşmuyor.
6. Tek ad tablosu zaten tek; asıl ikilik tür ve sınıf adlarında (üç ayrı yer).
7. 4D dalında main'de olmayan commit yok; yedek push gereksiz.

## Düzeltilmesi gerekenler

D1. Plandan sonra verilen kararlar planda yok (envanter 5.17, 5.18, 5.19; MOTOR_HAKEM "Dilim 0b").
- Kaynak, turun bittiği tek noktada son metinle etiketlenir; beşinci değer `mixed_engine_model`; değer listesi ile motorun değerlerini eşleyen test.
- Planın B0 satırı ("model sayılan tek değer qwen") ve K14 ("boş kayıt motor sayılsın") bu kararla değişir: etiket çıkışta verilince boş kayıt kalmamalıdır; `qwen` ve `mixed_engine_model` "modelden" sayılır.
- Ad çakışması: planın "B0b"si öneri şeridi alanıdır; tasarımın "Dilim 0b"si çıkışta etiketlemedir. Planınki "B0c" olsun.
- Yeri: çıkışta etiketleme, B2'nin ilk adımıyla aynı iştir ("`finish_turn` ve çıkış sınıflaması ayrı modüle"). B2'nin sıfırıncı alt kalemi (B2.0) olarak yazılsın; tavan sayısı değişmez.

D2. Prototipin 18 maddesi ve envanter bölüm 6'nın üç sırası "havuz" olarak işaretlenmiş. Kadir bunların plana eksiksiz girmesini açıkça istedi (13 Kasım raporu, bölüm 5). "Havuz" bir kapı göstermedikçe yapılmamak demektir; aynı planlama hatasını tekrarlar. Kaynağı bulut oturumunun kendi cümlesidir (KESME_SONRASI 10.3 sıra 6); o cümle yanlıştı.
- Düzeltme: Kapı 1'den sonra adı konmuş bir hat: "Hat C: hikâye içi öğeler, efektler, atmosfer", envanter bölüm 6'daki sırayla (bilgi kutuları ve Notlar; beş büyü efekti, şifa, vuruş ve gereken motor alanları; atmosfer doğrulaması; mum ışığı, sayfa çevirme, kintsugi). T2'deki 18 satır ve T1'deki üç satır "K1 sonrası" olur. P32 ve P33 atmosfer değildir.

D3. Kapı 1'in koşulu (K2). Planın itirazı haklı: Kadir 30 dakikayı oyun kabuğunda ve hikâye sütununda geçirir, ikisi de Tur 2'de. Ama planın önerisi (Kapı 1, Tur 1 ve Tur 2'den sonra) on ekranı Kapı 1'in önüne koyar; başarı ölçüsü haftalardır sınanmadı.
- Karşı öneri: Tur 1'i oynayış ekranlarından kur: savaş (A2.1), oyun kabuğu (A2.6), hikâye sütunu (A2.7), yazı kutusu (A2.5), büyü seçimi (A2.2; kör karşılaştırma burada kalır). Kimlik ve kurulum özeti Tur 2'ye. Kapı 1, Tur 1'den sonra. Bedeli: Kadir Kapı 1'de karakteri bir kez daha eski kurulum ekranlarıyla (ya da adım zarlarıyla) kurar. İki seçenek de K2'de Kadir'e sunulsun.

D4. Harcama sayacı. Bölüm 10'un notu: `model-chain-spend.json` 3 Kasım'dan beri değişmemiş, ama 12 Kasım'da 17 Haiku cevabı var. Aylık Haiku sınırı bu dosyadan okunuyorsa sınır çalışmıyor olabilir. Kapı 1 bulut zinciriyle oynanacak; bu bir güvenlik (harcama) sorusudur, "okuma işi" değil.
- Düzeltme: O11 Kapı 1'in sert ön koşulu olsun ve iki soruyu cevaplasın: Haiku çağrıları sayaca yazılıyor mu; yazılmıyorsa neden. Sayaç çalışmıyorsa düzeltmesi para yüzeyidir (kırmızı test, bağımsız inceleme).

D5. Tur süresi ölçütü hangi modelle. MOTOR_HAKEM bölüm 6 "yerel modelde" diyor; Kapı 1 bulut zinciriyle oynanıyor. K15'e eklenmeli: süre, Kadir'in oynadığı kipte (bulut) ölçülür; yerel model için ayrı bir kısa ölçüm yapılır, çünkü sınır dolunca yakınlar yerel modele düşecek.

D6. A0'daki 18 sorunun önerisi yok. Kadir programcı değil; her soruya planın önerdiği cevap yazılmalı ki "hepsi öneri gibi" diyebilsin.

D7. Bölüm 10'a eklenecek işler (plandan sonra oldu):
- `slot_web.sh` ve `slot.sh` korumaları (Kadir onayladı; koşulları narration-source ledger'ında). Bitene kadar: commit edilmemiş işi olan klasörde `node` ve `codegen` çalıştırılmaz. Bu kural Hat A'nın her ekran oturumu için de geçerlidir.
- Borç defteri dalı `task/debt-register-20261113` (6df2124a; D-074, D-075, D-076) yazıldı; O4'ün durumu güncellensin.
- B0'ın push koşulu: tam paketin birinci parçası (para ve kayıt modülleri) yeşil özet verecek.
- Codex ile bağımsız inceleme denemesi (KESME_SONRASI 10.9): B1a'nın incelemesinde, Kadir'in ayrıca onayıyla.
- Plan belgelerinin yedeği projede (`claude/yedek/PLAN_BELGELERI_YEDEK_20261113.md`); bu plan onaylanınca yedek yenilenir.
- İzlenmeyen tek kopyalar: `AI-DND-4d` ve `AI-DND-portre` altındaki plan ve tasarım dosyaları (K18 yalnız 4D'yi söylüyor; portre de eklensin).

D8. Küçükler:
- W-3 ("muhafız ölünce yasa tepkisi görünmüyor") "havuz: dünya" olmuş. Başarı ölçüsünün "seçimin sonucunu görme" kutusuyla doğrudan ilgili; "K1 sonrası" ve adı konmuş bir kalem olsun (B4'e).
- B2.4 (savaş anlatımı) her vuruşa yaklaşık 6 sn ekler (tahmin). B2.1-B2.3 bitince süre ölçülsün; B2.4'e ondan sonra Kadir karar versin (K15'e bağlı).
- Bölüm 7: B2 dört alt kalemdir ve her biri bağımsız inceleme ister; "9 kalem" gerçekte 12 inceleme kapısıdır. Yazılsın.

## 22 karar için görüş
Planın önerisine katıldıklarım: K1, K3, K4, K5, K6, K7, K8, K9, K10, K11, K12, K13, K16, K17, K18 (portre eklenerek), K19, K20, K21, K22.
Farklı düşündüklerim: K2 (D3), K14 (D1), K15 (D5 ve D8).

## Bakılmayanlar
Bölüm 8'in satırları kaynaklarla tek tek karşılaştırılmadı (plan kendi sınırını yazmış: "bir paragraftaki iki isteği tek satır saymış olabilirim"). Sayımlar (a)-(c) yeniden yapılmadı. Hiçbir test koşulmadı.

## Kadir'in kararı (2026-11-13, 13:12)

K2: Kapı 1, arayüzün Tur 1 ve Tur 2'si (10 ekran) kabul edildikten sonra yapılır. Planın önerisi seçildi; D3'teki karşı öneri uygulanmaz. Tur dizilişi plandaki gibi kalır. Kabul edilen bedel: başarı ölçüsünün sınanması on ekranın bitmesine kadar ertelenir. Korunan kural: her arayüz turunun sonunda Kadir en az 10 dakika oynar; bu oynayışlar Kapı 1 sayılmaz ama dört kutunun durumu not edilir.
