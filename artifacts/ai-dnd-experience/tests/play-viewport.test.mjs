import assert from 'node:assert/strict';
import { readGameBrowserSource } from './helpers/read-game-browser-source.mjs';
import { storyFollowHarness } from './helpers/story-follow-harness.mjs';
import { readFile } from 'node:fs/promises';
import path from 'node:path';
import { after, before, test } from 'node:test';
import ts from 'typescript';
import { clippedControlOverflow, keyboardInset, transcriptFollowsBottom } from '../src/lib/play-viewport.ts';

process.env.PORT ||= '4183';
process.env.BASE_PATH ||= '/';
delete process.env.REPL_ID;

let vite;
let renderTranscript;

before(async () => {
  const { createServer } = await import('vite');
  vite = await createServer({
    configFile: path.join(process.cwd(), 'vite.config.ts'),
    server: { middlewareMode: true },
    appType: 'custom',
    logLevel: 'silent',
  });
  const React = await import('react');
  const { renderToStaticMarkup } = await import('react-dom/server');
  const transcript = await vite.ssrLoadModule('/src/components/campaign-transcript.tsx');
  renderTranscript = (entries, resultCue = '') => renderToStaticMarkup(React.createElement(transcript.Transcript, {
    entries,
    scrollRef: React.createRef(),
    onScroll: () => {},
    resultCue,
  }));
});

after(async () => {
  await vite?.close();
});

const skill = {
  skill: 'Stealth',
  ability: 'dexterity',
  d20: 8,
  ability_modifier: 1,
  proficiency_modifier: 2,
  total_modifier: 3,
  total: 11,
  dc: 15,
  outcome: 'failure',
  difficulty: 'medium',
  proficient: true,
};

test('history reading does not follow the bottom; the bottom still follows', () => {
  assert.equal(transcriptFollowsBottom(true), true);
  assert.equal(transcriptFollowsBottom(false), false);
});

test('keyboard inset is the covered bottom and never negative', () => {
  assert.equal(keyboardInset(800, 430, 0), 370);
  assert.equal(keyboardInset(800, 800, 0), 0);
  assert.equal(keyboardInset(800, 900, 20), 0);
});

test('keyboard recovery respects the clipping container as well as the viewport', () => {
  assert.equal(clippedControlOverflow(580, 500, 640), 80);
  assert.equal(clippedControlOverflow(580, 700, 430), 150);
  assert.equal(clippedControlOverflow(420, 500, 640), 0);
  assert.equal(clippedControlOverflow(580, Number.NaN, 640), 0);
});

test('a validated own turn preserves the reader position and marks a new response when needed', async () => {
  const source = readGameBrowserSource();
  const ast = ts.createSourceFile('game-browser.tsx', source, ts.ScriptTarget.Latest, true, ts.ScriptKind.TSX);
  let submit = '';
  const visit = node => {
    if (ts.isVariableDeclaration(node) && ts.isIdentifier(node.name) && node.name.text === 'submitTurn') submit = node.getText(ast);
    ts.forEachChild(node, visit);
  };
  visit(ast);
  const guard = submit.indexOf('if (!startedOperation) return;');
  const send = submit.indexOf('void playGameTurn(');
  assert.ok(guard >= 0 && send > guard);
  assert.match(submit, /const wasFollowingResponse = transcriptFollowsBottom\(wasAtBottom\.current\)/);
  assert.match(submit, /setNewResponseEntryIndex\(wasFollowingResponse \? null : next\.length - 1\)/);
});

