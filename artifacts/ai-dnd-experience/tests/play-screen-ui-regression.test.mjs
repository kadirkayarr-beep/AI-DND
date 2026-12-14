import assert from "node:assert/strict";
import { spawn } from "node:child_process";
import { createRequire } from "node:module";
import { createServer } from "node:net";
import { constants as fsConstants } from "node:fs";
import { access, mkdir, mkdtemp, rm, stat, writeFile } from "node:fs/promises";
import os from "node:os";
import path from "node:path";
import { setTimeout as delay } from "node:timers/promises";
import { after, test } from "node:test";
import { RENDERED_CONTRAST_SCRIPT, RENDERED_CONTRAST_FLAT_SCRIPT, contrastOffenders } from "./helpers/rendered-contrast.mjs";

const chromiumPath = process.env.CHROMIUM_PATH;
if (!chromiumPath || !path.isAbsolute(chromiumPath)) {
  throw new Error("CHROMIUM_PATH must be set to an absolute executable browser path");
}
const chromiumStat = await stat(chromiumPath);
if (!chromiumStat.isFile() || (process.platform !== "win32" && (chromiumStat.mode & 0o111) === 0)) {
  throw new Error(`CHROMIUM_PATH is not an executable file: ${chromiumPath}`);
}
await access(chromiumPath, fsConstants.X_OK);
const outputDir = process.env.UI_TEST_OUTPUT || path.join(os.tmpdir(), "ai-dnd-ui-verification");
const fixturePath = "/tests/play-screen-fixture/";

async function freePort() {
  const server = createServer();
  await new Promise((resolve, reject) => server.listen(0, "127.0.0.1", resolve).once("error", reject));
  const address = server.address();
  await new Promise((resolve, reject) => server.close((error) => error ? reject(error) : resolve()));
  return address.port;
}

async function waitFor(url, parseJson = false, attempts = 100, timeoutNote = () => "") {
  for (let attempt = 0; attempt < attempts; attempt += 1) {
    try {
      const response = await fetch(url);
      if (response.ok) return parseJson ? response.json() : response;
    } catch {}
    await delay(100);
  }
  throw new Error(`Timed out waiting for ${url}${timeoutNote()}`);
}

// D-087: on CI the browser has taken longer than the general wait (about 10 s) to open its debugging port,
// so only the browser start waits about 30 s; the timeout message says whether the Chrome process had exited.
function waitForBrowser(browser, browserPort) {
  return waitFor(`http://127.0.0.1:${browserPort}/json/version`, true, 300, () => (
    browser.exitCode === null && browser.signalCode === null
      ? " (Chrome process still running)"
      : ` (Chrome process had exited: code ${browser.exitCode}, signal ${browser.signalCode})`
  ));
}

class CdpPage {
  constructor(url) {
    this.socket = new WebSocket(url);
    this.nextId = 0;
    this.pending = new Map();
    this.exceptions = [];
    this.ready = new Promise((resolve, reject) => {
      this.socket.addEventListener("open", resolve, { once: true });
      this.socket.addEventListener("error", reject, { once: true });
    });
    this.socket.addEventListener("message", (event) => {
      const message = JSON.parse(event.data.toString());
      if (message.method === "Runtime.exceptionThrown") this.exceptions.push(message.params.exceptionDetails.text);
      if (message.id) {
        const pending = this.pending.get(message.id);
        if (!pending) return;
        this.pending.delete(message.id);
        message.error ? pending.reject(new Error(message.error.message)) : pending.resolve(message.result);
      }
    });
  }

  async send(method, params = {}) {
    await this.ready;
    const id = ++this.nextId;
    const result = new Promise((resolve, reject) => this.pending.set(id, { resolve, reject }));
    this.socket.send(JSON.stringify({ id, method, params }));
    return result;
  }

  async evaluate(expression) {
    const result = await this.send("Runtime.evaluate", {
      expression,
      awaitPromise: true,
      returnByValue: true,
    });
    if (result.exceptionDetails) throw new Error(result.exceptionDetails.text);
    return result.result.value;
  }

  close() {
    this.socket.close();
  }
}

async function press(page, key, code, keyCode, modifiers = 0, includeEnterText = true) {
  const text = key === "Enter" && includeEnterText ? "\n" : undefined;
  await page.send("Input.dispatchKeyEvent", { type: "keyDown", key, code, windowsVirtualKeyCode: keyCode, modifiers });
  if (text) await page.send("Input.dispatchKeyEvent", { type: "char", key, code, windowsVirtualKeyCode: keyCode, modifiers, text, unmodifiedText: text });
  await page.send("Input.dispatchKeyEvent", { type: "keyUp", key, code, windowsVirtualKeyCode: keyCode, modifiers });
}

async function targetPoint(page, selector) {
  const rect = await page.evaluate(`(() => { const r = document.querySelector(${JSON.stringify(selector)})?.getBoundingClientRect(); return r && { x:r.left+r.width/2, y:r.top+r.height/2 }; })()`);
  assert.ok(rect, `No visible target for ${selector}`);
  return rect;
}

async function mouseClick(page, selector) {
  const { x, y } = await targetPoint(page, selector);
  await page.send("Input.dispatchMouseEvent", { type: "mouseMoved", x, y });
  await page.send("Input.dispatchMouseEvent", { type: "mousePressed", x, y, button: "left", clickCount: 1 });
  await page.send("Input.dispatchMouseEvent", { type: "mouseReleased", x, y, button: "left", clickCount: 1 });
}

async function mousePressAt(page, { x, y }) {
  await page.send("Input.dispatchMouseEvent", { type: "mouseMoved", x, y });
  await page.send("Input.dispatchMouseEvent", { type: "mousePressed", x, y, button: "left", clickCount: 1 });
  await page.send("Input.dispatchMouseEvent", { type: "mouseReleased", x, y, button: "left", clickCount: 1 });
}

// Animation frames: what the page changed by script is laid out and painted.
function frames(page, count = 2) {
  return page.evaluate(`new Promise((done) => { let left = ${count}; const next = () => (--left <= 0 ? done(true) : requestAnimationFrame(next)); requestAnimationFrame(next); })`);
}

// A switch that typesets the story again is over when `ready` holds and the box has the same height and place in two
// frames that follow each other; a fixed number of frames can end in the middle of it.
async function steadyBox(page, selector, ready, limit = 10000) {
  const steady = await page.evaluate(`new Promise((done) => {
    const end = performance.now() + ${limit};
    let before = null;
    const look = () => {
      const box = document.querySelector(${JSON.stringify(selector)});
      const now = box ? box.scrollHeight + "/" + box.scrollTop : null;
      if (now !== null && now === before && (${ready})) { done(true); return; }
      if (performance.now() > end) { done(false); return; }
      before = now;
      requestAnimationFrame(look);
    };
    requestAnimationFrame(look);
  })`);
  assert.equal(steady, true, `${selector} did not come to rest within ${limit} ms`);
}

// A control that was scrolled into view may still be moving; its point is taken once two reads 20 ms apart agree.
async function settled(read) {
  let before = null;
  for (let attempt = 0; attempt < 100; attempt += 1) {
    const now = await read();
    if (now && before && Math.abs(now.x - before.x) < 0.5 && Math.abs(now.y - before.y) < 0.5) return now;
    before = now;
    await delay(20);
  }
  return before;
}

// The bookmarks are Radix tabs: they open on a real pointer press, a synthetic .click() does not move them.
const AYRAC = '[aria-label="Defter ayraçları"] [role="tab"]';
const ayracNoktasi = (page, ad) => page.evaluate(`(() => { const t = [...document.querySelectorAll(${JSON.stringify(AYRAC)})].find((e) => e.textContent.trim() === ${JSON.stringify(ad)}); t?.scrollIntoView({ block: "nearest" }); const r = t?.getBoundingClientRect(); return r && { x: r.left + r.width / 2, y: r.top + r.height / 2 }; })()`);
async function ayracAc(page, ad) {
  const nokta = await settled(() => ayracNoktasi(page, ad));
  assert.ok(nokta, `no bookmark named ${ad}`);
  await mousePressAt(page, nokta);
  await waitForValue(page, `document.querySelector('${AYRAC}[aria-selected="true"]')?.textContent.trim() === ${JSON.stringify(ad)}`);
}
const seciliAyrac = (page) => page.evaluate(`document.querySelector('${AYRAC}[aria-selected="true"]')?.textContent.trim()`);

// The three writing modes are a radio group of the kit (Söyleyiş biçimi); the labels are the three the player sees.
const KIP = '[aria-label="Söyleyiş biçimi"] [role="radio"]';
const kipNoktasi = (page, ad) => page.evaluate(`(() => { const t = [...document.querySelectorAll(${JSON.stringify(KIP)})].find((e) => e.textContent.trim() === ${JSON.stringify(ad)}); t?.scrollIntoView({ block: "center" }); const r = t?.getBoundingClientRect(); return r && { x: r.left + r.width / 2, y: r.top + r.height / 2 }; })()`);
async function kipSec(page, ad) {
  const nokta = await settled(() => kipNoktasi(page, ad));
  assert.ok(nokta, `no writing mode named ${ad}`);
  await mousePressAt(page, nokta);
  await waitForValue(page, `document.querySelector(${JSON.stringify(KIP + '[aria-checked="true"]')})?.textContent.trim() === ${JSON.stringify(ad)}`);
}
const seciliKip = (page) => page.evaluate(`document.querySelector('${KIP}[aria-checked="true"]')?.textContent.trim()`);

// The settings: the Ayarlar button of the desk row opens a small window under it (desktop) or a sheet from the bottom (phone).
const AYAR_PENCERESI = '.kitap-pusula, .kitap-pencere';
const ayarIcinde = (secici) => AYAR_PENCERESI.split(", ").map((k) => `${k} ${secici}`).join(", ");
async function ayarlariAc(page) {
  const nokta = await settled(() => page.evaluate(`(() => { const b = [...document.querySelectorAll('.kitap-masa-ust button')].find((e) => e.textContent.trim() === "Ayarlar"); const r = b?.getBoundingClientRect(); return r && { x: r.left + r.width / 2, y: r.top + r.height / 2 }; })()`));
  assert.ok(nokta, "no Ayarlar button on the desk row");
  await mousePressAt(page, nokta);
  await waitForSelector(page, AYAR_PENCERESI);
}
// The phone sheet's veil fades out after the window is gone and swallows a press on the button under it: the window is
// closed for the next press when neither it nor its veil is left.
const AYAR_KATMANI = `${AYAR_PENCERESI}, .kitap-perde`;
async function ayarSecenegi(page, grup, ad) {
  const nokta = await settled(() => page.evaluate(`(() => { const g = document.querySelector(${JSON.stringify(ayarIcinde(`[aria-label="${grup}"]`))}); const t = g && [...g.querySelectorAll('[role="radio"]')].find((e) => e.textContent.trim() === ${JSON.stringify(ad)}); t?.scrollIntoView({ block: "center" }); const r = t?.getBoundingClientRect(); return r && { x: r.left + r.width / 2, y: r.top + r.height / 2 }; })()`));
  assert.ok(nokta, `no setting ${grup} / ${ad}`);
  await mousePressAt(page, nokta);
}
async function ayarAnahtari(page, etiket, acik) {
  const durum = await page.evaluate(`(() => { const l = [...document.querySelectorAll(${JSON.stringify(ayarIcinde("label"))})].find((e) => e.textContent.includes(${JSON.stringify(etiket)})); const s = l?.querySelector('[role="switch"]'); s?.scrollIntoView({ block: "center" }); const r = s?.getBoundingClientRect(); return s && { on: s.getAttribute("aria-checked") === "true", x: r.left + r.width / 2, y: r.top + r.height / 2 }; })()`);
  assert.ok(durum, `no switch ${etiket}`);
  if (durum.on !== acik) await mousePressAt(page, durum);
  await waitForValue(page, `[...document.querySelectorAll(${JSON.stringify(ayarIcinde("label"))})].find((e) => e.textContent.includes(${JSON.stringify(etiket)}))?.querySelector('[role="switch"]')?.getAttribute("aria-checked") === ${JSON.stringify(String(acik))}`);
}
async function ayarlariKapat(page) {
  await press(page, "Escape", "Escape", 27);
  await waitForValue(page, `!document.querySelector('${AYAR_KATMANI}')`);
}

async function mouseWheel(page, selector, deltaY) {
  const { x, y } = await targetPoint(page, selector);
  await page.send("Input.dispatchMouseEvent", { type: "mouseWheel", x, y, deltaY, deltaX: 0 });
}

async function mouseWheelAt(page, x, y, deltaY) {
  await page.send("Input.dispatchMouseEvent", { type: "mouseWheel", x, y, deltaY, deltaX: 0 });
}

async function touchSwipeAt(page, x, y, endX, endY) {
  await page.send("Input.dispatchTouchEvent", { type: "touchStart", touchPoints: [{ x, y, id: 1 }] });
  await page.send("Input.dispatchTouchEvent", { type: "touchMove", touchPoints: [{ x: endX, y: endY, id: 1 }] });
  await page.send("Input.dispatchTouchEvent", { type: "touchEnd", touchPoints: [] });
}

async function tabTo(page, selector, maxTabs = 60) {
  for (let index = 0; index < maxTabs; index += 1) {
    if (await page.evaluate(`document.activeElement === document.querySelector(${JSON.stringify(selector)})`)) return;
    await press(page, "Tab", "Tab", 9);
  }
  assert.fail(`Keyboard Tab did not reach ${selector}`);
}

