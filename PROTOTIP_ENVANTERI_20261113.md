# Prototipte onaylanan her şey ve gerçek arayüzdeki durumu (2026-11-13)

Kaynaklar: `UI_PROTOTIP_V2/V3/V3B/V4_20261111/NOTLAR.md`, `UI_TASARIM_BELGESI_20261111.md`, `UI_TEMEL_PLAN_20261111.md`, `UI_DILIM1_PLAN_20261111.md`, `YOL_HARITASI_20261112.md`, `KESME_SONRASI_TASARIM_20261112.md`. Gerçek arayüz: `C:\Users\Kadir\Desktop\AI-DND-ui-a\artifacts\ai-dnd-experience\src` taranarak kontrol edildi.

**Planlama hatası (dürüst):** `UI_TEMEL_PLAN` (satır 21) 3B zarı, yeni ekranları, motor eklemelerini (sahne etiketi, iyileşme kaynağı, hasar türü), sesi ve portreyi "temel biter bitmez" diye sıraya koymuştu. Sonraki plan (`YOL_HARITASI_20261112`, `UI_KURULUM_AKISI`) kurulum akışına ve eksik ekranlara odaklandı; prototip öğeleri bu planlardan **hiç geçmedi**. "Atmosfer" yalnız adı geçen bir havuz maddesi kaldı. Kadir'in onayladığı iş sahipsiz kaldı.

Durum sütunu: VAR = kodda ve oyunda; KODDA = kod var, oyunda görünürlüğü doğrulanmadı; YOK = hiç yok.

## 1. Çekirdek tasarım dili
| # | Onaylanan öğe | Durum | Motor verisi gerekir mi |
|---|---|---|---|
| 1 | Yazılmamış sayfa fikri, hikâye taze mürekkep gibi belirir, satır sonunda kalem ucu | VAR (`ink-text.tsx`, belirme hızı ayarı, kalem damlası) | Hayır |
| 2 | Okuma teması gece/gündüz/sistem, kontrast ≥ 4,5:1 | VAR | Hayır |
| 3 | Efekt seviyesi Kapalı/Az/Tam, hareketi azalt | VAR | Hayır |
| 4 | Kâğıt dokusu, cilt oluğu, sayfa kenarı yığını | YOK | Hayır |
| 5 | Mum ışığı havuzu (kalem ucunu izler) | YOK | Hayır |
| 6 | Sayfa çevirme ("yeni sahne" geçişi) | YOK | Hayır |
| 7 | Düğme basılınca 2 px iner, kalem ucu nefes alır | YOK | Hayır |

