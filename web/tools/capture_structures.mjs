// Renders the app's 3D viewer (AlphaFold DB models coloured by pipeline outputs) to PNG for the poster.
// Requires `npx vite preview --port 4173` running in web/.
import { chromium } from "@playwright/test";
const out = process.argv[2];
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1500, height: 1000 }, deviceScaleFactor: 2.5 });
for (const [name, label, mode] of [["BRCA1", /BRCA1 · Findlay/, "Disagreement"], ["PTEN", /PTEN · Mighell/, "Disagreement"], ["MSH2", /MSH2 · Jia/, "Disagreement"], ["PTEN_plddt", /PTEN · Mighell/, "Structural confidence"]]) {
  await page.goto("http://localhost:4173/#/explorer");
  await page.getByRole("radio", { name: label }).click();
  await page.getByTestId("mol-viewer").locator("canvas").waitFor({ timeout: 30000 });
  await page.getByLabel(new RegExp(mode)).check();
  await page.addStyleTag({ content: "[data-testid=mol-viewer] ~ div { display: none !important; }" });
  await page.waitForTimeout(2500);
  await page.getByTestId("mol-viewer").screenshot({ path: `${out}/structure_${name}.png` });
  console.log("captured", name);
}
await browser.close();