// Pictures are for people to look at: only taken when a folder was asked for (CI sets none and collects none).
async function saveScreenshot(page, name) {
  if (!process.env.UI_TEST_OUTPUT) return;
  const result = await page.send("Page.captureScreenshot", { format: "jpeg", quality: 86, captureBeyondViewport: false });
  await writeFile(path.join(outputDir, name), Buffer.from(result.data, "base64"));
}

async function stopChild(child) {
  if (child.exitCode !== null) return;
  child.kill("SIGTERM");
  await Promise.race([
    new Promise((resolve) => child.once("exit", resolve)),
    delay(4000),
  ]);
}

async function createPage(browserPort, url, width, height, loadAttempts = 400, onTarget = () => {}) {
  // The tab gets its screen size before the page loads, as on a real device, and the checks start once the page
  // and its fonts have finished loading; a page opened first and resized later is still moving under the checks.
  const target = await fetch(`http://127.0.0.1:${browserPort}/json/new?about:blank`, { method: "PUT" }).then((response) => response.json());
  onTarget(target.id); // registered at once, so a page that never loads is still closed when its test ends
  const page = new CdpPage(target.webSocketDebuggerUrl);
  await page.send("Page.enable");
  await page.send("Runtime.enable");
  await page.send("Emulation.setDeviceMetricsOverride", {
    width, height, deviceScaleFactor: 1, mobile: width < 600,
  });
  // The tabs share one browser profile and one origin: each starts from empty storage, as in a fresh browser.
  await page.send("Storage.clearDataForOrigin", { origin: new URL(url).origin, storageTypes: "all" });
  await page.send("Page.navigate", { url });
  await waitForValue(page, "location.href !== 'about:blank' && document.readyState === 'complete'", loadAttempts);
  await page.evaluate("document.fonts.ready.then(() => new Promise((done) => requestAnimationFrame(() => requestAnimationFrame(() => done(true)))))");
  return { page, targetId: target.id };
}

