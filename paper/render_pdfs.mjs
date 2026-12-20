import os from 'node:os';
import path from 'node:path';
import {createRequire} from 'node:module';
import {fileURLToPath} from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const home = os.homedir();
const pkgJson = process.env.PLAYWRIGHT_PACKAGE_JSON || path.join(home, 'kurzemnek-prometheus/work/hub-direct38-20261025/package.json');
const require = createRequire(pkgJson);
const {chromium} = require('playwright-core');

const chromeLibs = process.env.CHROMIUM_LIBRARY_PATH || path.join(home, '.chromelibs/x/usr/lib/x86_64-linux-gnu');
const browser = await chromium.launch({
  executablePath: process.env.CHROMIUM_PATH || path.join(home, '.cache/ms-playwright/chromium-1248/chrome-linux64/chrome'),
  headless: true,
  env: {
    ...process.env,
    LD_LIBRARY_PATH: [chromeLibs, process.env.LD_LIBRARY_PATH].filter(Boolean).join(':'),
  },
});

try {
  for (const [htmlFile, pdfFile, footerLeft] of [
    ['paper_en.html', 'MRM_ModelBench_Preprint_EN_v1.pdf', 'Kurzemnek (2026) · Machine-Readable Marketing Working Paper MRM-WP-2026-03-v1.0 (kurzemnek.ru/method)'],
    ['paper_ru.html', 'MRM_ModelBench_Paper_RU_v1.pdf', 'Курземнек (2026) · Серия препринтов Машиночитаемого маркетинга MRM-WP-2026-03-v1.0 (kurzemnek.ru/method)'],
  ]) {
    const page = await browser.newPage();
    await page.goto('file://' + path.join(__dirname, htmlFile), {waitUntil: 'networkidle'});
    await page.pdf({
      path: path.join(__dirname, pdfFile),
      format: 'A4',
      printBackground: true,
      displayHeaderFooter: true,
      headerTemplate: '<div></div>',
      footerTemplate: `<div style="width:100%;font-size:8px;color:#64748b;font-family:sans-serif;padding:0 16mm;display:flex;justify-content:space-between;"><span>${footerLeft}</span><span>Page <span class="pageNumber"></span> of <span class="totalPages"></span></span></div>`,
      margin: {top: '14mm', bottom: '16mm', left: '15mm', right: '15mm'},
    });
    console.log('Rendered', pdfFile);
    await page.close();
  }
} finally {
  await browser.close();
}
