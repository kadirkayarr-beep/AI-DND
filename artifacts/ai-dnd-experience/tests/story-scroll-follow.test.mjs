// G1.7 (D-088, D-089, D-090, D-180, D-574): the story scroll follow logic and the 409 `unresolved_action` message.
// Browserless: the production callbacks run in a vm (helpers/story-follow-harness.mjs); no browser is started.
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import path from 'node:path';
import { after, before, test } from 'node:test';
import ts from 'typescript';
import { storyFollowHarness } from './helpers/story-follow-harness.mjs';
import { readGameBrowserSource } from './helpers/read-game-browser-source.mjs';
import * as recovery from '../src/lib/action-recovery.ts';

process.env.PORT ||= '4187';
process.env.BASE_PATH ||= '/';
delete process.env.REPL_ID;

let vite;
before(async () => {
  const { createServer } = await import('vite');
  vite = await createServer({ configFile: path.join(process.cwd(), 'vite.config.ts'), server: { middlewareMode: true }, appType: 'custom', logLevel: 'silent' });
});
after(async () => { await vite?.close(); });

// D-090 (1): the reader moved but the scroll event has not arrived; a ResizeObserver run in between must not drag them down.
test('resizeBeforeScrollKeepsReader: a layout run before the reader scroll event does not throw the story to the bottom', async () => {
  const h = await storyFollowHarness();
  h.readerInput('wheel'); h.node.scrollTop = 100; // the reader scrolled up; the scroll event is still queued
  h.resize(220, 375, 600); // a card opens: the observer runs first
  assert.equal(h.node.scrollTop, 100, 'the reader is not dragged back');
  h.context.scroll({ currentTarget: h.node });
  assert.equal(h.context.wasAtBottom.current, false, 'the reader left the bottom');
  assert.equal(h.node.scrollTop, 100);
});

// D-090 (2): a layout scroll that lands right after the reader touched the story (rotate the phone) is still layout.
test('layoutScrollAfterReaderInputKeepsPosition: a rotate right after a touch keeps following', async () => {
  const h = await storyFollowHarness();
  h.resize(154, 178, 8715); h.context.scroll({ currentTarget: h.node });
  assert.equal(h.node.scrollTop, 8561);
  h.readerInput('pointerdown'); // the reader touches the story, then turns the phone
  h.node.clientHeight = 359; h.node.clientWidth = 352; h.node.scrollHeight = 3772;
  h.node.scrollTop = 3211; // the browser's own move during the resize
  h.context.scroll({ currentTarget: h.node });
  h.resize(359, 352, 3772);
  assert.equal(h.context.wasAtBottom.current, true, 'a layout move is not the reader leaving the bottom');
  assert.equal(h.node.scrollTop, 3413, 'the latest narration stays in view');
});

// D-088: a scroll nobody asked for by touch or key (find in page, a screen reader) that lands with a layout change is the user's.
test('programmaticScrollDoesNotForceBottom: a find-in-page jump with a layout change is not undone', async () => {
  const h = await storyFollowHarness();
  h.resize(220, 375, 4075); h.context.scroll({ currentTarget: h.node });
  assert.equal(h.node.scrollTop, 3855);
  h.node.clientHeight = 219; h.node.scrollTop = 160; // a match far up is brought into view while the header grows 1 px
  h.context.scroll({ currentTarget: h.node });
  assert.equal(h.context.wasAtBottom.current, false, 'the view left the bottom');
  assert.equal(h.node.scrollTop, 160, 'the story is not thrown back to the bottom');
});

// D-089: the observer and the reader-input listeners follow the story box itself, not the entry count.
test('observersReattachToNewStoryNode: the story node is a callback ref and the observer effect depends on it', () => {
  const source = readGameBrowserSource();
  const ast = ts.createSourceFile('game-browser.tsx', source, ts.ScriptTarget.Latest, true, ts.ScriptKind.TSX);
  let deps;
  const visit = (node) => {
    if (ts.isCallExpression(node) && node.expression.getText(ast) === 'useEffect' && (node.arguments[0]?.getText(ast) ?? '').includes('new ResizeObserver')) deps = node.arguments[1]?.getText(ast);
    ts.forEachChild(node, visit);
  };
  visit(ast);
  assert.ok(deps, 'the observer effect exists');
  assert.doesNotMatch(deps, /entries/, 'not keyed on the entry count');
  assert.match(deps, /storyNode/, 'keyed on the story node');
  assert.match(source, /scrollRef=\{attachStory\}/, 'the transcript box reports its node through a callback ref');
});