test("isolated real play UI stays usable at phone and desktop sizes", async (t) => {
  await mkdir(outputDir, { recursive: true });
  const env = await startFixtureEnv(t);
  const metrics = [];

  for (const viewport of [{ width: 360, height: 800 }, { width: 390, height: 844 }, { width: 360, height: 640 }, { width: 800, height: 900 }, { width: 768, height: 1024 }, { width: 1440, height: 900 }, { width: 1920, height: 1080 }]) {
    const menu = await env.page(`${fixturePath}?screen=opening`, viewport.width, viewport.height);
    await waitForSelector(menu.page, '[data-testid="app-start"]');
    const menuMeasure = await menu.page.evaluate(`(() => { const image=document.querySelector('[data-testid="image-approved-ouroboros"]'); return { width:innerWidth,height:innerHeight,scrollWidth:document.documentElement.scrollWidth,approvedImage:Boolean(image&&image.getAttribute('role')==='img'&&image.getBoundingClientRect().width>0),imageAlt:image?.getAttribute('aria-label'),create:Boolean(document.querySelector('[data-testid="button-create-session"]')),continue:Boolean(document.querySelector('[data-testid="button-continue-session"]')),heading:document.querySelector('h1')?.innerText }; })()`);
    assert.equal(menuMeasure.approvedImage, true, `approved entry art missing at ${viewport.width}px`);
    assert.match(menuMeasure.imageAlt, /yılan/i);
    assert.equal(menuMeasure.create, true);
    assert.equal(menuMeasure.continue, true);
    assert.equal(menuMeasure.heading, "UNWRITTEN");
    assert.ok(menuMeasure.scrollWidth <= viewport.width, `opening menu overflows at ${viewport.width}px`);
    assert.equal(await menu.page.evaluate("document.querySelector('[data-testid=\"button-create-session\"]').tagName"), "BUTTON");
    await saveScreenshot(menu.page, `opening-${viewport.width}x${viewport.height}.jpg`);
    menu.page.close();
    await env.closeTarget(menu.targetId);

    const play = await env.page(`${fixturePath}?screen=play`, viewport.width, viewport.height);
    await waitForSelector(play.page, '[data-testid="app-session"]');
    await waitForSelector(play.page, '[data-testid="transcript-scroll"]');
    assert.equal(await play.page.evaluate("Boolean(document.querySelector('[data-testid=\"input-player-message\"]'))"), true, "the input is simply there");
    assert.equal(await play.page.evaluate("Boolean(document.querySelector('[data-testid=\"button-open-composer\"]'))"), false);
    assert.notEqual(await play.page.evaluate("document.activeElement?.getAttribute('data-testid')"), "input-player-message", "loading the page must not raise a phone keyboard");
    if (viewport.width === 390 || viewport.width === 1920) await saveScreenshot(play.page, `play-reading-${viewport.width}.jpg`);
    const inputBox = await play.page.evaluate("(() => { const r=document.querySelector('[data-testid=\"input-player-message\"]').getBoundingClientRect(); return {top:r.top,bottom:r.bottom,height:innerHeight}; })()");
    assert.ok(inputBox.top >= 0 && inputBox.bottom <= inputBox.height, `the input must be on screen without scrolling at ${viewport.width}x${viewport.height}: ${JSON.stringify(inputBox)}`);
    // The story is read once it has settled at its last message: content that grows right after load is followed a moment later
    // (measured: back at the bottom within 0.4 s), and a reading taken inside that moment is not where the story rests.
    // The wait and the reading are one call inside the page, so nothing can grow between them; a story that never settles
    // within 10 s is reported with the width it failed at (D-091).
    const longStory = await play.page.evaluate(`(async () => { const settled = () => { const a=document.querySelector('[data-testid="transcript-scroll"]'); const last=[...document.querySelectorAll('.story-text')].at(-1)?.getBoundingClientRect(); const box=a.getBoundingClientRect(); return Boolean(last && last.bottom > box.top && last.top < box.bottom && (a.scrollHeight <= a.clientHeight + 2 || a.scrollHeight - a.scrollTop - a.clientHeight <= 2)); }; const measure = () => { const nodes = [...document.querySelectorAll('.story-text')]; const area = document.querySelector('[data-testid="transcript-scroll"]'); const rect = (node) => { const r = node?.getBoundingClientRect(); return r ? { top: r.top, bottom: r.bottom, width: r.width, height: r.height } : null; }; const areaRect = rect(area); const lastParagraph = rect(nodes.at(-1)); const context=document.querySelector('[aria-label="Sahne bilgileri"]'); return { count:nodes.length,chars:nodes.map(n=>n.innerText).join('').length,scrollHeight:area.scrollHeight,clientHeight:area.clientHeight,scrollTop:area.scrollTop,scrollWidth:document.documentElement.scrollWidth,storyColumn:rect(document.querySelector('[data-testid="kitap-sol-sayfa"]')),sceneContext:rect(context),transcript:areaRect,lastParagraph,lastParagraphVisible:Boolean(lastParagraph&&areaRect&&lastParagraph.bottom>areaRect.top&&lastParagraph.top<areaRect.bottom),css:{contextOverflow:getComputedStyle(context).overflow,transcriptOverflow:getComputedStyle(area).overflowY,transcriptMaxHeight:getComputedStyle(area).maxHeight,playDisplay:getComputedStyle(document.querySelector('.kitap-masa')).display}}; }; for (let attempt = 0; attempt < 100 && !settled(); attempt += 1) await new Promise((resolve) => setTimeout(resolve, 100)); const measured = measure(); return { ...measured, settled: settled(), viewportWidth: innerWidth }; })()`);
    assert.ok(longStory.settled, `the story never settled at its last message within 10 s at ${longStory.viewportWidth}px: ${JSON.stringify(longStory)}`);
    assert.ok(longStory.count >= 18);
    assert.ok(longStory.chars > 1000);
    // Read once the story has settled, before the reader scrolls anywhere.
    const earlier = await play.page.evaluate("(() => { const b=document.querySelector('[aria-label=\"Hikâyenin önceki satırları\"]'); return b && { scrollHeight:b.scrollHeight, clientHeight:b.clientHeight, atEnd:b.scrollTop + b.clientHeight >= b.scrollHeight - 2, overflowY:getComputedStyle(b).overflowY }; })()");
    // The dice check is a margin note (ZarNotu): one sentence, the d20 the engine kept and a button that opens the whole check,
    // which sits in a hidden region until then.
    const noteState = () => play.page.evaluate("(() => { const card=document.querySelector('[data-testid=\"skill-check-result\"]'); const note=card?.closest('.kitap-zar-notu'); const button=note?.querySelector('.kitap-zar-notu-dugme'); return { cardShown:Boolean(card&&card.getClientRects().length), open:button?.getAttribute('aria-expanded'), width:note?.clientWidth, scrollWidth:note?.scrollWidth, label:[button?.getAttribute('aria-label'),button?.innerText,note?.querySelector('svg[role=\"img\"]')?.getAttribute('aria-label'),note?.innerText].join(' '), sentence:note?.querySelector('.kitap-kenar-metin')?.innerText ?? '', text:card?.innerText ?? '' }; })()");
    const initialRollCard = await noteState();
    assert.match(initialRollCard.sentence, /Gizlilik/i, "translated skill label should use the existing Turkish catalog");
    assert.equal(initialRollCard.open, "false", "the dice note should start closed");
    assert.equal(initialRollCard.cardShown, false, "the whole check stays hidden until the button opens it");
    assert.ok(initialRollCard.scrollWidth <= initialRollCard.width + 1, `dice note overflows at ${viewport.width}px`);
    assert.doesNotMatch(`${initialRollCard.label} ${initialRollCard.sentence}`, /DC\s*\d/i, "hidden DC must not appear in visible or accessible text");
    // The reader scrolls up with the wheel (their own input), then the note is brought to the middle of its page box.
    // On two pages the note's entry is on the left page, which keeps its own box; on one page it is the follow box.
    await play.page.evaluate("document.querySelector('[data-testid=\"skill-check-result\"]').closest('.transcript-scroll').setAttribute('data-note-scroller', 'yes')");
    await mouseWheel(play.page, '[data-note-scroller="yes"]', -300);
    await waitForValue(play.page, "(() => { const a=document.querySelector('[data-note-scroller=\"yes\"]'); return a.scrollHeight - a.scrollTop - a.clientHeight > 80; })()");
    await play.page.evaluate("document.querySelector('[data-testid=\"skill-check-result\"]').closest('.kitap-zar-notu').querySelector('.kitap-zar-notu-dugme').scrollIntoView({block:'center'})");
    // Note position = its button's own on-screen top, read once its layout has been stable for 3 consecutive 20 ms reads (the transcript auto-follows new messages).
    const cardTopOf = async () => {
      let last = null;
      for (let settled = 0, tries = 0; settled < 3 && tries < 200; tries += 1) {
        const now = await play.page.evaluate("document.querySelector('[data-testid=\"skill-check-result\"]').closest('.kitap-zar-notu').querySelector('.kitap-zar-notu-dugme').getBoundingClientRect().top");
        settled = now === last ? settled + 1 : 0; last = now;
        await delay(20);
      }
      return last;
    };
    const readingPositionBeforeCardToggle = await cardTopOf();
    await play.page.evaluate("document.querySelector('[data-testid=\"skill-check-result\"]').closest('.kitap-zar-notu').querySelector('.kitap-zar-notu-dugme').focus()");
    assert.equal(await play.page.evaluate("document.activeElement?.tagName === 'BUTTON' && document.activeElement.classList.contains('kitap-zar-notu-dugme')"), true, "the note's button should be keyboard-focusable");
    if (viewport.width === 390 || viewport.width === 1440) await saveScreenshot(play.page, `skill-check-card-${viewport.width}-closed.jpg`);
    await pressSpace(play.page);
    await waitForValue(play.page, "document.querySelector('[data-testid=\"skill-check-result\"]').closest('.kitap-zar-notu').querySelector('.kitap-zar-notu-dugme').getAttribute('aria-expanded') === 'true' && document.querySelector('[data-testid=\"skill-check-result\"]').getClientRects().length > 0");
    const openedRollCard = { text: (await noteState()).text, position: await cardTopOf() };
    if (viewport.width === 390 || viewport.width === 1440) await saveScreenshot(play.page, `skill-check-card-${viewport.width}-open.jpg`);
    assert.ok(Math.abs(openedRollCard.position - readingPositionBeforeCardToggle) <= 2, `expanding result details must not jump the story (${viewport.width}x${viewport.height}: note top ${readingPositionBeforeCardToggle} -> ${openedRollCard.position}, moved ${openedRollCard.position - readingPositionBeforeCardToggle}px)`);
    assert.match(openedRollCard.text, /Atılan zarlar|Kullanılan D20/);
    assert.match(openedRollCard.text, /Orta/);
    assert.match(openedRollCard.text, /Zorluk\s*Orta, DC 15/);
    assert.doesNotMatch(openedRollCard.text.replace(/Zorluk\s*Orta, DC 15/, ''), /DC\s*\d/i, "DC appears only in the difficulty row");
    await pressSpace(play.page);
    await waitForValue(play.page, "document.querySelector('[data-testid=\"skill-check-result\"]').getClientRects().length === 0");
    const closedRollPosition = await cardTopOf();
    assert.ok(Math.abs(closedRollPosition - readingPositionBeforeCardToggle) <= 2, `closing result details must not jump the story (${viewport.width}x${viewport.height}: note top ${readingPositionBeforeCardToggle} -> ${closedRollPosition}, moved ${closedRollPosition - readingPositionBeforeCardToggle}px)`);
    // Reading size lives in the Arayüz window (Yazı boyu: Normal / Büyük); the story text follows the book's body size.
    const storyFont = () => play.page.evaluate("(() => { const s=getComputedStyle(document.querySelector('.story-text')); return { size:parseFloat(s.fontSize), line:parseFloat(s.lineHeight), boy:document.querySelector('.kitap-oyun').getAttribute('data-kitap-boy') }; })()");
    const normalFont = await storyFont();
    assert.equal(normalFont.boy, "normal");
    await ayarlariAc(play.page);
    const windowBox = await play.page.evaluate(`(() => { const r=document.querySelector(${JSON.stringify(AYAR_PENCERESI)}).getBoundingClientRect(); return { left:r.left, right:r.right, top:r.top, bottom:r.bottom, innerWidth, innerHeight, scrollWidth:document.documentElement.scrollWidth }; })()`);
    assert.ok(windowBox.left >= 0 && windowBox.right <= windowBox.innerWidth && windowBox.top >= 0 && windowBox.bottom <= windowBox.innerHeight, `settings window is clipped at ${viewport.width}px: ${JSON.stringify(windowBox)}`);
    assert.ok(windowBox.scrollWidth <= windowBox.innerWidth, `settings overflow at ${viewport.width}px`);
    await play.page.evaluate(`document.querySelector(${JSON.stringify(ayarIcinde('[aria-label="Yazı boyu"] [role="radio"]:last-child'))}).focus()`);
    await pressSpace(play.page);
    await waitForValue(play.page, "document.querySelector('.kitap-oyun').getAttribute('data-kitap-boy') === 'buyuk'");
    const bigFont = await storyFont();
    assert.equal(bigFont.size - normalFont.size, 2, `Büyük must make the story text 2px larger: ${JSON.stringify({ normalFont, bigFont })}`);
    assert.ok(Math.abs(bigFont.line / bigFont.size - 1.55) < 0.01, `story line height stays 1.55: ${JSON.stringify(bigFont)}`);
    assert.ok(await play.page.evaluate("document.documentElement.scrollWidth <= innerWidth"), `settings change overflows at ${viewport.width}px`);
    assert.deepEqual(await play.page.evaluate("Object.keys(JSON.parse(localStorage.getItem('unwritten-kitap-ayar-v1'))).sort()"), ["boy", "duzen", "efektKapali", "el", "gorunum", "lambaKaranlikta"]);
    if (viewport.width === 390 || viewport.width === 800 || viewport.width === 1440) await saveScreenshot(play.page, `settings-window-${viewport.width}.jpg`);
    await ayarSecenegi(play.page, "Yazı boyu", "Normal");
    await waitForValue(play.page, "document.querySelector('.kitap-oyun').getAttribute('data-kitap-boy') === 'normal'");
    assert.deepEqual(await storyFont(), normalFont, "choosing Normal again returns the story text to its first size");
    await ayarlariKapat(play.page);
    const zoomEquivalent = await play.page.evaluate("({scrollWidth:document.documentElement.scrollWidth,innerWidth})");
    if (viewport.width === 800) {
      assert.ok(zoomEquivalent.scrollWidth <= zoomEquivalent.innerWidth, "1600px desktop at 200% browser zoom should fit an 800px CSS viewport");
    }
    // [GEVŞETME OLABİLİR] On two pages the story is shared by both: the right page (the follow box) need not overflow; the left page
    // holds the earlier lines in a box of its own, which overflows, is a scroll box and rests at its last line.
    if (viewport.width > 760) {
      assert.ok(earlier && earlier.scrollHeight > earlier.clientHeight && earlier.atEnd && ["auto", "scroll"].includes(earlier.overflowY), `desktop: the earlier lines should scroll in their own box and rest at their last line at ${viewport.width}px: ${JSON.stringify(earlier)}`);
    }
    // [GEVŞETME OLABİLİR] 31 Oct contract ("phone narrative expands into the page, no inner scroll box") replaced by the current
    // fixed-height phone shell: the transcript scrolls inside its own box, which must stay inside the viewport and reach its last message.
    else {
      assert.ok(longStory.scrollHeight > longStory.clientHeight, `mobile transcript should scroll inside its own box: ${JSON.stringify(longStory)}`);
      assert.ok(longStory.transcript?.height > 0 && longStory.transcript.bottom <= viewport.height + 1, `mobile transcript is clipped by the viewport: ${JSON.stringify(longStory)}`);
      assert.ok(longStory.scrollTop + longStory.clientHeight >= longStory.scrollHeight - 2, `mobile transcript must be scrolled to, and reach, its last message: ${JSON.stringify(longStory)}`);
      const composerBottom = await play.page.evaluate("(() => { const box=document.querySelector('[data-testid=\"command-box\"]'); return box ? box.getBoundingClientRect().bottom : null; })()");
      assert.ok(composerBottom === null || composerBottom <= viewport.height + 1, `composer is clipped below the phone viewport: ${composerBottom}`);
    }
    assert.ok(longStory.storyColumn?.height > 0, `story column is not visible at ${viewport.width}px: ${JSON.stringify(longStory)}`);
    assert.ok(longStory.sceneContext?.height > 0, `live scene context is not visible at ${viewport.width}px`);
    assert.ok(longStory.transcript?.height > 0, `campaign transcript is not visible at ${viewport.width}px`);
    assert.equal(longStory.lastParagraphVisible, true, `latest narration is outside the transcript viewport at ${viewport.width}px`);
    assert.ok(longStory.scrollWidth <= viewport.width, `play UI overflows at ${viewport.width}px`);
    assert.notEqual(longStory.css.contextOverflow, "auto", `scene context is clipped at ${viewport.width}px`);
    if (viewport.width > 760) assert.ok(longStory.transcript.height >= 320, `desktop narrative area too short: ${JSON.stringify(longStory)}`);
    // [GEVŞETME OLABİLİR] the transcript is now meant to be its own scroll box on phones (see above).
    else assert.ok(["auto", "scroll"].includes(longStory.css.transcriptOverflow), `mobile transcript must scroll inside its own box: ${JSON.stringify(longStory)}`);
    assert.equal(await play.page.evaluate("document.querySelector('[data-testid=\"header-character-hp\"] .kitap-muhur-sayi')?.textContent.trim()"), "12 / 12", "persistent health missing during exploration");
    assert.equal(await play.page.evaluate("document.querySelector('[data-testid=\"header-character-hp\"] [role=\"img\"]')?.getAttribute('aria-label')"), "Durum: can 12 / 12", "the health seal must say its number to a screen reader");
    assert.equal(await play.page.evaluate("Boolean(document.querySelector('[data-testid=\"combat-status-strip\"]'))"), false, "exploration fixture unexpectedly has active combat");

    // The writing field is on the page from the start (no open/close buttons): it takes the draft, the mode and Enter.
    const draft = "Kuzgun avlusunda dikkatlice yaklaşıyorum. ".repeat(20).slice(0, 825);
    await play.page.evaluate("document.querySelector('[data-testid=\"input-player-message\"]').focus()");
    const turnRequestCount = () => play.page.evaluate("window.__playFixture.apiRequests.filter((request) => request.path.endsWith('/turn') && request.method === 'POST').length");
    const clearDraft = () => play.page.evaluate("(() => { const input=document.querySelector('[data-testid=\"input-player-message\"]'); const setter=Object.getOwnPropertyDescriptor(HTMLTextAreaElement.prototype,'value').set; setter.call(input,''); input.dispatchEvent(new Event('input',{bubbles:true})); })()");
    // Touch keyboards and narrow screens write a new line with Enter; the field carries no desktop Enter hint at any width.
    assert.equal(await play.page.evaluate("Boolean(document.querySelector('[data-testid=\"desktop-enter-hint\"]'))"), false, "no layout may advertise desktop Enter submission");
    if (viewport.width <= 640) {
      await play.page.send("Input.insertText", { text: "telefon" });
      await press(play.page, "Enter", "Enter", 13);
      assert.equal(await play.page.evaluate("document.querySelector('[data-testid=\"input-player-message\"]').value"), "telefon", "touch-sized Enter must leave the non-empty draft unsent");
      assert.equal(await turnRequestCount(), 0);
      await clearDraft();
    } else {
      await play.page.evaluate(`document.querySelector(${JSON.stringify(KIP + '[aria-checked="true"]')}).focus()`);
      await press(play.page, "Enter", "Enter", 13);
      assert.equal(await turnRequestCount(), 0, "Enter outside the message box must not submit");
      await play.page.evaluate("document.querySelector('[data-testid=\"input-player-message\"]').focus()");
      await play.page.send("Input.insertText", { text: "satır bir" });
      await play.page.evaluate("window.__shiftEnterPrevented = null; window.addEventListener('keydown', event => { if (event.key === 'Enter' && event.shiftKey) window.__shiftEnterPrevented = event.defaultPrevented; }, { once: true });");
      await press(play.page, "Enter", "Enter", 13, 8);
      assert.equal(await turnRequestCount(), 0, "Shift+Enter must not submit");
      assert.equal(await play.page.evaluate("window.__shiftEnterPrevented"), false, "Shift+Enter must retain the browser default instead of being intercepted");
      assert.equal(await play.page.evaluate("document.querySelector('[data-testid=\"input-player-message\"]').value"), "satır bir", "the fixture must not fake a Shift+Enter newline");
      assert.equal(await turnRequestCount(), 0);
      await clearDraft();
      await play.page.send("Input.insertText", { text: "   " });
      await press(play.page, "Enter", "Enter", 13);
      assert.equal(await turnRequestCount(), 0, "whitespace-only Enter must not submit");
      await clearDraft();
      await play.page.send("Input.insertText", { text: "ime-marker" });
      await play.page.evaluate("(() => { const input=document.querySelector('[data-testid=\"input-player-message\"]'); input.dispatchEvent(new CompositionEvent('compositionstart',{bubbles:true})); input.dispatchEvent(new KeyboardEvent('keydown',{key:'Enter',bubbles:true,cancelable:true,isComposing:true})); input.dispatchEvent(new CompositionEvent('compositionend',{bubbles:true})); })()");
      await play.page.evaluate("document.querySelector('[data-testid=\"input-player-message\"]').dispatchEvent(new KeyboardEvent('keydown',{key:'Enter',bubbles:true,cancelable:true,repeat:true}))");
      assert.equal(await play.page.evaluate("document.querySelector('[data-testid=\"input-player-message\"]').value"), "ime-marker", "IME confirmation and repeated Enter must preserve the non-empty draft");
      assert.equal(await turnRequestCount(), 0, "IME confirmation and repeated Enter must not submit");
      await clearDraft();
    }
    await play.page.send("Input.insertText", { text: draft });
    const draftMeasure = await play.page.evaluate(`(() => { const input = document.querySelector('[data-testid="input-player-message"]'); const button = document.querySelector('[data-testid="button-send-turn"]'); const rect = button.getBoundingClientRect(); return { length: input.value.length, top: rect.top, bottom: rect.bottom, height: innerHeight, scrollY, scrollHeight: document.documentElement.scrollHeight, disabled: button.disabled }; })()`);
    assert.equal(draftMeasure.length, 825);
    assert.equal(draftMeasure.disabled, false);
    assert.equal(await play.page.evaluate(`document.querySelectorAll(${JSON.stringify(KIP)}).length`), 3);
    assert.equal(await seciliKip(play.page), "yap");
    await kipSec(play.page, "söyle");
    assert.equal(await seciliKip(play.page), "söyle");
    assert.equal(await play.page.evaluate("document.querySelector('[data-testid=\"input-player-message\"]').value.length"), 825, "changing mode must preserve the draft");
    assert.equal(await play.page.evaluate("window.__playFixture.lastTurn"), null, "changing mode must not submit a turn");
    await kipSec(play.page, "yap");
    assert.equal(await seciliKip(play.page), "yap");
    // A bookmark change keeps the draft and the mode, and a pointer press on a bookmark does not move the focus into the field.
    await ayracAc(play.page, "Karakter");
    assert.equal(await play.page.evaluate("document.querySelector('[data-testid=\"input-player-message\"]').value.length"), 825, "leaving for another bookmark must preserve the draft");
    await ayracAc(play.page, "Hikâye");
    assert.equal(await play.page.evaluate("document.querySelector('[data-testid=\"input-player-message\"]').value.length"), 825, "bookmark round trip must preserve the draft");
    assert.equal(await seciliKip(play.page), "yap", "bookmark round trip must preserve the mode");
    assert.notEqual(await play.page.evaluate("document.activeElement?.getAttribute('data-testid')"), "input-player-message", "coming back by a pointer press must not raise the phone keyboard");
    assert.equal(await play.page.evaluate("document.querySelector('[data-testid=\"input-player-message\"]').maxLength"), 4000);
    await tabTo(play.page, `${KIP}[aria-checked="true"]`, 120);
    await press(play.page, "ArrowRight", "ArrowRight", 39);
    await waitForValue(play.page, "document.activeElement?.textContent.trim() === 'söyle'");
    await pressSpace(play.page);
    await waitForValue(play.page, `document.querySelector(${JSON.stringify(KIP + '[aria-checked="true"]')})?.textContent.trim() === 'söyle'`);
    assert.equal(await seciliKip(play.page), "söyle", "the mode choice must be keyboard operable");
    assert.equal(await play.page.evaluate("document.querySelector('[data-testid=\"input-player-message\"]').value.length"), 825);
    await kipSec(play.page, "yap");
    assert.equal(await seciliKip(play.page), "yap");
    assert.equal(await play.page.evaluate("document.querySelector('.location-ribbon')"), null, "large duplicate location card must not sit above the story");
    assert.match(await play.page.evaluate("document.querySelector('[data-testid=\"header-location\"]')?.innerText ?? ''"), /Kuzgun Hanı avlusu/, "header must show the real current location");
    assert.equal(await play.page.evaluate("document.querySelector('[data-testid=\"exploration-disclosure\"]')"), null, "experimental controls must be removed from the story page");
    await ayracAc(play.page, "Dünya");
    await waitForSelector(play.page, '[data-testid="world-experimental"] > summary');
    assert.equal(await play.page.evaluate("document.querySelector('[data-testid=\"world-experimental\"]').open"), false, "experimental controls must default closed");
    assert.match(await play.page.evaluate("document.querySelector('[data-testid=\"world-experimental\"] > summary')?.innerText ?? ''"), /Ke[şŞ][iİ]f ve yolculuk/i); // innerText is upper-cased by CSS (KEŞİF); JS /i does not fold İ to i
    const beforeExperimentalToggle = await play.page.evaluate("({requests:window.__playFixture.apiRequests.length,state:window.__playFixture.stateSnapshot(),draft:document.querySelector('[data-testid=\"input-player-message\"]')?.value ?? null,lastTurn:window.__playFixture.lastTurn})");
    await play.page.evaluate("document.querySelector('[data-testid=\"world-experimental\"] > summary').scrollIntoView({block:'center'})");
    await mouseClick(play.page, '[data-testid="world-experimental"] > summary');
    assert.equal(await play.page.evaluate("document.querySelector('[data-testid=\"world-experimental\"]').open"), true);
    assert.equal(await play.page.evaluate("Boolean(document.querySelector('[data-testid=\"exploration-disclosure\"]'))"), true);
    const experimentalLayout = await play.page.evaluate("(() => { const content=document.querySelector('.world-experimental-content'); const r=content.getBoundingClientRect(); return { width:r.width, scrollWidth:content.scrollWidth, clientWidth:content.clientWidth, overflowY:getComputedStyle(content).overflowY }; })()");
    assert.ok(experimentalLayout.width > 0 && experimentalLayout.scrollWidth <= experimentalLayout.clientWidth, `experimental controls overflow horizontally: ${JSON.stringify(experimentalLayout)}`);
    assert.equal(experimentalLayout.overflowY, "visible", "experimental controls must not be trapped in a narrow inner scroll box");
    if (viewport.width === 390 || viewport.width === 1920) await saveScreenshot(play.page, `world-experimental-open-${viewport.width}.jpg`);
    assert.equal(await play.page.evaluate("window.__playFixture.apiRequests.length"), beforeExperimentalToggle.requests, "show/hide must not call any API");
    assert.equal(await play.page.evaluate("window.__playFixture.stateSnapshot()"), beforeExperimentalToggle.state, "show/hide must not change campaign mechanics/state");
    assert.equal(await play.page.evaluate("document.querySelector('[data-testid=\"input-player-message\"]')?.value ?? null"), beforeExperimentalToggle.draft, "show/hide must preserve the draft state");
    assert.equal(await play.page.evaluate("window.__playFixture.lastTurn"), beforeExperimentalToggle.lastTurn, "show/hide must not submit a turn");
    await play.page.evaluate("document.querySelector('[data-testid=\"world-experimental\"] > summary').scrollIntoView({block:'center'})");
    await mouseClick(play.page, '[data-testid="world-experimental"] > summary');
    assert.equal(await play.page.evaluate("document.querySelector('[data-testid=\"world-experimental\"]').open"), false);
    assert.equal(await play.page.evaluate("window.__playFixture.apiRequests.length"), beforeExperimentalToggle.requests);
    assert.equal(await play.page.evaluate("window.__playFixture.stateSnapshot()"), beforeExperimentalToggle.state);
    assert.equal(await play.page.evaluate("document.querySelector('[data-testid=\"input-player-message\"]')?.value ?? null"), beforeExperimentalToggle.draft);
    await press(play.page, "Escape", "Escape", 27);
    assert.equal(await seciliAyrac(play.page), "Dünya", "Escape must not throw the reader off the page");
    await ayracAc(play.page, "Hikâye");
    assert.equal(await play.page.evaluate("document.querySelector('[data-testid=\"input-player-message\"]').value.length"), 825, "returning from the world page preserves the existing draft");
    if (viewport.height >= 800) assert.ok(draftMeasure.bottom <= viewport.height, `Gönder is not visible without scrolling at ${viewport.width}px`);
    else {
      await play.page.evaluate("document.querySelector('[data-testid=\"button-send-turn\"]').scrollIntoView({ block: 'center' })");
      assert.ok(await play.page.evaluate("(() => { const r = document.querySelector('[data-testid=\"button-send-turn\"]').getBoundingClientRect(); return r.top >= 0 && r.bottom <= innerHeight })()"));
    }
    if (viewport.width === 390) {
      await play.page.send("Emulation.setDeviceMetricsOverride", { width:390, height:420, deviceScaleFactor:1, mobile:true });
      await frames(play.page, 3);
      await play.page.evaluate("document.querySelector('[data-testid=\"input-player-message\"]').focus(); document.querySelector('[data-testid=\"button-send-turn\"]').scrollIntoView({ block:'end' })");
      const keyboardMeasure = await play.page.evaluate("(() => { const r=document.querySelector('[data-testid=\"button-send-turn\"]').getBoundingClientRect(); return { viewport:innerHeight, top:r.top, bottom:r.bottom, visible:r.top>=0&&r.bottom<=innerHeight, visualViewport:visualViewport?.height }; })()");
      assert.equal(keyboardMeasure.visible, true, `send control obscured in keyboard-height viewport: ${JSON.stringify(keyboardMeasure)}`);
      metrics.push({ viewport:{width:390,height:420}, keyboardViewportSimulation:keyboardMeasure, note:"Headless browser: reduced mobile viewport height; OS keyboard itself is not available." });
      await saveScreenshot(play.page, "play-keyboard-viewport-390.jpg");
      await play.page.send("Emulation.setDeviceMetricsOverride", { width:390, height:844, deviceScaleFactor:1, mobile:true });
      await frames(play.page, 2);
    }
    await saveScreenshot(play.page, `play-${viewport.width}x${viewport.height}-draft.jpg`);
    await play.page.evaluate("document.querySelector('[data-testid=\"input-player-message\"]').focus()");
    await press(play.page, "Tab", "Tab", 9);
    // The microphone toggle (when the browser can listen) stands between the field and Gönder.
    if (await play.page.evaluate("document.activeElement?.getAttribute('aria-label')") === "Sesle yaz") await press(play.page, "Tab", "Tab", 9);
    assert.equal(await play.page.evaluate("document.activeElement?.getAttribute('data-testid')"), "button-send-turn");
    let preservedScrollTop = null;
    // A reader of the earlier story is on the one-flow page (another bookmark), whose box holds all of it; the two-page right page is only the last turns.
    if (viewport.width >= 1440) {
      await ayracAc(play.page, "Karakter");
      await mouseWheel(play.page, '[data-testid="transcript-scroll"]', -1200);
      await waitForValue(play.page, "(() => { const n=document.querySelector('[data-testid=\"transcript-scroll\"]'); return n.scrollTop < n.scrollHeight-n.clientHeight-20; })()");
      preservedScrollTop = await play.page.evaluate("document.querySelector('[data-testid=\"transcript-scroll\"]').scrollTop");
    }
    if (viewport.width > 760) {
      await play.page.evaluate("document.querySelector('[data-testid=\"input-player-message\"]').focus()");
      await press(play.page, "Enter", "Enter", 13, 0, false);
    } else {
          await mouseClick(play.page, '[data-testid="button-send-turn"]');
    }
    await waitForValue(play.page, "window.__playFixture.lastTurn?.message?.length === 825");
    await waitForValue(play.page, "Array.from(document.querySelectorAll('.story-text')).some(node => node.innerText.includes('Yankı:'))");
    await waitForValue(play.page, "document.querySelector('[data-testid=\"input-player-message\"]')?.value === ''");
    assert.equal(await play.page.evaluate("Boolean(document.querySelector('[data-testid=\"button-open-composer\"]'))"), false, "a turn leaves the input in place");
    assert.equal(await play.page.evaluate("Array.from(document.querySelectorAll('[data-testid^=\"transcript-player-\"] .kitap-soz')).at(-1)?.textContent"), draft, "the transcript must show the original player words verbatim");
    if (preservedScrollTop !== null) {
      // The cleared draft shrinks the input, so the story region grows a line or two; the reader stays where they were.
      assert.ok(Math.abs(await play.page.evaluate("document.querySelector('[data-testid=\"transcript-scroll\"]').scrollTop") - preservedScrollTop) <= 120, "a new response must not jump away from history being read");
      await waitForSelector(play.page, '[data-testid=\"button-new-response\"]');
      const jump = await play.page.evaluate(`(() => { const b = document.querySelector('[data-testid="button-new-response"]'); const r = b.getBoundingClientRect(); const box = document.querySelector('.transcript-region').getBoundingClientRect(); return { position: getComputedStyle(b).position, h: r.height, inside: r.left >= box.left && r.right <= box.right && r.top >= box.top && r.bottom <= box.bottom, border: getComputedStyle(b).borderTopWidth }; })()`);
      assert.ok(jump.position === "absolute" && jump.inside && jump.h >= 44 && jump.border !== "0px", `the new-response button should float over the story as a styled pill: ${JSON.stringify(jump)}`);
      assert.equal(await play.page.evaluate("document.activeElement?.getAttribute('data-testid')"), "input-player-message", "new responses must leave the focus in the input");
      await mouseClick(play.page, '[data-testid="button-new-response"]');
      await waitForValue(play.page, "(() => { const a=document.querySelector('[data-testid=\"transcript-scroll\"]'); const t=Array.from(document.querySelectorAll('[data-testid^=\"transcript-narration-\"]')).at(-1)?.getBoundingClientRect(); const r=a.getBoundingClientRect(); return Boolean(t&&t.bottom>r.top&&t.top<r.bottom&&a.scrollTop>0); })()");
      assert.equal(await play.page.evaluate("document.activeElement?.getAttribute('data-testid')"), "input-player-message", "pointer jump must preserve the existing focus");
      await ayracAc(play.page, "Hikâye");
    }
    // Karakter is a page of the book, not a drawer: its head carries the name and the seal, it scrolls in its own box under the bookmarks.
    await ayracAc(play.page, "Karakter");
    await waitForSelector(play.page, '[data-testid="panel-character-column"]');
    assert.equal(await play.page.evaluate("document.querySelector('[role=\"dialog\"]')"), null, "a bookmark page must not open a modal");
    const identityMeasure = await play.page.evaluate("(() => { const p=document.querySelector('[data-testid=\"character-identity-notes\"]'); const r=p.getBoundingClientRect(); return {width:r.width, scrollWidth:p.scrollWidth, clientWidth:p.clientWidth}; })()");
    assert.ok(identityMeasure.width >= 250, `character identity box too narrow: ${JSON.stringify(identityMeasure)}`);
    await play.page.evaluate("(() => { const panel=document.querySelector('[data-testid=\"kitap-ayrac-karakter\"] .kitap-oyun-panel'); panel.scrollTop=panel.scrollHeight; })()");
    assert.equal(await play.page.evaluate(`(() => { const r=document.querySelector(${JSON.stringify(AYRAC + '[aria-selected="true"]')}).getBoundingClientRect(); return r.top>=0&&r.bottom<=innerHeight; })()`), true, "the bookmarks must remain visible while the page is scrolled");
    await tabTo(play.page, AYRAC + '[aria-selected="true"]');
    let landedInPage = false;
    for (let step = 0; step < 30 && !landedInPage; step += 1) { // on two pages the left page comes first in reading and focus order
      await press(play.page, "Tab", "Tab", 9);
      landedInPage = await play.page.evaluate("!!document.activeElement?.closest('[data-testid=\"kitap-ayrac-karakter\"]')");
    }
    assert.equal(landedInPage, true, "Tab from the open bookmark must reach the page's own controls");
    if (viewport.width === 390) await saveScreenshot(play.page, "character-panel-390.jpg");

    // Dünya by touch: the bookmark opens the page, its inner tabs keep their arrow keys, and closed experimental controls take no focus.
    const worldBookmark = await ayracNoktasi(play.page, "Dünya");
    await play.page.send("Input.dispatchTouchEvent", { type: "touchStart", touchPoints: [{ x: worldBookmark.x, y: worldBookmark.y, id: 1 }] });
    await play.page.send("Input.dispatchTouchEvent", { type: "touchEnd", touchPoints: [] });
    await waitForValue(play.page, `document.querySelector('${AYRAC}[aria-selected="true"]')?.textContent.trim() === "Dünya"`);
    assert.equal(await play.page.evaluate("document.querySelector('[role=\"dialog\"]')"), null, "a bookmark page must not open a modal");
    assert.equal(await play.page.evaluate("document.querySelector('[data-testid=\"tab-world\"]')?.getAttribute('aria-selected')"), "true");
    if (viewport.width === 1440) {
      assert.equal(await play.page.evaluate("document.querySelector('[data-testid=\"world-experimental\"]')?.open ?? false"), false);
      await play.page.evaluate("document.querySelector('[data-testid=\"tab-world\"]').focus()");
      const focusTrail = [];
      for (let i = 0; i < 25; i += 1) {
        await press(play.page, "Tab", "Tab", 9);
        const focusState = await play.page.evaluate("(() => { const a=document.activeElement; return {hidden:Boolean(a?.closest('details:not([open]) .world-experimental-content')), shown:Boolean(a&&a.getClientRects().length), name:a?.getAttribute('data-testid') || a?.id || a?.getAttribute('aria-label') || `${a?.tagName}:${(a?.innerText||'').trim().slice(0,32)}`}; })()");
        assert.equal(focusState.hidden, false, "closed experimental controls must not receive focus");
        assert.equal(focusState.shown, true, `Tab must land on something on the screen: ${focusState.name}`);
        focusTrail.push(focusState.name);
      }
      assert.ok(new Set(focusTrail).size >= 4, `forward Tab traversal must visit real visible controls; trail=${JSON.stringify(focusTrail)}`);
      // The book itself never scrolls under a wheel over the page: only the page's own box moves.
      const scrollBefore = await play.page.evaluate("({page:document.scrollingElement.scrollTop,book:document.querySelector('.kitap-oyun').scrollTop})");
      const panelPoint = await targetPoint(play.page, '[data-testid="kitap-ayrac-dunya"] .kitap-oyun-panel');
      await mouseWheelAt(play.page, panelPoint.x, panelPoint.y, 700);
      await frames(play.page, 3);
      assert.deepEqual(await play.page.evaluate("({page:document.scrollingElement.scrollTop,book:document.querySelector('.kitap-oyun').scrollTop})"), scrollBefore, "wheel input over the world page must not scroll the book");
      await play.page.evaluate("document.querySelector('[data-testid=\"tab-world\"]').focus()");
    }
    await play.page.evaluate("document.querySelector('[data-testid=\"tab-world\"]').focus()");
    await press(play.page, "ArrowRight", "ArrowRight", 39);
    assert.equal(await play.page.evaluate("document.activeElement?.id"), "tab-npcs");
    assert.equal(await play.page.evaluate("document.activeElement?.getAttribute('aria-selected')"), "true");
    await press(play.page, "Tab", "Tab", 9);
    assert.equal(await play.page.evaluate("!!document.activeElement?.closest('[data-testid=\"kitap-ayrac-dunya\"]')"), true);
    if (viewport.width === 390 || viewport.width === 1440) await saveScreenshot(play.page, `world-panel-${viewport.width}.jpg`);
    await ayracAc(play.page, "Hikâye");
    const beforeSuggestionRequests = await turnRequestCount();
    const suggestionSelector = '[data-testid="button-suggestion-talk-npc-marek"]';
    const openSceneIdeas = async () => {
      await waitForSelector(play.page, '[data-testid="scene-ideas"] > summary');
      if (!await play.page.evaluate("document.querySelector('[data-testid=\"scene-ideas\"]')?.open")) {
        await play.page.evaluate("document.querySelector('[data-testid=\"scene-ideas\"] > summary')?.scrollIntoView({block:'center'})");
        await mouseClick(play.page, '[data-testid="scene-ideas"] > summary');
      }
      await waitForValue(play.page, "document.querySelector('[data-testid=\"scene-ideas\"]')?.open === true");
      await play.page.evaluate("document.querySelector('[data-testid=\"button-suggestion-talk-npc-marek\"]')?.scrollIntoView({block:'center'})");
    };
    assert.equal(await play.page.evaluate("document.querySelector('[data-testid=\"scene-ideas\"]')?.open"), false, "scene ideas stay closed until the player opens them");
    await openSceneIdeas();
    await mouseClick(play.page, suggestionSelector);
    await waitForSelector(play.page, '[data-testid="input-player-message"]');
    assert.equal(await play.page.evaluate("document.querySelector('[data-testid=\"input-player-message\"]').value"), "Marek ile konuşmak istiyorum.", "a suggestion puts the selected draft in the writing field");
    assert.equal(await seciliKip(play.page), "söyle");
    assert.equal(await play.page.evaluate("document.activeElement?.getAttribute('data-testid')"), "input-player-message");
    assert.equal(await turnRequestCount(), beforeSuggestionRequests, "choosing a suggestion does not submit");
    await openSceneIdeas();
    await mouseClick(play.page, suggestionSelector);
    assert.equal(await play.page.evaluate("document.querySelector('[data-testid=\"input-player-message\"]').value"), "Marek ile konuşmak istiyorum.", "a suggestion replaces the draft when the field already has one");
    assert.equal(await seciliKip(play.page), "söyle");
    assert.equal(await turnRequestCount(), beforeSuggestionRequests, "replacing a draft does not submit");
    await clearDraft();
    await kipSec(play.page, "yap");
    assert.equal(await seciliKip(play.page), "yap", "subsequent turn checks begin with their own draft and mode");
    // The journal is a bookmark, reached with the arrow keys from the story's; it opens no modal.
    await tabTo(play.page, AYRAC + '[aria-selected="true"]', 120);
    for (const next of ["Karakter", "Çanta", "Dünya", "Günlük"]) {
      await press(play.page, "ArrowRight", "ArrowRight", 39);
      await waitForValue(play.page, `document.querySelector('${AYRAC}[aria-selected="true"]')?.textContent.trim() === ${JSON.stringify(next)}`);
    }
    await waitForSelector(play.page, '[data-testid="panel-journal"]');
    assert.equal(await seciliAyrac(play.page), "Günlük");
    assert.equal(await play.page.evaluate("document.querySelector('[role=\"dialog\"]')"), null, "a bookmark page must not open a modal");
    if (viewport.width === 1920) await saveScreenshot(play.page, "bookmark-journal-1920.jpg");
    for (const back of ["Dünya", "Çanta", "Karakter", "Hikâye"]) {
      await press(play.page, "ArrowLeft", "ArrowLeft", 37);
      await waitForValue(play.page, `document.querySelector('${AYRAC}[aria-selected="true"]')?.textContent.trim() === ${JSON.stringify(back)}`);
    }
    if (viewport.width === 390) {
      const enterText = async (text, mode) => {
        if (mode === 'say') await kipSec(play.page, "söyle");
        await play.page.evaluate("document.querySelector('[data-testid=\"input-player-message\"]').focus()");
        await play.page.send("Input.insertText", { text });
        await play.page.evaluate("document.querySelector('[data-testid=\"button-send-turn\"]').click()");
      };
      await enterText("normal-marker");
      await waitForValue(play.page, "Array.from(document.querySelectorAll('.story-text')).some(node => node.innerText.includes('Yankı: normal-marker'))");

      await play.page.evaluate("window.__playFixture.holdNext()");
      await enterText("pending-marker");
      await waitForValue(play.page, "document.querySelector('[data-testid=\"button-send-turn\"]').disabled");
      await waitForSelector(play.page, '[data-testid="pending-turn-status"]');
      await mouseWheel(play.page, '[data-testid="transcript-scroll"]', -1000);
      await frames(play.page, 3);
      await saveScreenshot(play.page, "pending-turn-390.jpg");
      assert.equal(await play.page.evaluate("document.querySelector('[data-testid=\"pending-turn-status\"]').innerText.trim()"), "Hamlen işleniyor");
      assert.equal(await play.page.evaluate("getComputedStyle(document.querySelector('.pending-turn-mark .ouroboros')).animationDuration"), "22s");
      assert.equal(await play.page.evaluate("[...document.styleSheets].some((sheet) => [...sheet.cssRules].some((rule) => rule instanceof CSSKeyframesRule && rule.name === 'pending-turn-ouroboros'))"), true, "the keyframes the mark turns by exist (the duration alone reads 22s without them)");
      await play.page.send("Emulation.setEmulatedMedia", { features: [{ name: "prefers-reduced-motion", value: "reduce" }] });
      assert.equal(await play.page.evaluate("getComputedStyle(document.querySelector('.pending-turn-mark .ouroboros')).animationName"), "none", "reduced motion should show the mark without animation");
      // Looser than the old file, which took the position before the switch and held it through it (marked on the approval list): under reduced motion the story is typeset as plain text, each entry runs one line longer (79 to 105 px) and nine entries above the view push it down 233 px; Chrome's scroll anchoring does not carry that. So the position is taken once the preference is back to normal and the response must not move it.
      await play.page.send("Emulation.setEmulatedMedia", { features: [] });
      await steadyBox(play.page, '[data-testid="transcript-scroll"]', "getComputedStyle(document.querySelector('.pending-turn-mark .ouroboros')).animationName === 'pending-turn-ouroboros'");
      const mobileReadingPosition = await play.page.evaluate("({scrollY, transcriptTop:document.querySelector('[data-testid=\"transcript-scroll\"]').scrollTop})");
      assert.equal(await play.page.evaluate(`[...document.querySelectorAll(${JSON.stringify(KIP)})].every((mode) => mode.disabled)`), true, "the writing modes are locked while a move is on its way");
      assert.equal(await play.page.evaluate("document.querySelector('[data-testid=\"input-player-message\"]').disabled"), true);
      const pendingRequests = await play.page.evaluate("window.__playFixture.apiRequests.filter((request) => request.path.endsWith('/turn') && request.method === 'POST').length");
      await play.page.evaluate("document.querySelector('[data-testid=\"button-send-turn\"]').click()");
      await play.page.evaluate("document.querySelector('[data-testid=\"input-player-message\"]').dispatchEvent(new KeyboardEvent('keydown',{key:'Enter',bubbles:true,cancelable:true}))");
      assert.equal(await play.page.evaluate("window.__playFixture.apiRequests.filter((request) => request.path.endsWith('/turn') && request.method === 'POST').length"), pendingRequests, "pending request must block a duplicate submit");
      assert.equal(await play.page.evaluate("Array.from(document.querySelectorAll('.story-text')).some(node => node.innerText.includes('Yankı: pending-marker'))"), false);
      await play.page.evaluate("window.__playFixture.release()");
      await waitForValue(play.page, "Array.from(document.querySelectorAll('.story-text')).some(node => node.innerText.includes('Yankı: pending-marker'))");
      await waitForValue(play.page, "!document.querySelector('[data-testid=\"pending-turn-status\"]')");
      assert.equal(await play.page.evaluate("window.scrollY"), mobileReadingPosition.scrollY, "a mobile response must not scroll the reader");
      assert.equal(await play.page.evaluate("document.querySelector('[data-testid=\"transcript-scroll\"]').scrollTop"), mobileReadingPosition.transcriptTop, "a response must preserve the transcript's mobile reading position");
      await waitForSelector(play.page, '[data-testid="button-new-response"]');

      await play.page.evaluate("window.__playFixture.failNext()");
      await enterText("retry-marker", "say");
      await waitForValue(play.page, "!!document.querySelector('[data-testid=\"status-error\"]')");
      await waitForValue(play.page, "!document.querySelector('[data-testid=\"pending-turn-status\"]')");
      assert.equal(await play.page.evaluate("document.querySelector('[data-testid=\"input-player-message\"]').value"), "retry-marker");
      assert.equal(await seciliKip(play.page), "söyle", "error must preserve the selected mode");
      const failedActionId = await play.page.evaluate("window.__playFixture.lastTurn.action_id");
      // R02: the unclear failure offers an explicit retry; pressing Send again must not send a second move.
      await waitForSelector(play.page, '[data-testid="button-retry-turn"]');
      const requestsBeforeSend = await play.page.evaluate("window.__playFixture.apiRequests.filter((request) => request.path.endsWith('/turn') && request.method === 'POST').length");
      await play.page.evaluate("document.querySelector('[data-testid=\"button-send-turn\"]').click()");
      assert.equal(await play.page.evaluate("window.__playFixture.apiRequests.filter((request) => request.path.endsWith('/turn') && request.method === 'POST').length"), requestsBeforeSend, "a new move must not go out while the previous one is unresolved");
      assert.equal(await play.page.evaluate("document.querySelector('[data-testid=\"input-player-message\"]').value"), "retry-marker", "the draft is kept");
      await play.page.evaluate("document.querySelector('[data-testid=\"button-retry-turn\"]').click()");
      await waitForValue(play.page, "Array.from(document.querySelectorAll('.story-text')).some(node => node.innerText.includes('Yankı: retry-marker'))");
      assert.equal(await play.page.evaluate("window.__playFixture.lastTurn.action_id"), failedActionId, "retry must retain the original action id");
      await waitForValue(play.page, "document.querySelector('[data-testid=\"input-player-message\"]')?.value === ''");
    }
    const errors = play.page.exceptions;
    assert.deepEqual(errors, []);
    metrics.push({ viewport, longStory, draft: draftMeasure, menu: menuMeasure, jsExceptions: errors });
    play.page.close();
    await env.closeTarget(play.targetId);
  }

  const empty = await env.page(`${fixturePath}?screen=play&empty-state=1`, 1920, 1080);
  await waitForSelector(empty.page, '[data-testid=\"app-session\"]');
  await ayracAc(empty.page, "Karakter");
  assert.equal(await empty.page.evaluate("document.querySelector('[data-testid=\"karakter-yaninda\"] [role=\"group\"]')?.innerText"), "Yanında kimse yok");
  await ayracAc(empty.page, "Dünya");
  await mouseClick(empty.page, '[data-testid=\"tab-combat\"]');
  assert.equal(await empty.page.evaluate("document.querySelector('[data-testid=\"combat-idle-state\"] strong')?.innerText"), "Çatışma yok");
  assert.equal(await empty.page.evaluate("window.__playFixture.lastTurn"), null);
  empty.page.close();

  const touchDesktop = await env.page(`${fixturePath}?screen=play&touch=1`, 1440, 900);
  await waitForSelector(touchDesktop.page, '[data-testid="app-session"]');
  assert.equal(await touchDesktop.page.evaluate("navigator.maxTouchPoints"), 1);
  await waitForSelector(touchDesktop.page, '[data-testid="input-player-message"]');
  await touchDesktop.page.evaluate("document.querySelector('[data-testid=\"input-player-message\"]').focus()");
  assert.equal(await touchDesktop.page.evaluate("Boolean(document.querySelector('[data-testid=\"desktop-enter-hint\"]'))"), false, "touch-enabled desktop must hide the Enter hint while the composer is open");
  await touchDesktop.page.send("Input.insertText", { text: "touch-enter-marker" });
  await press(touchDesktop.page, "Enter", "Enter", 13, 0, false);
  assert.equal(await touchDesktop.page.evaluate("window.__playFixture.apiRequests.filter(request=>request.path.endsWith('/turn')&&request.method==='POST').length"), 0, "touch-enabled desktop Enter must not submit");
  assert.equal(await touchDesktop.page.evaluate("document.querySelector('[data-testid=\"input-player-message\"]').value"), "touch-enter-marker", "touch-enabled desktop Enter must preserve the draft");
  assert.deepEqual(touchDesktop.page.exceptions, []);
  touchDesktop.page.close();

  // On the phone one page shows at a time: the story's own box scrolls, a bookmark page scrolls in its own box, and the story
  // keeps its place while another page is open.
  const mobileScroll = await env.page(`${fixturePath}?screen=play`, 390, 844);
  await waitForSelector(mobileScroll.page, '[data-testid=\"app-session\"]');
  const storyTop = () => mobileScroll.page.evaluate("document.querySelector('[data-testid=\"transcript-scroll\"]').scrollTop");
  const pageBeforeDrawer = await mobileScroll.page.evaluate("(() => { const sc=document.querySelector('[data-testid=\"transcript-scroll\"]'); const max=sc.scrollHeight-sc.clientHeight; if(max<120) return {max,top:sc.scrollTop}; sc.scrollTop=160; return {max,top:sc.scrollTop}; })()");
  assert.ok(pageBeforeDrawer.max > 0, `mobile narrative (its own scroll box) must genuinely scroll: ${JSON.stringify(pageBeforeDrawer)}`);
  assert.ok(pageBeforeDrawer.top > 0, `test must start from a nonzero page scroll: ${JSON.stringify(pageBeforeDrawer)}`);
  await ayracAc(mobileScroll.page, "Karakter");
  const modalCanScroll = await mobileScroll.page.evaluate("(() => { const d=document.querySelector('[data-testid=\"kitap-ayrac-karakter\"] .kitap-oyun-panel'); return {max:d.scrollHeight-d.clientHeight, top:d.scrollTop}; })()");
  assert.ok(modalCanScroll.max > 0, `mobile bookmark page must have an internal scroll range: ${JSON.stringify(modalCanScroll)}`);
  await touchSwipeAt(mobileScroll.page, 190, 640, 190, 440);
  await frames(mobileScroll.page, 3);
  assert.ok(await mobileScroll.page.evaluate("document.querySelector('[data-testid=\"kitap-ayrac-karakter\"] .kitap-oyun-panel').scrollTop > 0"), "touch scrolling remains available inside the bookmark page");
  const pageDuringDrawer = await storyTop();
  await mouseWheelAt(mobileScroll.page, 190, 20, 550);
  await touchSwipeAt(mobileScroll.page, 190, 30, 190, 5);
  await frames(mobileScroll.page, 3);
  assert.equal(await storyTop(), pageDuringDrawer, "wheel and touch gestures on the bookmark row must not move the long mobile narrative");
  await ayracAc(mobileScroll.page, "Hikâye");
  assert.equal(await storyTop(), pageBeforeDrawer.top, "coming back restores the story's previous scroll position");
  await mouseWheelAt(mobileScroll.page, 190, 400, 240);
  await frames(mobileScroll.page, 3);
  assert.notEqual(await storyTop(), pageBeforeDrawer.top, "story scrolling works again after the other page closes");
  mobileScroll.page.close();

  for (const viewport of [{ width: 390, height: 844 }, { width: 1440, height: 900 }]) {
    const combat = await env.page(`${fixturePath}?screen=play&combat=1`, viewport.width, viewport.height);
    await waitForSelector(combat.page, '[data-testid="combat-status-strip"]');
    assert.equal(await combat.page.evaluate("document.querySelector('[data-testid=\"header-character-hp\"] .kitap-muhur-sayi')?.textContent.trim()"), "12 / 12");
    assert.match(await combat.page.evaluate("document.querySelector('[data-testid=\"combat-status-player\"]')?.innerText ?? ''"), /Can 12\/12/);
    await ayracAc(combat.page, "Dünya");
    assert.equal(await combat.page.evaluate("document.querySelector('[data-testid=\"tab-combat\"]')?.getAttribute('aria-label')"), "Çatışma sürüyor", "the combat tab says the fight is on");
    await saveScreenshot(combat.page, `combat-hp-${viewport.width}.jpg`);
    metrics.push({ viewport, combatHp: await combat.page.evaluate("({seal:document.querySelector('[data-testid=\"header-character-hp\"] .kitap-muhur-sayi')?.innerText,strip:document.querySelector('[data-testid=\"combat-status-player\"]')?.innerText})") });
    combat.page.close();
    await env.closeTarget(combat.targetId);
  }

  for (const viewport of [{ width: 390, height: 844 }, { width: 1440, height: 900 }]) {
    const creation = await env.page(`/tests/character-creation-fixture/`, viewport.width, viewport.height);
    await waitForSelector(creation.page, '[data-testid="screen-character-creation"]');
    await waitForValue(creation.page, "getComputedStyle(document.querySelector('.character-creation-screen')).backgroundColor === 'rgb(14, 18, 22)'");
    assert.equal(await creation.page.evaluate("getComputedStyle(document.querySelector('.character-creation-screen')).backgroundColor"), "rgb(14, 18, 22)");
    if (viewport.width === 390) await saveScreenshot(creation.page, "character-creation-390.jpg");
    if (viewport.width === 1440) await saveScreenshot(creation.page, "character-creation-1440.jpg");
    await creation.page.evaluate("document.querySelector('.cc-portrait-grid .cc-choice-card').click()");
    assert.equal(await creation.page.evaluate("!!document.querySelector('.cc-portrait-grid .cc-choice-card.selected')"), true);
    await creation.page.evaluate("document.querySelector('.cc-nav-next').click()");
    // Plan part B (owner decision, 2026-11-12): the first step is Tür, the next is Sınıf. Same checks, new order.
    assert.equal(await creation.page.evaluate("document.querySelector('.cc-step-title-text')?.innerText"), "Sınıfını Seç");
    await creation.page.evaluate("document.querySelector('.cc-nav-prev').click()");
    assert.equal(await creation.page.evaluate("document.querySelector('.cc-step-title-text')?.innerText"), "Türünü Seç");
    assert.equal(await creation.page.evaluate("!!document.querySelector('.cc-portrait-grid .cc-choice-card.selected')"), true);
    await creation.page.evaluate("document.querySelector('[data-testid=\"button-back-character-creation\"]').click()");
    assert.equal(await creation.page.evaluate("window.__creationFixture.backCount"), 1);
    assert.deepEqual(creation.page.exceptions, []);
    metrics.push({ viewport, characterCreation: "selection, next/back and return verified" });
    creation.page.close();
    await env.closeTarget(creation.targetId);
  }

  await writeFile(path.join(outputDir, "measurements.json"), JSON.stringify({ fixture: "fixed mock responses; not signed in and not a real campaign", metrics }, null, 2));
});

