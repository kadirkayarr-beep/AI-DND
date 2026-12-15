# Devir notu: CI ve hikâye takibi oturumu (2026-11-14)

Worktree: `C:\Users\Kadir\Desktop\AI - DND\.claude\worktrees\arayuz-kurali-20261113`, dal `task/d091-olcum-bekleme-20261114`, temiz.

**Durum.** main `a8946ea0` (PR #44 yazı tipleri girdi), son koşu 43598111533 yeşil. Bu oturumdan main'e girenler: PR #40, PR #43 (`64e20dad`: D-082 düzeltmesi, D-087 beklemesi, CLAUDE.md dar merge istisnası), PR #45 (`6331b7d6`: D-091 ölçüm beklemesi, CLAUDE.md "Kısa yazım ve az okuma").

**Son kararlar (Kadir).**
- D-086 sayacı kapandı. İzleme D-082'de: düzeltmeyle sonraki 10 CI koşusunda tarayıcı testi düşerse satır kanıt paketinden okunur ve Kadir'e yazılır.
- Kırmızı denemeyi yeniden koşmadan önce kanıt paketi indirilir (paket yalnız son deneme için duruyor).
- KRİT-02 donuk; B5.3'e gelince "KRİT-02'yi açalım mı" diye sorulur (yön: tutarı motor belirler). Planda üç yere yazıldı.
- K25, K26, K27 plan belgesinde yazılı (bölüm 12). Plan depoda değil: `AI-DND-b01-isolated\YENIDEN_TASARIM_PLANI_20261113.md`, tek kopya.
- Raporlar en çok 25 satır.

**Açık iş ve bilinen kırıklar (borç defteri).**
- D-082 açık: Kadir'in oynayışı bekleniyor (telefonda cevap gelirken yukarı kaydır: alta atıyor mu, yeni cevap görünüyor mu).
- D-091 açık: açılışta içeriği neyin uzattığı bilinmiyor (0,4 saniyeye kadar son anlatı görünmüyor).
- D-087 açık: tarayıcı açılış zaman aşımı; 30 saniyelik beklemenin çare olduğu doğrulanmadı.
- D-088, D-089, D-090 park. Satır 291 (360x800, alta 4 piksel) bitti mi bilinmiyor.
- Onay listesinde bekleyen "gevşetme olabilir" maddeleri: PR #43 ve PR #45 açıklamalarında.

**Push edilmemiş.** `task/d087-tarayici-acilis-20261114` dalında `02ae85f6` yerelde; içeriği `e67898b9` olarak main'e girdi, kayıp yok. Yerel not: `.local/d086-izleme.md` (depoya girmez).

**Sıradaki adım.** Kadir'in oynayışı (D-082). CI'da tarayıcı testi düşerse: paketi indir, satırı ve genişliği yaz, dur. O20 hâlâ açık: `task/ui-butunlestirme-20261113` main'i yeniden almalı.
