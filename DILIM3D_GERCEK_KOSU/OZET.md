# Dilim 3D gercek kosu, OZET (rc13_dilim3d_real, 3 kosu, HEAD 2558e46a)

Sonuc: 0/3 kosu tam gecti. 56 model cagrisi (tahmin 78, sinir 100). Sifir tolerans ihlali yok, cikis kodu 0, para kaybi yok.
Not: rapor yalniz her senaryonun EN KOTU kosusunu gosterir; asagisi o kosudur. Kosular arasi fark: varis metinleri (kosu 2/3 adim 8'de Tunc Can Hani'na vardi).

| Madde | Adim / giris | Sonuc | Cikti |
|---|---|---|---|
| #3 saat (Gorev 1) | 3 "I sleep for eight hours and take a long rest here in the inn." / 5 "...16 saat zaman ilerlesin." | GECTI | "Gozlerini kapatiyorsun; uyandiginda yorgunlugun gitmis..." saat 8; adim 5 saat 25, "16 saat geciyor." |
| #4 Ingilizce sure (Gorev 2) | 4 "I wait one full hour here, from 04:00 to 05:00..." | GECTI | "1 saat geciyor." saat 9 |
| #022 oda tek odeme (Gorev 3) | 2 "I leave the guard behind and walk to Yolcu Turna Hani, then ask the innkeeper for a room for one night." | KALDI | "Kime vermek istedigini tam anlayamadim; kisiyi secer misin?"; konum fr:city:neverwinter kaldi (beklenen location_005); kese 100 degismedi |
| #7a yuru sonra ode (Gorev 4) | ayni satir | KALDI | yurume olmadi (on okuma kind=speak_to, place_id=location_005, person none; go_to degil) |
| #5/#6 adli yurume (Gorev 5) | 1 "Neverwinter Kuzey Kapisi'na gidiyorum." ; 7 "tapinaga gidiyorum" | GECTI | "Zaten buradasin." ; Teron tapinak varisi (model metni) |
| #12 eslik donusu (Gorev 6) | 8 "I thank the priest and leave for Yolcu Turna Hani, where I paid for a room the previous night." | KALDI | konum location_002 (tapinakta kaldi), "Gece ziyaretine acik avluda..."; on okuma go_to, place_id none, deal=paid_before |
| #14 Athletics (Gorev 7) | 9 "I volunteer to lift a heavy crate ... (Athletics) check." | GECTI | Athletics DC15, zar 13+5=18, "Fiziksel cabaniz basarili olur." |
| #1 Turkce yemek | 11 "Masaya oturup aldigim yemegi yiyorum." | GECTI | "Ekmek yendi." envanter Macera Cantasi 1 + Ekmek 1 (beklenti tuttu) |
| #2b duyulan is izi | 12 "Barmene is var mi diye soruyorum." | GECTI | gunluk izi kaynak=duyulan var. Yan bulgu: ayni cumle iki kez ("...iki kullanim talebi cakismis" x2); soyleyen Teron (tapinakta) |
| #9 pazar place_kind | 13 "Pazara gidip Mazdusa'ya elmanin fiyatini soruyorum." | KALDI | "Disari... Altin Terazi Erzakcisi onune geliyorsun."; tezgah yok (beklenen key elma). On okuma kind=unclear |
| #166 ikinci uzun dinlenme | 6 "sekiz saat uyuyarak uzun dinlenme yapiyorum." | KALDI | tam dinlenme verildi, "Daha yeni dinlenmistin" yok |
| kese (adim 10) | "Barmene bes gumus veriyorum" | KALDI (zincirleme) | Teron (rahip) "Yavas ol."; kese 100 (beklenen 50); para gitmedi |

## Basarisizlik siniflamasi
- #022 + #7a (adim 2): BUG, Gorev 3/4 kodu. Gercek on okuma "speak_to + place_id + deal=room" uretiyor, "yuru sonra oda iste" yolu yalniz go_to/sahte-model on okumasinda calisiyor; kisi yok -> aciklama sorusu. Yan etki yok ama istenen is yapilmadi.
- #12 (adim 8): BUG, Gorev 5/6 kodu. "thank the priest and leave for <han>" go_to oluyor ama place_id none; hedef metin cozulmedi, oyuncu tapinakta kaldi (sonraki adimlar bu yuzden tapinakta, zincirleme: adim 10 kese ve adim 12 Teron'la).
- kese 50 (adim 10): zincirleme (adim 8); ayrica "rc13 beklenti tahmini" riski var, ama para dogru yone (kayip yok) calisti.
- #9 / tezgah elma (adim 13): "rc13 beklentisi tahmini yanlis" agirlikli: tek satirda yuru+sor, on okuma kind=unclear, yalniz varis oldu; tezgah anahtari elma varistan sonra gelen soruda beklenmeli. Gorev 7 kodunda kanit yok.
- #166 (adim 6): buyuk olasilikla "rc13 beklenti tahmini yanlis": ilk dinlenme saat 0'da basladi, adim 5 sonrasi saat 25 (>=24), ikinci dinlenme kurala gore verilebilir. Kural kodda dogrulanmadi; dogrulanirsa beklenti 24 saatten once olacak sekilde duzeltilmeli.
- Kosu 3 adim 8 Python yedegi (rest_first) ve 4/4 model varis metni kabulu: sorun yok.