// ---- S4: rendered checks (one server and one browser for the file, same disposable fixtures) ----
// One dev server and one browser for the whole file (started by the first test, stopped when the file ends). Every test
// opens its own tabs, with empty storage and its own emulation, and closes them when it ends, even when it fails.
let sharedEnv = null;
// The children and the profile are kept here from the moment they exist, so a setup that fails half way is still cleaned up.
const started = { vite: null, browser: null, tempProfile: null };
after(async () => {
  await Promise.all([started.vite && stopChild(started.vite), started.browser && stopChild(started.browser)]);
  if (started.tempProfile) await rm(started.tempProfile, { recursive: true, force: true, maxRetries: 20, retryDelay: 250 });
});

async function startShared() {
  const tempProfile = await mkdtemp(path.join(os.tmpdir(), "ai-dnd-chromium-"));
  started.tempProfile = tempProfile;
  const vitePort = await freePort();
  const browserPort = await freePort();
  const require = createRequire(import.meta.url);
  const viteCli = path.join(path.dirname(require.resolve("vite/package.json")), "bin", "vite.js");
  const vite = spawn(process.execPath, [viteCli, "--config", "vite.config.ts", "--host", "127.0.0.1"], {
    cwd: process.cwd(),
    env: { ...process.env, PORT: String(vitePort), BASE_PATH: "/", REPL_ID: undefined, AI_DND_API_ORIGIN: `http://127.0.0.1:${await freePort()}` },
    stdio: "ignore",
  });
  started.vite = vite;
  const browser = spawn(chromiumPath, [
    "--headless=new", "--disable-gpu", "--disable-dev-shm-usage",
    `--remote-debugging-port=${browserPort}`, `--user-data-dir=${tempProfile}`,
    "about:blank",
  ], { stdio: "ignore" });
  started.browser = browser;
  const baseUrl = `http://127.0.0.1:${vitePort}`;
  // A fresh dev server compiles the page on its first request, which can take well over 10 s on a busy machine.
  await waitFor(`${baseUrl}${fixturePath}`, false, 600);
  await waitForBrowser(browser, browserPort);
  return { vite, browser, tempProfile, baseUrl, browserPort, firstPage: true };
}

