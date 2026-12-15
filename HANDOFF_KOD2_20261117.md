# KOD 2 devir notu — 17 Kasım 2026 (~03:25)

Bağlam %89 doldu; bu not yeni oturum için.

## Bitenler
- PR #120 (güvenlik borç satırları D-311..D-320) merge, main b8642550, CI yeşil.
- PR #121 (D-249/D-250 oynayış düzeltmesi) merge, main e94d81a3 — Kadir oynadı (35 tur) ve "Evet, merge et" dedi. 5 test yeniden yazımını onayladı. **Main CI sonucu bu notta doğrulanmadı**: `gh run list --repo kadirkayarr-beep/AI-DND --branch main --limit 3` ile bak; kırmızıysa kanıtı indir, sonra bildir.
- Güvenlik araştırması: guvenlik-20261117/ (1-3 inceleyici, 4-dogrulama.md). Kritik/yüksek yok. D-320: para/kayıt/Geri Al uç noktaları Opus ile ayrıca incelenmeli.
- Codex rapor doğrulaması: CODEX_RAPOR_DOGRULAMA_20261117.md (BM başlangıç listesi).
- A2.2 taslak A bitti: commit 41fe17ea, dal task/a22-taslak-a-20261116, görüntüler a2-hazirlik-20261116/taslak-a/. Taslak B (v0) Kadir'den bekleniyor.

## Çalışan
- BM ("önce model", K37) tasarım + plan ajanı (Opus, arka planda). Worktree ..\AI-DND-k2-bm, dal task/bm-once-model-20261117. Çıktılar: ai-dnd/docs/superpowers/specs/2026-11-17-bm-once-model-design.md, plans/2026-11-17-bm-once-model.md, Kadir özeti BM_TASARIM_OZETI_20261117.md. Kod yok; Kadir tasarımı onaylamadan uygulama başlamaz.

## Sırada
1. Main CI kontrolü (yukarıda).
2. BM özetini Kadir'e sun; kararlarını al; onaydan sonra planı uygula (hız kuralları: kayda dokunmayan görevde ayrı inceleme yok, en çok 1 düzeltme turu, paralel worktree, tam paket + Opus bütün dal incelemesi paralel; para/kayıt/Geri Al görevi Opus incelemesi).
3. Oynayış bulguları: OYNAYIS_NOTLARI_20261117.md (B1-B7). BM kapsamına alınması istendi.
4. Sonra: BS (plan hazır: AI-DND-k2-bs-savas-verisi, c756247e, push yok), BA, A2.2 A/B karşılaştırması.

## Açık işler / dikkat
- Oynayış klasörü AI-DND-oynayis şu an e9cc7c21'de (PR #121 ucu, main ile aynı içerik); oyun 8008/22785'te açık olabilir. 8018 başkasının.
- Stash'ler AI-DND-k2-d249-duzeltme'de duruyor (eski taslaklar; HEAD bunları içeriyor). Silinmedi.
- Haftalık kullanım %47 (03:20).
- B8: menü yılan logosu yalnız yüklemede dönüyor; Kadir sürekli dönmesini istiyor (OYNAYIS_NOTLARI B8). Küçük UI işi, henüz yapılmadı.
- Logo (Kadir onayı 2026-11-17: "logoyu sevdim, önerine katılıyorum"): v0 kalem çizimi ouroboros (WebGL + gömülü dokular, ~3 MB) oyuna alınacak; BM bittikten sonra ayrı görev, PR #122 (logo sürekli döner) üstüne. Gece temasında `filter: invert(1)` ile açık renk sürüm (denendi, okunaklı). Zip: a2-hazirlik-20261116/logo-v0-20261117/index-v8.zip. Doğrulanmadı: 24-40 px küçük sürüm gece teması, uzun süre işlemci yükü, telefon.
- Çalışma yeri taşıma (Kadir onayı 2026-11-17: "Evet, BM'den sonra"): BM bitince bütün worktree'ler `git worktree move` ile masaüstünden `C:\Users\Kadir\Calisma\AI-DND\` altına (silme yok, dal silme yok). Aynı işte `AI-DND-TOOLS/slot.sh` (satır 2, 9, 23, 24: sabit `/c/Users/Kadir/Desktop/$WT`), CLAUDE.md worktree kuralı (`..\AI-DND-k2-<iş>`) ve bellek yolları güncellenir. Liste: MASAUSTU_KLASOR_LISTESI_20261117.md (101 git klasörü: 5 aktif, 76 temiz+yüklenmiş, 20 dikkat; AI-DND-ui 621 değişmiş dosya). Kullanılan klasörler BM sürerken taşınmaz.
- Taşıma başladı (Kadir: "bu önerine geçelim", 2026-11-17): 95 eski klasör (94 worktree + AI-DND-denetim kopyası) `C:\Users\Kadir\Calisma\AI-DND\` altına taşındı; kayıt + geri alma komutu: `C:\Users\Kadir\Calisma\AI-DND\TASIMA_KAYDI_20261117.md`. `git worktree prune --dry-run` temiz. Masaüstünde kalan: AI - DND (ana repo), AI-DND-k2-bm, -k2-bm-t11, -oynayis, -b01-isolated, -TOOLS, -k2-logo-donsun (kilitli, "Permission denied"). Kalan iş (BM ve T8 düzeltmesi bitince): slot.sh `D=` satırı Calisma'ya baksın (yoksa Desktop), aktif klasörler taşınsın, CLAUDE.md worktree kuralı + bellek yolları güncellensin (CLAUDE.md değişikliği PR ister).
