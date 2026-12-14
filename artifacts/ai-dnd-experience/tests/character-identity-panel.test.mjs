import assert from 'node:assert/strict';
import { readGameBrowserSource } from './helpers/read-game-browser-source.mjs';
import { mkdir, readdir, readFile, rm } from 'node:fs/promises';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
import { after, before, test } from 'node:test';

const pnpm = path.resolve(process.cwd(), '../../node_modules/.pnpm');
const esbuildDir = (await readdir(pnpm)).find((name) => name.startsWith('esbuild@'));
const esbuild = await import(pathToFileURL(path.join(pnpm, esbuildDir, 'node_modules/esbuild/lib/main.js')).href);

let renderNotes;
let buildDir;

before(async () => {
  buildDir = path.join(process.cwd(), 'node_modules/.cache/character-identity-panel');
  await mkdir(buildDir, { recursive: true });
  const outfile = path.join(buildDir, 'character-identity-notes.mjs');
  await esbuild.build({
    absWorkingDir: process.cwd(),
    entryPoints: ['src/components/character-identity-notes.tsx'],
    outfile,
    bundle: true,
    format: 'esm',
    platform: 'node',
    jsx: 'automatic',
    external: ['react', 'react/jsx-runtime', 'react/jsx-dev-runtime'],
  });
  const component = await import(pathToFileURL(outfile).href);
  const React = await import('react');
  const { renderToStaticMarkup } = await import('react-dom/server');
  renderNotes = (character) => renderToStaticMarkup(React.createElement(component.CharacterIdentityNotes, { character }));
});

after(async () => {
  if (buildDir) await rm(buildDir, { recursive: true, force: true });
});

function character(identity) {
  return {
    origin: undefined,
    appearance: undefined,
    personality: undefined,
    backstory: undefined,
    ...identity,
  };
}

function notes(html) {
  const start = html.indexOf('data-testid="character-identity-notes"');
  assert.ok(start >= 0);
  return html.slice(start);
}

test('stored identity text is shown in full and is not editable', () => {
  const appearance = `Görünüş ${'ı'.repeat(1000)}`;
  const backstory = `Geçmiş ${'ş'.repeat(2000)}`;
  const value = character({
    origin: '  Kuzey köyü, şığüöçİ  ',
    appearance,
    personality: 'Sakin ve ölçülü',
    backstory,
  });
  const before = JSON.stringify(value);
  const html = renderNotes(value);
  const section = notes(html);
  assert.equal(JSON.stringify(value), before);
  assert.match(section, /Köken/);
  assert.ok(section.includes('  Kuzey köyü, şığüöçİ  '));
  assert.match(section, /Görünüş/);
  assert.ok(section.includes(appearance));
  assert.match(section, /Kişilik/);
  assert.match(section, /Sakin ve ölçülü/);
  assert.match(section, /Geçmiş/);
  assert.ok(section.includes(backstory));
  assert.equal((section.match(/data-state="present"/g) ?? []).length, 4);
  assert.doesNotMatch(section, /<button|<input|<textarea|<select|Belirtilmedi/);
});

test('missing and null fields stay unlabeled fiction and an empty string stays empty', () => {
  const absent = renderNotes(character({}));
  for (const field of ['origin', 'appearance', 'personality', 'backstory']) {
    const at = absent.indexOf(`data-testid="character-identity-${field}"`);
    const block = absent.slice(at, absent.indexOf('</div>', at));
    assert.match(block, /data-state="missing"/);
    assert.match(block, /Kayıtta yok/);
  }
  assert.doesNotMatch(notes(absent), /Kuzey|Sakin|Belirtilmedi/);
  const empty = renderNotes(character({
    origin: null,
    appearance: '',
    personality: null,
    backstory: null,
  }));
  assert.match(empty, /data-testid="character-identity-appearance"[^>]*data-state="empty"/);
  const appearanceAt = empty.indexOf('data-testid="character-identity-appearance"');
  const personalityAt = empty.indexOf('data-testid="character-identity-personality"');
  assert.doesNotMatch(empty.slice(appearanceAt, personalityAt), /Kayıtta yok/);
});

test('identity notes run at full length on the Karakter page, which scrolls as one, and the command box keeps its place', async () => {
  const css = await readFile('src/index.css', 'utf8');
  const page = readGameBrowserSource();
  const panel = await readFile('src/components/character-panel.tsx', 'utf8');
  assert.match(css, /\.identity-note-text \{[^}]*white-space: pre-wrap/);
  // Task 3: the old .play-shell rule matched nothing after the book. The writing field keeps its place at the page foot
  // (its own height, never laid over the story); the character column is a bookmark page shown on every width.
  const book = await readFile('src/pages/game/kitap-oyun.css', 'utf8');
  // The only place that draws the notes is the Karakter page: no box of their own there, the page is the scroll box.
  for (const rule of (css + book).match(/[^{}]*\.identity-notes \{[^}]*\}/g) ?? []) assert.doesNotMatch(rule, /max-height|overflow/);
  assert.match(book, /\.kitap-oyun-panel \{[^}]*overflow-y: auto/);
  assert.match(book, /\.kitap-hikaye-yuva\[data-yuva="yazma"\] \{ flex: 0 0 auto; \}/);
  assert.doesNotMatch(book, /\.kitap-(hikaye-yuva|yazma)[^{]*\{[^}]*position:\s*(fixed|absolute|sticky)/);
  assert.match(book, /\.kitap-oyun \.world-column \{ display: block; position: static; \}/);
  // Task 4: the Karakter page has no old play-grid column class left that a narrow-screen rule could hide or pin.
  const karakter = await readFile('src/pages/game/kitap-karakter.tsx', 'utf8');
  assert.doesNotMatch(karakter + css + book, /workspace-left/);
  assert.match(panel, /<CharacterIdentityNotes character=\{character\} \/>/);
  assert.match(page, /import \{ CharacterPanel \} from '@\/components\/character-panel';/);
  assert.match(page, /<CharacterPanel character=\{state\.character\} catalog=\{catalog\} inventory=\{state\.inventory\} walletTotalCp=\{state\.wallet\?\.total_cp \?\? null\} \/>/);
  assert.match(page, /karakter=\{\(hikayeyeGec, gecUyari\) => <KitapKarakter state=\{state\} sessionId=\{sessionId\} campaignId=\{campaignId\} catalog=\{characterCatalogQuery\.data\} decisionScope=\{decisionScope\} conversionBlocked=\{turnSending \|\| undoBusy \|\| Boolean\(blockingMutation\(\)\)\} onCommand=\{\(text, command\) => \{ submitTurn\(text, command, 'do'\); hikayeyeGec\(\); \}\} onRest=\{\(text\) => \{ submitTurn\(text, undefined, 'do'\); hikayeyeGec\(\); \}\} restBlocked=\{restBlocked\} onLateQuestFailure=\{gecUyari\} \/>\}/);
  assert.doesNotMatch(page, /command-input[\s\S]{0,200}character-identity-notes|character-identity-notes[\s\S]{0,200}command-input/);
});
