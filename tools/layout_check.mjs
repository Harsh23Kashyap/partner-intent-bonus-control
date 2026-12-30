// Layout checks that website/qa.config.json cannot express: chart labels that collide with each other or with
// chart lines, words broken inside the word, table columns hidden in a sideways scroll, content past a card's edge,
// arm bars of one pair drawn at different lengths, and a skip link that shows before it has focus. Pages taller than
// 16,000 px are also captured in 4,096 px bands, because one full-page capture in Chrome repeats past 16,384 px.
// Usage, from the package folder after `npm run build` in website/:
//   node tools/layout_check.mjs [package_dir] [--out dir]
// Playwright comes from the toolkit's QA install ($PRT_TOOLKIT/qa, default ../../toolkit/qa), or from a node_modules
// folder above tools/ when there is no toolkit. It drives Google Chrome.
// Writes layout-check.json, element screenshots in layout/ and band captures in layout/bands/ under qa/ or --out;
// an earlier report moves to history/ there. Exits 1 on any failure.
import crypto from "node:crypto";
import fs from "node:fs";
import http from "node:http";
import path from "node:path";
import { createRequire } from "node:module";

const args = process.argv.slice(2);
const outAt = args.indexOf("--out");
const outArg = outAt >= 0 ? args.splice(outAt, 2)[1] : null;
const pkg = path.resolve(args[0] || ".");
const toolkit = path.resolve(process.env.PRT_TOOLKIT || path.join(pkg, "..", "..", "toolkit"));
const fromToolkit = path.join(toolkit, "qa", "package.json");
const moduleAnchor = fs.existsSync(fromToolkit) ? fromToolkit : path.join(pkg, "website", "package.json");
const { chromium } = createRequire(moduleAnchor)("playwright");
const dist = path.join(pkg, "website", "dist");
const qaDir = outArg ? path.resolve(outArg) : path.join(pkg, "qa");
const outDir = path.join(qaDir, "layout");
const bandDir = path.join(outDir, "bands");
const reportPath = path.join(qaDir, "layout-check.json");
const BAND = 4096;
const configuredBase = process.env.SITE_BASE || "./";
const sitePrefix = configuredBase.startsWith("/") ? (configuredBase.endsWith("/") ? configuredBase : configuredBase + "/") : "/";
fs.mkdirSync(bandDir, { recursive: true });
for (const f of fs.readdirSync(bandDir)) if (f.endsWith(".png")) fs.rmSync(path.join(bandDir, f));
if (fs.existsSync(reportPath)) {
  fs.mkdirSync(path.join(qaDir, "history"), { recursive: true });
  fs.renameSync(reportPath, path.join(qaDir, "history", `layout-check-${new Date().toISOString().replace(/[:.]/g, "-")}.json`));
}

const TYPES = { ".html": "text/html; charset=utf-8", ".js": "text/javascript", ".css": "text/css", ".json": "application/json",
  ".svg": "image/svg+xml", ".woff2": "font/woff2", ".woff": "font/woff" };
const server = http.createServer((req, res) => {
  const requestPath = decodeURIComponent(new URL(req.url, "http://x").pathname);
  let rel = (requestPath.startsWith(sitePrefix) ? requestPath.slice(sitePrefix.length) : requestPath.replace(/^\/+/, "")) || "index.html";
  const file = path.join(dist, rel);
  if (!file.startsWith(dist) || !fs.existsSync(file) || fs.statSync(file).isDirectory()) {
    res.writeHead(404, { "content-type": TYPES[".html"] });
    return res.end(fs.readFileSync(path.join(dist, "404.html")));
  }
  res.writeHead(200, { "content-type": TYPES[path.extname(file)] || "application/octet-stream", "cache-control": "no-store" });
  res.end(fs.readFileSync(file));
});
await new Promise((r) => server.listen(0, "127.0.0.1", r));
const origin = `http://127.0.0.1:${server.address().port}`;

const VIEWS = [
  { name: "phone", width: 390, height: 844, text: 100 },
  { name: "tablet", width: 768, height: 1024, text: 100 },
  { name: "desktop", width: 1440, height: 900, text: 100 },
  { name: "tablet-text-200", width: 768, height: 1024, text: 200 },
  { name: "phone-text-250", width: 390, height: 844, text: 250 },
];