async function startFixtureEnv(t) {
  sharedEnv ??= startShared();
  const shared = await sharedEnv;
  const opened = new Set();
  t.after(async () => {
    for (const targetId of opened) await fetch(`http://127.0.0.1:${shared.browserPort}/json/close/${targetId}`).catch(() => {});
  });
  const closeTarget = async (targetId) => { opened.delete(targetId); await fetch(`http://127.0.0.1:${shared.browserPort}/json/close/${targetId}`).catch(() => {}); };
  const pageAt = async (route, width, height) => {
    // Only the first page after the server start may wait for the dev server's first compile.
    const attempts = shared.firstPage ? 2400 : 400;
    shared.firstPage = false;
    return createPage(shared.browserPort, `${shared.baseUrl}${route}`, width, height, attempts, (targetId) => opened.add(targetId));
  };
  const open = async (route, width, height) => {
    const { page, targetId } = await pageAt(route, width, height);
    return { page, close: async () => { page.close(); await closeTarget(targetId); } };
  };
  return { open, page: pageAt, closeTarget };
}

const READING_STATES = [["night", "normal"], ["day", "normal"], ["night", "high"], ["day", "high"]];

function setReadingState(page, theme, contrast) {
  return page.evaluate(`(() => { document.documentElement.setAttribute('data-unw-theme', ${JSON.stringify(theme)}); document.documentElement.setAttribute('data-unw-contrast', ${JSON.stringify(contrast)}); })()`);
}