test('transcript keeps player then narration order, the recorded roll, and a focus-free result cue', () => {
  const html = renderTranscript([
    { kind: 'player', text: 'Kapıya bakıyorum.' },
    { kind: 'narration', text: 'Kapı kilitli.', skillCheckResult: skill },
  ], 'Yeni sonuç geldi. 2');
  const playerAt = html.indexOf('data-testid="transcript-player-0"');
  const narrationAt = html.indexOf('data-testid="transcript-narration-1"');
  assert.ok(playerAt >= 0 && narrationAt > playerAt);
  assert.match(html, /Kapıya bakıyorum\./);
  assert.match(html, /Kapı kilitli\./);
  // Task 3: the roll is a margin note with the engine's die; the full check sits behind its button.
  assert.match(html, /Gizlilik zarı 11, zorluk 15\. Başaramadın\./);
  assert.match(html, /aria-label="d20 zarı: 8"/);
  assert.match(html, /<dt>Kullanılan D20<\/dt><dd>8<\/dd>/);
  assert.match(html, /<dt>Sonuç<\/dt><dd>Başarısız<\/dd>/);
  assert.match(html, /<dt>Zorluk<\/dt><dd>Orta, DC 15<\/dd>/);
  assert.doesNotMatch(html.replace(/<div><dt>Zorluk<\/dt><dd>[^<]*<\/dd><\/div>/, ''), /DC\s*\d/i);
  assert.match(html, /aria-live="polite"/);
  assert.match(html, /Yeni sonuç geldi\. 2/);
  assert.doesNotMatch(html, /autofocus|tabIndex=\{0\}|focus\(\)/);
});

