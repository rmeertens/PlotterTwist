const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
(async () => {
  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const page = await browser.newPage({ viewport: { width: 960, height: 600 } });
  await page.route('http://local/**', r => { const p = path.join(__dirname, r.request().url().replace('http://local/', ''));
    r.fulfill({ body: fs.readFileSync(p), contentType: p.endsWith('.js') ? 'application/javascript' : 'text/html' }); });
  page.on('console', m => console.log('page:', m.text()));
  await page.goto('http://local/index.html'); await page.waitForFunction('window.ready === true');
  await page.evaluate(() => window.setFrame(0)); await page.waitForTimeout(500); await page.evaluate(() => window.setFrame(0));
  fs.mkdirSync('frames', { recursive: true }); fs.mkdirSync('keys', { recursive: true });
  for (let k = 0; k < (process.env.KEYS_ONLY ? 8 : 8); k++) { await page.evaluate(t => window.setFrame(t), k); await page.screenshot({ path: `keys/k${k}.png` }); }
  if (process.env.KEYS_ONLY) { await browser.close(); return; }
  const per = 14; let n = 0;
  for (let k = 0; k < 7; k++) for (let s = 0; s < per; s++) { await page.evaluate(t => window.setFrame(t), k + s / per); await page.screenshot({ path: `frames/f${String(n++).padStart(3, '0')}.png` }); }
  for (let s = 0; s < 10; s++) { await page.evaluate(() => window.setFrame(7)); await page.screenshot({ path: `frames/f${String(n++).padStart(3, '0')}.png` }); }
  await browser.close(); console.log('frames', n);
})();