// T5 (book shell): on the phone another bookmark hides the story page (the box shrinks to nothing, the browser drops its
// scroll and fires a scroll event); when the reader comes back the story follows its bottom again, new lines included.
test('bookmarkRoundTripKeepsFollowing: a hidden story page that comes back still follows the live box to its bottom', async () => {
  const h = await storyFollowHarness();
  h.node.clientHeight = 0; h.node.clientWidth = 0; h.node.scrollHeight = 0; h.node.scrollTop = 0;
  h.context.scroll({ currentTarget: h.node });
  h.resize(0, 0, 0);
  assert.equal(h.context.wasAtBottom.current, true, 'hiding the page is layout, not the reader leaving the bottom');
  h.resize(220, 375, 600); // back on Hikâye; a reply arrived meanwhile
  assert.equal(h.node.scrollTop, 380, 'the latest line is in view');
});

// T5 (book shell): if a bookmark change rebuilds the story box, every follow callback moves to the new box.
test('bookmarkRebuildTargetsNewBox: after the story box is rebuilt the observer and the scroll handler read the new box', async () => {
  const h = await storyFollowHarness();
  const old = h.node;
  const fresh = h.remount();
  h.resize(220, 375, 600);
  assert.equal(fresh.scrollTop, 380, 'the new box follows its bottom');
  assert.equal(old.scrollTop, 200, 'the old box is left alone');
  h.userScroll(100);
  assert.equal(h.context.wasAtBottom.current, false, 'the reader scrolling the new box is seen');
});

// Task 3 (book pages): with Karakter open the story runs as one flow on the left page, so the follow box is rebuilt
// there. A reader who was reading back still gets the reply marked as new, and the jump focuses that entry.
test('newResponseWhileKarakterOpen: the rebuilt one-flow box still marks a new response and the jump focuses it', async () => {
  const h = await storyFollowHarness({ following: false });
  h.remount();
  h.resize(220, 375, 600);
  assert.equal(h.context.wasAtBottom.current, false, 'opening a bookmark is layout: the reader is still reading back');
  assert.equal(h.context.transcriptFollowsBottom(h.context.wasAtBottom.current), false, 'so the reply is marked as a new response');
  h.context.newResponseEntryIndex = 5;
  h.context.jump(true);
  const hedef = h.entry('transcript-narration-5');
  assert.equal(hedef.tabIndex, -1);
  assert.equal(hedef.focused.preventScroll, true, 'the entry takes focus without a second scroll');
  assert.equal(hedef.scrolled.block, 'end');
  assert.deepEqual(h.context.cleared, [['index', null], ['cue', '']]);
});

// Task 3 fix round 1 (controller measurement, 390x844): the phone's one-flow box is first built as the two-page left
// page (the width is known one render later) and arrives as the follow box with that page's scrollTop, 575 px short of
// the end. A box that takes over following lands on its end at once, before any layout or scroll event.
test('oneFlowBoxLandsOnEnd: a box handed over while following starts at its end, not where its old role left it', async () => {
  const h = await storyFollowHarness();
  const kutu = h.remount(0);
  assert.equal(kutu.scrollTop, 200, 'the new follow box rests on its end (scrollHeight 420 - clientHeight 220)');
  h.context.scroll({ currentTarget: kutu }); // the browser's scroll event for that move
  assert.equal(h.context.wasAtBottom.current, true, 'still following');
  h.resize(220, 375, 640); // a new answer arrives
  assert.equal(kutu.scrollTop, 420, 'and it follows the new end');
});
test('oneFlowBoxLandsOnEnd: a reader who was reading back is not moved by the hand-over', async () => {
  const h = await storyFollowHarness({ following: false });
  const kutu = h.remount(40);
  assert.equal(kutu.scrollTop, 40);
});

// Task 8 fix round 1 (I3): on two pages the right page is rebuilt when a bookmark turns the left page into the one flow
// and back. A reader who was reading back finds the place again; a reader at the end comes back to the end.
test('rightPageKeepsThePlaceOnABookmarkRoundTrip: a rebuilt right page returns to where the reader left it', async () => {
  const h = await storyFollowHarness({ following: false });
  h.readerInput('wheel'); h.userScroll(100); // reading back on the right page
  h.remount(0, 'hepsi'); // Karakter opens: the one-flow box
  h.remount(0, 'sag'); // back on Hikaye: a new right page, scrolled to its top
  assert.equal(h.node.scrollTop, 100, 'the place is kept');
  assert.equal(h.context.wasAtBottom.current, false, 'still reading back');
});
test('rightPageKeepsThePlaceOnABookmarkRoundTrip: each box role keeps its own place and a reader at the end returns to the end', async () => {
  const h = await storyFollowHarness({ following: false });
  h.readerInput('wheel'); h.userScroll(100);
  const flow = h.remount(0, 'hepsi');
  assert.equal(flow.scrollTop, 0, 'the one flow does not inherit the right page place');
  h.readerInput('wheel'); h.userScroll(30);
  assert.equal(h.remount(0, 'sag').scrollTop, 100, 'the right page place survives the flow being read');
  const end = await storyFollowHarness({ following: true });
  end.remount(0, 'hepsi'); const back = end.remount(0, 'sag');
  assert.equal(back.scrollTop, 200, 'a reader at the end is back at the end');
});

