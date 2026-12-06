import assert from 'node:assert/strict';
import { readGameBrowserSource } from './helpers/read-game-browser-source.mjs';
import {readFile} from 'node:fs/promises';
import {test} from 'node:test';
import {createRequire} from 'node:module';
const require=createRequire(import.meta.url);
const postcss=createRequire(require.resolve('vite'))('postcss');
// CSS contract tests, not a substitute for parent-managed browser hit-testing.
// Task 3: the old .design-preview.play-shell rules matched no element after the book (Task 2). The same claims are
// checked on the book's play CSS (kitap-oyun.css) and the kit (kitap.css), with the same width/height media logic.
const css=postcss.parse(await readFile('src/pages/game/kitap-oyun.css','utf8')+'\n'+await readFile('src/components/kitap/kitap.css','utf8'));
function style(selector,width,height=800){const out={};css.walkRules(rule=>{if(!rule.selectors.includes(selector))return;let p=rule.parent;while(p){if(p.type==='atrule'&&p.name==='container'){const max=p.params.match(/max-height:\s*(\d+)px/);if(max&&height>+max[1])return;}if(p.type==='atrule'&&p.name==='media'){const min=p.params.match(/min-width:\s*(\d+)px/),max=p.params.match(/max-width:\s*(\d+)px/);if(min&&width<+min[1]||max&&width>+max[1])return;}p=p.parent;}rule.walkDecls(d=>out[d.prop]=d.value);});return out;}
const awaitSource=readGameBrowserSource();
// Decision (brief, Task 3): the action area follows the last entry inside the page flow, so it scrolls with the story
// instead of in a box of its own; it can no longer push the story off the page, because both share the one flow.
test('auxiliary actions scroll with the story inside the page flow instead of pushing it',()=>{
 for(const width of [1280,375]){
  const flow=style('.kitap-oyun-akis',width);
  assert.equal(flow.flex,'1 1 0'); assert.equal(flow.display,'flex');
  assert.equal(style('.kitap-oyun .transcript-scroll',width)['overflow-y'],'auto');
 }
 const source=awaitSource;
 assert.ok(source.includes('topControls={<>'));
 assert.ok(source.includes("akis('sag', yuva('islem', islemParcasi))"));
 assert.ok(source.includes("akis(tekAkis ? 'hepsi' : 'sol', tekAkis ? yuva('islem', islemParcasi) : null)"));
});
test('transcript owns its allocation and cannot paint over the writing field',()=>{
 for(const width of [1280,375]) {
  const page=style('.kitap-oyun-sayfa',width);
  const wrapper=style('.kitap-oyun .transcript-region',width);
  const inner=style('.kitap-oyun .transcript-scroll',width);
  assert.equal(page.overflow,'hidden'); assert.equal(page['min-height'],'0');
  assert.equal(wrapper['min-height'],'0'); assert.equal(inner['min-height'],'0');
  assert.equal(inner['overflow-y'],'auto');
  for(const selector of ['.kitap-yaz','.kitap-yaz-sira','.kitap-hikaye-yuva[data-yuva="yazma"]','.kitap-yazma']){
   assert.equal(style(selector,width)['z-index'],undefined,selector);
   assert.equal(style(selector,width).position,undefined,selector);
  }
 }
});
test('both story and writing field stay within a bounded page column on mobile',()=>{
 const page=style('.kitap-oyun-sayfa',375);
 assert.equal(page.display,'flex'); assert.equal(page['flex-direction'],'column');
 assert.equal(page['min-height'],'0'); assert.equal(page.overflow,'hidden');
 assert.equal(style('.kitap-hikaye-yuva[data-yuva="yazma"]',375).flex,'0 0 auto');
 assert.equal(style('.kitap-satir',375)['grid-template-columns'],'minmax(0, 1fr)');
});
// Boundary moved (gevşetme olabilir): the old grid gave the story 220px on a tall phone and 48px on a short one; the
// book's page flow keeps 120px on every screen, and the book itself is at least 560px (600px on a phone) tall.
test('every screen keeps one story flow with a floor; the writing field never takes the story row',()=>{
 for(const [width,height] of [[1280,600],[375,476],[375,812]]) {
  assert.equal(style('.kitap-oyun-akis',width,height)['min-height'],'120px');
  assert.equal(style('.kitap-oyun-akis',width,height).flex,'1 1 0');
 }
 assert.equal(style('.kitap-cilt',1280,600).height,'clamp(560px, calc(100dvh - 94px), 1120px)');
 assert.equal(style('.kitap-cilt',375,476)['min-height'],'600px');
});
test('writing line reserves the Gönder width without clipping or overlapping the field',()=>{
 for(const width of [1280,375]) {
  assert.equal(style('.kitap-yaz-sira',width).display,'flex');
  const field=style('.kitap-yaz-girdi',width);
  assert.equal(field['min-width'],'0'); assert.equal(field.flex,'1 1 auto');
  assert.equal(style('.kitap-oyun .kitap-yaz-sira > .kitap-dugme',width).flex,'0 0 auto');
  assert.equal(style('.kitap-dugme',width)['min-width'],'var(--dokunma)');
 }
 // Under 768px Gönder is the 44px return key; its word stays for screen readers.
 assert.equal(style('.kitap-yaz .kitap-dugme-ana',375).width,'var(--dokunma)');
});
