import assert from 'node:assert/strict';
import path from 'node:path';
import { after, before, test } from 'node:test';
import { readGameBrowserSource } from './helpers/read-game-browser-source.mjs';
import {
  readPrefersReducedMotion,
  subscribePrefersReducedMotion,
} from '../src/lib/reduced-motion.ts';
import { createAppearanceStore } from '../src/lib/appearance-store.ts';
import { resolveEffectsLevel, DEFAULT_APPEARANCE_SETTINGS } from '../src/lib/appearance-settings.ts';

process.env.PORT ||= '4190';
process.env.BASE_PATH ||= '/';
delete process.env.REPL_ID;

let vite;
let React;
let renderToStaticMarkup;
let AppearanceProvider;
let OkumaAyarlari;
let useAppearance;

before(async () => {
  const { createServer } = await import('vite');
  vite = await createServer({
    configFile: path.join(process.cwd(), 'vite.config.ts'),
    server: { middlewareMode: true },
    appType: 'custom',
    logLevel: 'silent',
  });
  ({ AppearanceProvider, useAppearance } = await vite.ssrLoadModule('/src/components/appearance-provider.tsx'));
  ({ OkumaAyarlari } = await vite.ssrLoadModule('/src/components/appearance-settings-panel.tsx'));
  React = await import('react');
  ({ renderToStaticMarkup } = await import('react-dom/server'));
});
after(async () => { await vite?.close(); });

function withWindow(fakeWindow, run) {
  const had = 'window' in globalThis;
  const previous = globalThis.window;
  globalThis.window = fakeWindow;
  try { return run(); } finally { if (had) globalThis.window = previous; else delete globalThis.window; }
}

// Okuma (A2.8): the appearance settings under Arayüz in the book's settings wheel, on kit controls (Radix toggle groups
// and switches, no raw inputs).
const renderPanel = () => renderToStaticMarkup(
  React.createElement(AppearanceProvider, null, React.createElement(OkumaAyarlari)),
);
const EFEKT = { Kapalı: 'off', Az: 'low', Tam: 'full' };
const HIZ = { Yavaş: 'slow', Normal: 'normal', Hızlı: 'fast', Anında: 'instant' };
const group = (html, label) => {
  const start = html.indexOf(`role="radiogroup"`, html.indexOf(`<p class="kitap-etiket">${label}</p>`));
  assert.ok(start >= 0, `${label} group is rendered`);
  assert.match(html.slice(start, html.indexOf('>', start)), new RegExp(`aria-label="${label}"`));
  return html.slice(start, html.indexOf('</div>', start));
};
const choices = (html, label) => [...group(html, label).matchAll(/role="radio" aria-checked="(?:true|false)"[^>]*>([^<]*)</g)].map((m) => m[1]);
const checkedIn = (html, label, names) => [...group(html, label).matchAll(/role="radio" aria-checked="true"[^>]*>([^<]*)</g)].map((m) => names[m[1]]);
const switches = (html) => [...html.matchAll(/role="switch" aria-checked="(true|false)"[\s\S]*?<span>([^<]*)<\/span><\/label>/g)].map((m) => [m[2], m[1] === 'true']);
const checkedValue = (html) => { const found = checkedIn(html, 'Efekt seviyesi', EFEKT); assert.equal(found.length, 1, 'exactly one effects level is checked'); return found[0]; };

test('Okuma renders effects level and ink speed as choice groups and three switches in Turkish; no theme choice and no control for a setting without a consumer', () => {
  const html = renderPanel();
  assert.match(html, /<h2[^>]*>Okuma<\/h2>/);
  assert.equal((html.match(/role="radiogroup"/g) ?? []).length, 2);
  assert.deepEqual(choices(html, 'Efekt seviyesi'), ['Kapalı', 'Az', 'Tam']);
  assert.deepEqual(choices(html, 'Mürekkep belirme hızı'), ['Yavaş', 'Normal', 'Hızlı', 'Anında']);
  assert.deepEqual(switches(html).map(([label]) => label), ['Yüksek kontrast', 'Disleksi dostu yazı tipi', 'Ana menü müziği']);
  assert.doesNotMatch(html, /<input(?![^>]*aria-hidden="true")[^>]*>/, 'no raw input a reader can reach');
  assert.doesNotMatch(html, /Hareketi azalt/, 'no explanatory filler');
  // The story theme is chosen by Arayüz's Görünüm in the same window: Okuma has no Gece/Gündüz/Sistem of its own.
  assert.doesNotMatch(html, /Okuma teması|>Gece<|>Gündüz<|>Sistem</);
  // Dice set, health gauge, spell-slot style and font scale are stored but nothing reads them yet: no control.
  assert.doesNotMatch(html, /zar|can göstergesi|büyü yuvası|yazı boyutu/i);
});

