// The owner's first browser play (31 Oct 2026): the UI items, rendered from the real components.
import assert from 'node:assert/strict';
import { readGameBrowserSource } from './helpers/read-game-browser-source.mjs';
import { readFile } from 'node:fs/promises';
import path from 'node:path';
import { after, before, test } from 'node:test';

process.env.PORT ||= '4181';
process.env.BASE_PATH ||= '/';
delete process.env.REPL_ID;

let vite;
let React;
let render;
let levelUp;

before(async () => {
  const { createServer } = await import('vite');
  vite = await createServer({
    configFile: path.join(process.cwd(), 'vite.config.ts'),
    server: { middlewareMode: true },
    appType: 'custom',
    logLevel: 'silent',
  });
  levelUp = await vite.ssrLoadModule('/src/components/level-up-controls.tsx');
  React = await import('react');
  const { renderToStaticMarkup } = await import('react-dom/server');
  render = (type, props) => renderToStaticMarkup(React.createElement(type, props));
});

after(async () => {
  await vite?.close();
});

test('the level button only exists once a level has really been earned', () => {
  assert.equal(levelUp.levelUpEarned({ level: 3, progression_level: 3 }), false);
  assert.equal(levelUp.levelUpEarned({ level: 1 }), false);
  assert.equal(levelUp.levelUpEarned({ level: 4, progression_level: 3 }), true);
  assert.equal(levelUp.levelUpEarned({ level: 2 }), true);
  assert.equal(levelUp.levelUpEarned(null), false);
});

test('a blocked level check speaks Turkish, never a raw code, and Kapat is its own button', () => {
  const html = render(levelUp.LevelUpChoices, {
    preview: { status: 'blocked', reason: 'level_not_earned' },
    draft: { cantrip: '', preparedSpell: '', confirmed: false },
    onChange() {}, onConfirm() {}, onCancel() {},
  });
  assert.doesNotMatch(html, /level_not_earned/);
  assert.match(html, /Henüz yeni bir seviye kazanmadın\./);
  assert.match(html, /<button[^>]*class="dnd-button secondary"[^>]*>Kapat<\/button>/);
});

test('the starting level sits above the class cards in its own marked block, not under the feature list', async () => {
  const source = await readFile('src/components/creation-steps/class-step.tsx', 'utf8');
  const block = source.indexOf('data-testid="starting-level-block"');
  const control = source.indexOf('<FighterStartingLevelControl', block);
  const cards = source.indexOf('cc-cards-grid cc-portrait-grid');
  assert.ok(block > 0 && block < control && control < cards, 'level block, then the control, then the class cards');
  const css = await readFile('src/components/character-creation-screen.css', 'utf8');
  assert.match(css, /\.cc-starting-level select[^}]*min-height:\s*44px/);
});

// Replaced by plan part A (owner decision, 2026-11-12): the "Seviye N" label and the header caption are gone.
// Boundary change, same strictness: the level is chosen in the start step, not repeated in the heading.
test('the wizard heading carries no level label or header caption', async () => {
  const source = await readFile('src/components/character-creation-screen.tsx', 'utf8');
  assert.match(source, /<div className="cc-label">Karakter Defteri<\/div>/);
  assert.doesNotMatch(source, /Karakter Defteri · Seviye/);
  assert.doesNotMatch(source, /cc-header-caption/);
  assert.doesNotMatch(source, /D&D 2024 Kuralları ile Karakter Yaratımı/);
});

test('the input is simply there: open at the start and still open after a turn', async () => {
  const source = readGameBrowserSource();
  // Task 3: there is no open/close state any more; only death closes the writing field.
  assert.doesNotMatch(source, /composerOpen|setComposerOpen|button-open-composer|button-close-composer/);
  assert.match(source, /const yazma = writingClosed \? null : \(/);
  // The turn result path (use-turn-send.ts): the old anchors here no longer existed, so the slice was empty; it is the real one now.
  const start = source.indexOf('const stillVisible = activeSessionRef.current === sessionId;');
  const end = source.indexOf('if (stillVisible) setLevelUpCard(', start);
  assert.ok(start >= 0 && end > start, 'the turn result path is found');
  assert.doesNotMatch(source.slice(start, end), /writingClosed|blur\(\)/, 'a turn result never closes or blurs the writing field');
});

test('the composer does not grab focus when the page loads, so a phone keyboard stays down', async () => {
  const source = readGameBrowserSource();
  // Task 3: the field takes focus only from a drafted move or after a send on a keyboard device, never on mount.
  const column = source.slice(source.indexOf('export function StoryColumn'));
  const focusCalls = column.match(/messageInputRef\.current\?\.focus\([^)]*\)/g) ?? [];
  assert.deepEqual(focusCalls, ['messageInputRef.current?.focus({ preventScroll: true })', 'messageInputRef.current?.focus()']);
  assert.match(column, /if \(wasSending\.current && !sending && desktopEnterSupported && document\.activeElement === document\.body\) \{\s*messageInputRef\.current\?\.focus\(\{ preventScroll: true \}\);/);
  assert.match(column, /setMessage\(text\);\s*messageInputRef\.current\?\.focus\(\);/);
  assert.doesNotMatch(source, /autoFocus/);
});
