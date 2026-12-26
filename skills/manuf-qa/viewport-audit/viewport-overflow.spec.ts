// Adapted from jakubkrehel/skills viewport-audit (https://github.com/jakubkrehel/skills @2c72762), MIT
// Playwright horizontal-overflow regression test template for golden-rule U5 (mobile-first).
// Copy into the target project's tests/ directory (requires @playwright/test already installed).
// Configure via VIEWPORT_ROUTES (comma-separated) or edit `fixed` below.
import { expect, test } from '@playwright/test';

const envRoutes = (process.env.VIEWPORT_ROUTES ?? '')
  .split(',')
  .map((s) => s.trim())
  .filter(Boolean);

const envWidths = (process.env.VIEWPORT_WIDTHS ?? '320,375,768,1280,1920')
  .split(',')
  .map((s) => Number(s.trim()))
  .filter((n) => Number.isFinite(n) && n > 0);

const fixed: Array<{ route: string; widths: number[]; selectors: string[] }> = envRoutes.length
  ? envRoutes.map((route) => ({ route, widths: envWidths, selectors: [] }))
  : [{ route: '/', widths: envWidths, selectors: [] }];

for (const { route, widths, selectors } of fixed) {
  for (const width of widths) {
    test(`${route} fits at ${width}px without horizontal overflow`, async ({ page }) => {
      await page.emulateMedia({ reducedMotion: 'reduce' });
      await page.setViewportSize({ width, height: 900 });
      await page.goto(route, { waitUntil: 'networkidle' });
      await page.evaluate(() => document.fonts.ready);
      const { sideways, outside } = await page.evaluate((list) => {
        const edge = document.documentElement.clientWidth;
        const past = (el: Element) => {
          const r = el.getBoundingClientRect();
          return r.left < -0.5 || r.right > edge + 0.5;
        };
        const badSelectors = list.filter((s) => [...document.querySelectorAll(s)].some(past));
        const bodyHits = [...document.body.querySelectorAll('*')]
          .filter((el) => {
            if ((el as SVGElement).ownerSVGElement) return false;
            const r = el.getBoundingClientRect();
            return r.width > 0 && r.height > 0 && past(el);
          })
          .map((el) => `${el.localName}${el.id ? `#${el.id}` : ''}`)
          .slice(0, 5);
        return {
          sideways: Math.max(0, document.documentElement.scrollWidth - edge),
          outside: badSelectors.length ? badSelectors : bodyHits,
        };
      }, selectors);
      expect(sideways, `${route} at ${width}px overflows horizontally by ${sideways}px (${outside.join(', ')})`).toBe(0);
      expect(outside, `${route} at ${width}px has elements outside viewport`).toEqual([]);
    });
  }
}