test('defaults are checked per group: full effects, normal ink speed, both readability switches off, menu music on', () => {
  const html = renderPanel();
  assert.deepEqual(checkedIn(html, 'Efekt seviyesi', EFEKT), ['full']);
  assert.deepEqual(checkedIn(html, 'Mürekkep belirme hızı', HIZ), ['normal']);
  assert.deepEqual(switches(html), [['Yüksek kontrast', false], ['Disleksi dostu yazı tipi', false], ['Ana menü müziği', true]]);
});

test('stored ink speed and readability flags come back through the provider', () => {
  const store = { localStorage: { getItem: () => JSON.stringify({ theme: 'day', inkRevealSpeed: 'fast', highContrast: true, dyslexiaFont: true }), setItem() {} } };
  const html = withWindow(store, renderPanel);
  assert.deepEqual(checkedIn(html, 'Mürekkep belirme hızı', HIZ), ['fast']);
  assert.deepEqual(switches(html), [['Yüksek kontrast', true], ['Disleksi dostu yazı tipi', true], ['Ana menü müziği', true]]);
  // The stored theme has no control in Okuma (the book's Görünüm), but the provider still restores it for the screens
  // outside the book (library, character creation).
  const ThemeProbe = () => React.createElement('i', { 'data-theme': useAppearance().settings.theme });
  const probe = withWindow(store, () => renderToStaticMarkup(React.createElement(AppearanceProvider, null, React.createElement(ThemeProbe))));
  assert.match(probe, /data-theme="day"/);
});

test('with storage unavailable the panel shows the default level, where a readable store would show the stored one', () => {
  const readable = { localStorage: { getItem: () => JSON.stringify({ effectsLevel: 'low' }), setItem() {} } };
  assert.equal(checkedValue(withWindow(readable, renderPanel)), 'low');
  assert.equal(checkedValue(renderPanel()), DEFAULT_APPEARANCE_SETTINGS.effectsLevel);
  const throwing = { get localStorage() { throw new Error('blocked'); } };
  assert.equal(checkedValue(withWindow(throwing, renderPanel)), 'full');
  const failingStore = { localStorage: { getItem() { throw new Error('blocked'); }, setItem() { throw new Error('blocked'); } } };
  assert.equal(checkedValue(withWindow(failingStore, renderPanel)), 'full');
});

test('the stored level is restored through the provider and marked as current', () => {
  for (const level of ['off', 'low', 'full']) {
    const store = { localStorage: { getItem: () => JSON.stringify({ effectsLevel: level }), setItem() {} } };
    const html = withWindow(store, renderPanel);
    assert.equal(checkedValue(html), level);
    assert.deepEqual(checkedIn(html, 'Efekt seviyesi', EFEKT), [level]);
    assert.equal((html.match(/aria-checked="true"/g) ?? []).length, 3, 'one checked choice in each of the two groups, plus the menu-music switch (on by default)');
  }
});

test('reduced motion caps the resolved level regardless of the chosen one', () => {
  for (const effectsLevel of ['off', 'low', 'full']) {
    const settings = { ...DEFAULT_APPEARANCE_SETTINGS, effectsLevel };
    assert.equal(resolveEffectsLevel(settings, true), 'off');
    assert.equal(resolveEffectsLevel(settings, false), effectsLevel);
  }
});

function fakeMedia(initial) {
  const listeners = new Set();
  const query = {
    matches: initial,
    addEventListener(_t, l) { listeners.add(l); },
    removeEventListener(_t, l) { listeners.delete(l); },
  };
  return { query, listeners, flip(next) { query.matches = next; for (const l of [...listeners]) l(); } };
}

test('reduced-motion preference is read live and the subscription is removable', () => {
  const media = fakeMedia(false);
  const win = { matchMedia: () => media.query };
  assert.equal(readPrefersReducedMotion(win), false);
  let calls = 0;
  const off = subscribePrefersReducedMotion(win, () => { calls += 1; });
  media.flip(true);
  assert.equal(readPrefersReducedMotion(win), true);
  assert.equal(calls, 1);
  off();
  media.flip(false);
  assert.equal(calls, 1);
  assert.equal(media.listeners.size, 0);
});

