# HANDOFF (KOD 2, 2026-12-02)

Eski devir notu (2026-11-26 - 30): `C:\Users\Kadir\Calisma\AI-DND\AI-DND-k2-kapi\HANDOFF.md`. Güncel olan bu dosyadır.

## Durum
- main `5545f2bc`. Üst üste üç PR açık, üçü de Kadir'in oynayışını bekliyor, main'e birleştirme yok: #179 (dalga 1, main'e), #180 (dalga 2, #179 üstüne), #181 (kısmen turu, #180 üstüne, uç `c4e5c49f`, iki CI iş akışı yeşil).
- Dal `borc/dalga-3-20261130` (taban `borc/kismen-20261129`): dalga 3 hızlı planı ve bu dosya. Kod değişikliği yok, PR yok. Çalışma yeri `C:\Users\Kadir\Desktop\AI-DND-borc-kontrol`; defteri ve birleştirmeyi yalnız denetleyici yazar.
- Kulvarlar: A = `AI-DND-borc-A` (yuva 9), B = `AI-DND-borc-B` (yuva 2), C = `AI-DND-borc-C` (yuva 1, yalnız Python). D = yuva 6, henüz kurulmadı (plan T2).

## Sıradaki iş: yalnız dalga 3
- Plan: `docs/superpowers/plans/2026-11-30-dalga-3-hizli-plan.md`. Spec: `docs/superpowers/plans/2026-11-26-borc-sifirlama-plani.md` (G3.1-G3.12). Defter: `.superpowers/sdd/borc-sifirlama/progress.md`.
- Başlama koşulu: Kadir "dalga 3'e başla" der (CLAUDE.md: oynayış beklerken sonraki dilim Kadir söylemeden başlamaz). Önce T1-T4 hazırlık, sonra kulvarlar.
- Haftalık kota: 2026-11-30 gecesi %32 kullanılmıştı; 6 Aralık 20:00'de sıfırlanır. %88'de yeni aşama yok.

## Dalga 3 dışında açık kalanlar (KOD 2'nin bekleyen işi değil)
- Kadir: 10 dakikalık oynayış (#179, #180, #181). Sonra birleştirme.
- Kod-1 (tarayıcı): D-083, D-087, D-091, D-273, D-236.
- Dalga 4 (sonra, plan G4): D-556, D-588, D-589, D-591, D-598, D-599, D-600.
- Yerel model ölçümü (dalga 3 planında, kulvarlar bitince): D-386, D-605, D-606.
- Kapanmayan: D-616 (tasarım ister), D-612 (yuva 3-5 yasak).

## Kurallar (yeni oturum için özet)
- Force push, dal silme, dosya silme, `git stash`/`reset --hard`/`clean` yok. Anahtar dosyaları ve pnpm kilit dosyasının adı yasak.
- Test yalnız `AI-DND-TOOLS/slot.sh` ile; yuva 3, 4, 5 asla; tarayıcı testi yok; tam paket yerelde yok.
- Para, kayıt, Geri Al: bağımsız Opus incelemesi. Fable yok. Onay sorma; karar ver, Ruling yaz.
- Push'tan sonra CI'a bak. Asla push edilmeyecek yerel dallar (gitleaks yanlış alarmı `8849fedc` taşır): `borc/dalga-2-20261126`, `task/borc-g215-20261126`, `task/borc-g216-20261126`, `task/borc-redfix2-20261126`.

## Masaüstü (2026-12-02)
- Rehber: `C:\Users\Kadir\Desktop\MASAUSTU_REHBERI.md`. 50 boş worktree `C:\Users\Kadir\Calisma\AI-DND\` altına, inceleme kopyaları `inceleme-kopyalari\` altına taşındı. Kayıt: `AI-DND-TOOLS/MASAUSTU_TASIMA_20261202.tsv`. Eski belgelerdeki `Desktop\AI-DND-k2-*` yolları artık `Calisma\AI-DND\` altındadır.
