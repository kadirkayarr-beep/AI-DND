# Unwritten arayüz tasarım belgesi (taslak, Kadir onayı bekliyor)

Önceki plan: `UI_TASARIM_PLANI_20261111.md`. Prototipler: V1, V2, V3, V3b, V4 (hepsi atılabilir). Bu belge onaylanmadan ürün koduna dokunulmaz.

## 1. Onaylanan yön
- Fikir: yazılmamış sayfa. Hikâye taze mürekkep gibi belirir, satır sonunda kalem ucu bekler.
- Kapsam: oyunun tamamı, masaüstü ve telefon, tek tasarım sistemi.
- Beğenilenler: elle yazılmış yetenekler, çatlayan mühür (can), mum (büyü yuvası), mekân atmosferi, hikâye sözcüklerinde bilgi kutuları, 3B d20, hikâye anlatımı, notlar paneli (kapanabilir), beş vakit atmosferi.
- Reddedilenler: yetenek şerit çubukları, mürekkep şişesi (varsayılan değil, ayardan seçilebilir), düz yarı saydam büyü katmanları, çizim şimşek/kar tanesi gibi klip-art.

## 2. Katmanlar
1. **Okuma teması** (oyuncu seçer): gece, gündüz, sistem. Yazı kontrastı her zaman 4,5:1 ve üstü.
2. **Sahne atmosferi** (dünyadan gelir): vakit, mekân türü, durum. Yalnızca sayfayı boyar (kâğıt tonu, ışık, sis, vinyet, parçacık). **Hikâye metnini asla değiştirmez**; V4'teki metin değişimi prototip yapaylığıdır.
3. **Efektler** (olaydan gelir): hasar türü, iyileşme kaynağı. Sayfaya işler, üstüne yapışmaz. Her efekt merkezi bir kayıttan geçer, süre sonunda ve yedek zamanlayıcıyla silinir, `__effectLeftovers()` testi gerçek zamanda yapılır.

## 3. Motor sözleşmesi (arayüz yalnızca motor verisini okur)
| Bilgi | Durum |
|---|---|
| Saat ve dakika | Var (`public_time`: hour, minute) |
| Vakit | Motor 4 değer verir: şafak 5-7, gündüz 7-17, akşam 17-20, gece. Arayüz saatten beşe böler: gündüz = sabah 7-12 + öğleden sonra 12-17. Motor değişikliği gerekmez |
| Mekân türü (dış/iç, orman/han/zindan/liman) | Doğrulanacak |
| Kalabalık, ateş durumu | Yok ya da doğrulanacak; yoksa yeni sahne etiketi (motor işi) |
| Hasar türü | Doğrulanacak |
| İyileşme kaynağı (iksir, büyü, dinlenme, sınıf yeteneği) | Doğrulanacak |
| Görünüş kaydı (portre) | Yaratımda oyuncu seçer, motor saklar (karar A) |
| Ölüm kurtarma durumu, defter girdileri | Doğrulanacak |
| Pazar ekranı | Motorda ticaret ve makbuz var, tam pazar ekranı desteği yok; dürüstçe işaretli |

Atmosfer tek bir veri tablosudur (mekân türü × vakit → ön ayar); yeni yer eklemek kod gerektirmez.

## 4. Ayarlar (yalnızca görünüm, oyun kaydına girmez)
Zar seti (kemik, obsidyen, altın kakmalı), can göstergesi (mühür veya mürekkep), büyü yuvası (mum veya mürekkep haznesi), tema, efekt seviyesi (kapalı, az, tam), ses (varsayılan kapalı), yazı boyutu, disleksi dostu yazı tipi, yüksek kontrast, mürekkep belirme hızı. Şimdilik tarayıcıda saklanır, hesap sonra.

## 5. Ekranlar
Kitaplık (kampanya başına kitap), yaratım (görünüş), oynama, savaş, karakter sayfası, çanta, pazar, büyü hazırlama (4C), dinlenme, görev günlüğü, defter, harita, ayarlar, kaydet/yükle/geri al, ölüm, okuyucu "hikâyeni oku".

## 6. Kalite kuralları
Kontrast 4,5:1 (soluk yazı dahil; V4'te tek parçacık altında 2,88:1 açığı çözülecek), en çok 14 hareketli öğe, hareketi azalt ve "kapalı" iken yalnızca renk tonu, GPU Gemma ile paylaşıldığı için ağır iş yok, yeni yer eklemek kod gerektirmez, her ekranda erişilebilirlik ve performans denetimi.

## 7. Süreç ve sıra
1. Bu belge onaylanır. 2. Tasarım sistemi (jeton, bileşen). 3. `game-browser.tsx` bölünür, ekranlar sırayla taşınır: önce 1+2+5 (kitaplık, defter, ölüm/seviye), sonra harita ve savaş. 4C/4D ile sırası ayrıca konuşulur. Ürün koduna geçmeden önce açık motor bilgileri doğrulanır.

## 8. Açık sorular
- Beş vakit sınırları (7/12/17/20 ve 5) uygun mu?
- 4C ile ara mı verilir yoksa UI önce mi?
- Ses ve portre isteğe bağlı, sonraya.