test('reduced-motion helpers tolerate a missing or throwing matchMedia', () => {
  for (const win of [null, undefined, {}, { matchMedia() { throw new Error('nope'); } }]) {
    assert.equal(readPrefersReducedMotion(win), false);
    assert.doesNotThrow(() => subscribePrefersReducedMotion(win, () => {})());
  }
});

test('reduced-motion subscription falls back to addListener, and never throws into the caller', () => {
  const listeners = new Set();
  const legacy = { matches: true, addListener: (l) => listeners.add(l), removeListener: (l) => listeners.delete(l) };
  let calls = 0;
  const off = subscribePrefersReducedMotion({ matchMedia: () => legacy }, () => { calls += 1; });
  assert.equal(listeners.size, 1);
  for (const l of listeners) l();
  assert.equal(calls, 1);
  off();
  assert.equal(listeners.size, 0);
  const throwingQuery = { matches: false, addEventListener() { throw new Error('no'); }, removeEventListener() { throw new Error('no'); } };
  assert.doesNotThrow(() => subscribePrefersReducedMotion({ matchMedia: () => throwingQuery }, () => {})());
  assert.doesNotThrow(() => subscribePrefersReducedMotion({ matchMedia: () => ({ matches: false }) }, () => {})());
  const throwingOff = { matches: false, addEventListener() {}, removeEventListener() { throw new Error('no'); } };
  assert.doesNotThrow(() => subscribePrefersReducedMotion({ matchMedia: () => throwingOff }, () => {})());
});

function memoryStorage(initial = null) {
  let value = initial;
  return { getItem: () => value, setItem: (_k, next) => { value = next; }, read: () => value };
}

test('setSetting persists and a fresh store restores it; unchanged value does not notify; unsubscribe stops calls', () => {
  const storage = memoryStorage();
  const store = createAppearanceStore(storage);
  let notified = 0;
  const off = store.subscribe(() => { notified += 1; });
  store.set('effectsLevel', 'low');
  assert.equal(store.get().effectsLevel, 'low');
  assert.equal(JSON.parse(storage.read()).effectsLevel, 'low');
  assert.equal(createAppearanceStore(storage).get().effectsLevel, 'low');
  store.set('effectsLevel', 'low');
  assert.equal(notified, 1);
  off();
  store.set('effectsLevel', 'off');
  assert.equal(notified, 1);
});

test('a throwing setItem or getItem does not crash and the in-memory choice is kept', () => {
  const blocked = { getItem() { throw new Error('blocked'); }, setItem() { throw new Error('blocked'); } };
  const store = createAppearanceStore(blocked);
  assert.equal(store.get().effectsLevel, 'full');
  assert.doesNotThrow(() => store.set('effectsLevel', 'off'));
  assert.equal(store.get().effectsLevel, 'off');
  assert.equal(createAppearanceStore(null).get().effectsLevel, 'full');
});

test('provider exposes the reduced-motion-capped level and the raw choice; no-provider defaults', () => {
  function Probe() {
    const a = useAppearance();
    return React.createElement('i', { 'data-level': a.effectsLevel, 'data-choice': a.settings.effectsLevel, 'data-rm': String(a.prefersReducedMotion) });
  }
  const html = (win, provided) => withWindow(win, () => renderToStaticMarkup(
    provided ? React.createElement(AppearanceProvider, null, React.createElement(Probe)) : React.createElement(Probe)));
  const stored = { getItem: () => JSON.stringify({ effectsLevel: 'low' }), setItem() {} };
  const reduced = { localStorage: stored, matchMedia: () => ({ matches: true }) };
  const normal = { localStorage: stored, matchMedia: () => ({ matches: false }) };
  assert.match(html(reduced, true), /data-level="off" data-choice="low" data-rm="true"/);
  assert.match(html(normal, true), /data-level="low" data-choice="low" data-rm="false"/);
  assert.match(html(reduced, false), /data-level="full" data-choice="full" data-rm="false"/);
});

test('the book play screen keeps Okuma under Arayüz in its settings wheel', () => {
  const source = readGameBrowserSource();
  assert.match(source, /<AyarCarki [^>]*>\s*<OkumaAyarlari \/>/);
  assert.match(source, /import \{ OkumaAyarlari \} from '@\/components\/appearance-settings-panel';/);
});
