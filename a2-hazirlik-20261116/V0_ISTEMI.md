# A2.2 v0 istemi (taslak B) — 16 Kasım 2026

Karar dayanağı: K31 (A2.2 iki taslak: A Opus, B v0), K32 (v0 paketi), K33 (koddan önce taslak, Kadir onaylar).

## Kadir için kullanım (sırayla)

1. v0.dev'de yeni sohbet aç.
2. Şu 6 dosyayı ekle (hepsi `C:\Users\Kadir\Desktop\AI-DND-b01-isolated\a2-hazirlik-20261116\v0-paket\` içinde):
   - `kitap-tema-degiskenleri.css` (oyunun renk, yazı ve boşluk değişkenleri)
   - `09-kurulum-gece-1440.png`, `10-kurulum-gunduz-1440.png` (kitap hedef resmi)
   - `bugun-SS4.png`, `bugun-SS5.png`, `bugun-SS6.png` (bugünkü kötü hâl)
3. Aşağıdaki "İSTEM" bloğunun tamamını kopyala, yapıştır, gönder.
4. v0 bitirince sağ üstten kodu ZIP olarak indir. ZIP'i şu klasöre koy: `C:\Users\Kadir\Desktop\AI-DND-b01-isolated\a2-hazirlik-20261116\v0-cikti\tur-1\`. Bana "v0 tur 1 hazır" yaz.
5. En çok 3 tur. Düzeltme gerekirse "DÜZELTME" bloğunu kullan; her turun ZIP'i `tur-2`, `tur-3` klasörüne.

Bu paketten başka bir şey gönderme (motor kodu, kayıt, anahtar, içerik dosyası yok). Başka bir şey gerekirse önce bana sor.

İstem İngilizce; v0 İngilizceyi daha iyi uyguluyor. Ekrandaki bütün yazılar Türkçe. Özeti: kitap görünümlü "5. adım: Beceriler ve Büyü" ekranı; seçilen kartta balmumu damga; çakışan seçenek soluk ve nedeni yanında; uyarı ilgili bölümün yanında; İngilizce ve "sunucu" kelimesi yok; 3 tema; 1440 ve 390 genişlik; dört örnek senaryo.

Bilerek koyduğum örnek veri: 27 Şövalye büyüsünün Türkçe adı (SS4'te zaten görünen liste), uydurma Büyücü büyü adları ve kısa uydurma açıklamalar. Gerçek oyun verisi bağlanırken değişir.

## İSTEM

```text
Build a static, front-end-only draft of ONE screen of a dark-fantasy solo RPG called "Unwritten": step 5 of character creation, "Beceriler & Büyü" (skills and spells). This is a design draft for the owner to choose between two designs; it is not wired to any backend.

ATTACHMENTS
- kitap-tema-degiskenleri.css: the game's real design tokens (colors, fonts, spacing, shadows). Use ONLY these CSS variables for color, font and spacing. No hex/rgb/hsl literals, no Tailwind palette colors (no bg-amber-500 etc.). Tailwind arbitrary values like bg-[var(--sayfa)] or text-[color:var(--murekkep)] are fine.
- 09-kurulum-gece-1440.png and 10-kurulum-gunduz-1440.png: the TARGET look. An open book on a desk: left page and right page, paper texture, ink text, handwriting accents, wax seals, ribbon bookmark. Match this mood and structure.
- bugun-SS4.png, bugun-SS5.png, bugun-SS6.png: TODAY's screen. The owner called it "all plain text, no design, disgraceful". Use them only to see what content the screen must hold and what NOT to do.

THEMING
Wrap the whole screen in a root element with data-kitap-tema="gunduz" | "gece" | "karanlik" (day / night / dark) and data-kitap-el="a" | "b" | "c" (three handwriting fonts). The CSS file switches all variables from these attributes. All three themes must look right.

TECH CONSTRAINTS (the draft will be ported into an existing Vite + React + Tailwind 4 app)
- React + TypeScript + Tailwind only. shadcn/ui components only from this list: card, checkbox, toggle-group, toggle, badge, tabs, select, field, label, tooltip, collapsible, button, input, radio-group, scroll-area, skeleton, separator. Icons: lucide-react.
- No Next.js-specific imports (no next/image, next/font, next/link, server components). No other npm packages. No network calls, no localStorage. All data is local mock data in a separate file.
- Never use raw browser <select>, raw <input type="checkbox">, or alert().
- Output: one screen component (e.g. SkillsSpellsStep.tsx), one mock-data file, plus a small demo wrapper page.

LANGUAGE RULES (strict)
- Every visible string is Turkish. No English word anywhere on screen: not "cantrip", "Fighting Style", "Ability Score Improvement", "Metamagic", "Strength", "+2 strength", class or subclass English names.
- Never show the word "sunucu" (server) or any technical wording. Write as a book narrator would.
- Spell names are Turkish only. Do NOT show the English name in parentheses (today's "Kutsama (Bless)" is a complaint).
- Ability names: Kuvvet (KUV), Çeviklik (ÇEV), Dayanıklılık (DAY), Zekâ (ZEK), Bilgelik (BİL), Karizma (KAR).

PAGE STRUCTURE (1440 px wide)
- Top: the creation step strip, 8 steps, single row: 1. Tür, 2. Sınıf, 3. Geçmiş, 4. Yetenekler, 5. Beceriler & Büyü (active), 6. Ekipman, 7. Kimlik, 8. Onay. Earlier steps look done; later steps look locked.
- Left page of the book = character summary ("Karakter özeti"): Sınıf, Geçmiş, Tür, hit die, six ability scores, Can / Zırh / İnisiyatif / Hız, chosen skills, and (new) the spells chosen so far as a short handwritten list. Values that are only computed on final creation show a short "Oluşturunca hesaplanır" (never overflowing; today a long phrase overflows the column).
- Right page = the step content: small label "Adım 5", heading "Beceriler, Büyüler ve Sınıf Seçimleri", one literary line "Sınıfına tanınan becerileri ve varsa büyülerini seç.", then the blocks below in order.
- Bottom of the right page: "Önceki Adım" and "Sonraki Adım". When the step is incomplete, "Sonraki Adım" is disabled AND a line beside it names what is missing (e.g. "Eksik: Uzmanlık 1/2"); clicking that line scrolls to and highlights the block. Every block also shows its own message inline; nothing is reported only at the page bottom.

SELECTION CARDS (core of the design; replaces bare checkboxes)
- Each skill, spell or option is a small paper card (name, optional one-line description, optional small tag). The whole card is the toggle; keyboard Space/Enter toggles it; visible focus ring.
- Selected card: a red wax seal stamp pressed in its corner + a thicker ink frame + screen-reader text "seçildi". Draw a simple placeholder seal (it will be swapped for the game's own seal drawing).
- Each block heading has a counter like "2 / 2 seçildi" that turns to a "tamam" ink tone when complete.
- When the block limit is full, the remaining cards stay visible but faded, and one line under the heading says "Sınır doldu. Değiştirmek için seçtiğin birini kaldır." Extra clicks never fail silently.
- A conflicting option (already chosen at another level, or already owned) stays visible but faded, with the reason written next to it on the card, e.g. "1. seviyede zaten seçtin" or "Geçmişinden geliyor". It cannot be selected.
- Locked owned items (from background or species) look owned but locked, with the tag "Geçmişten" or "Türden".
- Spells that are not yet active in the game get one small badge "Henüz oyunda işlemiyor"; explain it ONCE at the top of the block, never repeat a sentence on every card (today 23 of 27 cards repeat the same sentence).

LONG LISTS
- A spell block with 16+ options gets: a search field ("Büyü ara"), a toggle-group filter "Hepsi / Oyunda işleyenler / Seçtiklerin", and a responsive grid (3 columns at 1440, 1 column at 390). No inner scroll trap; the page scrolls.

BLOCKS (render only those the scenario needs)
1. Sınıf Becerileri: pick N from the class list. Background skills appear locked with "Geçmişten".
2. Tür Becerileri: only for Human (1) or Half-Elf (2): pick from all 18 skills.
3. Uzmanlık: only Rogue at level 1: pick 2 from skills the character already owns. Helper: "Yalnız usta olduğun becerilerden seç; bu becerilerde ustalık bonusun iki katına çıkar." If one is missing: "Uzmanlık için 2 beceri seçmelisin (1/2)".
4. Dövüş Tarzı (Fighter, and Paladin from level 2): radio-style cards, exactly one.
5. Büyü Sözleri (cantrips): pick N.
6. 1. Seviye Büyüler: pick N. Heading and one-line note vary by class (see scenarios).
7. Higher start levels (2-5): one section per level with a clear handwritten level heading ("2. seviye", "3. seviye"...), each with its own picks. Styled like the rest of the book, never bare form controls.
8. Yetenek Puanı Artışı (level 4): choose "Bir yeteneğe +2" or "İki farklı yeteneğe +1" (toggle-group), then the abilities as cards showing current score and the result (e.g. "KUV 15 → 17"), cap 20 (a card that would exceed 20 is faded with "En çok 20 olabilir"). Then a confirmation card whose sentence is grammatical: "Kuvvet +2 artışını onaylıyorum." Before any pick: "Önce bir artış seç." Never "ASI seçimi yapılmadı seçimini onaylıyorum".
9. A short scope note for higher starts, in book voice: "Bu seviyede 6 özellik oyunda işliyor, 3 özellik henüz tam işlemiyor. Can ve deneyim puanı oluşturunca hesaplanır."

STATES (all reachable from the demo wrapper)
- Normal (each scenario below), nothing selected yet, limit full, conflict shown, step complete.
- Loading: skeleton cards in the book style.
- Error: "Büyü listesi yüklenemedi." with a "Yeniden dene" button, inside the block, rest of the page still usable.
- Class with no spells (Barbarian): no spell blocks, one quiet line "Barbarın büyüsü yok; bu adımda yalnız becerilerini seçersin."

DEMO WRAPPER (draft-only, visually separate, small, top-right, collapsible; label "Taslak denetimi")
- Scenario: Şövalye 1. seviye / Şövalye 5. seviye / Büyücü 1. seviye / Hırsız 1. seviye / Barbar 1. seviye
- Theme: Gündüz / Gece / Karanlık; Handwriting: A / B / C
- State: Normal / Yükleniyor / Liste yüklenemedi

MOCK DATA
Skills (18): Akrobasi, Hayvan Terbiyesi, Arkana, Atletizm, Kandırma, Tarih, İçgörü, Gözdağı, Soruşturma, Tıp, Doğa, Algı, Gösteri, İkna, Din, El Çabukluğu, Gizlilik, Hayatta Kalma.

Scenario "Şövalye 1. seviye" (Paladin; species İnsan → 1 Tür Becerisi; background Asker grants Atletizm, Gözdağı):
- Sınıf Becerileri: pick 2 of Atletizm, İçgörü, Gözdağı, Tıp, İkna, Din.
- No cantrips. Spell block heading "1. Seviye Hazırlanan Büyüler", note "Büyü yuvası harcayarak yapılan güçlü büyüler.", pick 2 of these 27: Kutsama, Yara İyileştirme, Emir, Zorunlu Düello, İyi ve Kötüyü Sezme, Büyü Sezme, Zehir ve Hastalık Sezme, İlahi Lütuf, İlahi Darbe, Kahramanlık, İyilik ve Kötülüğe Karşı Koruma, Yiyecek ve İçecek Arındırma, Dağlayan Darbe, İnanç Kalkanı, Gürleyen Darbe, Gazaplı Darbe, Yardım, At Çağırma, Huzurlu Dinlenme, Küçük Onarım, Nesne Bulma, Büyülü Silah, Şifa Duası, Zehirden Korunma, Parlayan Darbe, Koruyucu Bağ, Doğruluk Alanı.
- Only Kutsama, Yara İyileştirme, İlahi Lütuf, İnanç Kalkanı work in game (give each a one-line Turkish description you write); the other 23 carry the "Henüz oyunda işlemiyor" badge and no description.

Scenario "Şövalye 5. seviye": everything above, plus:
- 2., 3., 4., 5. seviye: one extra prepared spell each, from the same 27. A spell chosen at level 1 or an earlier level is faded with "1. seviyede zaten seçtin" / "2. seviyede zaten seçtin". Pre-select Yara İyileştirme at level 1 so the conflict is visible at level 2.
- 2. seviye Dövüş Tarzı: Okçuluk, Savunma, Düello, Büyük Silah Dövüşü, Çift Silah Dövüşü, Kutsanmış Savaşçı. If Kutsanmış Savaşçı: pick 2 different Ruhban büyü sözleri from Rehberlik, Kutsal Alev, Işık, Ölümü Ertele, Mucize.
- 3. seviye Alt Sınıf: one option "Adanmışlık Yemini" (one option still looks like a choice card, preselected only if the user clicks).
- 4. seviye Yetenek Puanı Artışı with current scores KUV 15, ÇEV 10, DAY 14, ZEK 8, BİL 12, KAR 16.
- 5. seviye: no extra choice; say so in one line.
- Scope note as in block 9.

Scenario "Büyücü 1. seviye" (Wizard; background Bilge grants Arkana, Tarih):
- Sınıf Becerileri: pick 2 of Arkana, Tarih, İçgörü, Soruşturma, Tıp, Din, Doğa.
- Büyü Sözleri: pick 3 of Ateş Oku, Buz Işını, Büyü Eli, Işık, Küçük Marifet, Zehir Püskürtme, Şok Dokunuşu.
- Spell heading "Büyü Kitabına Eklenen 1. Seviye Büyüler", note "Bu seçimler büyü kitabına eklenir. Bu sürümde büyü hazırlama ve 1. seviye büyü yapma henüz açık değil.", pick 6 of Sihirli Füze, Kalkan, Uyku, Büyü Sezme, Yanan Eller, Sis Bulutu, Kılık Değiştirme, Tüy Düşüşü, Dilleri Anlama, Gürleyen Dalga. Write a one-line Turkish description for each.

Scenario "Hırsız 1. seviye" (Rogue; background Suçlu grants El Çabukluğu, Gizlilik):
- Sınıf Becerileri: pick 4 of Akrobasi, Atletizm, Kandırma, İçgörü, Gözdağı, Soruşturma, Algı, İkna, El Çabukluğu, Gizlilik.
- Uzmanlık: pick 2 from owned skills.
- No spell blocks (Rogue has none at level 1; show the quiet line like Barbarian's, worded for Hırsız).

Scenario "Barbar 1. seviye" (background Asker grants Atletizm, Gözdağı): Sınıf Becerileri pick 2 of Hayvan Terbiyesi, Atletizm, Gözdağı, Doğa, Algı, Hayatta Kalma; the no-spell line.

PHONE (390 px wide)
- One column. The left-page summary collapses into a "Karakter özeti" collapsible at the top of the page. Step strip stays one horizontally scrollable row. No horizontal page scroll. Cards one per row. Footer buttons full width, stacked.

QUALITY BAR
- Touch targets at least var(--dokunma) (44px). No text smaller than 12px. Visible keyboard focus everywhere. Respect prefers-reduced-motion (the seal may "press" with a short animation only when motion is allowed).
- No glassmorphism, no neon, no gradients that are not in the tokens, no generic dashboard look. It must feel like a handwritten book, not a web form.
```

## DÜZELTME (2. ve 3. tur)

```text
Revision <2|3> of 3. Keep everything that is not listed below. Fix only these, in order:
1. <Kadir'in notu>
2. <...>
Then re-check the LANGUAGE RULES and the PHONE section, and list in one short paragraph what you changed.
```

## Sonrası (benim işim; Kadir'in yapacağı bir şey yok)

- ZIP'i okurum, çalıştırmam. Bileşeni oyunun kendi uygulamasına, ayrı bir taslak worktree'de taşırım; yeni paket kurmam. v0'ın kendi damgası yerine A1'in `secim-damgasi` çizimi konur.
- Taslak A (Opus) ile aynı dört senaryoyu 1440 ve 390 genişlikte, üç temada görüntülerim; sekiz maddelik bitti tanımına göre ikisini yan yana koyarım; ayrı göz `ui-design-review:review` ile inceler. Seçim Kadir'in.
- Hiçbiri main'e gitmez. Kazanan yol, testleri ve gerçek veriyle A2.2'nin kodu olur (K33 onayından sonra).