// Task 3: the old .play-shell rules matched no element after the book (Task 2); the same claims now hold on the book.
test('the book locks its pages to the screen, scrolls the story inside them, and lets the book scroll above the keyboard', async () => {
  const book = await readFile('src/pages/game/kitap-oyun.css', 'utf8');
  const kit = await readFile('src/components/kitap/kitap.css', 'utf8');
  const root = book.match(/\.kitap-oyun \{([^}]*)\}/)[1];
  // Narrow, short and zoomed screens: the book itself scrolls; it shrinks by the on-screen keyboard, never pads under it.
  assert.match(root, /height: calc\(100dvh - var\(--keyboard-inset, 0px\)\);/);
  assert.match(root, /overflow-y: auto;/);
  assert.match(root, /overflow-x: clip;/);
  assert.doesNotMatch(book, /padding-bottom: var\(--keyboard-inset/);
  // The story text, the player's lines and the writing field keep their reading sizes from the book tokens.
  assert.match(book, /\.kitap-oyun \.story-text \{ font-size: var\(--govde\); line-height: 1\.55;/);
  assert.match(kit, /\.kitap-soz \{[^}]*font-size: var\(--el\);/);
  const field = kit.match(/\.kitap-yaz-girdi \{([^}]*)\}/)[1];
  for (const rule of [/font-size: calc\(var\(--el\) \* 1\.09\);/, /max-height: 40dvh;/, /min-width: 0;/, /flex: 1 1 auto;/, /overflow-y: auto;/]) assert.match(field, rule);
  // The pickers above the field wrap and shrink instead of pushing the page wider.
  assert.match(book, /\.kitap-yazma-ust \{[^}]*flex-wrap: wrap;/);
  assert.match(book, /\.kitap-yazma-ust > \[data-testid\^="select-"\] \{ flex: 0 1 14rem; min-width: 0; \}/);
  // The story box owns its scroll: no height cap, never overflow visible.
  assert.match(book, /\.kitap-oyun \.transcript-scroll \{ flex: 1 1 0; min-height: 0; max-height: none; overflow-y: auto;/);
  assert.doesNotMatch(book, /\.transcript-scroll \{[^}]*max-height:\s*(18|30)dvh/);
  assert.doesNotMatch(book, /\.transcript-scroll \{[^}]*overflow: visible/);
  assert.match(book, /\.kitap-oyun-akis \{[^}]*min-height: 120px;/);
  // Tap targets: the book's controls are 44px.
  assert.match(await readFile('src/index.css', 'utf8'), /--dokunma: 44px;/);
  assert.match(book, /\.kitap-zar-notu-dugme \{[^}]*min-height: var\(--dokunma\);/);
  const viewport = await readFile('index.html', 'utf8');
  assert.match(viewport, /interactive-widget=resizes-content/);
  assert.doesNotMatch(viewport, /maximum-scale|user-scalable\s*=\s*no/);
  assert.doesNotMatch(book, /cc-point-buy|cc-method-tab|opening-screen|reveal-screen/);
  const creation = await readFile('src/components/character-creation-screen.css', 'utf8');
  assert.match(creation, /\.cc-point-buy-bar,\s*\.cc-roll-bar \{[^}]*background: color-mix\(in srgb, var\(--unw-accent-light\) 14%, var\(--unw-surface\)\)/s);
});

test('the play screen fixture renders GameBrowser and does not touch auth', async () => {
  const fixture = await readFile('tests/play-screen-fixture/main.tsx', 'utf8');
  assert.match(fixture, /import GameBrowser from "@\/pages\/game-browser"/);
  assert.match(fixture, /ui-fixture-not-backend/);
  assert.doesNotMatch(fixture, /ClerkProvider|clerk-access|VITE_CLERK/);
  const app = await readFile('src/main.tsx', 'utf8');
  assert.match(app, /ClerkProvider/);
  assert.doesNotMatch(app, /play-screen-fixture/);
});

test('this package keeps the mode buttons and the existing turn submission path', async () => {
  const page = readGameBrowserSource();
  // Task 3: the three modes are the writing field's own row (kit YazmaAlani), mapped both ways to the turn modes.
  assert.match(page, /<YazmaAlani kip=\{KIP_ESLEME\[interactionMode\]\} kipDegisince=\{\(kip\) => setInteractionMode\(HAMLE_TURU\[kip\]\)\}/);
  const kit = await readFile('src/components/kitap/yazma-alani.tsx', 'utf8');
  assert.match(kit, /\{ deger: 'yap', etiket: 'yap' \}/);
  assert.match(kit, /\{ deger: 'soyle', etiket: 'söyle' \}/);
  assert.match(kit, /\{ deger: 'sor', etiket: 'anlatıcıya sor' \}/);
  const hikaye = await readFile('src/lib/kitap-hikaye.ts', 'utf8');
  assert.match(hikaye, /KIP_ESLEME: Record<InteractionMode, YazmaKipi> = \{ do: 'yap', say: 'soyle', ask_dm: 'sor' \}/);
  assert.match(page, /getTurnInteractionMetadata\(/);
  assert.match(page, /action_id: actionId/);
  assert.match(page, /submitTurn\(message, undefined, interactionMode\)/);
  assert.match(page, /onDraft=\{\(text, mode = 'do', targetId\) =>/);
  assert.match(page, /setInteractionMode\(mode\)/);
  assert.match(page, /setMessage\(text\); hikayeyeDon\(\);/);
  assert.match(page, /getElementById\('player-message'\)/);
  assert.doesNotMatch(page, /interaction_mode:\s*undefined/);
});


test('the writing field cannot cover the story: it sits in the page column, and the scene area scrolls with the story', async () => {
  const book = await readFile('src/pages/game/kitap-oyun.css', 'utf8');
  const kit = await readFile('src/components/kitap/kitap.css', 'utf8');
  // The writing field's slot is a plain item at the page foot: it takes its own height, it is never laid over the flow.
  assert.match(book, /\.kitap-hikaye-yuva\[data-yuva="yazma"\] \{ flex: 0 0 auto; \}/);
  for (const selector of ['.kitap-hikaye-yuva', '.kitap-hikaye-parcalari', '.kitap-yazma', '.kitap-yazma-ust']) {
    for (const [, body] of book.matchAll(new RegExp(`${selector.replace(/[.[\]"^=]/g, '\\$&')}[^{]*\\{([^}]*)\\}`, 'g'))) {
      assert.doesNotMatch(body, /position:\s*(fixed|absolute|sticky)/, selector);
    }
  }
  assert.doesNotMatch(kit.match(/\.kitap-yaz \{([^}]*)\}/)[1], /position:\s*(fixed|absolute|sticky)/);
  // The scene area (action area) is inside the story's own scroll box, which scrolls; the page slot clips the rest.
  assert.match(book, /\.kitap-oyun \.transcript-scroll \{[^}]*overflow-y: auto/);
  assert.match(book, /\.kitap-oyun-sayfa \{[^}]*overflow: hidden/);
  const page = readGameBrowserSource();
  assert.match(page, /className="story-scene-context"[^>]*aria-label="Sahne bilgileri"/);
  assert.match(page, /akis\('sag', yuva\('islem', islemParcasi\)\)/);
});

test('overflow stays inside the page and the writing field can wrap on a phone', async () => {
  const book = await readFile('src/pages/game/kitap-oyun.css', 'utf8');
  const kit = await readFile('src/components/kitap/kitap.css', 'utf8');
  assert.match(book, /\.kitap-oyun-sayfa \{[^}]*min-height: 0;[^}]*overflow: hidden/);
  assert.match(book, /\.kitap-oyun \{[^}]*overflow-x: clip;/);
  assert.match(kit, /\.kitap-yaz \{[^}]*display: flex; flex-direction: column;/);
  assert.match(book, /\.kitap-yazma-ust \{[^}]*flex-wrap: wrap;/);
  // On the phone Gönder becomes a 44px key so the field keeps its line (kit, max-width 767px).
  assert.match(kit, /@media \(max-width: 767px\) \{[\s\S]*?\.kitap-yaz \.kitap-dugme-ana \{ width: var\(--dokunma\); padding: 0; \}/);
});


test('transcript follow-bottom ends at the answer rather than a decorative tail', () => {
  const html = renderTranscript([{ kind: 'narration', text: 'Son cevap tamamen okunmalı.' }]);
  assert.match(html, /aria-description="Anlatı ve oyuncunun özgün sözleri tek akışta"/);
  assert.doesNotMatch(html, /class="reader-note"/,
    'a trailing note must not push a short answer above the small transcript viewport');
  // S3: the only thing after the answer text is the inline, empty, aria-hidden quill tip inside the same paragraph (no block, no height).
  assert.match(html, /Son cevap tamamen okunmalı\.<span class="ink-tip" data-testid="ink-tip" aria-hidden="true"><\/span><\/p><\/div><\/div><\/div><button/);
});


test('height-only transcript resize keeps the previously followed last line visible', async (t) => {
  const h = await storyFollowHarness(); h.resize(59);
  t.diagnostic(`FOLLOW_TRACE height-only ${JSON.stringify(h.trace)}`);
  assert.equal(h.node.scrollHeight - h.node.scrollTop - h.node.clientHeight, 0);
});
test('layout scroll arriving before ResizeObserver cannot turn following into history reading', async (t) => {
  const h = await storyFollowHarness(); h.resize(59, 375, 420, true);
  t.diagnostic(`FOLLOW_TRACE scroll-before-observer ${JSON.stringify(h.trace)}`);
  assert.equal(h.context.wasAtBottom.current, true);
  assert.equal(h.node.scrollHeight - h.node.scrollTop - h.node.clientHeight, 0);
});
test('document movement cannot revoke following inside an independently scrolling transcript', async () => {
  const h = await storyFollowHarness(); h.node.clientHeight = 59; h.documentScroll();
  assert.equal(h.context.wasAtBottom.current, true);
});
test('wrapping growth keeps following but never drags a history reader to the bottom', async () => {
  for (const following of [true, false]) {
    const h = await storyFollowHarness({ following }); h.resize(220, 320, 700, true);
    assert.equal(h.context.wasAtBottom.current, following);
    assert.equal(h.node.scrollTop, following ? 480 : 200);
  }
});
test('height-only resize preserves the explicit history-reading position', async () => {
  const h = await storyFollowHarness({ following: false }); h.resize(59, 375, 420, true);
  assert.equal(h.context.wasAtBottom.current, false); assert.equal(h.node.scrollTop, 200);
});
test('actual transcript scroll still opts out and back into following', async () => {
  const h = await storyFollowHarness(); h.userScroll(0);
  assert.equal(h.context.wasAtBottom.current, false);
  h.resize(59); assert.equal(h.node.scrollTop, 0);
  h.userScroll(361); assert.equal(h.context.wasAtBottom.current, true);
  h.resize(100); assert.equal(h.node.scrollTop, 320);
});

test('browser scroll clamping after ResizeObserver preserves history intent until a real user scroll', async () => {
  const h = await storyFollowHarness({ following: false }); h.resize(375);
  // Browser clamps scrollTop when the scrolling box grows, then delivers scroll.
  h.context.scroll({ currentTarget: h.node });
  assert.equal(h.node.scrollTop, 45);
  assert.equal(h.context.wasAtBottom.current, false);
  h.resize(220); h.userScroll(0);
  assert.equal(h.context.wasAtBottom.current, false);
  h.userScroll(200); assert.equal(h.context.wasAtBottom.current, true);
});

test('a growing transcript box that clamps a following reader up to the bottom keeps following', async () => {
  const h = await storyFollowHarness();
  h.resize(375); // the box grows: scrollTop is clamped from 200 up to 45, which is the bottom
  assert.equal(h.node.scrollTop, 45);
  assert.equal(h.context.wasAtBottom.current, true, 'a clamp is not the reader leaving the bottom');
  h.context.scroll({ currentTarget: h.node }); // the clamp's own scroll event
  assert.equal(h.context.wasAtBottom.current, true);
  h.resize(375, 375, 600); // a new answer arrives
  assert.equal(h.node.scrollTop, 225, 'the new answer is still followed');
});

// D-082, PR #39 revert. Recorded in Chrome when the viewport changed after the play screen was drawn
// (764x485 -> 390x844): the browser left the view 202 px above the bottom and the reader touched nothing.
for (const scrollFirst of [false, true]) {
  test(`a viewport resize that leaves a following reader above the bottom keeps following (${scrollFirst ? 'scroll event' : 'ResizeObserver'} first)`, async () => {
    const h = await storyFollowHarness();
    h.resize(154, 178, 8715); h.context.scroll({ currentTarget: h.node }); // drawn in the small window and followed
    assert.equal(h.node.scrollTop, 8561);
    h.node.clientHeight = 359; h.node.clientWidth = 352; h.node.scrollHeight = 3772;
    h.node.scrollTop = 3211; // the browser's own move during the resize
    h.resize(359, 352, 3772, scrollFirst);
    h.context.scroll({ currentTarget: h.node }); // the queued scroll event
    assert.equal(h.context.wasAtBottom.current, true, 'a layout move is not the reader leaving the bottom');
    assert.equal(h.node.scrollTop, 3413, 'the latest narration stays in view');
  });
}

// D-082 part 2: the reader's own scroll is theirs even when layout changes in the same frame.
test('a reader wheel scroll away from the bottom that lands with a one-pixel layout change is not undone', async () => {
  const h = await storyFollowHarness();
  h.resize(220, 375, 4075); h.context.scroll({ currentTarget: h.node }); // followed to the bottom
  assert.equal(h.node.scrollTop, 3855);
  h.readerInput('wheel'); h.node.clientHeight = 219; h.node.scrollTop = 160; // header grew 1 px while the reader scrolled up
  h.context.scroll({ currentTarget: h.node });
  assert.equal(h.context.wasAtBottom.current, false, 'the reader left the bottom');
  assert.equal(h.node.scrollTop, 160, 'the story is not thrown back to the bottom');
  h.resize(219, 375, 4240); // a result card opens
  assert.equal(h.node.scrollTop, 160, 'opening a card does not move the reader');
});
test('the same move without any reader input is still layout and keeps following', async () => {
  const h = await storyFollowHarness();
  h.resize(220, 375, 4075); h.context.scroll({ currentTarget: h.node });
  h.node.clientHeight = 219; // G1.7 (D-088): a 1 px layout change explains a view that stays 1 px off the bottom; a jump to 160 it does not
  h.context.scroll({ currentTarget: h.node });
  assert.equal(h.context.wasAtBottom.current, true);
  assert.equal(h.node.scrollTop, 3856);
});
test('reader input that is long past does not claim a later layout scroll', async () => {
  const h = await storyFollowHarness();
  h.resize(220, 375, 4075); h.context.scroll({ currentTarget: h.node });
  h.readerInput('touchmove'); h.wait(2000);
  h.node.clientHeight = 219; // G1.7 (D-088): same as above, the layout change must explain the position
  h.context.scroll({ currentTarget: h.node });
  assert.equal(h.context.wasAtBottom.current, true);
});
