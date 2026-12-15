# D-249 düzeltmesi oynayışı (17 Kasım 2026, ~02:20-03:00)

Sürüm: PR #121, `e9cc7c21` (oynayış klasörü AI-DND-oynayis). Karakter: Dorin Karaağaç, 35 tur.
Kaynak: Kadir oynadı (kendi sözü: "ben oynadım raporu asistana yazdırdım"); kapsamlı rapor aşağıda "Kadir'in tam raporu" bölümüne eklenecek.

## Düzeltmenin hedefleri

| Hedef | Sonuç |
|---|---|
| X1/X2 söylenti korunur, ikinci kişi bilir | Geçti (tapınak). Pazar örneğinde cevap saptı (S1). |
| F1/F2 çıplak "bilmiyorum" yok | Geçti. Bazı NPC'ler "benim işim değil" diye kapatıyor. |
| F3/E11 ilk giriş ≤6, dönüş ≤4 | Geçti (6 giriş 4-6, 3 dönüş 4). |
| İş haberi dönüşte | Görünmedi; günlükte var. |
| F4 dükkân satırı çiftlenmez | Geçti. |
| E9 rol ile hitap | Çavuş cevap verdi ama sahne ayrıntısını bilmiyor (S3). |
| Ad + soru | Geçti (3 NPC). |
| E5/E6/E7 yol sonu, "Dışarı" yok | Geçti. |
| Gidiş ≠ takip | Geçti (7 komut). |
| Geri Al, kaydet/yükle | Geçti (iç yer kaydı doğrulanmadı). |

## Yeni ya da kalan sorunlar

- S1 (02:31): Cümlede başka NPC adı (Çarnuva) geçince cevap o kişinin yerini ve iş haberini veriyor ("Teslim edene 15 bakır."); soru cevaplanmıyor. Adı çıkarınca doğru cevap geldi. Ad geçen cümleyi yakalayan motor yolu (BM).
- S2 (02:49, geri alınan tur): Aynı NPC'ye aynı yer sorulunca daha önce anlattığı söylentiyi bilmiyor gibi ("ben bilmem"). Açıkça hatırlatınca anlattı.
- S3 (02:51): Sahnedeki ayrıntı (çizelgede karalanmış isim) NPC'nin bilgisinde yok: "Hangi çizelge?", "Hangi isim?".
- S4 (02:29, 02:55): Günlük duyulan söylentiyi farklı kaydediyor (gerginlik yerine öğün dağıtımı; çizikler yerine buluşma notu).
- S5 (02:57): Akşam 17:10'da rahip iki kez "sabah duam" diyor (saat NPC konuşmasına geçmiyor ya da model yok sayıyor).
- S6 (02:56): "Şehirden uzaklaşarak yol boyunca yürümeye devam ediyorum." ilerlemedi, kervancının hazır satırı çıktı; "Yol boyunca ilerliyorum." ilerledi (BM).
- Tekrar eden hazır satırlar: "Dorin. Tamam." (iki NPC), "Nivrek burada; tezgâhı açık." (iki kez), kâhyanın aynı hareketi, çavuşun hep nöbet çizelgesiyle konuşmayı kapatması.
- İstenmeyen teklif: S1'deki "Teslim edene 15 bakır." (para değişmedi).

Kapsam dışı sayılanlar: D-307 (ikinci kasaba), D-308 (ulak), D-326 (rol + kişi sorusu), A2 ekranları.

## Kadir'in tam raporu: öncelikli bulgular (B1-B7)

Eşleme: B1=S1, B2=S2, B3=S4, B4=S3, B5=yeni, B6=S5, B7=S6.