// Task 8 fix round 2 (F3): the hook outlives a campaign change; the next campaign opens at its end.
test('aNewCampaignOpensAtItsEnd: the places and the reading-back flag of the last campaign are dropped', async () => {
  const h = await storyFollowHarness({ following: false });
  h.readerInput('wheel'); h.userScroll(100);
  h.newSession();
  assert.equal(h.context.wasAtBottom.current, true, 'following again');
  const next = h.remount(0, 'sag');
  assert.equal(next.scrollTop, 200, 'the new campaign opens at its end, not at 100');
});

// D-180: the server's 409 unresolved_action has one message, on every route.
const refusal = { status: 409, data: { detail: { code: 'unresolved_action', unresolved_action_id: 'open-1' } } };
const other409 = { status: 409, data: { detail: { code: 'something_else' } } };
test('unresolved409ShowsRecovery: one recovery message for the refusal, none for other errors', () => {
  const message = recovery.unresolvedActionMessage(refusal);
  assert.match(message, /sonucu henüz kesinleşmemiş bir hamle var/);
  assert.match(message, /sunucudan kontrol et ya da bilinçli olarak vazgeç/);
  assert.equal(recovery.unresolvedActionMessage(other409), null);
  assert.equal(recovery.unresolvedActionMessage(null), null);
});
test('unresolved409ShowsRecovery: the shared error mapper (undo, save, level-up) shows it instead of the generic line', async () => {
  const { friendlyError } = await vite.ssrLoadModule('/src/pages/game/shell-parts.tsx');
  assert.equal(friendlyError(refusal, 'Bu tur artık geri alınamıyor.'), recovery.unresolvedActionMessage(refusal));
  assert.doesNotMatch(friendlyError(other409, 'Bu tur artık geri alınamıyor.'), /kesinleşmemiş/);
});
test('ambientRefusalReleasesLockAndWarns: the ambient route turns the refusal into a warning and drops its pending request', () => {
  const state = { pendingAmbientActionRef: { current: 'req' }, ambientActionRequest: 'req', notice: null, ambientActionError: false };
  const handled = recovery.handleAmbientActionError(refusal, 'req', {
    pendingRef: state.pendingAmbientActionRef,
    setRequest: (v) => { state.ambientActionRequest = v; },
    setNotice: (v) => { state.notice = v; },
    setError: (v) => { state.ambientActionError = v; },
  });
  assert.equal(handled, true);
  assert.equal(state.pendingAmbientActionRef.current, null, 'the pending ref lock is released');
  assert.equal(state.ambientActionRequest, null);
  assert.equal(state.notice.tone, 'warning');
  assert.equal(state.notice.detail, recovery.unresolvedActionMessage(refusal));
  assert.equal(state.ambientActionError, false, 'not shown as a network failure');
  // another error keeps the old path: error flag set, lock untouched
  const s2 = { ref: { current: 'req' }, err: false, req: 'req' };
  recovery.handleAmbientActionError(other409, 'req', { pendingRef: s2.ref, setRequest: (v) => { s2.req = v; }, setNotice: () => { throw new Error('no notice'); }, setError: (v) => { s2.err = v; } });
  assert.equal(s2.err, true); assert.equal(s2.ref.current, 'req');
  // a stale request is ignored
  const s3 = { ref: { current: 'newer' }, err: false };
  recovery.handleAmbientActionError(refusal, 'old', { pendingRef: s3.ref, setRequest: () => { throw new Error('stale'); }, setNotice: () => { throw new Error('stale'); }, setError: () => { s3.err = true; } });
  assert.equal(s3.ref.current, 'newer'); assert.equal(s3.err, false);
});
test('unresolved409ShowsRecovery: spell preparation, species action, quest and ambient routes map the refusal', async () => {
  const prep = await vite.ssrLoadModule('/src/lib/spell-preparation.ts');
  assert.equal(prep.prepareRefusalText(refusal), recovery.unresolvedActionMessage(refusal));
  const read = (name) => readFileSync(new URL(`../src/${name}`, import.meta.url), 'utf8');
  for (const file of ['lib/use-species-action.ts', 'pages/game/use-quest-commands.ts']) {
    assert.match(read(file), /unresolvedActionMessage\(/, `${file} maps the refusal through action-recovery`);
  }
});

// D-574: the story scroll code is its own hook; GameBrowser no longer carries it.
test('GameBrowser keeps no scroll internals; they live in use-story-scroll', () => {
  const page = readFileSync(new URL('../src/pages/game-browser.tsx', import.meta.url), 'utf8');
  assert.doesNotMatch(page, /new ResizeObserver|readerInputAt|storyLayoutRef/);
  assert.match(page, /useStoryScroll\(/);
  assert.match(readFileSync(new URL('../src/pages/game/use-story-scroll.ts', import.meta.url), 'utf8'), /new ResizeObserver/);
  assert.ok(page.split('\n').length <= 820, `game-browser.tsx has ${page.split('\n').length} lines; it only shrinks`);
});
