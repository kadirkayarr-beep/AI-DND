# A1 Oturum 1: kanıt (14 Kasım 2026)

Dal `task/ui-a1-tema-20261114` (bütünleştirme dalı 44de21fe'den), worktree `Desktop\AI-DND-a1`. Galeri: geliştirme sunucusunda `/galeri` (`?gorunum=gunduz|gece|karanlik|saat&saat=gunduz|gece`). Bu klasör commit edilmedi (27 MB görüntü).

## 1-2. Görüntüler ve hedefle yan yana
| Görüntü | Yan yana dosyası | Hedef |
|---|---|---|
| `A1_gunduz_1440.png` | `A1_gunduz_1440_yanyana.png` | 02 |
| `A1_gece_1440.png` | `A1_gece_1440_yanyana.png` | 01 |
| `A1_karanlik_1440.png` | `A1_karanlik_1440_yanyana.png` | 08 |
| `A1_gunduz_390.png` | `A1_gunduz_390_yanyana.png` | 12 (karakter; galeri hikâye gösterir) |
| `A1_gece_390.png` | `A1_gece_390_yanyana.png` | 11 |
| `A1_karanlik_390.png` | `A1_karanlik_390_yanyana.png` | karanlık telefon hedefi yok; 11 ile |
| `A1_gece_1920_genis.png` | (G7) kitap 1860×986, ekranla büyüyor | — |
| `A1_odak_gece_1440.png` | Tab ×3 + sağ ok: "Karakter" ayracı odakta ve seçili | — |

Kalan farklar: (1) mum, mühür ve kenar notu simgeleri yok (Oturum 2); okuma lambası eklendi (13. bölüm). (2) Örnek metin galerinin kendi metni; hedefteki metin kopyalanmadı. (3) Telefonda masada yalnız saat düğmesi var; Ayarlar düğmesi telefonda gizli (G6, Oturum 2'de iki seçenek). (4) Sağ sayfa başlığında mum ve mühür yerine "Yeni iş" rozeti duruyor (örnek). (5) Karakter, Çanta, Dünya, Günlük sayfaları boş çizgili satır (A2'nin işi). (6) Karanlık temada seçili ayraç hedeften biraz kalın görünüyor; kalınlık ölçüldü, ikisi de 400; fark çizim farkı, değiştirilmedi.

## 3. 390'da yatay kaydırma
Üç temada `scrollWidth = clientWidth = 390` (1440'ta 1440, 1920'de 1920).

## 4. Odak sırası (gece, 1440, Tab ile)
1 Gündüze çevir · 2 Ayarlar · 3 Hikâye ayracı (seçili; ok tuşları ayraçlar arasında gezer, seçili ayraç `aria-selected`) · 4 sayfa paneli (Radix sekme paneli) · 5 "Ne yapıyorsun?" yazma alanı · 6 Sesle yaz · 7 Gönder · 8 yap/söyle/anlatıcıya sor (radyo grubu, ok tuşlarıyla) · 9 Görünüm grubu · 10 Sayfa düzeni · 11 El yazısı (ad: "B, Kalam") · 12 Yazı boyu · 13 odak örneği grubu · 14 Kâğıt dokusu anahtarı · 15 Gönder (örnek) · 16 Rastgele seç. Devre dışı düğmeler sıraya girmiyor.

## 5. Aramalar (değişen dosyalar, 44de21fe'ye göre; `src/index.css` ve `src/components/kitap/cizimler/` kapsam dışı)
- Renk kodu (`#hex`, `rgb(`, `rgba(`, `hsl(`): `grep -nE '#[0-9a-fA-F]{3,8}\b|\brgba?\(|\bhsla?\('` → sonuç yok. Testte de: `tests/kitap-a1.test.mjs` "no hand-written colour ...".
- Çizim klasöründe değişken: `kalem-ucu.tsx:6,7 var(--mum)`. `--mum-cizgi` ve `--soluk` mum çiziminde kullanılacak (Oturum 2; tanımları üç temada `src/index.css`'te var).
- Ham `<select`, `type="checkbox"`, `alert(`: yok.
- Sayfanın tamamına süzgeç: yok. Tek `feTurbulence` `cizimler/secim-damgasi.tsx`'te, yalnız 30 piksellik balmumu damgaya uygulanıyor (taslaktaki çizimin kendisi).

## 6. Ağ
Galeri açılırken 10 yazı tipi isteği, hepsi `127.0.0.1:5199/src/fonts/...`; dış adrese istek: 0 (altı görüntüde de). `fonts.css`'te `http` geçmiyor.

## 7. Yazı tipi geç gelince kayma
`.woff2` istekleri 4 saniye tutuldu, sonra bırakıldı. `font-display: swap` iken: 1440'ta sol sayfanın son paragrafı 30,6 piksel, sağ sayfa ilk paragrafı 2 piksel kaydı. Dört yeni ailede `font-display: optional` ile: 1440 ve 390'da 0 piksel. Bedeli: yazı tipi ilk çizimde hazır değilse o açılışta yedek kalır. İlk sürümde 390 görüntülerinde el yazısı yedeğe düşmüştü (ayrı göz bulgusu 1; önceki hâlimdeki "normal açılışta geldi" cümlesi yalnız 1440'a bakıyordu, yanlıştı). Düzeltme: Literata (düz, eğik) ve Kalam'ın latin ve latin-ext dosyaları `index.html`'de önyükleniyor; yedek liste `cursive` yerine Literata ile bitiyor. Ölçüm (`CSS.getPlatformFontsForNode`, 390 ve 1440, 3+3 açılış): el yazısı Kalam, gövde, kenar notu ve başlık Literata; Georgia'ya düşen harf yok. Charm ve Bad Script önyüklenmiyor: seçildikleri ilk açılışta yedek kalabilir (doğrulamadım).

## 8. Kontrast (son hâl; kitap metinleri görünür alan görüntüsünden `_kitap.png`, galeri seti tam sayfadan; metin = harfin en koyu/en açık pikseli, zemin = harf dışı piksellerin ortancası; ölçüm kutusu harflerin kapladığı alan)
| Tema | Genişlik | Metin türü | Oran | Metin pikseli (konum, renk) | Zemin (komşu piksellerin ortancası) | Görüntü |
|---|---|---|---|---|---|---|
| gece | 1440 | gövde | 8.25:1 | metin (93,398) #1F1810 | zemin #C0B185 | A1_gece_1440_kitap.png |
| gece | 1440 | kenar notu | 5.91:1 | metin (1218,254) #0F362E | zemin #BDAC81 | A1_gece_1440_kitap.png |
| gece | 1440 | kenar notu, sırt gölgesi | 6.86:1 | metin (637,185) #1B3E34 | zemin #D4C599 | A1_gece_1440_kitap.png |
| gece | 1440 | oyuncunun eli | 8.11:1 | metin (121,315) #1F1810 | zemin #C0AF83 | A1_gece_1440_kitap.png |
| gece | 1440 | yer tutucu | 5.75:1 | metin (812,749) #30281B | zemin #B1A278 | A1_gece_1440_kitap.png |
| gece | 1440 | düğme yazısı | 10.06:1 | metin (1333,755) #D4C394 | zemin #1F1810 | A1_gece_1440_kitap.png |
| gece | 1440 | etiket | 8.61:1 | metin (511,139) #30281B | zemin #D7C69C | A1_gece_1440_kitap.png |
| gece | 1440 | ayraç (kapalı) | 5.50:1 | metin (1042,61) #30281B | zemin #AF9E71 | A1_gece_1440_kitap.png |
| gece | 1440 | masa düğmesi | 8.93:1 | metin (171,38) #B9AE95 | zemin #0E0B07 | A1_gece_1440_kitap.png |
| gece | 1440 | sayfa numarası | 5.29:1 | metin (94,832) #30281B | zemin #AA9B72 | A1_gece_1440_kitap.png |
| gece | 1440 | etiket (galeri) | 7.21:1 | metin (120,1156) #31291D | zemin #C7B78A | A1_gece_1440.png |
| gece | 1440 | devre dışı yazı | 7.26:1 | metin (510,1745) #30281B | zemin #C7B68A | A1_gece_1440.png |
| gece | 1440 | hata iletisi | 6.66:1 | metin (339,2897) #0F362E | zemin #C7B78A | A1_gece_1440.png |
| gece | 390 | gövde (tek sayfa) | 7.18:1 | metin (39,588) #1F1810 | zemin #B3A57B | A1_gece_390_kitap.png |
| gece | 390 | kenar notu | 5.44:1 | metin (110,666) #0F362E | zemin #B5A57B | A1_gece_390_kitap.png |
| gece | 390 | kenar notu, sırt tarafı (tek sayfa) | 5.65:1 | metin (110,666) #0F362E | zemin #B9A87E | A1_gece_390_kitap.png |
| gece | 390 | oyuncunun eli | 8.25:1 | metin (74,554) #1F1810 | zemin #C0B185 | A1_gece_390_kitap.png |
| gece | 390 | yer tutucu | 5.70:1 | metin (91,718) #30281B | zemin #B1A177 | A1_gece_390_kitap.png |
| gece | 390 | etiket | 6.75:1 | metin (229,105) #30281B | zemin #BFB083 | A1_gece_390_kitap.png |
| gece | 390 | ayraç (kapalı) | 5.43:1 | metin (85,39) #31291C | zemin #AF9E72 | A1_gece_390_kitap.png |
| gece | 390 | masa düğmesi | 8.99:1 | metin (364,32) #B9AE95 | zemin #0C0A07 | A1_gece_390_kitap.png |
| gece | 390 | sayfa numarası | 5.23:1 | metin (347,804) #30281B | zemin #A99A72 | A1_gece_390_kitap.png |
| gece | 390 | etiket (galeri) | 7.16:1 | metin (57,1115) #31291D | zemin #C7B68A | A1_gece_390.png |
| gece | 390 | devre dışı yazı | 7.26:1 | metin (69,2076) #30281B | zemin #C7B68A | A1_gece_390.png |
| gece | 390 | hata iletisi | 6.66:1 | metin (52,4281) #0F362E | zemin #C7B78A | A1_gece_390.png |
| gece | 1024 | gövde | 7.82:1 | metin (94,444) #1F1810 | zemin #BCAC81 | A1_gece_1024_ara.png |
| gece | 1024 | kenar notu | 6.90:1 | metin (625,315) #0F362E | zemin #CABA92 | A1_gece_1024_ara.png |
| gece | 1024 | kenar notu, sırt gölgesi | 6.16:1 | metin (225,337) #10372F | zemin #C2B185 | A1_gece_1024_ara.png |
| gece | 1024 | oyuncunun eli | 8.18:1 | metin (121,371) #1F1810 | zemin #C0B085 | A1_gece_1024_ara.png |
| gece | 1024 | yer tutucu | 5.90:1 | metin (604,617) #30281B | zemin #B4A479 | A1_gece_1024_ara.png |
| gece | 1024 | düğme yazısı | 10.06:1 | metin (925,617) #D4C394 | zemin #1F1810 | A1_gece_1024_ara.png |
| gece | 1024 | etiket | 8.47:1 | metin (336,139) #30281B | zemin #D4C599 | A1_gece_1024_ara.png |
| gece | 1024 | ayraç (kapalı) | 5.50:1 | metin (713,61) #30281B | zemin #AF9E71 | A1_gece_1024_ara.png |
| gece | 1024 | masa düğmesi | 8.86:1 | metin (171,38) #B9AE95 | zemin #100C08 | A1_gece_1024_ara.png |
| gece | 1024 | sayfa numarası | 5.29:1 | metin (94,700) #30281B | zemin #AA9B72 | A1_gece_1024_ara.png |
| gece | 1180 | gövde | 7.32:1 | metin (94,484) #1F1810 | zemin #B7A67C | A1_gece_1180_ara.png |
| gece | 1180 | kenar notu | 6.05:1 | metin (958,254) #0F362E | zemin #BFAE83 | A1_gece_1180_ara.png |
| gece | 1180 | kenar notu, sırt gölgesi | 6.88:1 | metin (507,226) #183D32 | zemin #D4C398 | A1_gece_1180_ara.png |
| gece | 1180 | oyuncunun eli | 7.84:1 | metin (121,405) #1F1810 | zemin #BDAC81 | A1_gece_1180_ara.png |
| gece | 1180 | yer tutucu | 5.84:1 | metin (682,649) #30281B | zemin #B3A379 | A1_gece_1180_ara.png |
| gece | 1180 | düğme yazısı | 10.06:1 | metin (1079,649) #D4C394 | zemin #1F1810 | A1_gece_1180_ara.png |
| gece | 1180 | etiket | 8.40:1 | metin (384,139) #30281B | zemin #D4C497 | A1_gece_1180_ara.png |
| gece | 1180 | ayraç (kapalı) | 5.50:1 | metin (782,61) #30281B | zemin #AF9E71 | A1_gece_1180_ara.png |
| gece | 1180 | masa düğmesi | 8.88:1 | metin (171,38) #B9AE95 | zemin #0F0C07 | A1_gece_1180_ara.png |
| gece | 1180 | sayfa numarası | 5.31:1 | metin (94,732) #30281B | zemin #AB9B73 | A1_gece_1180_ara.png |
| gece | 1366 | gövde | 7.67:1 | metin (94,388) #1F1810 | zemin #BBAA80 | A1_gece_1366_ara.png |
| gece | 1366 | kenar notu | 5.89:1 | metin (1144,254) #0F362E | zemin #BCAC80 | A1_gece_1366_ara.png |
| gece | 1366 | kenar notu, sırt gölgesi | 6.81:1 | metin (600,185) #1B3E34 | zemin #D7C399 | A1_gece_1366_ara.png |
| gece | 1366 | oyuncunun eli | 8.00:1 | metin (121,315) #1F1810 | zemin #BEAE83 | A1_gece_1366_ara.png |
| gece | 1366 | yer tutucu | 5.85:1 | metin (775,617) #30281B | zemin #B4A378 | A1_gece_1366_ara.png |
| gece | 1366 | düğme yazısı | 10.06:1 | metin (1260,623) #D4C394 | zemin #1F1810 | A1_gece_1366_ara.png |
| gece | 1366 | etiket | 8.56:1 | metin (474,139) #30281B | zemin #D5C699 | A1_gece_1366_ara.png |
| gece | 1366 | ayraç (kapalı) | 5.50:1 | metin (968,61) #30281B | zemin #AF9E71 | A1_gece_1366_ara.png |
| gece | 1366 | masa düğmesi | 8.92:1 | metin (171,38) #B9AE95 | zemin #0F0B07 | A1_gece_1366_ara.png |
| gece | 1366 | sayfa numarası | 5.29:1 | metin (94,700) #30281B | zemin #AA9B72 | A1_gece_1366_ara.png |
| gece | 1911 | gövde | 7.91:1 | metin (93,441) #1F1810 | zemin #BDAD82 | A1_gece_1911_ara.png |
| gece | 1911 | kenar notu | 6.17:1 | metin (1521,244) #0F362E | zemin #C0B085 | A1_gece_1911_ara.png |
| gece | 1911 | kenar notu, sırt gölgesi | 7.68:1 | metin (733,200) #0F362E | zemin #D5C499 | A1_gece_1911_ara.png |
| gece | 1911 | oyuncunun eli | 7.82:1 | metin (121,340) #1F1810 | zemin #BCAC81 | A1_gece_1911_ara.png |
| gece | 1911 | yer tutucu | 5.72:1 | metin (1048,757) #30281B | zemin #B2A178 | A1_gece_1911_ara.png |
| gece | 1911 | düğme yazısı | 10.06:1 | metin (1802,760) #D4C394 | zemin #1F1810 | A1_gece_1911_ara.png |
| gece | 1911 | etiket | 8.66:1 | metin (725,142) #30281B | zemin #DAC699 | A1_gece_1911_ara.png |
| gece | 1911 | ayraç (kapalı) | 5.52:1 | metin (1469,53) #30281B | zemin #B09E72 | A1_gece_1911_ara.png |
| gece | 1911 | masa düğmesi | 8.94:1 | metin (171,38) #B9AE95 | zemin #0D0B07 | A1_gece_1911_ara.png |
| gece | 1911 | sayfa numarası | 5.19:1 | metin (94,837) #30281B | zemin #AA9971 | A1_gece_1911_ara.png |
| gece | 1920 | gövde | 8.13:1 | metin (93,442) #1F1810 | zemin #C1AF84 | A1_gece_1920_ara.png |
| gece | 1920 | kenar notu | 6.22:1 | metin (1527,245) #0F362E | zemin #C0B185 | A1_gece_1920_ara.png |
| gece | 1920 | kenar notu, sırt gölgesi | 7.74:1 | metin (735,189) #0F362E | zemin #D5C59A | A1_gece_1920_ara.png |
| gece | 1920 | oyuncunun eli | 7.96:1 | metin (121,341) #1F1810 | zemin #BFAD83 | A1_gece_1920_ara.png |
| gece | 1920 | yer tutucu | 5.65:1 | metin (1052,934) #30281B | zemin #B1A077 | A1_gece_1920_ara.png |
| gece | 1920 | düğme yazısı | 10.06:1 | metin (1811,935) #D4C394 | zemin #1F1810 | A1_gece_1920_ara.png |
| gece | 1920 | etiket | 8.70:1 | metin (729,132) #30281B | zemin #D8C79C | A1_gece_1920_ara.png |
| gece | 1920 | ayraç (kapalı) | 5.52:1 | metin (1477,63) #30281B | zemin #B09E72 | A1_gece_1920_ara.png |
| gece | 1920 | masa düğmesi | 8.94:1 | metin (171,38) #B9AE95 | zemin #0D0B07 | A1_gece_1920_ara.png |
| gece | 1920 | sayfa numarası | 5.20:1 | metin (94,1012) #30281B | zemin #A89A70 | A1_gece_1920_ara.png |
| gece | 800 | gövde | 7.91:1 | metin (94,534) #1F1810 | zemin #BDAD82 | A1_gece_800_ara.png |
| gece | 800 | kenar notu | 6.64:1 | metin (513,374) #0F362E | zemin #C6B78B | A1_gece_800_ara.png |
| gece | 800 | kenar notu, sırt gölgesi | 6.50:1 | metin (225,395) #10372F | zemin #C6B68A | A1_gece_800_ara.png |
| gece | 800 | oyuncunun eli | 8.20:1 | metin (119,464) #1F1810 | zemin #C1B085 | A1_gece_800_ara.png |
| gece | 800 | yer tutucu | 5.92:1 | metin (491,760) #30281B | zemin #B5A47A | A1_gece_800_ara.png |
| gece | 800 | düğme yazısı | 10.06:1 | metin (702,731) #D4C394 | zemin #1F1810 | A1_gece_800_ara.png |
| gece | 800 | etiket | 8.46:1 | metin (266,162) #30281B | zemin #D6C49A | A1_gece_800_ara.png |
| gece | 800 | ayraç (kapalı) | 5.50:1 | metin (489,61) #30281B | zemin #AF9E71 | A1_gece_800_ara.png |
| gece | 800 | masa düğmesi | 8.76:1 | metin (171,38) #B9AE95 | zemin #110E08 | A1_gece_800_ara.png |
| gece | 800 | sayfa numarası | 5.29:1 | metin (94,832) #30281B | zemin #AA9B72 | A1_gece_800_ara.png |
| gunduz | 1440 | gövde | 9.84:1 | metin (95,395) #26211A | zemin #D0CBBB | A1_gunduz_1440_kitap.png |
| gunduz | 1440 | kenar notu | 5.54:1 | metin (1218,254) #1D5145 | zemin #CFCABB | A1_gunduz_1440_kitap.png |
| gunduz | 1440 | kenar notu, sırt gölgesi | 5.29:1 | metin (637,195) #205348 | zemin #CDC9B9 | A1_gunduz_1440_kitap.png |
| gunduz | 1440 | oyuncunun eli | 9.84:1 | metin (124,318) #26211A | zemin #D0CBBB | A1_gunduz_1440_kitap.png |
| gunduz | 1440 | yer tutucu | 6.01:1 | metin (812,749) #4A4439 | zemin #D1CCBC | A1_gunduz_1440_kitap.png |
| gunduz | 1440 | düğme yazısı | 11.18:1 | metin (1333,755) #DCD8C8 | zemin #26211A | A1_gunduz_1440_kitap.png |
| gunduz | 1440 | etiket | 5.98:1 | metin (555,139) #4A4439 | zemin #CFCCBC | A1_gunduz_1440_kitap.png |
| gunduz | 1440 | ayraç (kapalı) | 5.07:1 | metin (1042,61) #4A4439 | zemin #C1BCA9 | A1_gunduz_1440_kitap.png |
| gunduz | 1440 | masa düğmesi | 10.00:1 | metin (72,35) #D5D0C0 | zemin #1F2624 | A1_gunduz_1440_kitap.png |
| gunduz | 1440 | sayfa numarası | 5.86:1 | metin (94,832) #4A4439 | zemin #CDCABA | A1_gunduz_1440_kitap.png |
| gunduz | 1440 | etiket (galeri) | 5.80:1 | metin (120,1156) #4B453A | zemin #CFCABB | A1_gunduz_1440.png |
| gunduz | 1440 | devre dışı yazı | 5.87:1 | metin (510,1745) #4A4439 | zemin #CECABA | A1_gunduz_1440.png |
| gunduz | 1440 | hata iletisi | 5.54:1 | metin (339,2897) #1D5145 | zemin #CFCABB | A1_gunduz_1440.png |
| gunduz | 390 | gövde (tek sayfa) | 9.82:1 | metin (39,615) #26211A | zemin #CFCBBB | A1_gunduz_390_kitap.png |
| gunduz | 390 | kenar notu | 5.52:1 | metin (168,667) #1D5145 | zemin #CECABA | A1_gunduz_390_kitap.png |
| gunduz | 390 | kenar notu, sırt tarafı (tek sayfa) | 5.45:1 | metin (110,666) #1F5246 | zemin #CFCABB | A1_gunduz_390_kitap.png |
| gunduz | 390 | oyuncunun eli | 9.84:1 | metin (74,554) #26211A | zemin #D0CBBB | A1_gunduz_390_kitap.png |
| gunduz | 390 | yer tutucu | 5.94:1 | metin (91,718) #4A4439 | zemin #D0CBBB | A1_gunduz_390_kitap.png |
| gunduz | 390 | etiket | 5.89:1 | metin (251,105) #4A4439 | zemin #CFCABB | A1_gunduz_390_kitap.png |
| gunduz | 390 | ayraç (kapalı) | 5.07:1 | metin (85,39) #4A443A | zemin #C1BCAA | A1_gunduz_390_kitap.png |
| gunduz | 390 | masa düğmesi | 10.00:1 | metin (366,30) #D5D0C0 | zemin #1F2624 | A1_gunduz_390_kitap.png |
| gunduz | 390 | sayfa numarası | 5.80:1 | metin (347,804) #4A4439 | zemin #CCC9B9 | A1_gunduz_390_kitap.png |
| gunduz | 390 | etiket (galeri) | 5.78:1 | metin (57,1115) #4B453A | zemin #CECABA | A1_gunduz_390.png |
| gunduz | 390 | devre dışı yazı | 5.87:1 | metin (69,2076) #4A4439 | zemin #CECABA | A1_gunduz_390.png |
| gunduz | 390 | hata iletisi | 5.54:1 | metin (52,4281) #1D5145 | zemin #CFCABB | A1_gunduz_390.png |
| gunduz | 1024 | gövde | 9.84:1 | metin (96,451) #26211A | zemin #D0CBBB | A1_gunduz_1024_ara.png |
| gunduz | 1024 | kenar notu | 5.59:1 | metin (683,316) #1D5145 | zemin #D0CBBB | A1_gunduz_1024_ara.png |
| gunduz | 1024 | kenar notu, sırt gölgesi | 5.36:1 | metin (225,347) #205348 | zemin #CFCABB | A1_gunduz_1024_ara.png |
| gunduz | 1024 | oyuncunun eli | 9.84:1 | metin (124,374) #26211A | zemin #D0CBBB | A1_gunduz_1024_ara.png |
| gunduz | 1024 | yer tutucu | 6.01:1 | metin (604,617) #4A4439 | zemin #D1CCBC | A1_gunduz_1024_ara.png |
| gunduz | 1024 | düğme yazısı | 11.18:1 | metin (925,617) #DCD8C8 | zemin #26211A | A1_gunduz_1024_ara.png |
| gunduz | 1024 | etiket | 6.07:1 | metin (361,139) #4A4439 | zemin #D2CDBE | A1_gunduz_1024_ara.png |
| gunduz | 1024 | ayraç (kapalı) | 5.07:1 | metin (713,61) #4A4439 | zemin #C1BCA9 | A1_gunduz_1024_ara.png |
| gunduz | 1024 | masa düğmesi | 9.88:1 | metin (72,35) #D5D0C0 | zemin #202725 | A1_gunduz_1024_ara.png |
| gunduz | 1024 | sayfa numarası | 5.86:1 | metin (94,700) #4A4439 | zemin #CDCABA | A1_gunduz_1024_ara.png |
| knlık + lamba (G10) | 1440 | gövde | 12.89:1 | metin (505,382) #E6DFCE | zemin #181C21 | A1_karanlik_1440_lambali_G10.png |
| knlık + lamba (G10) | 1440 | kenar notu | 7.37:1 | metin (1303,224) #7DB5A8 | zemin #181C21 | A1_karanlik_1440_lambali_G10.png |
| knlık + lamba (G10) | 1440 | kenar notu, sırt gölgesi | 6.00:1 | metin (637,185) #80B5A7 | zemin #2B2D2C | A1_karanlik_1440_lambali_G10.png |
| knlık + lamba (G10) | 1440 | oyuncunun eli | 12.89:1 | metin (373,316) #E6DFCE | zemin #181C21 | A1_karanlik_1440_lambali_G10.png |
| knlık + lamba (G10) | 1440 | yer tutucu | 6.93:1 | metin (948,739) #A9A595 | zemin #181C21 | A1_karanlik_1440_lambali_G10.png |
| knlık + lamba (G10) | 1440 | düğme yazısı | 13.70:1 | metin (1305,755) #11161B | zemin #E6DFCE | A1_karanlik_1440_lambali_G10.png |
| knlık + lamba (G10) | 1440 | etiket | 5.74:1 | metin (677,139) #ADA896 | zemin #2C2E2E | A1_karanlik_1440_lambali_G10.png |
| knlık + lamba (G10) | 1440 | ayraç (kapalı) | 5.79:1 | metin (1074,61) #A9A595 | zemin #242B33 | A1_karanlik_1440_lambali_G10.png |
| knlık + lamba (G10) | 1440 | masa düğmesi | 8.17:1 | metin (73,34) #A9A595 | zemin #050708 | A1_karanlik_1440_lambali_G10.png |
| knlık + lamba (G10) | 1440 | sayfa numarası | 6.87:1 | metin (96,832) #A9A595 | zemin #181D22 | A1_karanlik_1440_lambali_G10.png |
| knlik | 1440 | gövde | 12.89:1 | metin (505,382) #E6DFCE | zemin #181C21 | A1_karanlik_1440_kitap.png |
| knlik | 1440 | kenar notu | 7.37:1 | metin (1303,224) #7DB5A8 | zemin #181C21 | A1_karanlik_1440_kitap.png |
| knlik | 1440 | kenar notu, sırt gölgesi | 7.23:1 | metin (637,195) #7CB4A7 | zemin #181D22 | A1_karanlik_1440_kitap.png |
| knlik | 1440 | oyuncunun eli | 12.89:1 | metin (373,316) #E6DFCE | zemin #181C21 | A1_karanlik_1440_kitap.png |
| knlik | 1440 | yer tutucu | 6.93:1 | metin (948,739) #A9A595 | zemin #181C21 | A1_karanlik_1440_kitap.png |
| knlik | 1440 | düğme yazısı | 13.70:1 | metin (1305,755) #11161B | zemin #E6DFCE | A1_karanlik_1440_kitap.png |
| knlik | 1440 | etiket | 6.73:1 | metin (677,139) #A9A595 | zemin #1A1F23 | A1_karanlik_1440_kitap.png |
| knlik | 1440 | ayraç (kapalı) | 5.79:1 | metin (1074,61) #A9A595 | zemin #242B33 | A1_karanlik_1440_kitap.png |
| knlik | 1440 | masa düğmesi | 8.17:1 | metin (73,34) #A9A595 | zemin #050708 | A1_karanlik_1440_kitap.png |
| knlik | 1440 | sayfa numarası | 6.87:1 | metin (96,832) #A9A595 | zemin #181D22 | A1_karanlik_1440_kitap.png |
| knlik | 1440 | etiket (galeri) | 6.85:1 | metin (147,1156) #A8A494 | zemin #181C21 | A1_karanlik_1440.png |
| knlik | 1440 | devre dışı yazı | 6.87:1 | metin (538,1745) #A9A595 | zemin #181D22 | A1_karanlik_1440.png |
| knlik | 1440 | hata iletisi | 7.37:1 | metin (438,2897) #7DB5A8 | zemin #181C21 | A1_karanlik_1440.png |
| knlik | 390 | gövde (tek sayfa) | 12.89:1 | metin (354,623) #E6DFCE | zemin #181C21 | A1_karanlik_390_kitap.png |
| knlik | 390 | kenar notu | 7.31:1 | metin (203,676) #7DB5A8 | zemin #181D22 | A1_karanlik_390_kitap.png |
| knlik | 390 | kenar notu, sırt tarafı (tek sayfa) | 7.23:1 | metin (120,666) #7CB4A7 | zemin #181D22 | A1_karanlik_390_kitap.png |
| knlik | 390 | oyuncunun eli | 12.89:1 | metin (157,545) #E6DFCE | zemin #181C21 | A1_karanlik_390_kitap.png |
| knlik | 390 | yer tutucu | 6.93:1 | metin (213,716) #A9A595 | zemin #181C21 | A1_karanlik_390_kitap.png |
| knlik | 390 | etiket | 6.93:1 | metin (351,105) #A9A595 | zemin #181C21 | A1_karanlik_390_kitap.png |
| knlik | 390 | ayraç (kapalı) | 5.73:1 | metin (138,39) #A8A494 | zemin #242B32 | A1_karanlik_390_kitap.png |
| knlik | 390 | masa düğmesi | 8.17:1 | metin (367,29) #A9A595 | zemin #050708 | A1_karanlik_390_kitap.png |
| knlik | 390 | sayfa numarası | 6.87:1 | metin (349,804) #A9A595 | zemin #181D22 | A1_karanlik_390_kitap.png |
| knlik | 390 | etiket (galeri) | 6.79:1 | metin (84,1115) #A8A494 | zemin #181D22 | A1_karanlik_390.png |
| knlik | 390 | devre dışı yazı | 6.87:1 | metin (92,2076) #A9A595 | zemin #181D22 | A1_karanlik_390.png |
| knlik | 390 | hata iletisi | 7.37:1 | metin (151,4281) #7DB5A8 | zemin #181C21 | A1_karanlik_390.png |
| knlik | 1024 | gövde | 12.89:1 | metin (398,408) #E6DFCE | zemin #181C21 | A1_knlik_1024_ara.png |
| knlik | 1024 | kenar notu | 7.16:1 | metin (718,325) #7DB5A8 | zemin #1A1F23 | A1_knlik_1024_ara.png |
| knlik | 1024 | kenar notu, sırt gölgesi | 7.29:1 | metin (225,347) #7CB4A7 | zemin #181C21 | A1_knlik_1024_ara.png |
| knlik | 1024 | oyuncunun eli | 12.89:1 | metin (373,372) #E6DFCE | zemin #181C21 | A1_knlik_1024_ara.png |
| knlik | 1024 | yer tutucu | 6.93:1 | metin (740,607) #A9A595 | zemin #181C21 | A1_knlik_1024_ara.png |
| knlik | 1024 | düğme yazısı | 13.70:1 | metin (893,623) #11161B | zemin #E6DFCE | A1_knlik_1024_ara.png |
| knlik | 1024 | etiket | 6.79:1 | metin (458,139) #A9A595 | zemin #1A1E22 | A1_knlik_1024_ara.png |
| knlik | 1024 | ayraç (kapalı) | 5.79:1 | metin (745,61) #A9A595 | zemin #242B33 | A1_knlik_1024_ara.png |
| knlik | 1024 | masa düğmesi | 8.17:1 | metin (73,34) #A9A595 | zemin #050708 | A1_knlik_1024_ara.png |
| knlik | 1024 | sayfa numarası | 6.87:1 | metin (96,700) #A9A595 | zemin #181D22 | A1_knlik_1024_ara.png |

En düşük: 5.07:1 (ayraç (kapalı), gunduz 1440). Ölçülen satır: 165.

Not: 390'da tek sayfa var; "sırt tarafı (tek sayfa)" satırı son kenar notunun cilt tarafındaki ilk 60 pikselidir.

## 9. Kaynak notu
`artifacts/ai-dnd-experience/src/components/kitap/cizimler/KAYNAK.md` (kalem ucu, kurdele, seçim damgası; `kagit-tanesi-koyu.png` 61593 bayt, `kagit-tanesi-acik.png` 54679 bayt, ikisi 256×256).

## 10. Koşular (inceleme düzeltmelerinden sonra)
- `tsc --build` + `tsc -p tsconfig.json --noEmit` (ai-dnd-experience): 0 hata.
- `npm run test`: test:standard 569 test, 568 geçti, 0 kaldı, 1 atlandı (F03, eski; bu işle ilgisiz); test:c06 258/258.
- `npm run test:ui` (CHROMIUM_PATH = Chrome): 7/7.
- Yeni: `tests/kitap-a1.test.mjs` 34/34 (test:standard içinde); `tests/unw-theme.test.mjs` 11/11 (dokuz aile, 48 kural, 32 dosya).
- Üretim derlemesi (`vite build`): altı önyükleme adresi karma adlı dosyalara çevriliyor; galeri derlemeye girmiyor.
- Sabit komşu set (korumalı WSL, yuva 3, ilk sürümde; düzeltmeler motor koduna dokunmadı): test_journey_runner, test_journey_report, test_journey_schema, test_journeys: 162 test, exit 0 (`runs/20261114T193245-a1komsu`).

## 11. Ayrı göz incelemesi ve düzeltmeler (Kadir: 1-8 ve 9-12'nin hepsi)
1. El yazısı telefonda yedeğe düşüyordu: önyükleme ve Literata yedeği (yukarıda 7. bölüm).
2. Yazma alanı yazdıkça büyüyor (en çok ekranın %40'ı); telefonda Gönder 44 piksellik ↵ düğmesi, adı ekran okuyucuya "Gönder".
3. Başka ayraç açıkken sol sayfa hikâyenin son satırlarını ve yazma alanını gösteriyor (`A1_odak_gece_1440.png`: Karakter açık).
4. Telefonda hikâye tek akış: yer adı ve tarih başta, son satırlar ve yazma alanı sonda.
5. Geniş ekranda yazı kitapla büyüyor (1920'de gövde 22,84 px); metin sütunu 22em. Satır başına harf 1440'ta 42, 1920'de 42 (önce yaklaşık 85).
6. Kurdele kitabın altından sarkıyor, V ucu görünüyor.
7. Devre dışı işaretli onay kutusu dolgusuz, kesik çizgili, soluk.
8. Sayı kutusunda hata çift çizgi ve hakem yeşili ileti; devre dışı kesik çizgi.
9. "Kâğıt dokusu" etiketindeki parantezli açıklama kalktı.
10. Telefonda "yap / söyle / anlatıcıya sor" yazma çizgisinin başından başlıyor.
11. Karanlık seçili ayraç: kalınlık ölçüldü (400, öteki ayraçlarla aynı); değiştirilmedi.
12. Telefonda tema düğmesi 44×44 piksel, ekran kenarından 8 piksel içeride.
Kırmızı test: 1-9 için önce kırmızı test yazıldı. 9'un testi düzeltmeden sonra eklendi, ilk koşuda yeşildi. 10-12 görüntü ve ölçümle doğrulandı.

## 12. Gerçekçilik geçişi (Kadir onayından sonra; dönüş noktası `f22bc5ba`, yerel dal `task/ui-a1-onay1-20261114`)
Commit `67779b1a`. Eklenenler, hepsi `src/index.css` değişkeni ve efekt seviyesi Kapalı iken düz: cilt bezinde dokuma ve aşınmış köşeler; kitabın masaya değdiği gölge ve cildin iç kenar gölgesi; ince yaprak kenarları (on katman) ve yaprak bloğunun gölgesi; sayfanın sırta kıvrılmadan önceki ışık bandı ve daha derin sırt çizgisi; kâğıt tanesi kâğıda basılı gibi (çarpma karışımı); mürekkebin kâğıda hafif yayılması; ayraçlarda kâğıt tanesi; ana düğme basılınca 1 piksel iner (anında, hareket değil). Süzgeç yok. Önce/sonra: `A1_<tema>_1440_oncesonra.png`; önceki görüntüler `once/` klasöründe. Kontrast en düşük 5,01:1, kayma 0, 390'da yatay kaydırma yok.

## 13. Kurdele ve okuma lambası (Kadir, 14 Kasım 2026; commit `8c5ac10d`)
- Kurdele yeniden çizildi (`cizimler/kurdele.tsx`): saten dokuma kurdele, sırt boyunca hafif S kıvrımı, bir yerde yarım dönüş (incelir, ışık alır), sayfaya düşen yumuşak gölge, sırtın tepesinde çizgili kapitalbant, kitabın altından yana düşen V uç. Düz direk görünümü kalktı.
- Okuma lambası taslaktan alındı (`cizimler/okuma-lambasi.tsx`, `class="fener"`): pirinç kıskaç kitabın üst kenarında, kol sırtın üstünden ampule uzanır. Yalnız gece yanar (T7); gündüz yok. Karanlıkta yalnız G10 seçeneği açıksa (galeride anahtar; karar senin; `A1_karanlik_1440_lambali_G10.png`). Telefonda yok (G6).
- Yaydığı ışık: ampulün çevresinde sıcak hale (5 saniyede bir yavaşça nefes alır; "hareketi azalt" açıkken durur, ölçüldü: animasyon `none`), cilt ve masaya düşen sıcak ışık, sayfaların sırt tepesinde sıcak ışık lekesi ve köşelere doğru kararma. Değerler `src/index.css`'te (`--lamba-hale`, `--isik-cilt`, `--lamba-havuz`, `--isik-sol/sag`).
- Önce/sonra: `A1_<tema>_1440_oncesonra.png` (önce = onaylanan `f22bc5ba`).
- Ölçüm: kontrast en düşük 5,01:1; kayma 0; 390'da yatay kaydırma yok; dış adrese istek yok; üretim derlemesinde galeri ve lamba kodu yok, 6 önyükleme var.

## 14. İkinci ayrı göz (Opus ve Fable) ve düzeltmeler (Kadir: 15 maddenin hepsi; commit `9f670cf5`..`63ad3759`)
1. Telefonda kurdele: yalnız kısa düz uç sayfanın altından görünür.
2. 768-1179 piksel: lamba gizli (ayraçlara yer yok); ayraçlar içeri alındı. Ölçüm: 390, 800, 1024, 1180, 1366, 1440, 1920'de lamba, ayraç ve masa düğmeleri çakışmıyor; 360 ve 390'da ayraçlar tema düğmesine değmiyor (önce 12 ve 22 piksel biniyordu).
3. Lamba ışığı sayfaya düşüyor (sırt tepesinde daha güçlü sıcak leke), masaya daha az.
4. Kurdele: S kıvrımı büyüdü (genlik 7), yassı saten gibi kenarından ışık alıyor.
5. Kurdele ucu gövdeyle ek yeri olmadan birleşiyor, belirgin yana düşüyor.
6. Kapitalbant koyu iplik renginde; kırmızı yok.
7. Efekt seviyesi Kapalı: lamba ışığı ve eklenen bütün gölgeler de düzleşiyor.
8. Cilt dokuması düzensiz (iki aralık ve eğik iplik) ve üstünde kâğıt tanesi.
9. Onay kutusu ve anahtar satırının tamamı 44 piksellik dokunma alanı; sayı kutusu 44 piksel.
10. Lamba ve kurdele kitapla büyüyor (1920'de lamba 80 piksel).
11. Lamba ışığı sabit; nefes alma kalktı (eski test bu davranışı sabitliyordu, Kadir'in kararıyla eşit sıkılıkta "sabit ışık" testiyle değişti).
12. Kurdeledeki dokuma çizgileri hafifledi.
13. Hale başlığın altında, aşağı doğru.
14. G10: karanlıkta lamba açıkken sayfanın sırt tepesi de hafif aydınlanıyor.
15. Galeride elle seçilmiş görünümde masa düğmesi "Saate dön" oluyor.
Ek bulgu (kendi ölçümüm): 800-1024 piksel genişlikte kenar notu sütunu hikâye metnini dört kelimelik dar bir sütuna sıkıştırıyordu (onaylı hâlde de vardı). Bu genişliklerde kenar notu satırın altına alındı. Ayrıca hikâye satırları kaydırılan sayfada büzülmesin diye taslaktaki `flex: 0 0 auto` eklendi.
Ölçüm aracı notu: tam sayfa çekimi (sayfa dışını da çeken ayar) kaydırılan sayfa içini yanlış gösterebiliyor; bu yüzden kitap görüntüleri görünür alandan (`A1_<tema>_<genişlik>_kitap.png`), galeri seti tam sayfadan alındı.

## 15. Kadir'in ekran görüntüsünden sonra (commit `72a51bab`)
- Kurdele sayfanın altında kırılıyordu (gövde ve uç ayrı çizimdi). Artık tek parça ve ölçülen boyda çiziliyor (esnetme yok): sayfa bloğu ve cilt kenarından kıvrılıp yana sarkıyor, V uçla bitiyor.
- Lamba yeniden çizildi: vidalı kıskaç, pirinç gövde, spiral boyun, parlak kubbe başlık ve kıvrık kenar, içi yanan başlık, beyaz sıcak ampul. Ampulden aşağı genişleyen yumuşak ışık konisi eklendi (efekt kapalıyken yok).
- Ekran görüntüsündeki kesik "Y": kaydırılmış sayfanın en üst satırı artık kesilmek yerine soluyor (taslaktaki gibi).
- Senin ekran boyunda (1911×905) da ölçüldü: `A1_gece_1911_ara.png`.
- Not: ekran görüntüsünde sağ sayfadaki "Karakter" başlığının gri zemini büyük olasılıkla fareyle seçilmiş metin; kodda böyle bir zemin yok (doğrulamadım).

## 16. Üçüncü ayrı göz (Opus, Fable) ve düzeltmeler (Kadir: "Hepsini düzelt")
- Lamba: boyun alçaldı, lamba 96 piksel (geniş ekranda 108); 1911×905'te tepesi pencerenin içinde (üst 8 satırda pirinç pikseli 0). Kıskacın kumaşa basan çenesi var, boyun dış çizgisi kahverengi, spiral seyrek, başlık okura hafif dönük. Işık konisinin kenarı yumuşak (düz kesim yok).
- Kurdele: saten parlaklığı kurdelenin enine göre çiziliyor (12 şerit), burguda parlak kenar öbür yana geçiyor; uç 4 piksel uzun, yana yatıyor, V ucun iki çatalı da kenar ışığıyla görünür; kapitalbant ince bir şerit. Telefonda uç sayfanın altından çıkıp cilt kenarını aşıyor.
- 800 genişlikte yazma satırı tek sıra (Gönder simge); "Yeni iş" altın çerçevesiz; başlık yan notu `div` (konsol uyarısı kalktı); gece ayraç odağına masa renginde dış halka; 1180 altında lamba ışığı lekesi yok; sayı kutusu hatasında işaret var; galeri notu güncel.
- Koşular: kitap-a1 46/46; `test:standard` 581 (580 geçti, 1 eski atlama F03); `test:ui` 7/7; typecheck 0; build 0 (galeri pakette yok, 6 preload); yolculuk komşu seti 162/162 (`runs/20261114T221107-a1komsu5`).
- Kontrast: 12 görünüm, 153 ölçüm, en düşük 5,07:1 (gündüz).
- Görüntüler: `*_tur3.png` (14 dosya).

## 17. Kurdele ucu (Kadir ekran görüntüsü: yana savrulan uç ve yatay kesim sağ çatalı ayrı bir şerit gibi gösteriyordu)
- Uç artık düz iniyor (hafif eğim), V kesim simetrik ve uca dik; kenar ışığı iki kenarda çok hafif. Görüntü: `A1_kurdele_uc_duz.png` (1440 ve 1911).

## 18. Kurdele rengi (Kadir ekran görüntüsü: kenardan geçerken pembeleşiyordu)
- Kıvrım ve burgu geçişlerindeki neredeyse beyaz parlamalar kaldırıldı; kıvrım yalnız gölgeyle anlatılıyor. 1911 genişlikte kenar geçişinde renk (120, 54, 48) idi, şimdi (104, 35, 30): gövdeyle aynı ton. Görüntü: `A1_kurdele_renk_oncesonra.png` (solda önce, ortada sonra).

## 19. Kurdele ucu, en güçlü model (Fable; commit `cc1597e4`)
- Neden: kuyruğun yan kenarlarına çizilen açık kenar çizgisinin yarısı kurdelenin dışındaydı; siyah masada soluk pembe bir çizgi gibi görünüyor, kuyruğu başka renk gösteriyordu. Parlaklık çizgisi de açık pembeydi.
- Düzeltme: parlaklık, koyu dış çizgi ve kenar ışığı kurdele şekline kırpıldı; kenar ışığı yalnız V kesikte; çizgiler saten kırmızısı. Kuyruğun dış kenar pikseli `561e1b` iken `350c0b` oldu (dışarıda açık piksel yok).
- Testler 48/48, typecheck 0. Görüntü: `A1_kurdele_kuyruk_fable_1911.png`, `A1_kurdele_kuyruk_fable_1440.png` (solda önce, sağda sonra).

## 20. Ayrı göz incelemesi ve cila (ui-review → ui-polish; Kadir: "yap daha sonra çıkan sonuçlara")
Önce/sonra: `A1_cila_768_once.png` → `A1_cila_768_390.png` (768 gece ve 390 telefon). Ayraçlar üç temada: `A1_cila_ayraclar.png`. Ayar penceresi ve telefonda bildirim: `A1_cila_ayar_bildirim.png`. Gündüz 1911 ve karanlık 1024: `A1_cila_1911_1024.png`.

Ölçümler (başsız Chrome, gerçek sayfa):
- Yazma kutusu ve "Ne yapıyorsun?" (yer tutucu + 4 piksel): 360: 156/133 (Büyük 156/144); 390: 186/133; 768: 148/133 (Büyük 148/144; önce 96/140, kelime bölünüyordu); 900: 214; 1179: 354. Hepsinde tek satır.
- Sol hikâye sayfası son satırında açılıyor (kaydırma + görünen = toplam): 360, 390, 768 normal ve Büyük; 1024 ve üstünde taşma yok.
- Ayraçlar (kurdele sağı → ilk ayraç; son ayraç → sayfa kenarı): 768: 18/8; 900: 84/8; 959: 113/8; 960: 30/8; 1440: 180/48. Önce 768'de son ayraç sayfa kenarını 3 piksel aşıyordu.
- Açık ayraç: kapalılar sayfa üstünde biter (78), açık olan 2 piksel aşağı (80) ve 3 piksel yukarı (31) uzanır; telefonda kapalılar cilt kenarında (56).
- El yazısı: A ve C örnekleri önce Literata ile çiziliyordu (yazı tipi "loaded" olduğu hâlde); şimdi Charm ve Bad Script. Ayarlardan A seçilince hikâyedeki oyuncu satırları Charm.
- Bildirim: telefonda 673-730, yazma satırı 747'de başlıyor; 1440'ta 643-700, yazma satırı 713'te.
- Odak sırası (Tab): telefonda önce ayraçlar sonra saat düğmesi; masaüstünde önce saat düğmesi, sonra Ayarlar.
- Kontrast: 12 görünüm, 153 satır, en düşük 5,07 (gündüz 390); eşik 4,5.

Doğrulanmadı: 1214 pikselden uzun ekranlarda bildirimin yazma satırıyla ilişkisi (kitap orada büyümeyi bırakıyor; park).
