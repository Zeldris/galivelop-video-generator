// Foto de un HTML. Uso: GW_PLAYWRIGHT_DIR=../galivelop node foto.mjs entrada.html salida.png ancho alto
import { createRequire } from 'node:module';
import { join, resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

const [, , html, png, w, h] = process.argv;
const dir = resolve(process.env.GW_PLAYWRIGHT_DIR ?? '.');
const load = createRequire(join(dir, 'x.js'));
let pw;
for (const name of ['playwright', '@playwright/test', 'playwright-core']) {
  try { pw = load(name); break; } catch { /* se prueba el siguiente */ }
}
if (!pw) {
  console.error(`foto: no encuentro Playwright en ${dir}; pon en GW_PLAYWRIGHT_DIR la carpeta que lo tiene instalado`);
  process.exit(1);
}
const browser = await pw.chromium.launch();
const page = await browser.newPage({ viewport: { width: +w, height: +h }, deviceScaleFactor: 2 });
await page.goto(pathToFileURL(resolve(html)).href);
await page.evaluate(() => document.fonts.ready);
await page.screenshot({ path: png });
await browser.close();
