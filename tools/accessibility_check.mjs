// Axe checks for the saved website at its production or local base path.
import fs from "node:fs";
import http from "node:http";
import path from "node:path";
import { createRequire } from "node:module";

const pkg = path.resolve(process.argv[2] || ".");
const website = path.join(pkg, "website");
const rootRequire = createRequire(path.join(website, "package.json"));
const { chromium } = rootRequire("playwright");
const axePath = rootRequire.resolve("axe-core");
const axeSource = fs.readFileSync(axePath, "utf8");
const axeVersion = rootRequire("axe-core/package.json").version;
const dist = path.join(website, "dist");
const qaDir = path.join(pkg, "qa", "axe");
fs.mkdirSync(qaDir, { recursive: true });
const base = process.env.SITE_BASE || "./";
const sitePrefix = base.startsWith("/") ? (base.endsWith("/") ? base : base + "/") : "/";
const contentTypes = { ".html": "text/html; charset=utf-8", ".js": "text/javascript", ".css": "text/css", ".json": "application/json", ".svg": "image/svg+xml", ".woff2": "font/woff2", ".woff": "font/woff" };
const server = http.createServer((req, res) => {
  const requestPath = decodeURIComponent(new URL(req.url, "http://x").pathname);
  const rel = (requestPath.startsWith(sitePrefix) ? requestPath.slice(sitePrefix.length) : requestPath.replace(/^\/+/, "")) || "index.html";
  const file = path.join(dist, rel);
  if (!file.startsWith(dist) || !fs.existsSync(file) || fs.statSync(file).isDirectory()) {
    res.writeHead(404, { "content-type": "text/html; charset=utf-8" });
    return res.end(fs.readFileSync(path.join(dist, "404.html")));
  }
  res.writeHead(200, { "content-type": contentTypes[path.extname(file)] || "application/octet-stream", "cache-control": "no-store" });
  res.end(fs.readFileSync(file));
});
await new Promise((resolve) => server.listen(0, "127.0.0.1", resolve));
const origin = `http://127.0.0.1:${server.address().port}`;
const pageUrl = origin + sitePrefix;
const cases = [
  ["desktop-default", 1440, "light", false, false],
  ["desktop-expanded", 1440, "light", true, false],
  ["desktop-dark", 1440, "dark", false, false],
  ["phone-default", 390, "light", false, false],
  ["phone-expanded", 390, "light", true, false],
  ["tablet-default", 768, "light", false, false],
  ["tablet-expanded", 768, "light", true, false],
  ["phone-404", 390, "light", false, true],
];
const browser = await chromium.launch({ channel: "chrome", headless: true });
let failures = 0;
try {
  for (const [name, width, colorScheme, expanded, missing] of cases) {
    const page = await browser.newPage({ viewport: { width, height: 900 }, colorScheme });
    const response = await page.goto(missing ? pageUrl + "404.html" : pageUrl, { waitUntil: "domcontentloaded" });
    if (!missing) await page.waitForSelector("#main[data-ready]");
    if (expanded) await page.locator("details").evaluateAll((nodes) => nodes.forEach((node) => { node.open = true; }));
    await page.addScriptTag({ content: axeSource });
    const result = await page.evaluate(async () => axe.run(document, { runOnly: { type: "tag", values: ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa"] } }));
    const summary = {
      checkedAt: new Date().toISOString(),
      engine: `axe-core ${axeVersion}`,
      page: name,
      viewportWidth: width,
      colorScheme,
      violationCount: result.violations.length,
      incompleteCount: result.incomplete.length,
      passCount: result.passes.length,
      violations: result.violations.map((item) => ({ id: item.id, impact: item.impact, nodes: item.nodes.length })),
      incomplete: result.incomplete.map((item) => ({ id: item.id, impact: item.impact, nodes: item.nodes.length })),
      httpStatus: response.status(),
    };
    fs.writeFileSync(path.join(qaDir, `${name}.json`), JSON.stringify(summary, null, 2) + "\n");
    console.log(`${name}: ${summary.violationCount} violations, ${summary.incompleteCount} incomplete, ${summary.passCount} passes`);
    if (summary.violationCount) failures += summary.violationCount;
    await page.close();
  }
} finally {
  await browser.close();
  server.close();
}
if (failures) process.exitCode = 1;
