// Renders conference/poster/poster_A0.html to PDF (A0 portrait, vector text) and PNG (150 DPI).
import { chromium } from "@playwright/test";
import { pathToFileURL } from "node:url";
import { resolve } from "node:path";
const html = resolve(process.argv[2]);
const outDir = resolve(process.argv[3]);
const browser = await chromium.launch();
const page = await browser.newPage();
await page.goto(pathToFileURL(html).href, { waitUntil: "networkidle" });
await page.pdf({ path: `${outDir}/poster_A0.pdf`, width: "841mm", height: "1189mm", printBackground: true, preferCSSPageSize: true });
// 150 DPI PNG: A0 = 33.11 x 46.81 in -> 4967 x 7022 px; CSS px at 96 dpi = 3179 x 4494, scale 1.5625
const p2 = await browser.newPage({ viewport: { width: 3179, height: 4494 }, deviceScaleFactor: 1.5625 });
await p2.goto(pathToFileURL(html).href, { waitUntil: "networkidle" });
await p2.screenshot({ path: `${outDir}/poster_A0_150dpi.png`, fullPage: false });
const overflow = await p2.evaluate(() => {
  const foot = document.querySelector("footer").getBoundingClientRect().top;
  const cols = [...document.querySelectorAll("main > div")].map((c) => Math.round(foot - c.lastElementChild.getBoundingClientRect().bottom));
  return { spaceAboveFooterPx: cols, docHeight: document.documentElement.scrollHeight, page: window.innerHeight };
});
console.log(JSON.stringify(overflow));
await browser.close();