## 2. Göstergeler
| # | Onaylanan öğe | Durum | Not |
|---|---|---|---|
| 8 | **Can = çatlayan balmumu mühür** (4 çatlak %80/55/30/12, %30 altı kırmızı, 0'da ikiye ayrılır) | YOK (can düz kalp + "49/49") | Sayı her zaman yazılı kalmalı |
| 9 | **Can = mürekkep şişesi** (sıvı düzeyi, hasar katmanı, vuruşta çalkalanır, damlar) | YOK | **Kadir'in 2026-11-13 kararı: kalsın, ayardan seçilebilir, mümkünse daha güzel.** Şişe yalnız can durumunu gösterir; portre ayrı ekran öğesidir. |
| 10 | **Büyü yuvası = mum** (söner, kısalır, dinlenmede tek tek yanar) | YOK (düz sayı) | Alternatif: mürekkep haznesi (ayardan) |
| 11 | El yazısı yetenek sayıları + ince mürekkep altçizgisi (şerit çubuk reddedildi) | YOK (altın kutu) | |
| 12 | Mühür onarımı: kintsugi altın çizgi, kırık mührün dikiş izi | YOK | İyileşme kaynağı gerekir |
| 13 | Can sayısı yukarı/aşağı sayar | YOK | |
| 14 | Ayarda can göstergesi seçimi (mühür/şişe), yuva seçimi (mum/hazne), zar seti (kemik/obsidyen/altın kakmalı) | KODDA: `diceSet` değeri `appearance-settings.ts` içinde var ama **Görünüm ekranında seçici yok** | |

## 3. Zar
| # | Onaylanan öğe | Durum |
|---|---|---|
| 15 | Gerçek 3B d20 (three.js), kemik/obsidyen/altın kakmalı, temas gölgesi | YOK (`combat-panel` yalnız "d20" yazar) |
| 16 | Sert kural: sayı yalnız motor sonucundan; animasyon sonucu gösterir, karar vermez; üstteki yüz doğrulama (`__dieLast`) | YOK |
| 17 | GPU bütçesi: yalnız atış sırasında çizim, `low-power`; WebGL yoksa SVG yedek zar | YOK |
| 18 | Zar atış süresi seviyeye göre (Kapalı anında, Az 0,9 sn, Tam 1,7 sn) | YOK |

## 4. Büyü ve şifa efektleri (hasar türü ve iyileşme kaynağı motordan)
| # | Onaylanan öğe | Durum | Motor verisi |
|---|---|---|---|
| 19 | Ateş (yanık izi, kor, harf kömürleşmesi, kıvılcım) | YOK | Hasar türü: "doğrulanacak" |
| 20 | Soğuk (pencere camında kırağı, harf solar, "tink") | YOK | Hasar türü |
| 21 | Yıldırım (90 ms pozlama, Lichtenberg yanığı, harf titremesi) | YOK | Hasar türü |
| 22 | Nekrotik (mürekkep kanaması, harf çürür ve döner) | YOK | Hasar türü |
| 23 | Işınsal (yukarıdan ışık, yaldız parıltı) | YOK | Hasar türü |
| 24 | Vuruş: 60 ms hit-stop, ≤3 px sarsıntı, hasar sayısı mürekkep lekesi olarak yükselir | YOK | Hasar miktarı (var) |
| 25 | Şifa: iksir, şifa büyüsü, dinlenme (mumlar tek tek yanar), sınıf yeteneği | YOK | **Motorda şifa kaynağı alanı yok, eklenmeli** |
| 26 | Efekt kaydı (merkezi, yedek zamanlayıcı, `__effectLeftovers()` = 0, sekme gizlenince temizlik) | KODDA (`effect-registry.ts`; "henüz hiçbir sayfa efekti yok") | |

## 5. Sahne atmosferi
| # | Onaylanan öğe | Durum | Motor verisi |
|---|---|---|---|
| 27 | Beş vakit (şafak/sabah/ikindi/akşam/gece) × mekân (orman, yol, han, zindan, liman, mağara) tek JSON tablosu | KODDA (`scene-atmosphere.ts` + `scene-atmosphere-layer.tsx`, `environment-atmosphere.tsx` oyuna bağlı); **görünür çalışıp çalışmadığı doğrulanmadı**, senin ekranında fark edilmiyor | `time_of_day` var; `place_kind`, mekân kimliği "doğrulanacak" |
| 28 | Kalabalık 0–3 (NPC sayısından), ateş yanıyor/sönüyor, pencere ışığı | Motor alanı YOK (`UI_MOTOR_SOZLESMESI`: yok ya da doğrulanacak) | `crowd`, `fire`, `has_window` |
| 29 | Hava (yağmur, kar, sis, fırtına) | KODDA (`scene-atmosphere.ts` `world.weather` okur, `WEATHER_TABLE` kaplamaları var; düzeltme 2026-11-13: önceki "YOK" yanlıştı). Motor `world.weather` değerini gerçekten dolduruyor mu, doğrulanmadı | `weather` |
| 30 | Mekâna göre örnek satırlar (25) | YOK | Atmosfer metni değiştirmez; yalnız sayfa boyanır |
| 31 | Atmosfer ≤ 14 hareketli öğe, kapalı = sabit ton | Kural | |

## 6. Hikâye içi öğeler
| # | Onaylanan öğe | Durum |
|---|---|---|
| 32 | Mürekkep altçizgili bilgi kutuları: eşya (dalgalı), kişi (noktalı), yer (kesikli); hover/odak, Escape | YOK |
| 33 | "Defterine ekle" ve Notlar paneli (kapanabilir, başlık + sayı) | YOK (Günlük sekmesi var, bu değil) |

## 7. Ekranlar (`UI_TASARIM_BELGESI` §5)
Kitaplık, yaratım (görünüş), oynama, savaş, karakter sayfası, çanta, pazar, büyü hazırlama, dinlenme, görev günlüğü, defter, harita, ayarlar, kaydet/yükle/geri al, ölüm, okuyucu "hikâyeni oku". Hepsi **kesme çizgisinin altında ve zamanlanmamış** (L'nin beş paneli, J pazar, vb.). Kurulum ekranları yeniden tasarım konusu (bkz. `OYNAYIS_NOTLARI_20261113.md`).

## 8. Sonuç ve öneri
- Çalışan: temel ayarlar, tema, mürekkep belirme, atmosfer kodu (doğrulanacak), efekt kaydı altyapısı.
- Oyunda hiç görünmeyen: zar, mühür, şişe, mum, el yazısı sayılar, bilgi kutuları, notlar, tüm büyü/şifa/vuruş efektleri, sayfa dokusu ve geçişler.
- Motor işi gerekenler: hasar türü, şifa kaynağı, kalabalık, ateş, pencere, hava, mekân türü ve kimliği. "Motor hakem, model yazar" ilkesiyle uyumlu: değerler motordan gelir, model hiçbirini sürmez.
- Öneri: bu liste yeni oturumun tasarım işine **resmi girdi** olsun ve `YOL_HARITASI`/kesme sonrası plana yeni bir faz olarak yazılsın ("Atmosfer ve efektler"). Sıra: (1) tema kontrol seti = göstergeler + zar (satır 8–18), (2) hikâye içi öğeler (32–33), (3) efektler ve motor alanları (19–26), (4) atmosfer doğrulama ve genişletme (27–31).