async function sweepAllStates(page, screenName) {
  for (const [theme, contrast] of READING_STATES) {
    await setReadingState(page, theme, contrast);
    await frames(page, 2);
    const sweep = await page.evaluate(RENDERED_CONTRAST_SCRIPT);
    assert.ok(sweep.checked >= 5, `${screenName} ${theme}/${contrast}: sweep saw only ${sweep.checked} text nodes`);
    assert.deepEqual(contrastOffenders(sweep), [], `${screenName} ${theme}/${contrast}: text below its threshold (4.5, story text 7)`);
  }
}

// The play screen is the book: its look is one of three themes (Gündüz, Gece, Karanlık) and normal or high contrast, all set through
// the Arayüz / Okuma window like the reader does. (The opening and creation screens above keep the old day/night tokens.)
const BOOK_STATES = [["gunduz", "normal"], ["gece", "normal"], ["karanlik", "normal"], ["gunduz", "high"], ["gece", "high"], ["karanlik", "high"]];
const TEMA_ADI = { gunduz: "Gündüz", gece: "Gece", karanlik: "Karanlık" };

// Leaves the window open, with the state set.
async function setBookState(page, theme, contrast) {
  if (!await page.evaluate(`Boolean(document.querySelector(${JSON.stringify(AYAR_PENCERESI)}))`)) await ayarlariAc(page);
  await ayarSecenegi(page, "Görünüm", TEMA_ADI[theme]);
  await ayarAnahtari(page, "Yüksek kontrast", contrast === "high");
  await waitForValue(page, `document.querySelector('.kitap-masa')?.getAttribute('data-kitap-tema') === ${JSON.stringify(theme)} && document.documentElement.getAttribute('data-unw-contrast') === ${JSON.stringify(contrast)}`);
}

