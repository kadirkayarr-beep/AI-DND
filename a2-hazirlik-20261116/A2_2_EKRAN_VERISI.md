# Step 5 ("Beceriler & Büyü") - data and rules the screen shows today

Read-only survey. Worktree: C:\Users\Kadir\Desktop\AI-DND-k2-a2-hazirlik, branch task/a2-hazirlik-20261116.
Commit check: worktree HEAD is 94e67f58 (a docs commit "Debt register: D-305 / D-306" on top of a merge of PR #118).
origin/main is 9f3fe9fa (merge of PR #119). The history differs, but `git diff HEAD origin/main` is EMPTY, so file
contents equal origin/main. graphify-out/graph.json does not exist in this worktree, so all facts come from direct reads.

Abbreviations: SRC = artifacts/ai-dnd-experience/src ; ENGINE = ai-dnd (python) ;
API = lib/api-client-react/src/generated/api.schemas.ts ; CCS = SRC/components/character-creation-screen.tsx.

## 0. Findings that change the brief

- The step shows NO spell level, NO school, NO ritual/concentration flag, NO casting time/range, NO source tag per spell.
  A spell card is exactly: checkbox + Turkish name + one description sentence (CCS:1779-1781, 1816-1818).
  The engine catalog does not carry level/school/ritual/concentration either: each spell is only {id, name_tr, desc}
  (ENGINE api/dnd_2024_rules.py:848+). The API type is an untyped record (API:4109 `{ [key: string]: unknown }`).
  "Level" exists only as section header text ("1. Seviye ...") and as fieldset legends for higher starts.
- "Hazırlanabilir; oyunda etkisi henüz uygulanmadı." is NOT a UI string. It is the `desc` of 23 of the 27 Paladin level-1
  spells in the engine catalog (dnd_2024_rules.py:908-941, e.g. Compelled Duel at :913). It shows as the card description for
  those Paladin spells. Elsewhere the idea appears only as the generic notice "Bu seviyedeki N özellik henüz oyunda tam
  işlemiyor." (SRC/components/sorcerer-starting-creation.tsx:9).
- "Seviye 2 büyüsü daha önce seçildi." is Paladin-only (SRC/lib/paladin-starting-creation.ts:92).
- The creation screen does NOT use spell-names.ts, tr-names.ts or spellLabel(). Spell names are `name_tr ?? name ?? id`
  from the catalog only. Those two libs serve play/level-up screens (caster-level-up, combat-panel, spellcasting-panel,
  spell-preparation-screen, character-panel). skill-label.ts is used in the summary column and Barbarian Primal Knowledge.
  catalog-display.ts and character-catalog-defaults.ts: see section 7.

## 1. Navigation, step strip, summary column

STEPS (CCS:172-181), order: species, class, background, abilities, choices, equipment, identity, review.
Step 5 = id `choices`, strip label "5. Beceriler & Büyü", strip description "Uzmanlıklar ve büyüler".
Panel header (CCS:1553-1555): small label "Adım 5"; h2 "Beceriler, Büyüler ve Sınıf Seçimleri";
literary line "Sınıfına tanınan beceri uzmanlıklarını ve varsa büyülerini seç."
No StepDice (random roll) on step 5 (dice exist only on species, class, background).

Step strip (CCS:1061-1078): nav aria-label "Karakter yaratım adımları", one button per step (label + small description).
A step button is enabled only if EVERY earlier step is valid (`canNavigate`, CCS:1064), so step 5 unlocks after steps 1-4 are valid.
Active step = class `active`; locked = `disabled`.

Footer (CCS:2434-2484):
- "Önceki Adım" (left arrow) on every step except the first.
- When the step is invalid, a hint span `.cc-nav-hint` shows getStepValidationHint(step) (CCS:2453-2455) and "Sonraki Adım"
  is disabled (CCS:2459). When valid it goes to step 6 (Ekipman).
- A server notice banner `.cc-feedback` (role=status) shows `notice.title + notice.detail` at the bottom (CCS:2486-2490).
- Page chrome: brand "Unwritten / Solo Sefer · {region}", "Geri dön" button, intro "Karakter Defteri / Karakterini Yarat. /
  Her karar sana ait; kurallar ve zarlar yolunu belirleyecek." (CCS:1031-1058).

Summary column `aside.cc-verified-summary`, aria-label "Doğrulanmış özet", shown on every step EXCEPT review (CCS:2388-2430):
- label "Seçilenler", h2 "Karakter özeti"
- rows: Sınıf (TR name or "Seçilmedi"), Geçmiş, Tür, Ad (only once typed)
- class description paragraph only on the class step (not on step 5)
- when a class is chosen: "Can zarı d{hit_die}. Öncelik: {KUV/ÇEV/DAY/ZEK/BİL/KAR}."
- when an ability method is chosen: six scores like "KUV 15 (+2)"; at higher starts the affected values are replaced by
  "Oluşturulduğunda sunucu hesaplayacak" (StartingDerivedValue)
- "Can X. Zırh Y. İnisiyatif Z. Hız W." (HP deferred when start level > 1; AC deferred from level 4, Paladin from level 2)
- "Beceriler: <all proficient skills in Turkish via skillLabel>." (CCS:2420-2422) = background + class picks + species picks
- "Teçhizat: <package> · geçmiş A/B."
Expertise picks and spells are NOT in this column; they appear only in the review step.

Review step (step 8), skill/spell parts (CCS:2254-2348):
- "Usta Olunan Beceriler" pills (Turkish), "Tür Becerileri", "Uzmanlık" (gold pills), "Hünerler & Sınıf Özellikleri"
  including "Dövüş Tarzı: {label}" for Fighter.
- "Büyü Defteri": "Büyü Kurtulma DC", "Büyü Saldırı Bonusu"; cantrips and spells render as pills with the RAW ENGLISH ID
  (`{c}` / `{s}`, CCS:2313, 2321). Wizard/Cleric/Druid repeat the SpellSelectionHeading there.
- Higher start, Sorcerer block "Kaydedilecek seviye seçimleri" (CCS:2327-2343), raw ids: "2. seviye ek büyüler:",
  "Metamagic seçimleri:", "3. seviye ek büyüler:", "Alt sınıf seçimi:", "4. seviye ek büyü:", "4. seviye ek cantrip:",
  "Ability Score Improvement: strength +2 (sunucu uygular)", "Ek başlangıç serveti veya büyülü eşya seçimi uygulanmaz.",
  "5. seviye ek büyüler:". Other classes use *StartingSummary components (Barbarian, Rogue, Fighter, Paladin, Monk).
  Paladin summary: "Fighting Style: ...", "Ek hazır büyüler: ...", "Alt sınıf seçimi: ...", "Yetenek Puanı Artışı: ... (sunucu uygular)".

## 2. Skills blocks (top of step 5)

Skill display name = `namedCatalogLabel(catalog.skills, id)` = catalog `name_tr`, else the id (CCS:156-160).
Fields per skill: checkbox + Turkish name + optional source tag. NOT shown: governing ability (catalog has `ability`,
e.g. Athletics -> strength), description, bonus. Engine has 18 skills with TR names (dnd_2024_rules.py ~60-85,
e.g. "Animal Handling" -> "Hayvan Terbiyesi", "Sleight of Hand" -> "El Çabukluğu").

A. "Sınıf Becerileri ({n} / {N} Seçildi)" + small "Geçmiş becerileri zaten eklenmiştir. Tür bonus becerileri ayrı bölümden seçilir." (CCS:1559-1565)
   - options = the class `skill_options` list only (CCS:609-612). N = class `skill_count` (default 2 if absent; normalizer:119-125).
   - tags: "Geçmişten" if the background grants it, "Türden" if picked as a species skill; both are checked + disabled (CCS:1597-1598).
   - cap N via updateLimitedSelection: extra clicks are ignored silently.
   - test ids `checkbox-class-skill-{id}`.
B. "Tür Becerileri ({n} / {M} Seçildi)", only if species `skill_bonus_count` > 0 (Human 1, Half-Elf 2; dnd_2024_rules.py:388, 508) (CCS:1605-1668).
   Helper: Human "İnsan için beceri kataloğundan 1 ek beceri seç."; else "Yarı-Elf için beceri kataloğundan 2 ek beceri seç."
   Options = ALL catalog skills; tags "Geçmişten" / "Sınıftan" (disabled when already owned).
   If the skill catalog is empty: "Beceri kataloğu yüklenemedi." + "Yeniden dene" (status-skills-unavailable, button-retry-skills).
C. "Uzmanlık ({n} / {K} Seçildi)", only if K>0 (CCS:1670-1712). K = sum of class `expertise_progression` entries with level <= 1
   (CHARACTER_CREATION_LEVEL = 1, CCS:184, 614-617). Only Rogue has K = 2 at creation (Bard's first expertise is level 2 -> 0).
   Helper "Yalnızca usta olduğun becerilerden seç. Bu becerilerde ustalık bonusun iki katına çıkar."
   Options = skills the character already has (background + class + species). Unchecked boxes disable once K is reached.
   If a skill leaves proficiency, its expertise pick is dropped silently (effect CCS:625-633).

Class skill_count / list size (engine dnd_2024_rules.py:595-835; UI offline copy character-catalog-defaults.ts:200-380):
Barbarian 2 of 6; Bard 3 of ~16 (near the full list); Cleric 2 of 5; Druid 2 of 8; Fighter 2 of 9; Monk 2 of 6; Paladin 2 of 6;
Ranger 3 of 8; Rogue 4 of 10 (+2 expertise); Sorcerer 2 of 6; Warlock 2 of 7; Wizard 2 of 7.
Numbers come from the ENGINE catalog served as `CharacterCreationCatalogResponse.classes` (API:4099, 4257-4274). The UI keeps an
offline copy DEFAULT_CATALOG used only when no catalog prop is passed (CCS:251-254). The engine re-validates exact counts
(ai-dnd/api/character_creation.py:430-449).

## 3. Fighting style (Fighter, level 1) CCS:1714-1749
Only for class Fighter. Header "Dövüş Tarzı" + "Savaşçının uzmanlaştığı taktik duruşu seç." Cards (`cc-choice-card-sm`, testid
`fighting-style-{id}`): bold label = `name_tr` (else name, else id) + description if present. Engine labels already include the effect in
parentheses (dnd_2024_rules.py:688-694): "Okçuluk (+2 Menzilli Saldırı Bonusu)", "Savunma (+1 Zırh Sınıfı Bonusu)",
"Düello (Tek Elle Silah Kullanırken +2 Hasar)", "Büyük Silah Dövüşü (...)", "Çift Silah Dövüşü (...)". 5 styles ("Protection" exists in the
engine but is deliberately not offered, :1111). Empty catalog: "Dövüş tarzları kataloğu yüklenemedi." + "Yeniden dene".
Required for Fighter to continue (CCS:679). Review pill: "Dövüş Tarzı: {label}".

## 4. Cantrips and level-1 spells (spellcasters) CCS:1751-1827
Condition: class `is_spellcaster`. Cantrip block only if cantrips_count > 0; spell block only if spells_count > 0.
- Cantrip header: "Büyü Sözleri / Cantripler ({n} / {N} Seçildi)" + "Sınırsızca kullanılabilen temel büyüler."
- Spell header = SpellSelectionHeading (CCS:79-97, testid spell-selection-heading), by class:
  - Wizard: "Büyü Kitabına Eklenen 1. Seviye Büyüler ({n} / {N} Seçildi)"; note "Bu seçimler büyü kitabına eklenir. Bu sürümde Sihirbaz için büyü hazırlama ve 1. seviye büyü yapma henüz açık değil."
  - Cleric, Druid: "1. Seviye Büyü Seçimleri ({n} / {N} Seçildi)"; note "Bu seçimler karakter kaydında saklanır; hazırlanmış büyü sayılmaz. Bu sürümde bu sınıfın 1. seviye büyüleri yuva harcayarak kullanılamaz."
  - Bard, Paladin, Ranger, Sorcerer, Warlock: "1. Seviye Hazırlanan Büyüler ({n} / {N} Seçildi)"; note "Büyü yuvası harcayarak yapılan güçlü büyüler."
- Card per spell: checkbox, `name_tr` (engine usually appends the English id, e.g. "Ateş Oku (Fire Bolt)", but some have none, e.g. "Gök Gürültüsü Dalgası"),
  `desc` (one sentence; for 23 of 27 Paladin spells it is "Hazırlanabilir; oyunda etkisi henüz uygulanmadı.").
- Cap N: extra clicks ignored with no message. No search, grouping or filter.
- Id sent to the engine = `id` (or `name`). The UI normalizer renames engine key `spells_level_1` to `level_1` (normalizer:78-94).

Per class at level 1 (engine; pool sizes counted from dnd_2024_rules.py:848-1010, approximate):
| Class | cantrips to pick (pool) | level-1 spells to pick (pool) | heading kind |
| Bard | 2 (5) | 4 (6) | prepared-style |
| Cleric | 3 (6) | 2 (7) | "Seçimleri", not prepared |
| Druid | 2 (5) | 2 (6) | "Seçimleri", not prepared |
| Paladin | 0 | 2 (27) | prepared-style |
| Ranger | 0 | 2 (3) | prepared-style |
| Sorcerer | 4 (6) | 2 (8) | prepared-style |
| Warlock | 2 (5) | 2 (5) | prepared-style |
| Wizard | 3 (7) | 6 (10) | spellbook |
DRIFT: UI offline fallback says Wizard spells_count 4 (character-catalog-defaults.ts:379); engine says 6 (dnd_2024_rules.py:834) and a test asserts 6.
The fallback spells_catalog also has no Paladin or Ranger list, so with the fallback they must pick 2 spells from an EMPTY list (dead end);
with the real catalog it works. Fallback spell names differ from the engine ("Büyülü Füze" vs "Sihirli Füze (Magic Missile)").
There is no "prepared count" or slot display in step 5; limits appear only as the "(n / N Seçildi)" counters. Spell save DC / attack bonus are
shown only in the review step.

Classes with NO spell block at step 5 (is_spellcaster false): Barbarian, Fighter, Monk, Rogue. Nothing replaces it (no "no spells" message): the step ends after
skills / expertise / fighting style and the higher-start blocks. Paladin and Ranger are casters with 0 cantrips, so they show only the spell block.

## 5. Higher start levels (2-5)
The level picker is on step 2 (class), label "Başlangıç seviyesi" (select of numbers). Offered only for Sorcerer, Barbarian, Fighter, Monk, Paladin,
Rogue, and only for levels the live catalog advertises (CCS:1119-1129; per-class *-starting-creation.tsx). If the catalog is lost the control is also rendered
on other steps (CCS:1082-1105) with "Seviye seçenekleri yüklenemedi. Seçimleriniz korunuyor; yeniden deneyin veya açıkça seviye 1 seçin." and "Yeniden dene"
(class variants: "Seçili Şövalye/Savaşçı/Düzenbaz/Keşiş/Barbar seviyesi doğrulanamıyor. Yeniden deneyin veya açıkça seviye 1 seçin; seçim otomatik düşürülmez."; option text "N — kullanılamıyor").
Step 5 renders the higher-start blocks AFTER the normal skill/spell blocks (CCS:1828-1842). Ranger, Wizard, Cleric, Druid, Bard, Warlock have no higher start.
At higher starts HP/AC/ability numbers show "Oluşturulduğunda sunucu hesaplayacak". Each picker block also shows ProgressionEffectsNotice:
"Bu seviyedeki {N} özellik henüz oyunda tam işlemiyor." and (non-Sorcerer) "Seçimlerin son Oluştur onayıyla sunucuda doğrulanır."

### 5a. Sorcerer (SRC/components/sorcerer-starting-creation.tsx:46-100; lib/sorcerer-starting-creation.ts)
Counts from the engine (ENGINE class_progression/sorcerer.py:15-60): prepared totals by level [2,4,6,7,9], cantrip totals [4,4,4,5,5], 2 Metamagic.
- start>=2: legend "2. seviye ek büyüler", "{n}/2 seçildi", checkbox list of level-1 spells minus the initial picks.
- legend "Metamagic seçimleri — destek kapsamı sunucudan bildirilir", 2 picks (English ids, e.g. "Quickened Spell").
- start>=3: "3. seviye ek büyüler" (2 picks, excluding earlier picks); "Alt sınıf seçimi — destek kapsamı sunucudan bildirilir", "{0|1}/1 seçildi", radio list of subclass names (English from engine, e.g. "Draconic Sorcery", "Wild Magic Sorcery").
- start>=4: "4. seviye ek büyü" (1), "4. seviye ek cantrip" (1), "4. seviye Ability Score Improvement" = ASI picker + checkbox "{asi} seçimini onaylıyorum."
- start=5: "5. seviye ek büyüler" (2).
- start>=4 notice: "Normal başlangıç ekipmanı korunur. Üst seviyeye özel ek servet ve büyülü eşya seçimi henüz uygulanmıyor."
- Stale initial pick: "Bu başlangıç büyüleri güncel seçeneklerde yok. Yerlerine seçim yapmak için önce kaldırın." with buttons "Kaldır: {id}" (:102-119).
- Names: labels come only from the level-1 catalog (`spellLabels`, CCS:1830), so level 3-5 spells, level-4 cantrips and Metamagic show the RAW ENGLISH ID.
- Conflicts: spells already taken at another level are simply not listed (availableStartingSpells :111-119) and are auto-pruned (:129-146); no "already chosen" text.

### 5b. Paladin (SRC/components/paladin-starting-creation.tsx; start 2-5; block shown when level >= 2)
Selects (first option "Seçin", option text = raw English id):
- "{2|3|4|5}. seviye hazır büyü" (1 per level; ids from server)
- "Fighting Style" (Archery, Defense, Dueling, Great Weapon Fighting, Two-Weapon Fighting, Blessed Warrior; ENGINE class_progression/paladin.py:23)
- if Blessed Warrior: "Cleric cantrip 1" and "Cleric cantrip 2" (two different)
- start>=3: "Alt sınıf" (Oath of Devotion only)
- start>=4: fieldset "4. seviye seçimleri" with ASI picker + "{asi} seçimini onaylıyorum."
- Scope box (testid paladin-starting-scope): "Şövalye başlangıç seviyesi {N}", "Seviye seçimini son Oluştur onayıyla uygularsın. Bu akış tüm Şövalye özelliklerinin uygulandığı anlamına gelmez.", h4 "Bu seviyede oyunda işleyenler", "{n} özellik", pending notice, "Can ve XP sunucu tarafından oluşturulur."
- Missing blocks: "Şövalye seviye 2 seçenekleri doğrulanamadı." / "...3..." / "...4..." ; "Şövalye seviye {N} kapsamı doğrulanamadı."
Counts: +1 prepared spell at each of levels 2-5 (prepared_spell_count 1, paladin.py:101-112).

### 5c. Barbarian / Fighter / Monk / Rogue (start >= 3)
Common: select "Alt sınıf" ("Seçin" + server names, English); start>=4 fieldset "4. seviye Yetenek Puanı Artışı" with ASI picker + confirm checkbox;
footer "Seçimlerin son Oluştur onayıyla sunucuda doğrulanır."
Barbarian extra: select "İlkel Bilgi becerisi" (Turkish names via skillLabel; already-owned skills removed); footer "Zaten sahip olduğun beceriler listelenmez. Seçimlerin son Oluştur onayıyla sunucuda doğrulanır."
Start 2 for these four needs no choice. Scope heading strings ({Sınıf} = Barbar/Savaşçı/Düzenbaz/Keşiş):
2 "{Sınıf} başlangıç seviyesi 2 — ek seçim gerektirmez."; 3 "... seviyesi 3 — alt sınıf seçimi gerekir." (Barbar: "alt sınıf ve İlkel Bilgi seçimi gerekir.");
4 "... alt sınıf ve Yetenek Puanı Artışı seçimi gerekir."; 5 "... alt sınıf ve 4. seviye yetenek puanı artışı seçimi gerekir; 5. seviye ek seçim istemez."
Scope body: "Seviye seçimini son Oluştur onayıyla uygularsın. Bu akış tüm {Sınıf} özelliklerinin uygulandığı anlamına gelmez.", "Bu seviyede oyunda işleyenler", "{n} özellik", "Can ve XP sunucu tarafından oluşturulur." (Barbarian adds "Normal başlangıç ekipmanı korunur; ek servet veya büyülü eşya seçimi uygulanmaz.").
Missing blocks: "{Sınıf} seviye 3|4 seçenekleri doğrulanamadı." / "{Sınıf} seviye {N} kapsamı doğrulanamadı."

### 5d. ASI picker (SRC/components/asi-choice-picker.tsx), exact current text
- label "Ability Score Improvement"; placeholder "Bir artış seç"; options like "strength +2" or "strength +1 / dexterity +1" (lowercase English keys from asiChoiceLabel, lib/asi-choices.ts:20; nothing picked -> "ASI seçimi yapılmadı").
- paragraph: "Desteklenen kapsam: Strength, Dexterity, Constitution, Intelligence, Wisdom veya Charisma için tek +2 ya da iki farklı +1. Üst sınır 20 ve son değerler sunucuda doğrulanır. Dexterity artışı Zırh Sınıfını giyilen zırha göre günceller; zırhın kaynağı doğrulanamayan karakterde Dexterity değiştirici yükselten seçenek sunulmaz. Diğer feat seçenekleri desteklenmiyor."
- rules: one ability +2, or two different abilities +1 each; allowed list comes from the server (readAsiChoices accepts only feat "Ability Score Improvement"); a new pick clears the confirm checkbox; UI never computes the new scores. Confirm text "{strength +2} seçimini onaylıyorum." (disabled until a pick).

## 6. Validation / conflict messages (exact Turkish) and when they show
They show ONLY as the footer hint `.cc-nav-hint` while the step is invalid (getStepValidationHint CCS:704-774, choices case 736-756). One message at a time, in this order. There are no inline per-field errors.
1. startingValidation.message (higher-start picks, below)
2. `Sınıfın için ${N} beceri seçmelisin (${n}/${N} seçildi).` - class skills
3. `${species} için ${M} ek tür becerisi seçmelisin (${n}/${M} seçildi).` - species skills (${species} is the English id, e.g. "Human")
4. "Lütfen bir dövüş tarzı (fighting style) seçin." - Fighter style
5. `${N} büyü sözü (cantrip) seçmelisin (${n}/${N} seçildi).` - cantrips
6. `${N} 1. seviye büyü seçmelisin (${n}/${N} seçildi).` - level-1 spells
GAP: Expertise has no hint. isStepValid requires it (CCS:618-623, 678) but getStepValidationHint has no expertise branch, so a Rogue with fewer than 2 expertise picks sees "Sonraki Adım" disabled with an EMPTY hint.
Higher-start messages:
- Sorcerer (lib/sorcerer-starting-creation.ts:154-192): "Üst seviye seçimlerini temizleyin." ; "Seviye 1 için üst seviye seçimlerini temizleyin." ; "Desteklenen bir başlangıç seviyesi seçin." ; "Üst başlangıç seviyeleri yalnızca Sorcerer için destekleniyor." ; "Seviye seçenekleri alınamadı. Kataloğu yeniden deneyin veya açıkça seviye 1 seçin." ; "Başlangıç büyülerini geçerli ve farklı seçeneklerden seçin." ; "Seviye 2 için 2 farklı ek büyü seçin." ; "2 farklı Metamagic seçeneği seçin." ; "Seviye 2 için seviye 3 seçimlerini temizleyin." ; "Seviye 3 için 2 farklı ek büyü seçin." ; "Geçerli bir Sorcerer alt sınıfı seçin." ; "Seviye 4 için yeni büyü, cantrip ve sunucunun sunduğu ASI seçiminin onayı gerekiyor." ; "Seviye 5 için iki farklı yeni büyü seçin."
- Paladin (lib/paladin-starting-creation.ts:85-131): "Seviye {N} için sunucunun sunduğu bir hazır büyü seçin." (that level's spell missing/not offered) ; "Seviye {N} büyüsü daha önce seçildi." (that level's spell equals a level-1 pick or an earlier level's pick; belongs to the "{N}. seviye hazır büyü" select) ; "Bir Fighting Style seçin; Blessed Warrior için iki farklı Cleric cantrip gerekir." ; "Bir Paladin alt sınıfı seçin." ; "Seviye 4 için sunucunun sunduğu bir Ability Score Improvement seçin." ; "Ability Score Improvement seçimini onaylayın." ; "Paladin başlangıcı için önce diğer sınıfın veya üst seviyenin seçimlerini temizleyin." ; "Paladin seviye seçenekleri alınamadı. Yeniden deneyin veya açıkça seviye 1 seçin." ; "Paladin seviye {N} kaynağı doğrulanamadı. Yeniden deneyin veya daha düşük bir seviye seçin."
- Barbarian (lib/barbarian-starting-creation.ts:87-106): "Bir alt sınıf seçin." ; "Primal Knowledge için bir beceri seçin." ; "Bu beceriye zaten sahipsin; Primal Knowledge için başka bir beceri seçin." ; the two ASI messages ; "Barbarian seviye 3 kaynağı doğrulanamadı. Yeniden deneyin veya seviye 1 ya da 2 seçin." ; "Barbarian için yalnız başlangıç seviyesi 1 ile 5 arası destekleniyor." ; "Barbarian başlangıcı için önce diğer sınıfın veya üst seviyenin seçimlerini temizleyin." ; plus the generic "seviye seçenekleri alınamadı" / "seviye {N} kaynağı doğrulanamadı" pair.
- Fighter / Monk / Rogue (lib/{fighter,monk,rogue}-starting-creation.ts:73-86): "Bir Fighter|Monk|Rogue alt sınıfı seçin." ; the two ASI messages ; "{Class} başlangıcı için önce diğer sınıfın veya üst seviyenin seçimlerini temizleyin." ; "{Class} seviye seçenekleri alınamadı. Yeniden deneyin veya açıkça seviye 1 seçin." ; "{Class} seviye {N} kaynağı doğrulanamadı. Yeniden deneyin veya daha düşük bir seviye seçin." (English class names in these strings)
- Inline (non-footer) texts: the "... yüklenemedi." catalog notes, the Sorcerer "Kaldır" stale warning, and the "... doğrulanamadı." status lines.
- Engine text if a bad request reaches the server (English, not shown by the step): ai-dnd/api/character_creation.py:430-449, 572-612, e.g. "{Class} must choose exactly {N} cantrips (chose {n}).", "Invalid cantrip '{c}' for {Class}."
Step validity (CCS:676-684): startingValidation ok AND class skills == N AND species skills == M AND expertise == K (all owned skills) AND (Fighter -> style chosen) AND (caster -> cantrips == N and spells == N).

## 7. Where the data comes from
- Class counts and lists (skill_count, cantrips_count, spells_count, expertise_progression, fighting_styles, is_spellcaster, spellcasting_ability): ENGINE catalog (dnd_2024_rules.py:595-835) served as `classes` in CharacterCreationCatalogResponse (untyped, API:4099, 4257-4274). UI offline copy: SRC/lib/character-catalog-defaults.ts (can drift).
- Spell lists: ENGINE SPELLS_CATALOG (dnd_2024_rules.py:848-1010) -> `spells_catalog`; normalized in SRC/lib/character-catalog-normalizer.ts:52-101 (also getSpellOptionId, updateLimitedSelection, getRequiredSkillCount, getExpertiseChoiceCount, getClassSkillOptions, getFightingStyleOptions).
- Higher-start sets: `{sorcerer,barbarian,fighter,paladin,rogue,monk}_starting_creation` in the same response (API:4258-4263). Readers validate them and silently drop an invalid level and everything above.
- Name helpers: namedCatalogLabel (skills, CCS:156); `name_tr` (spells, styles); skillLabel (lib/skill-label.ts, DEFAULT_CATALOG only, used in summary column and Barbarian); lib/catalog-display.ts (catalogDisplayName, originFeatLabel, subclassCatalogName - subclass shown only through the matching class catalog, not used on step 5); lib/spell-names.ts spellLabel (form "Kutsama (Bless)", reads content/names/tr_names.json) and lib/tr-names.ts trName/nameLang - NOT used on step 5.
- Payload fields from this step (CCS:803-844): proficient_skills (all), species_bonus_skills, expertise_skills, fighting_style (Fighter only), cantrips, spells, starting_level, level_choices (API:3909-3916).
- Changing class resets skills, expertise, cantrips, spells, starting draft, fighting style and equipment package (CCS:455-463). Changing species or background resets species skills and bonus feat (CCS:465-468).

## 8. English leaks on this step
"Cantripler", "(cantrip)", "(fighting style)", "Metamagic", "Ability Score Improvement", "Fighting Style", "Cleric cantrip 1/2", "Strength/Dexterity/..." in the ASI paragraph,
ASI option labels "strength +2", spell ids at levels 3-5 and level-4 cantrips, Metamagic ids, subclass names (Draconic Sorcery, Oath of Devotion...), Paladin fighting style ids,
review-step spell pills and Sorcerer review lists (raw ids), `${species}` in the species-skills hint ("Human için ..."), class names "Barbarian/Fighter/Monk/Rogue" and "Primal Knowledge" in validation messages
(the field label itself is Turkish: "İlkel Bilgi becerisi").

## 9. Tests that pin this step (artifacts/ai-dnd-experience/tests, node:test .mjs)
Directly step-5 text/behaviour:
- character-creation.test.mjs: "normalizes server catalog fields and keeps spell selection keyed by unique IDs"; "species bonus skill selections stay separate from class skills"; "Expertise choices follow each class and level progression"; "Fighter style options come from the complete class rules catalog"; "Wizard keeps six spellbook choices without claiming prepared or usable access" (pins heading + note, lines 481-491); "Cleric and Druid selections explicitly confer no prepared or slot-casting access" (493-502); "other caster selection headings and counts retain their existing presentation" (504-512: Sorcerer/Warlock/Bard/Paladin/Ranger); "character creation screen renders all 8 progression steps and navigation controls"; "initial state contains zero silent preselected choices and blocks progression"; "never exposes developer terminology or internal server jargon in normal player UI"; "review step renders comprehensive summary including roleplay identity box"; "HP and AC previews follow package, armor, shield, Defense, Dwarf, and Tough rules"; "background cards show existing Turkish skill names without translating unknown tools".
- creation-step-order.test.mjs: "steps run species, class, background, then the unchanged rest"; "step labels and headings are renumbered"; "the class reset and the species/background reset touch disjoint choices, so neither erases the other in the new order"; "the creation payload is assembled from state at submit time, so step order cannot change it"; "the Previous button is hidden on the first step (Tür) and shown from the second (Sınıf)".
- creation-summary.test.mjs ("the summary appends the background kit to the class package", empty identity text), creation-declutter.test.mjs ("the starting-level block keeps its controls but not the explanatory sentence"), creation-mobile-layout.test.mjs ("stepper is a single horizontally scrollable row at phone width"), min-text-size.test.mjs (no text under 12 px / 0.75rem), touch-targets.test.mjs, no-sticky-action-bars.test.mjs.
Higher-start choices (labels, ids, messages):
- roadmap-c06-starting-draft.test.mjs (6 tests: metadata validation, level changes, pruning, submit rejections).
- roadmap-c06-starting-ui.test.mjs ("real level-three choice fieldsets show separate choices and honest pending effects"; "pending effects notice is conditional and counts effects without rendering untrusted server text"; "stale initial choices can be explicitly removed without clearing unrelated higher choices"; level control and source-loss tests).
- roadmap-c06-starts45-draft / -summary / -ui.test.mjs ("level5 live option emits5 and choices show retained earlier sections, CON2 and distinct new picks"; "higher start disclosure makes unsupported extra wealth and magic items explicit"; "higher-start derived draft values defer to server..."; "actual wizard summary wrappers defer initiative, spell DC/attack and CON scores/modifiers...").
- roadmap-c06-dex-asi-ui.test.mjs and roadmap-c06-nondex-asi-ui.test.mjs (ASI picker text; "creation renders source selector and changing pattern invalidates prior confirmation"; exact split payload).
- roadmap-c16-paladin-ui.test.mjs ("the creation bundle refuses every incomplete or repeated pick"; "start controls offer only catalog levels and the choices show exactly the needed picks").
- roadmap-c14-fighter-ui.test.mjs, roadmap-c15-monk-ui.test.mjs, roadmap-c18-rogue-ui.test.mjs (each: "starting components show the live levels and the server scope, and choosing never defaults"; "real screen: class step, choices and summary follow the live catalog for ... only").
- roadmap-c06-barbarian-start2/3/45-ui.test.mjs, roadmap-c06-barbarian4-ui.test.mjs, roadmap-c10-berserker-ui.test.mjs ("real screen: choices and summary render for Barbarian 3-5 only"; Primal Knowledge, subclass, ASI).
- starting-armor-class-ui.test.mjs ("every Armor Class the creation screen shows goes through StartingArmorClass"); roadmap-c10-starting-equipment-ui.test.mjs.
Spell-name display (play screens, share libs, not step 5): spell-preparation.test.mjs ("spell names: Turkish where a catalog has one, else the English id; server catalog first"; "D-043 ..."), tr-names.test.mjs.
Many of these assert on source text and test ids, so a redesign must keep these `data-testid` values or rewrite the tests with it: checkbox-class-skill-*, checkbox-species-skill-*, checkbox-expertise-skill-*, fighting-style-*, section-species-bonus-skills, section-expertise-skills, spell-selection-heading, status-skills-unavailable, button-retry-skills, status-fighting-styles-unavailable, button-retry-fighting-styles, paladin-prepared-N, paladin-style-choice, paladin-cantrip-N, paladin-subclass, paladin-asi-choice, paladin-asi-confirm, {fighter|monk|rogue|barbarian}-subclass / -asi-choice / -asi-confirm, barbarian-primal-skill, starting-level4-cantrips, starting-level5-prepared, starting-asi-choice, starting-con-plus-two, starting-equipment-limits, *-starting-level, *-starting-scope.
Park (BA, 2026-11-16): class names disagree. Engine catalog name_tr: Rogue "Hırsız", Wizard "Büyücü / İlimci", Cleric "Ruhban"; the UI higher-start texts say "Düzenbaz", and the Wizard note says "Sihirbaz". content/names/tr_names.json has no class names. The v0 and A drafts use the engine names; BA picks one.