// Runs in the page. Text boxes are glyph cells (ascent to descent); an overlap under 1 px in either direction is ignored.
function chartCollisions() {
  const out = [];
  const box = (el) => el.getBoundingClientRect();
  const hit = (a, b) => Math.min(a.right, b.right) - Math.max(a.left, b.left) > 1 && Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top) > 1;
  for (const svg of document.querySelectorAll("svg.chart")) {
    const name = svg.getAttribute("aria-labelledby")?.split(" ")[0] || "chart";
    const frame = box(svg);
    const texts = [...svg.querySelectorAll("text")].filter((t) => t.textContent.trim());
    const rects = texts.map(box);
    texts.forEach((t, i) => {
      const r = rects[i];
      if (r.left < frame.left - 1 || r.right > frame.right + 1 || r.top < frame.top - 1 || r.bottom > frame.bottom + 1) out.push(`${name}: "${t.textContent}" runs outside the chart`);
      for (let j = i + 1; j < texts.length; j++) if (hit(r, rects[j])) out.push(`${name}: "${t.textContent}" overlaps "${texts[j].textContent}"`);
    });
    // A label painted with a stroke halo of 3 px or more masks the lines behind it, but not the points.
    const halo = texts.map((t) => { const cs = getComputedStyle(t); return cs.paintOrder.startsWith("stroke") && parseFloat(cs.strokeWidth) >= 3; });
    for (const m of svg.querySelectorAll("line, circle.point")) {
      const half = parseFloat(getComputedStyle(m).strokeWidth || "1") / 2;
      const mb = box(m);
      const grown = { left: mb.left - half, right: mb.right + half, top: mb.top - half, bottom: mb.bottom + half };
      texts.forEach((t, i) => {
        if (halo[i] && m.tagName === "line") return;
        if (hit(rects[i], grown)) out.push(`${name}: "${t.textContent}" touches a ${m.getAttribute("class") || m.tagName} mark`);
      });
    }
  }
  return out;
}

