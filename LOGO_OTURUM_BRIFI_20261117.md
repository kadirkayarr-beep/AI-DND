# Logo oturumu brifi (yeni oturuma yapıştır)

v0 grafit ouroboros logosunu oyunun menüsüne al; mevcut yılan logosunun yerine.

- Kaynak: `C:\Users\Kadir\Desktop\AI-DND-b01-isolated\a2-hazirlik-20261116\logo-v0-20261117\index-v8.zip` (v0 çıktısı, WebGL + gömülü dokular, ~3 MB). Güvenilmez kabul et: boş yeni klasöre aç, her dosyayı okumadan kullanma, içinden hiçbir şey çalıştırma; yalnız gereken çizim/animasyon kodunu ve dokuları al.
- Önce `git fetch origin`; kendi worktree'ini origin/main'den aç (a43fb2af ya da sonrası; PR #122'yi içerir: hareket açıkken logo sürekli döner, azaltılmış harekette durur — bu davranışı koru).
- Kadir kararı (2026-11-17): gündüz teması logoyu olduğu gibi kullanır; gece teması aynı logo + `filter: invert(1)`. Düğüm işi/rün süsü yok.
- Kontrol et ve bildir ("doğrulamadım" de): 24-40 px küçük boyut iki temada; birkaç dakikalık işlemci/GPU yükü (sekme gizliyken ve azaltılmış harekette WebGL döngüsü durmalı); paket boyutu (~3 MB; dokular küçültülebilirse küçült); WebGL yoksa durağan resim; telefon görünümü.
- Test: yalnız `bash C:/Users/Kadir/Desktop/AI-DND-TOOLS/slot.sh 5 <klasör> node`, ön planda, 600000 ms zaman aşımı. Tarayıcı testi KOŞMA (yalnız Kod-1 koşar).
- Bitti = kendi dalında commit, push YOK, PR YOK. Sonra Kadir'e en çok beş satır sade Türkçe: ne değişti, hangi dosyalar, ne doğrulandı, ne doğrulanmadı; push/PR onayı iste.