async function sweepNow(page, label) {
  await frames(page, 2);
  const sweep = await page.evaluate(RENDERED_CONTRAST_FLAT_SCRIPT);
  assert.ok(sweep.checked >= 5, `${label}: sweep saw only ${sweep.checked} text nodes`);
  assert.deepEqual(contrastOffenders(sweep), [], `${label}: text below its threshold (4.5, story text 7)`);
}

// The attributes the settings window sets (tests 2, 3 and 4 prove the window drives them). For screens whose state is
// client-only (Hazırlık, level-up) and would be lost by a reload, which a stored setting needs.
function setBookStateByAttributes(page, theme, contrast) {
  return page.evaluate(`(() => {
    for (const el of [document.documentElement, document.querySelector('.kitap-masa'), document.querySelector('.kitap-oyun')]) el?.setAttribute('data-kitap-tema', ${JSON.stringify(theme)});
    document.documentElement.setAttribute('data-unw-theme', ${JSON.stringify(theme === "karanlik" ? "night" : "day")});
    document.documentElement.setAttribute('data-unw-contrast', ${JSON.stringify(contrast)});
  })()`);
}

// Per state: the settings window itself (viaWindow), then each bookmark page (the page is the book's, the window lies over it).
async function sweepBookStates(page, screenName, bookmarks = ["Hikâye"], { viaWindow = true } = {}) {
  for (const [theme, contrast] of BOOK_STATES) {
    if (viaWindow) {
      await setBookState(page, theme, contrast);
      await sweepNow(page, `${screenName} ${theme}/${contrast} Ayarlar`);
      await ayarlariKapat(page);
    } else {
      await setBookStateByAttributes(page, theme, contrast);
    }
    for (const ad of bookmarks) {
      await ayracAc(page, ad);
      // The root's attributes are written again from the stored setting on each bookmark change; the tested state is put back on it.
      if (!viaWindow) await setBookStateByAttributes(page, theme, contrast);
      await sweepNow(page, `${screenName} ${theme}/${contrast} ${ad}`);
      if (ad === "Dünya" && await page.evaluate("Boolean(document.querySelector('[data-testid=\"tab-combat\"].combat-live'))")) {
        await mouseClick(page, '[data-testid="tab-combat"]');
        await sweepNow(page, `${screenName} ${theme}/${contrast} Dünya / Çatışma`);
        await mouseClick(page, '[data-testid="tab-world"]');
      }
    }
    await ayracAc(page, "Hikâye");
  }
}

// The sweep judges the book's paper by its flat colour; this reads the real pixels behind the story's last lines (the paper
// grain and the lamp's shade included) with the text hidden, and returns the lowest contrast of the ink against them.
async function storyPixelContrast(page) {
  const lines = await page.evaluate(`(async () => {
    const hide = document.createElement('style');
    hide.id = "hide-text-for-pixels";
    hide.textContent = '*{color:transparent!important;text-shadow:none!important;caret-color:transparent!important}';
    const ink = getComputedStyle(document.querySelector('.story-text')).color;
    const rects = [];
    for (const p of document.querySelectorAll('.story-text')) {
      const range = document.createRange(); range.selectNodeContents(p);
      for (const q of range.getClientRects()) if (q.width > 40 && q.height > 4 && q.top >= innerHeight * 0.45 && q.bottom <= innerHeight && q.left >= 0 && q.right <= innerWidth) rects.push([q.left, q.top, q.width, q.height]);
    }
    document.head.appendChild(hide);
    await new Promise((done) => requestAnimationFrame(() => requestAnimationFrame(done)));
    return { ink, rects };
  })()`);
  const shot = await page.send("Page.captureScreenshot", { format: "png" });
  const result = await page.evaluate(`(async () => {
    document.getElementById('hide-text-for-pixels')?.remove();
    const bin = atob(${JSON.stringify(shot.data)}); const bytes = new Uint8Array(bin.length); for (let i = 0; i < bin.length; i += 1) bytes[i] = bin.charCodeAt(i);
    const image = await createImageBitmap(new Blob([bytes], { type: 'image/png' }));
    const canvas = document.createElement('canvas'); canvas.width = image.width; canvas.height = image.height;
    const context = canvas.getContext('2d', { willReadFrequently: true }); context.drawImage(image, 0, 0);
    const ink = ${JSON.stringify(lines.ink)}.match(/\\d+/g).map(Number);
    const linear = (v) => { const c = v / 255; return c <= 0.03928 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4); };
    const luminance = (r, g, b) => 0.2126 * linear(r) + 0.7152 * linear(g) + 0.0722 * linear(b);
    const inkLuminance = luminance(...ink);
    let lowest = Infinity;
    for (const [left, top, width, height] of ${JSON.stringify(lines.rects)}) {
      const data = context.getImageData(Math.floor(left), Math.floor(top), Math.ceil(width), Math.ceil(height)).data;
      for (let i = 0; i < data.length; i += 4) {
        const paper = luminance(data[i], data[i + 1], data[i + 2]);
        lowest = Math.min(lowest, (Math.max(inkLuminance, paper) + 0.05) / (Math.min(inkLuminance, paper) + 0.05));
      }
    }
    return { lines: ${JSON.stringify(lines.rects)}.length, lowest };
  })()`);
  return result;
}

test("rendered contrast: visible text holds 4.5:1 (story text 7:1) on opening, creation, play, combat and every bookmark page and the settings window, in the three book themes, normal and high contrast", async (t) => {
  const env = await startFixtureEnv(t);

  const opening = await env.open(`${fixturePath}?screen=opening`, 1280, 900);
  await waitForSelector(opening.page, '[data-testid="app-start"]');
  await sweepAllStates(opening.page, "opening");
  assert.deepEqual(opening.page.exceptions, []);
  await opening.close();

  const creation = await env.open("/tests/character-creation-fixture/", 1280, 900);
  await waitForSelector(creation.page, '[data-testid="screen-character-creation"]');
  await frames(creation.page, 3);
  await sweepAllStates(creation.page, "creation");
  assert.deepEqual(creation.page.exceptions, []);
  await creation.close();

  for (const query of ["?screen=play", "?screen=play&combat=1"]) {
    // 1920 is the widest page, where the lamp's shade falls farthest into the text (the real-pixel check below).
    const play = await env.open(`${fixturePath}${query}`, query === "?screen=play" ? 1920 : 1280, query === "?screen=play" ? 1080 : 900);
    await waitForSelector(play.page, '[data-testid="kitap-ayrac-hikaye"]');
    // The settings window is the same window in both fixtures, so it is swept once (the plain play screen); the combat screen sets the states directly.
    await sweepBookStates(play.page, `play${query}`, ["Hikâye", "Karakter", "Çanta", "Dünya", "Günlük"], { viaWindow: query === "?screen=play" });
    if (query === "?screen=play") {
      // Real pixels behind the story's last lines at 1920, in each theme: the sweep above reads the paper as one flat colour.
      for (const theme of ["gunduz", "gece", "karanlik"]) {
        await setBookState(play.page, theme, "normal");
        await ayarlariKapat(play.page);
        const pixels = await storyPixelContrast(play.page);
        assert.ok(pixels.lines >= 3, `${theme}: only ${pixels.lines} story lines found at the foot of the pages`);
        assert.ok(pixels.lowest >= 7, `${theme}: the story ink drops to ${pixels.lowest.toFixed(2)}:1 against the real paper pixels (needs 7:1)`);
      }
    }
    assert.deepEqual(play.page.exceptions, []);
    await play.close();
  }

  // The settings sheet on the phone (a window of its own, from the bottom) and the story page behind it.
  const phone = await env.open(`${fixturePath}?screen=play`, 390, 844);
  await waitForSelector(phone.page, '[data-testid="kitap-ayrac-hikaye"]');
  await sweepBookStates(phone.page, "play phone");
  assert.deepEqual(phone.page.exceptions, []);
  await phone.close();
});

test("375px play screen: the bookmarks, the desk row and the status strip each stay on one row, no label wraps, and they keep clear of the screen edges and of each other", async (t) => {
  const env = await startFixtureEnv(t);
  const play = await env.open(`${fixturePath}?screen=play`, 375, 800);
  await waitForSelector(play.page, '.kitap-ayraclar');
  for (const [theme, contrast] of BOOK_STATES) {
    await setBookState(play.page, theme, contrast);
    await ayarlariKapat(play.page);
    await frames(play.page, 3);
    const row = await play.page.evaluate(`(() => {
      const lineCount = (el) => { const tops = new Set(); const walk = document.createTreeWalker(el, NodeFilter.SHOW_TEXT); for (let n = walk.nextNode(); n; n = walk.nextNode()) { if (!n.nodeValue.trim()) continue; const range = document.createRange(); range.selectNodeContents(n); for (const r of range.getClientRects()) if (r.width > 0) tops.add(Math.round(r.top / 4)); } return tops.size; };
      const item = (el) => { const r = el.getBoundingClientRect(); const svg = el instanceof SVGElement; return { label: svg ? 'seal' : (el.textContent.trim() || el.getAttribute('aria-label') || el.className), left: r.left, right: r.right, top: r.top, lines: svg ? 1 : lineCount(el), clipped: el.scrollWidth > el.clientWidth + 1 }; };
      const visible = (el) => el.getBoundingClientRect().width > 0;
      const bookmarks = [...document.querySelectorAll('.kitap-ayraclar > *')].filter(visible).map(item);
      const desk = [...document.querySelectorAll('.kitap-masa-ust > *')].filter(visible).map(item);
      const strip = [...document.querySelectorAll('[data-testid="header-character-hp"] .kitap-durum > :is(svg, .kitap-muhur-sayi)')].filter(visible).map(item);
      return { width: innerWidth, scrollWidth: document.documentElement.scrollWidth, bookmarks, desk, strip };
    })()`);
    const tag = `${theme}/${contrast} ${JSON.stringify(row)}`;
    assert.ok(row.scrollWidth <= row.width, `page overflows at 375px ${tag}`);
    assert.ok(row.bookmarks.length === 5 && row.desk.length >= 1 && row.strip.length === 2, `a row lost its controls ${tag}`);
    const sideBySide = [...row.bookmarks, ...row.desk].sort((a, b) => a.left - b.left);
    for (const [name, items] of [["bookmark row", row.bookmarks], ["desk row", row.desk], ["status strip", row.strip]]) {
      assert.ok(Math.min(...items.map((i) => i.left)) >= 8 && Math.max(...items.map((i) => i.right)) <= row.width - 8, `${name} touches the screen edge ${tag}`);
      for (const it of items) {
        assert.equal(it.lines, 1, `"${it.label}" wraps ${tag}`);
        assert.equal(it.clipped, false, `"${it.label}" is clipped ${tag}`);
      }
    }
    for (let i = 1; i < sideBySide.length; i += 1) assert.ok(sideBySide[i].left >= sideBySide[i - 1].right - 0.5, `"${sideBySide[i].label}" overlaps its neighbour ${tag}`);
    for (let i = 1; i < row.strip.length; i += 1) assert.ok(row.strip[i].left >= row.strip[i - 1].right - 0.5, `"${row.strip[i].label}" overlaps its neighbour ${tag}`);
  }
  assert.deepEqual(play.page.exceptions, []);
  await play.close();
});

