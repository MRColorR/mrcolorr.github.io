import { test, expect } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";
import { site } from "./site.mjs";

const visualLocales = ["en", "de", "zh-Hans"];
for (const [locale, route] of Object.entries(site.locales)) {
  for (const theme of site.themes) {
    for (const [journey, suffix] of [["home", ""], ["privacy", "privacy/"]]) {
      test.describe(`${locale}/${theme}/${journey}`, () => {
        test.use({ locale, colorScheme: theme });
        test("accessibility and responsive layout", async ({ page }, testInfo) => {
          const requests = [];
          page.on("request", r => requests.push(r.url()));
          await page.setViewportSize({ width: 320, height: 900 });
          await page.goto(route + suffix);
          await expect(page.locator("html")).toHaveAttribute("lang", locale);
          await expect(page.locator("main")).toBeVisible();
          await expect(page.locator("#theme")).toHaveValue("system");
          await expect(page.locator('meta[name=robots][content*=noindex]')).toHaveCount(0);
          expect(await page.evaluate(() => getComputedStyle(document.body).backgroundColor)).toBe(theme === "dark" ? "rgb(17, 25, 35)" : "rgb(251, 252, 254)");
          await page.evaluate(() => document.fonts.ready);
          const results = await new AxeBuilder({ page }).analyze();
          await testInfo.attach("axe-results", {
            body: JSON.stringify({ violations: results.violations, incomplete: results.incomplete }, null, 2),
            contentType: "application/json",
          });
          // Preserve all findings and surface non-blocking warnings for triage in CI.
          if (results.violations.length) console.warn(JSON.stringify(results.violations.map(v => ({id: v.id, impact: v.impact, targets: v.nodes.map(n => n.target)}))));
          expect(results.violations.filter(({ impact }) => impact === "serious" || impact === "critical")).toEqual([]);
          // Explicit reflow assertions at every breakpoint, all locales and themes.
          for (const width of site.widths) {
            await page.setViewportSize({ width, height: 900 });
            await expect.poll(() => page.evaluate(() => document.documentElement.scrollWidth <= document.documentElement.clientWidth + 1)).toBe(true);
            for (const selector of ["#language", "#theme"]) {
              const box = await page.locator(selector).boundingBox();
              expect(box.height).toBeGreaterThanOrEqual(44);
            }
            if (width <= 375) {
              const geometry = await page.evaluate(() => {
                const selectors = [".brand", ".mobile-nav summary", "#language", "#theme"];
                return selectors
                  .map(selector => document.querySelector(selector))
                  .filter(el => el && el.getBoundingClientRect().width > 0)
                  .map(el => {
                    const {top, left, right, width, height} = el.getBoundingClientRect();
                    return {top, left, right, width, height};
                  });
              });
              expect(geometry).toHaveLength(journey === "home" ? 4 : 3);
              for (let index = 0; index < geometry.length; index++) {
                const control = geometry[index];
                expect(control.width).toBeGreaterThanOrEqual(44);
                expect(control.height).toBeGreaterThanOrEqual(44);
                expect(Math.abs(control.top - geometry[0].top)).toBeLessThanOrEqual(1);
                expect(control.left).toBeGreaterThanOrEqual(0);
                expect(control.right).toBeLessThanOrEqual(width);
                if (index) expect(control.left - geometry[index - 1].right).toBeGreaterThanOrEqual(0);
              }
              if (journey === "home" && visualLocales.includes(locale)) {
                await expect(page.getByRole("banner")).toHaveScreenshot(`header-${locale}-${theme}-${width}.png`, {
                  animations: "disabled", caret: "hide", maxDiffPixelRatio: 0.02,
                });
              }
            }
            if (visualLocales.includes(locale)) {
              await expect(page).toHaveScreenshot(`${locale}-${theme}-${journey}-${width}.png`, { animations: "disabled", caret: "hide", maxDiffPixelRatio: 0.01 });
            }
          }
          // Page navigation does not contact a third party.
          expect(requests.filter(url => !url.startsWith(site.baseURL + "/"))).toEqual([]);
          if (journey === "home") {
            await page.locator(`footer a[href="${route}privacy/"]`).click();
            await expect(page).toHaveURL(site.baseURL + route + "privacy/");
          }
        });
      });
    }
  }
}

test("mobile menu opens and remains keyboard-operable", async ({ page }) => {
  await page.setViewportSize({ width: 320, height: 900 });
  await page.goto("/de/");
  const menu = page.locator(".mobile-nav summary");
  await menu.focus();
  await page.keyboard.press("Enter");
  await expect(page.locator(".mobile-nav")).toHaveAttribute("open", "");
  await page.keyboard.press("Tab");
  await expect(page.locator(".mobile-nav nav a").first()).toBeFocused();
  await page.keyboard.press("Enter");
  await expect(page).toHaveURL(site.baseURL + "/de/#experience");
});

test("theme and language preferences survive navigation", async ({ page }) => {
  await page.goto("/");
  await page.locator("#theme").selectOption("dark");
  await expect(page.locator("html")).toHaveAttribute("data-theme", "dark");
  await page.locator("#language").selectOption("/it/");
  await expect(page).toHaveURL(site.baseURL + "/it/");
  await expect(page.locator("#theme")).toHaveValue("dark");
  await page.locator('footer a[href="/it/privacy/"]').click();
  await expect(page).toHaveURL(site.baseURL + "/it/privacy/");
  await page.locator("#language").selectOption("/de/privacy/");
  await expect(page).toHaveURL(site.baseURL + "/de/privacy/");
  await expect(page.locator("#theme")).toHaveValue("dark");
  await page.locator("#theme").selectOption("system");
  await expect(page.locator("html")).not.toHaveAttribute("data-theme");
});
