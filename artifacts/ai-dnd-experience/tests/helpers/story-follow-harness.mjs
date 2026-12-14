import assert from 'node:assert/strict';
import ts from 'typescript';
import { readGameBrowserSource } from './read-game-browser-source.mjs';
import { transcriptFollowsBottom } from '../../src/lib/play-viewport.ts';

// Execute the production callbacks with a deterministic layout-event queue.
// Regression trigger: only the scrolling viewport shrinks, before content RO.
export async function storyFollowHarness({ following = true } = {}) {
  const { runInNewContext } = await import('node:vm');
  const source = readGameBrowserSource();
  const ast = ts.createSourceFile('game-browser.tsx', source, ts.ScriptTarget.Latest, true, ts.ScriptKind.TSX);
  const declarations = new Map(); let resizeEffect, windowEffect, sessionEffect;
  const visit = node => {
    if (ts.isVariableDeclaration(node) && ts.isIdentifier(node.name)) declarations.set(node.name.text, node.initializer?.getText(ast));
    if (ts.isCallExpression(node) && node.expression.getText(ast) === 'useEffect') {
      const body = node.arguments[0]?.getText(ast) ?? '';
      if (body.includes('new ResizeObserver')) resizeEffect = body;
      if (body.includes("window.addEventListener('scroll', handleStoryScroll")) windowEffect = body;
      if (body.includes('savedTops.current = {}')) sessionEffect = body;
    }
    ts.forEachChild(node, visit);
  }; visit(ast);
  assert.ok(resizeEffect && windowEffect && sessionEffect);
  const trace = []; const observed = new Set(); let resizeCallback;
  const content = {};
  // Story entries the jump to a new response can reach: data-testid -> a focusable stand-in.
  const entries = new Map();
  const entry = (testId) => { if (!entries.has(testId)) entries.set(testId, { tabIndex: 0, focused: false, scrolled: null,
    scrollIntoView(options) { this.scrolled = options; }, focus(options) { this.focused = options ?? true; } }); return entries.get(testId); };
  // One story box; remount() builds a new one, as React does when the box is rebuilt (a bookmark change, T5).
  const makeNode = (start = 200, bolum = 'sag') => { let top = start; return { getAttribute: (ad) => (ad === 'data-bolum' ? bolum : null), clientHeight: 220, clientWidth: 375, scrollHeight: 420,
    get scrollTop() { return top; },
    set scrollTop(value) { top = Math.max(0, Math.min(value, this.scrollHeight - this.clientHeight)); trace.push(['follow', top]); },
    querySelector(selector) { const id = selector.match(/data-testid="([^"]+)"/)?.[1]; return id && id !== 'transcript-local' ? entry(id) : content; }, getBoundingClientRect() { return { bottom: 420 }; },
    listeners: {}, addEventListener(type, callback) { this.listeners[type] = callback; }, removeEventListener() {} }; };
  let node = makeNode();
  const clock = { now: 10_000 };
  const window = { innerHeight: 812, matchMedia: () => ({ matches: false }), addEventListener(_, callback) { this.scroll = callback; }, removeEventListener() {} };
  const context = { storyScrollRef: { current: node }, wasAtBottom: { current: following }, storyLayoutRef: { current: null }, storyLayoutScrollTopRef: { current: null },
    readerInputAt: { current: -Infinity }, savedTops: { current: {} }, performance: { now: () => clock.now },
    window, getComputedStyle: () => ({ overflowY: 'auto' }), transcriptFollowsBottom,
    newResponseEntryIndex: null, cleared: [],
    setNewResponseEntryIndex(value) { context.cleared.push(['index', value]); }, setResultCue(value) { context.cleared.push(['cue', value]); },
    ResizeObserver: class { constructor(callback) { resizeCallback = callback; } observe(target) { observed.add(target); } disconnect() { observed.clear(); } } };
  const names = ['readStoryLayout', 'readerIsScrolling', 'isStoryNearBottom', 'scrollStoryToBottom', 'layoutExplainsPosition', 'handleStoryScroll', 'jumpToNewResponse'];
  const code = names.filter(name => declarations.has(name)).map(name => `const ${name} = ${declarations.get(name)};`).join('\n')
    + `\nglobalThis.observe = ${resizeEffect}; globalThis.unobserve = observe(); (${windowEffect})(); globalThis.scroll = handleStoryScroll;`
    + `\nglobalThis.newSession = ${sessionEffect};`
    + (declarations.has('jumpToNewResponse') ? '\nglobalThis.jump = jumpToNewResponse;' : '');
  runInNewContext(ts.transpileModule(code, { compilerOptions: { target: ts.ScriptTarget.ES2022 } }).outputText, context);
  return { get node() { return node; }, context, trace, entry,
    // The session id changes: the effect keyed on it runs.
    newSession() { context.newSession(); },
    // The effect's cleanup runs, the callback ref hands over the new box and the effect runs again on it. `start` is the
    // new box's scrollTop as it arrives (a reused left page keeps where its old role left it).
    remount(start, bolum) { context.unobserve?.(); node = makeNode(start, bolum); context.storyScrollRef.current = node; context.unobserve = context.observe(); return node; },
    resize(height, width = node.clientWidth, contentHeight = node.scrollHeight, scrollFirst = false) {
      node.clientHeight = height; node.clientWidth = width; node.scrollHeight = contentHeight;
      trace.push(['resize', height, width, contentHeight]);
      if (node.scrollTop > Math.max(0, contentHeight - height)) node.scrollTop = Math.max(0, contentHeight - height);
      if (scrollFirst) { trace.push(['layout-scroll']); context.scroll({ currentTarget: node }); }
      if (observed.has(node) || (contentHeight !== 420 && observed.has(content))) { trace.push(['observer']); resizeCallback([]); }
    },
    userScroll(top) { node.scrollTop = top; context.scroll({ currentTarget: node }); },
    readerInput(type = 'wheel') { node.listeners[type](); },
    wait(ms) { clock.now += ms; },
    documentScroll() { window.scroll({ currentTarget: window }); },
  };
}