test("settings window: Escape closes it and returns focus to its opener, and picking a theme re-renders the page without a reload", async (t) => {
  const env = await startFixtureEnv(t);
  for (const [width, height] of [[1280, 900], [375, 800]]) {
    const play = await env.open(`${fixturePath}?screen=play`, width, height);
    await waitForSelector(play.page, '.kitap-ayraclar');
    const isOpener = `(() => { const b = [...document.querySelectorAll('.kitap-masa-ust button')].find((e) => e.textContent.trim() === "Ayarlar"); return document.activeElement === b; })()`;
    assert.equal(await play.page.evaluate(`Boolean(document.querySelector(${JSON.stringify(AYAR_KATMANI)}))`), false, "the settings are closed on load");
    // The keyboard opens it once: Tab to the Ayarlar button, Enter.
    for (let step = 0; step < 80 && !await play.page.evaluate(isOpener); step += 1) await press(play.page, "Tab", "Tab", 9);
    assert.equal(await play.page.evaluate(isOpener), true, "Tab reaches the Ayarlar button");
    // Enter on a button: key down, the character it types (a carriage return), key up.
    await play.page.send("Input.dispatchKeyEvent", { type: "keyDown", key: "Enter", code: "Enter", windowsVirtualKeyCode: 13 });
    await play.page.send("Input.dispatchKeyEvent", { type: "char", key: "Enter", code: "Enter", windowsVirtualKeyCode: 13, text: "\r", unmodifiedText: "\r" });
    await play.page.send("Input.dispatchKeyEvent", { type: "keyUp", key: "Enter", code: "Enter", windowsVirtualKeyCode: 13 });
    await waitForSelector(play.page, AYAR_PENCERESI);
    await waitForValue(play.page, `document.querySelector(${JSON.stringify(AYAR_PENCERESI)}).contains(document.activeElement)`);
    await press(play.page, "Escape", "Escape", 27);
    await waitForValue(play.page, `!document.querySelector(${JSON.stringify(AYAR_KATMANI)})`);
    await waitForValue(play.page, isOpener);
    assert.equal(await play.page.evaluate(isOpener), true, `focus returns to the button that opened the settings at ${width}px`);

    await play.page.evaluate("window.__noReload = true");
    await ayarlariAc(play.page);
    await ayarSecenegi(play.page, "Görünüm", "Gündüz");
    await waitForValue(play.page, "document.querySelector('.kitap-masa').getAttribute('data-kitap-tema') === 'gunduz'");
    const dayBackground = await play.page.evaluate(`getComputedStyle(document.querySelector(${JSON.stringify(AYAR_PENCERESI)})).backgroundColor`);
    await ayarSecenegi(play.page, "Görünüm", "Gece");
    await waitForValue(play.page, "document.querySelector('.kitap-masa').getAttribute('data-kitap-tema') === 'gece' && document.documentElement.getAttribute('data-kitap-tema') === 'gece'");
    await ayarSecenegi(play.page, "Görünüm", "Karanlık");
    await waitForValue(play.page, "document.querySelector('.kitap-masa').getAttribute('data-kitap-tema') === 'karanlik' && document.documentElement.getAttribute('data-kitap-tema') === 'karanlik'");
    assert.equal(await play.page.evaluate(`document.querySelector(${JSON.stringify(ayarIcinde('[aria-label="Görünüm"] [role="radio"][aria-checked="true"]'))})?.textContent.trim()`), "Karanlık");
    assert.notEqual(await play.page.evaluate(`getComputedStyle(document.querySelector(${JSON.stringify(AYAR_PENCERESI)})).backgroundColor`), dayBackground, "the open window repaints when the theme changes");
    assert.equal(await play.page.evaluate("window.__noReload === true"), true, "no page reload happened");
    assert.deepEqual(play.page.exceptions, []);
    await play.close();
  }
});

test("reading faces: Atkinson Hyperlegible (dyslexia setting), the book's Literata and its three hands (Charm, Kalam, Bad Script) load with Turkish glyphs and apply to the story text and the player's lines", async (t) => {
  const env = await startFixtureEnv(t);
  const play = await env.open(`${fixturePath}?screen=play`, 1280, 900);
  await waitForSelector(play.page, '.kitap-ayraclar');
  const sample = JSON.stringify("ğüşiöçİı");
  const faceLoads = async (family) => {
    let loaded = 0;
    for (let attempt = 0; attempt < 50 && !loaded; attempt += 1) {
      loaded = await play.page.evaluate(`document.fonts.load("16px '${family}'", ${sample}).then((faces) => faces.length)`);
      if (!loaded) await delay(200);
    }
    assert.ok(loaded > 0, `${family}: no face loaded for the Turkish sample`);
    assert.equal(await play.page.evaluate(`document.fonts.check("16px '${family}'", ${sample})`), true, `${family}: check is false for the Turkish sample`);
  };
  const faceOf = (selector) => play.page.evaluate(`getComputedStyle(document.querySelector(${JSON.stringify(selector)})).fontFamily`);
  // Dyslexia off (the default): the story text wears the book's face, the player's lines their chosen hand.
  await faceLoads("Literata");
  assert.match(await faceOf(".story-text"), /Literata/, "Literata is not the story text face");
  for (const [letter, family] of [["A", "Charm"], ["B", "Kalam"], ["C", "Bad Script"]]) {
    await ayarlariAc(play.page);
    await ayarSecenegi(play.page, "El yazısı", letter);
    await waitForValue(play.page, `document.querySelector('.kitap-masa').getAttribute('data-kitap-el') === ${JSON.stringify(letter.toLowerCase())}`);
    await ayarlariKapat(play.page);
    await faceLoads(family);
    assert.match(await faceOf(".kitap-soz"), new RegExp(family), `${family} is not the player's line face`);
  }
  // Dyslexia on: Atkinson Hyperlegible reaches the story text and the player's lines.
  await ayarlariAc(play.page);
  await ayarAnahtari(play.page, "Disleksi dostu yazı tipi", true);
  await waitForValue(play.page, "document.documentElement.getAttribute('data-unw-font') === 'dyslexia'");
  await ayarlariKapat(play.page);
  await faceLoads("Atkinson Hyperlegible");
  assert.match(await faceOf(".story-text"), /Atkinson Hyperlegible/, "Atkinson Hyperlegible is not the story text face");
  assert.match(await faceOf(".kitap-soz"), /Atkinson Hyperlegible/, "Atkinson Hyperlegible is not the player's line face");
  assert.deepEqual(play.page.exceptions, []);
  await play.close();
});

async function waitForSelector(page, selector) {
  const encoded = JSON.stringify(selector);
  for (let attempt = 0; attempt < 400; attempt += 1) {
    if (await page.evaluate(`!!document.querySelector(${encoded})`)) return;
    await delay(25);
  }
  const state = await page.evaluate(`(() => ({
    url: location.href,
    title: document.title,
    body: document.body?.innerText?.slice(0, 1200) ?? "",
    root: document.querySelector("#root")?.innerHTML?.slice(0, 1200) ?? "",
  }))()`);
  throw new Error(`Timed out waiting for selector ${selector}; state=${JSON.stringify(state)}; exceptions=${JSON.stringify(page.exceptions)}`);
}

async function waitForValue(page, expression, attempts = 400) {
  for (let attempt = 0; attempt < attempts; attempt += 1) {
    if (await page.evaluate(expression)) return;
    await delay(25);
  }
  const finalValue = await page.evaluate(expression);
  const state = await page.evaluate(`(() => ({ button: document.querySelector('[data-testid="button-send-turn"]')?.outerHTML, draft: document.querySelector('[data-testid="input-player-message"]')?.value, error: document.querySelector('[data-testid="status-error"]')?.innerText, lastTurn: window.__playFixture?.lastTurn }))()`);
  throw new Error(`Timed out waiting for ${expression}; value=${JSON.stringify(finalValue)}; state=${JSON.stringify(state)}`);
}

// ---- UI slice 3 S1: Hazırlık (spell preparation) screen against the fixture's preparing caster ----
async function pressSpace(page) {
  await page.send("Input.dispatchKeyEvent", { type: "keyDown", key: " ", code: "Space", windowsVirtualKeyCode: 32, text: " ", unmodifiedText: " " });
  await page.send("Input.dispatchKeyEvent", { type: "keyUp", key: " ", code: "Space", windowsVirtualKeyCode: 32 });
}

test("Hazırlık screen: fits 375px, is keyboard reachable, saves the player's own list, explains refusals and holds contrast in every reading state", async (t) => {
  const env = await startFixtureEnv(t);
  const phone = await env.open(`${fixturePath}?screen=play&caster=wizard`, 375, 800);
  await waitForSelector(phone.page, '[data-testid="spell-preparation"] input[value="Shield"]');
  const fit = await phone.page.evaluate(`(() => { const r = document.querySelector('[data-testid="spell-preparation"]').getBoundingClientRect(); return { left: r.left, right: r.right, width: innerWidth, scrollWidth: document.documentElement.scrollWidth }; })()`);
  assert.ok(fit.scrollWidth <= fit.width, `page overflows at 375px ${JSON.stringify(fit)}`);
  assert.ok(fit.left >= 0 && fit.right <= fit.width, `card leaves the screen ${JSON.stringify(fit)}`);
  assert.match(await phone.page.evaluate(`document.querySelector('[data-testid="spell-prepare-reason"]').textContent`), /Uzun dinlenmeyi bitirdin/);
  assert.match(await phone.page.evaluate(`document.querySelector('[data-testid="spell-window-row"]').textContent`), /Açık · uzun dinlenme/);
  await tabTo(phone.page, '[data-testid="spell-preparation"] input[value="Shield"]', 120);
  await pressSpace(phone.page);
  await waitForValue(phone.page, `document.querySelector('[data-testid="spell-preparation"] input[value="Shield"]').checked`);
  assert.match(await phone.page.evaluate(`document.querySelector('[data-testid="spell-prepare-count"]').textContent`), /^2 \/ 4 hazır$/);
  await tabTo(phone.page, '[data-testid="button-save-prepared"]', 40);
  await phone.page.send("Input.dispatchKeyEvent", { type: "keyDown", key: "Enter", code: "Enter", windowsVirtualKeyCode: 13, text: "\r", unmodifiedText: "\r" });
  await phone.page.send("Input.dispatchKeyEvent", { type: "keyUp", key: "Enter", code: "Enter", windowsVirtualKeyCode: 13 });
  await waitForSelector(phone.page, '[data-testid="spell-prepare-feedback"][data-tone="success"]');
  const sent = await phone.page.evaluate("window.__playFixture.lastPrepare");
  assert.deepEqual(sent.prepared, ["Magic Missile", "Shield"]);
  assert.match(sent.action_id, /^[0-9a-f-]{36}$/);
  assert.equal(Object.keys(sent).sort().join(","), "action_id,prepared");
  const said = await phone.page.evaluate(`document.querySelector('[data-testid="spell-prepare-feedback"]').textContent`);
  assert.match(said, /^Hazırlanan büyüler: .*\(Magic Missile\), .*\(Shield\)\. 2 boş yerin kaldı\.$/);
  assert.doesNotMatch(said, /engine text/);
  await sweepBookStates(phone.page, "hazırlık 375", ["Hikâye"], { viaWindow: false });
  assert.deepEqual(phone.page.exceptions, []);
  await phone.close();

  const desk = await env.open(`${fixturePath}?screen=play&caster=wizard&prep=level_up`, 1280, 900);
  await waitForSelector(desk.page, '[data-testid="spell-preparation"] input[value="Shield"]');
  assert.equal(await desk.page.evaluate(`document.querySelector('[data-testid="spell-preparation"] input[value="Magic Missile"]').disabled`), true, "a level step cannot take a spell out");
  assert.match(await desk.page.evaluate(`document.querySelector('[data-testid="spell-prepare-reason"]').textContent`), /yalnız büyü ekleyebilirsin/);
  await desk.page.evaluate(`document.querySelector('[data-testid="spell-preparation"] input[value="Sleep"]').click()`);
  await desk.page.evaluate("window.__playFixture.refusePrepare('prepare_window_closed')");
  await desk.page.evaluate(`document.querySelector('[data-testid="button-save-prepared"]').click()`);
  await waitForSelector(desk.page, '[data-testid="spell-prepare-feedback"][data-tone="error"]');
  const refusal = await desk.page.evaluate(`(() => { const n = document.querySelector('[data-testid="spell-prepare-feedback"]'); return { role: n.getAttribute('role'), text: n.textContent }; })()`);
  assert.equal(refusal.role, "alert");
  assert.match(refusal.text, /Hazırlık penceresi kapalı.*kaydedilmedi/);
  await sweepBookStates(desk.page, "hazırlık level_up desktop", ["Hikâye"], { viaWindow: false });
  assert.deepEqual(desk.page.exceptions, []);
  await desk.close();
});

// ---- UI slice 3 S2: Wizard/Cleric level-up controls rendered on the play page ----
test("Wizard and Cleric level-up: the earned step is offered (not 'henüz desteklenmiyor'), says the preparation window opens, fits 375px and holds contrast", async (t) => {
  const env = await startFixtureEnv(t);
  for (const [caster, width] of [["wizard", 375], ["cleric", 1280]]) {
    const play = await env.open(`${fixturePath}?screen=play&caster=${caster}&levelup=1`, width, 900);
    await waitForSelector(play.page, '[data-testid="button-open-level-up"]');
    await play.page.evaluate(`document.querySelector('[data-testid="button-open-level-up"]').click()`);
    await waitForSelector(play.page, '[data-testid="level-up-choices"]');
    const form = await play.page.evaluate(`document.querySelector('[data-testid="level-up-choices"]').textContent`);
    assert.doesNotMatch(form, /henüz desteklenmiyor/, caster);
    assert.match(form, /büyü hazırlama penceresi açık olur ve hazırlık sınırın 5 olur/, caster);
    assert.equal(await play.page.evaluate(`document.querySelector('[data-testid="button-confirm-level-up"]').disabled`), true, `${caster}: nothing confirmed yet`);
    if (caster === "wizard") {
      for (const [index, value] of [[1, "Shield"], [2, "Misty Step"]]) {
        await play.page.evaluate(`(() => { const s = document.querySelector('[data-testid="level-up-spellbook-${index}"]'); const set = Object.getOwnPropertyDescriptor(HTMLSelectElement.prototype, 'value').set; set.call(s, ${JSON.stringify(value)}); s.dispatchEvent(new Event('change', { bubbles: true })); })()`);
      }
    }
    await play.page.evaluate(`document.querySelector('[data-testid="level-up-confirm-caster"]').click()`);
    await waitForValue(play.page, `!document.querySelector('[data-testid="button-confirm-level-up"]').disabled`);
    const fit = await play.page.evaluate("({ width: innerWidth, scrollWidth: document.documentElement.scrollWidth })");
    assert.ok(fit.scrollWidth <= fit.width, `${caster}: page overflows ${JSON.stringify(fit)}`);
    await sweepBookStates(play.page, `level-up ${caster} ${width}`, ["Hikâye"], { viaWindow: false });
    assert.deepEqual(play.page.exceptions, []);
    await play.close();
  }
});