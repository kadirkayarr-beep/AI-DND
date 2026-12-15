# UI bilinen kiriklar (2026-11-11)

Yontem: her kosu `git archive <sha>` kopyasi (artifacts/ai-dnd-experience, ai-dnd, content, kok config), CRLF -> LF, node_modules/lib/attached_assets mevcut calisma agacindan junction; yalniz iki dosya kosuldu (`node --experimental-strip-types --test tests/<dosya>`). 72983bd0 ve c6f28b2c'de iki kirik de yeniden uretildi (diger testler gecti: conditional 5/6, roadmap-r02 34/35 ya da 35/36 sayimiyla tek kirik). 713ce578 (2026-11-04) ve a22ce75c / 6f4a7ade'de ikisi de yesil. Ikili arama `713ce578..c6f28b2c` (249 commit, topo sirasi). Calisma agacina dokunulmadi; gecici kopyalar silindi.

## 1) conditional-renderers.test.mjs: "Human postcommit reveal renders serialized origin, separate feats and bonus skill; empty values grant nothing"

- Hata: `AssertionError: Insight` (test satir 67: `html.includes('Insight')` false; actual false, expected true). Diger 5 test gecer.
- Kok commit: **7b0ecb0d** "Localize remaining character UI and catalog display labels while preserving engine identifiers" (2026-11-05). Ondeki 6f4a7ade yesil, 7b0ecb0d kirik.
- Neden: o commit `character-reveal` icindeki tur becerisi etiketini `{skill}` yerine `{skillLabel(skill)}` yapti; sayfa artik "Insight" degil Turkce karsiligini yaziyor. Test hala ingilizce motor kimligini bekliyor.
- Siniflandirma: **bayat test** (degisen/yenilenen davranisi sabitliyor); gercek gerileme degil, CRLF/ortam artefakti degil.
- Oneri: testteki `['reveal-species-bonus-skills','Insight']` beklentisini `skillLabel('Insight')` ciktisina (Turkce etiket) esitle, ayni siki: yine `data-testid` ve tam etiket metni kontrol edilsin ("gevsetme olabilir" isareti gerekmez, ayni siklik).

## 2) roadmap-r02.test.mjs: "lost reply: retry reuses the same UUID and original request, and the effect happens once"

- Hata: `AssertionError: a draft that is still the retried text is consumed with it` (test satir 283; actual `[]`, expected `['']`). Kok neden izi: retry sirasinda gonderme kapanisi `ReferenceError: setCombatStartNotice is not defined` atiyor, hata bildirimine dusuyor ("Hamle sonuclanamadi"), `setMessage('')` hic calismiyor. Gecici kopyada harness'e `setCombatStartNotice() {}` eklenince 35/35 yesil (dogrulandi).
- Kok commit: **61bd2060** "Combat shows a start banner from combat_started and a status strip with every side's hit points; the generic end line is said once" (2026-11-05). Onceki cb16138 yesil, 61bd2060 kirik. Bu commit `submit` kapanisina `setCombatStartNotice(...)` cagrisi ekledi; harness'ler kapanisi `vm.runInNewContext` ile enjekte ettigi icin enjekte edilen ortamda bu isim yok.
- Ek iz: **e33420ce** "Record combat transition resets in recovery test harnesses" digerlerinin harness'ini onardi (economic-recovery, turn-reconciliation, c06, c10, r02-recovery-ui, `tests/support/combat-start-env.mjs`) ama `roadmap-r02.test.mjs` harness'i atlandi. Bu dosya `npm run test:standard` disinda oldugu icin kirik fark edilmedi.
- Siniflandirma: **bayat test harness'i** (test ortami uretim kapanisinin yeni bagimliligini saglamiyor); uretim kodunda gerileme yok.
- Oneri: `roadmap-r02.test.mjs` harness `env`'ine diger dosyalardaki gibi `...combatStartInjection()` (tests/support/combat-start-env.mjs) ekle; iki assert aynen kalir (gevsetme yok).

## Genel

- Ikisi de Dilim 0 (2026-11-05) kokenli, Dilim 3/4 ve UI dalindan once; UI dalinin bir suclusu yok (c5ce21e4 ve 72983bd0 yalniz tasiyor).
- Ikisini de `test:standard` disinda kaldigi icin yakalanmadi; oneri: iki dosyayi standart kumeye (ya da komsu sete) ekle.
