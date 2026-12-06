# HANDOFF (KOD 2, 2026-12-02)

Eski devir notu (2026-11-26 - 30): `C:\Users\Kadir\Calisma\AI-DND\AI-DND-k2-kapi\HANDOFF.md`. Güncel olan bu dosyadır.

## Durum
- main `5545f2bc`. Üst üste üç PR açık, üçü de Kadir'in oynayışını bekliyor, main'e birleştirme yok: #179 (dalga 1, main'e), #180 (dalga 2, #179 üstüne), #181 (kısmen turu, #180 üstüne, uç `c4e5c49f`, iki CI iş akışı yeşil).
- Dal `borc/dalga-3-20261130` (taban `borc/kismen-20261129`, PR #182, #181 üstüne): dalga 3 iki turda bitti (kulvar A-D, sonra devir satırları için ikinci tur), bütün dal Opus incelemesi ve düzeltme dalgası yapıldı. Uç `9cccf419` ve sonrası (yalnız belge). main'e birleştirme yok.
- Kulvar dalları `task/borc-d3b-A..D` ve birinci tur dalları bu dala birleşti; worktree'ler `AI-DND-borc-A..D` boşta.

## Dalga 3 sonucu
- Plan `docs/superpowers/plans/2026-11-30-dalga-3-hizli-plan.md`, defter `.superpowers/sdd/borc-sifirlama/progress.md`.
- Kapanan satırlar ve kanıtlar: `docs/agents/debt-register.md` ("dalga 3" geçen satırlar). Açık/kısmen kalanlar: D-476 (d), D-621, D-164, D-286 (devir), D-615 ve defterdeki diğer "açık" satırlar.
- Onay listesi: `docs/agents/onay-listesi-20261115.md` sonundaki dalga 3 satırları (daraltmalar, etiket değişiklikleri, "gevşetme olabilir" işaretli D-680).
- Park (dalga sonu listesi, sahibi sonraki borç dalgası): `_softened_start` tek heceli yumuşamayı düşürüyor (kap/kabı); `test_c4_rows` tam-para testi hazır kartı da sınamalı; `bold_acts._open_offer` gizli teklif satırını hâlâ kaydediyor; `turn_front._sleep_after_walk` içindeki `talk_mode.close` satırı ölü olabilir.
- Oynayış bekliyor: Kadir #179-#182'yi oynamadan birleştirme yok.
- Haftalık kota 2026-12-02'de %41.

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

## Dalga 4 (2026-12-03 - 06, bitti; oynayış bekliyor)
- Dal `borc/dalga-4-20261203`, PR #183 (#182 üstüne). Uç `0599df4c`, iki CI iş akışı yeşil (quality 47656661837, bounded 47656661857). main'e birleştirme yok: #179-#183 Kadir oynayışını bekliyor. Defter: `.superpowers/sdd/borc-sifirlama/progress.md` "Dalga 4" bölümü.
- G4.1, G4.2 A-D, G4.3 ve G4.4 bitti. Bütün dal Opus incelemesi (542d8ba4..07d06fc8): düzeltmeyle onay; iki Important düzeltildi (bütün küçülme adımları PR tabanıyla karşılaştırır; iki kayıt testi günlüğü yine denetler). Büyüme düzeltmesi (Opus onayı): dalga 4'ün büyüttüğü 32 kalite anahtarı başlangıca indi; yeni kök modül `living_world_plan.py` (onay listesinde).
- Son kapı (`AI-DND-TOOLS/gate-20261206-son2`): dalga 4 büyümesi 0. Kalan büyümeler dalga 4'ten eski (D-682) ve cross-spawn açığı (D-681, yalnız geliştirme, pnpm kilidi değişmeli). desloppify objective 73.7 (hedef 74.9 tutmadı; game.py özel içe aktarmaları, D-598/D-599 motor tasarımı ister).
- Defter: D-588, D-589, D-591, D-556, D-600 kapandı; D-598, D-599 kısmen; yeni D-681, D-682, D-683; D-587 ve D-648'in yanlış kapanış sha'ları düzeltildi. Sayım (`AI-DND-TOOLS/gate-20261206-prep/regcount2.py`): 671 satır, 22 açık/kısmen, hepsi gerekçeli.
- Sonra (plan dışı, ayrı iş): motor tasarımı (D-599 ARCH, game.py döngüsü), pnpm kilidi (D-681), eski büyümeler (D-682), küçük bulgular (D-683).
- Ders: hızlı sete repo geneli bekçiler girer (test_unseeded_sessions, test_game_header_f401_gate, test_engine_patch_census, test_quality_size_budget, test_g215_shrink_rows, test_game_name); docs okuyan testler yuvada atlanır, çalışma ağacında doğrudan `python -m unittest` ile koş; yama ekleyen test sonrası `patch_census.py --write`; workflow metnini değiştiren işte workflow'u okuyan bütün testler aranır (test_ci_discovery_guards, test_quality_flip, test_quality_policy).
