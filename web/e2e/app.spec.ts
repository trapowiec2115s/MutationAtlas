import { test, expect } from "@playwright/test";
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, resolve } from "node:path";

const here = dirname(fileURLToPath(import.meta.url));
const results = JSON.parse(readFileSync(resolve(here, "../../results/results.json"), "utf-8"));
const SHOTS = resolve(here, "../../docs/screenshots");

test("overview shows metrics identical to results.json", async ({ page }) => {
  const errors: string[] = [];
  page.on("pageerror", (e) => errors.push(e.message));
  await page.goto("/#/overview");
  for (const id of ["BRCA1_HUMAN_Findlay_2018", "PTEN_HUMAN_Mighell_2018", "MSH2_HUMAN_Jia_2020"]) {
    const g = results.assays[id].global;
    await expect(page.getByText(`ρ = ${g.spearman_rho.toFixed(3)}`).first()).toBeVisible();
    await expect(page.getByText(g.n_variants.toLocaleString("en-US")).first()).toBeVisible();
  }
  const total = ["BRCA1_HUMAN_Findlay_2018", "PTEN_HUMAN_Mighell_2018", "MSH2_HUMAN_Jia_2020"]
    .reduce((s, id) => s + results.assays[id].global.n_variants, 0);
  await expect(page.getByText(total.toLocaleString("en-US")).first()).toBeVisible();
  await expect(page.getByText(/Research use only/).first()).toBeVisible();
  await page.screenshot({ path: `${SHOTS}/overview.png`, fullPage: true });
  expect(errors).toEqual([]);
});

test("explorer renders 3D viewer, search selects residue and inspector shows variants", async ({ page }) => {
  await page.goto("/#/explorer");
  await expect(page.getByTestId("mol-viewer").locator("canvas")).toBeVisible({ timeout: 30_000 });
  await page.getByLabel("Residue or variant").fill("R130G");
  await page.getByRole("button", { name: "Go" }).click();
  await expect(page.getByText("R130G").first()).toBeVisible();
  await expect(page.getByText("Variants measured")).toBeVisible();
  await page.waitForTimeout(1500);
  await page.screenshot({ path: `${SHOTS}/explorer.png` });
  // invalid reference residue is reported, not silently accepted
  await page.getByLabel("Residue or variant").fill("W130G");
  await page.getByRole("button", { name: "Go" }).click();
  await expect(page.getByText(/Reference residue at 130 is R/)).toBeVisible();
});

test("statistics page shows Moran's I and Holm p identical to results.json", async ({ page }) => {
  await page.goto("/#/statistics");
  const t = results.assays["BRCA1_HUMAN_Findlay_2018"].spatial_primary.long_range_circular_shift;
  await expect(page.getByText(t.I.toFixed(4)).first()).toBeVisible({ timeout: 30_000 });
  await page.getByRole("radio", { name: /MSH2/ }).click();
  const m = results.assays["MSH2_HUMAN_Jia_2020"].spatial_primary.long_range_circular_shift;
  await expect(page.getByText(m.I.toFixed(4)).first()).toBeVisible({ timeout: 30_000 });
  await expect(page.getByText(m.p_holm_H1.toFixed(4)).first()).toBeVisible();
  await page.waitForTimeout(800);
  await page.screenshot({ path: `${SHOTS}/statistics.png`, fullPage: true });
});

test("comparison, methods and sources pages render", async ({ page }) => {
  for (const r of ["compare", "methods", "sources"]) {
    await page.goto(`/#/${r}`);
    await expect(page.locator("main h2").first()).toBeVisible();
    await page.waitForTimeout(600);
    await page.screenshot({ path: `${SHOTS}/${r}.png`, fullPage: true });
  }
  await expect(page.getByText(/Data provenance manifest/)).toBeVisible();
});

test("mobile layout has no horizontal page overflow", async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/#/overview");
  await expect(page.getByText(/Research question/)).toBeVisible();
  const overflow = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
  expect(overflow).toBeLessThanOrEqual(1);
  await page.screenshot({ path: `${SHOTS}/mobile_overview.png`, fullPage: true });
});