// A word counts as broken when its characters sit on more than one line. Hyphens and slashes are normal break points.
function brokenWords(selector) {
  const out = [];
  const word = /[\p{L}\p{N}][\p{L}\p{N}.,'\u2019_]*[\p{L}\p{N}]/gu;
  const range = document.createRange();
  for (const host of document.querySelectorAll(selector)) {
    const walker = document.createTreeWalker(host, NodeFilter.SHOW_TEXT);
    for (let node = walker.nextNode(); node; node = walker.nextNode()) {
      const parent = node.parentElement;
      if (parent.closest("svg, [hidden], script, style, .sr-only") || getComputedStyle(parent).visibility === "hidden") continue;
      for (const m of node.data.matchAll(word)) {
        range.setStart(node, m.index);
        range.setEnd(node, m.index + m[0].length);
        const lines = new Set([...range.getClientRects()].filter((r) => r.width > 0).map((r) => Math.round(r.top)));
        if (lines.size > 1) out.push(`"${m[0]}" in <${parent.tagName.toLowerCase()}>`);
      }
    }
  }
  return [...new Set(out)];
}

// The QA runner lets a named scroll region be wider than the page, but a table column that sits outside the region's
// box stays hidden until the reader scrolls sideways.
function clippedRegions() {
  return [...document.querySelectorAll("main [role=region]")]
    .filter((el) => el.getClientRects().length && getComputedStyle(el).overflowX !== "visible" && el.scrollWidth > el.clientWidth + 1)
    .map((el) => `${el.getAttribute("aria-label") || el.className}: ${el.scrollWidth} px of content in a ${el.clientWidth} px box`);
}

// Content that runs past its card's padding edge stays inside the page, so the page-level overflow check misses it.
// Chart internals and content of a clipping scroll box inside the card are left to the other checks.
function cardOverflow() {
  const out = [];
  for (const card of document.querySelectorAll("main .card")) {
    const cs = getComputedStyle(card);
    const box = card.getBoundingClientRect();
    const left = box.left + parseFloat(cs.borderLeftWidth) + parseFloat(cs.paddingLeft) - 1;
    const right = box.right - parseFloat(cs.borderRightWidth) - parseFloat(cs.paddingRight) + 1;
    for (const el of card.querySelectorAll("*")) {
      if (el.closest("svg") !== null && el.tagName.toLowerCase() !== "svg") continue;
      if (!el.getClientRects().length || getComputedStyle(el).visibility === "hidden") continue;
      let clipped = false;
      for (let p = el.parentElement; p && p !== card; p = p.parentElement) {
        if (getComputedStyle(p).overflowX !== "visible") { clipped = true; break; }
      }
      if (clipped) continue;
      const r = el.getBoundingClientRect();
      if (r.width > 0 && (r.right > right || r.left < left)) {
        out.push(`${el.tagName.toLowerCase()}${el.id ? "#" + el.id : ""} in ${card.className}: ${Math.round(r.left)} to ${Math.round(r.right)} px, card content ${Math.round(left + 1)} to ${Math.round(right - 1)} px`);
      }
    }
  }
  return out.slice(0, 8);
}

// The three arm bars of one pair are one chart: their tracks must have one length, or the fills are on different scales.
function armBarScale() {
  const out = [];
  for (const group of document.querySelectorAll("main .arm-bars")) {
    const widths = [...group.querySelectorAll(".arm-bar")].map((b) => Math.round(b.getBoundingClientRect().width * 10) / 10);
    if (widths.length && Math.max(...widths) - Math.min(...widths) > 1) {
      out.push(`${group.parentElement.dataset.slot || group.parentElement.id}: bar tracks ${widths.join(", ")} px`);
    }
  }
  return out;
}

function skipLinkState() {
  const a = document.querySelector("a.skip");
  if (!a) return { found: false };
  const hidden = a.getBoundingClientRect();
  a.focus();
  const focused = a.getBoundingClientRect();
  a.blur();
  return { found: true, hiddenBottom: hidden.bottom, hiddenRight: hidden.right, focused: { top: focused.top, bottom: focused.bottom, left: focused.left, right: focused.right }, viewport: innerHeight };
}

// Scrolls a band-tall viewport down the page; each band is its own capture, so none can repeat another.
async function captureBands(page, v) {
  const height = await page.evaluate(() => document.documentElement.scrollHeight);
  if (height <= 16000) return null;
  await page.setViewportSize({ width: v.width, height: BAND });
  await page.waitForTimeout(400);
  const bands = [];
  for (let k = 0; k * BAND < height; k++) {
    const top = await page.evaluate((y) => { scrollTo(0, y); return scrollY; }, k * BAND);
    await page.waitForTimeout(150);
    const file = `${v.name}-${String(k + 1).padStart(2, "0")}.png`;
    const buf = await page.screenshot({ path: path.join(bandDir, file) });
    bands.push({ file: `layout/bands/${file}`, top, sha256: crypto.createHash("sha256").update(buf).digest("hex") });
  }
  await page.setViewportSize({ width: v.width, height: v.height });
  return { height, bands };
}

const checks = [];
const captures = {};
const record = (name, ok, detail = "") => { checks.push({ name, ok, detail }); console.log(`${ok ? "ok  " : "FAIL"} ${name}${detail ? " : " + detail.slice(0, 300) : ""}`); };
const checkSkip = (label, s) => {
  if (!s.found) return record(`${label}: skip link present`, false, "no a.skip");
  record(`${label}: skip link hidden until focused`, s.hiddenBottom <= 0 || s.hiddenRight <= 0, `bottom ${s.hiddenBottom.toFixed(1)} px`);
  record(`${label}: skip link fully visible on focus`, s.focused.top >= 0 && s.focused.bottom <= s.viewport && s.focused.left >= 0, JSON.stringify(s.focused));
};

const browser = await chromium.launch({ channel: "chrome", headless: true });
try {
  for (const v of VIEWS) {
    const context = await browser.newContext({ viewport: { width: v.width, height: v.height } });
    const page = await context.newPage();
    await page.goto(origin + sitePrefix, { waitUntil: "domcontentloaded" });
    await page.waitForSelector("#main[data-ready]", { state: "attached", timeout: 15000 });
    await page.evaluate(() => document.querySelectorAll("details").forEach((d) => { d.open = true; }));
    if (v.text !== 100) await page.evaluate((s) => { document.documentElement.style.fontSize = s + "%"; }, v.text);
    await page.evaluate(() => document.fonts.ready);
    await page.waitForTimeout(300);
    const hits = await page.evaluate(chartCollisions);
    record(`${v.name}: chart labels clear of each other and of chart lines`, hits.length === 0, hits.join("; "));
    const broken = await page.evaluate(brokenWords, "main, footer");
    record(`${v.name}: no word broken inside the word (main, footer)`, broken.length === 0, broken.join("; "));
    const clipped = await page.evaluate(clippedRegions);
    record(`${v.name}: no scroll region hides content sideways`, clipped.length === 0, clipped.join("; "));
    const spill = await page.evaluate(cardOverflow);
    record(`${v.name}: nothing runs past its card's padding edge`, spill.length === 0, spill.join("; "));
    const scale = await page.evaluate(armBarScale);
    record(`${v.name}: the arm bars of each pair share one length`, scale.length === 0, scale.join("; "));
    checkSkip(v.name, await page.evaluate(skipLinkState));
    await page.evaluate(() => scrollTo(0, 0));
    await page.screenshot({ path: path.join(outDir, `${v.name}-top.png`), clip: { x: 0, y: 0, width: v.width, height: 240 } });
    for (const [sel, file] of [[".ruler", "ruler"], [".strip", "strip"], ["#case-facts", "facts"], ["[data-slot='example-bars']", "example-bars"],
      ["#case-arms .arm-bars", "case-bars"], ["#case-arms .table-scroll", "case-table"], [".table-alt", "ruler-table"]]) {
      await page.locator(sel).first().screenshot({ path: path.join(outDir, `${v.name}-${file}.png`) });
    }
    const cap = await captureBands(page, v);
    if (cap) {
      captures[v.name] = cap;
      const tops = cap.bands.map((b) => b.top);
      const covered = tops[0] === 0 && tops.every((t, i) => i === 0 || (t > tops[i - 1] && t <= tops[i - 1] + BAND)) && tops.at(-1) + BAND >= cap.height;
      record(`${v.name}: ${cap.bands.length} band captures cover the ${cap.height} px page`, covered, tops.join(", "));
      const unique = new Set(cap.bands.map((b) => b.sha256)).size === cap.bands.length;
      record(`${v.name}: no band capture repeats another`, unique, unique ? "" : "two bands have the same pixels");
    }
    await context.close();
  }
  for (const v of [VIEWS[0], VIEWS[4]]) {
    const context = await browser.newContext({ viewport: { width: v.width, height: v.height } });
    const page = await context.newPage();
    await page.goto(origin + sitePrefix + "no-such-page", { waitUntil: "domcontentloaded" });
    if (v.text !== 100) await page.evaluate((s) => { document.documentElement.style.fontSize = s + "%"; }, v.text);
    await page.waitForTimeout(300);
    checkSkip(`404 ${v.name}`, await page.evaluate(skipLinkState));
    const broken = await page.evaluate(brokenWords, "main, footer");
    record(`404 ${v.name}: no word broken inside the word (main, footer)`, broken.length === 0, broken.join("; "));
    await page.screenshot({ path: path.join(outDir, `404-${v.name}-top.png`), clip: { x: 0, y: 0, width: v.width, height: 240 } });
    await context.close();
  }
} finally {
  await browser.close();
  server.close();
}

const report = { generated_at: new Date().toISOString(), runner: "tools/layout_check.mjs", dist: "website/dist", views: VIEWS, band_px: BAND, captures, checks,
  passed: checks.filter((c) => c.ok).length, failed: checks.filter((c) => !c.ok).length };
fs.writeFileSync(reportPath, JSON.stringify(report, null, 1) + "\n");
console.log(`\nlayout check ${report.failed ? "FAIL" : "PASS"}: ${report.passed} passed, ${report.failed} failed`);
process.exit(report.failed ? 1 : 0);
