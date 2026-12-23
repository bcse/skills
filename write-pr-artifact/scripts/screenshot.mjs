// node screenshot.mjs <page.html> <out-prefix>: one PNG per <figure> and one of the whole page, light and dark.
// Run it from a directory whose node_modules has @playwright/test, and give absolute paths.
import { createRequire } from "node:module";
import { join, resolve } from "node:path";
const { chromium } = createRequire(join(process.cwd(), "noop.js"))("@playwright/test");
const [file, out] = process.argv.slice(2);
const b = await chromium.launch();
for (const scheme of ["light", "dark"]) {
  const p = await b.newPage({ viewport: { width: 1000, height: 900 }, colorScheme: scheme, deviceScaleFactor: 1.5 });
  await p.goto("file://" + resolve(file));
  await p.evaluate(() => document.querySelectorAll("details").forEach((d) => (d.open = false)));
  const figs = await p.$$("figure");
  for (let i = 0; i < figs.length; i++) await figs[i].screenshot({ path: `${out}-${scheme}-fig${i + 1}.png` });
  await p.screenshot({ path: `${out}-${scheme}-full.png`, fullPage: true });
  await p.close();
}
await b.close();
