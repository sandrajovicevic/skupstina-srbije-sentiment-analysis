// Renderuje HTML slajdove (p1..p4.html) u PNG 1920x1080 headless Chromium-om.
// Upotreba: node fraze/skripte/render.js <ulazni_folder_sa_html> <izlazni_folder_za_png>
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const NAMES = { 'p1.html': 'slajd_1_vucic_fraze.png', 'p2.html': 'slajd_2_vucic_motivi.png',
                'p3.html': 'slajd_3_AV_ostali.png', 'p4.html': 'slajd_4_SL_manjine_predsedavajuci.png' };
(async () => {
  const [inDir, outDir] = process.argv.slice(2);
  fs.mkdirSync(outDir, { recursive: true });
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 });
  for (const [html, png] of Object.entries(NAMES)) {
    await page.goto('file://' + path.resolve(inDir, html));
    await page.waitForTimeout(300);
    await page.screenshot({ path: path.join(outDir, png) });
    console.log(png);
  }
  await browser.close();
})();