- **B1 (T9, 02:31):** Nivrek'e gerginlik soruldu, kaynak olarak Çarnuva adı geçti. Cevap Çarnuva'nın yeri + "Çarnuva, Bravika Konağı içinde vardiya öğünleri bekliyor. Teslim edene 15 bakır." T10'da ad çıkarılınca doğru cevap (yer kapma, güneşe göre tezgâh). Görev/para oluşmadı (görev 0, kese 61 altın).
- **B2 (T14A, 02:49, geri alındı):** Çarnuva genel soruda "satıcılar arasında ne döndüğünü ben bilmem" dedi; T14B açık hatırlatmada anlattı. Tapınak zincirinde olmadı.
- **B3 (02:29, 02:55):** Günlük izi duyulan söylentiyle uyuşmuyor. Erzakçı: konuşma "gerginlik", günlük "vardiya öğünleri gönderilecek". Tapınak: konuşma "kilitte taze çizikler", günlük "buluşma değişikliği notu gönderilecek". Günlükte üç kez "Söylediklerin konuşmada duyuldu." genel satırı. T8'de Nivrek de genel yer sorusuna öğün haberi verdi.
- **B4 (T16-T19):** Varışta çavuş çizelgeye yazıyor ve bir isim karalanmış; çavuş "Hangi çizelgeden bahsediyorsun?", sonra "Hangi isim? ... kimsenin adını karalamadım."
- **B5 (T13, T34, T35):** Dönüşler 4 cümle ve yer adı var ama onarım işi haberi yok; iz günlükte duruyor. Kâhya iş sorulunca yardım aradığını söylemiyor, tersliyor ("seni alakadar etmez").
- **B6 (T30-T31):** Saat 17:10, varış "akşamın alacakaranlığı"; rahip iki kez "sabah duam".
- **B7 (T26-T27):** "Şehirden uzaklaşarak yol boyunca yürümeye devam ediyorum." → kervancı uyarısı ("Buradan öte günlerce yol var; kervansız yürüyen pek dönmez."), konum/saat değişmedi. "Yol boyunca ilerliyorum." → İlgrum Koruluğu, 1 saat.

## Tekrar eden cümleler (Kadir'in tablosu, özet)

| Tur | İfade | Not |
|---|---|---|
| T2 | "Dorin... Pekâlâ. Bakalım." | tanışma onayı |
| T7, T18 | "Dorin. Tamam." | Nivrek ve Kemdila'da birebir |
| T11, T12 | "Nivrek burada; tezgâhı açık." | iki yanıt birebir |
| T4, T15 | "Çarnuva ellerini önünde bağlayıp avlunun girişine doğru kısa bir adım atar." | birebir anlatıcı cümlesi |
| T1, T16 | "Daha içeri açılan ağır bir kapı var; önünden kimse habersiz geçmiyor." | konak ve karakolda birebir |
| T6, T13, T21, T32, T34 | "Dışarı, Neverwinter sokaklarına çıkıyorsun." | beş kez |
| T13 | "Yeniden Bravika Konağı içindesin; her şey bıraktığın gibi." / "Çarnuva burada." | mekanik dönüş |
| T17, T19, T20, T33 | "benim işim değil", nöbet çizelgesi bahanesi | savuşturma kalıbı |
| T3, T35 | "İçeride kimin çalışıp çalışmadığı ... seni ilgilendirmez/alakadar etmez" | sorulmadan tekrar |
| T30, T31 | "sabah duam" | akşam saatiyle uyumsuz |

## Sayımlar ve kanıt

- İlk varış: T1 5, T6 5, T16 6, T21 6, T27 4, T29 6. Dönüş: T13 4, T32 4, T34 4.
- Geri Al: T14A'da ilk duyulan Kespur Tapınağı izi geri almayla kalktı, onarım izi kaldı (iç yer nesnesi doğrulanmadı).
- Kaydet/yükle (T25): konum, tur, saat 15:10, konuşmalar ve tapınak izi aynı; T29 tapınağa varıldı.
- Hata satırı yok; çift yer yok (7 yer).
- Kadir'in öncelik sırası: (1) başka NPC adı içeren soru yönlendirmesi ve genel yer sorusunun doğru söylentiyi döndürmesi; (2) günlükte duyulan bilginin doğru özeti; (3) sahne/zaman tutarlılığı ve tekrar eden ret kalıpları.

Birebir tur kaydı (35 tur, saatli) bu oturumun dökümünde; yukarıdaki alıntılar ondan.

## B8 (Kadir, 2026-11-17): menüdeki yılan logosu dönmüyor

Kadir: logo otomatik dönmeli, dönmüyor. Kök: `artifacts/ai-dnd-experience/src/components/ouroboros-logo.tsx` videoyu bilerek yalnız yükleme sürerken oynatıyor (Plan D1, "yalnız gerçek bekleme"); test `tests/menu-logo-music.test.mjs` bunu sabitliyor ("the logo plays only while something is loading"). Video dosyaları yerinde (public/logo/*.mp4). Düzeltme: azaltılmış hareket ve efekt kapalı dışında video sürekli döngüde oynar; test yeniden yazımı onay listesine (sahibin kararı, gevşetme değil davranış değişimi).
