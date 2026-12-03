import fs from 'node:fs';
import path from 'node:path';
import puppeteer from 'puppeteer-core';

const CHROME = '/usr/bin/google-chrome-stable';
const BASE = 'http://127.0.0.1:8766/agent-blast-radius';
const OUT = '/workspace/revenue/off-x/site-shots';
const AXE = fs.readFileSync('/workspace/revenue/off-x/node_modules/axe-core/axe.min.js', 'utf8');
fs.mkdirSync(OUT, { recursive: true });

const browser = await puppeteer.launch({
  executablePath: CHROME,
  headless: 'new',
  args: ['--no-sandbox', '--disable-gpu', '--hide-scrollbars'],
});

async function axePage(page, label) {
  await page.addScriptTag({ url: `${BASE}/axe.min.js` });
  const results = await page.evaluate(async () => await axe.run(document, { resultTypes: ['violations'] }));
  const v = results.violations || [];
  console.log(`AXE ${label}: ${v.length} violations`);
  for (const item of v) {
    console.log(`  - ${item.id} (${item.impact}) ${item.help} nodes=${item.nodes.length}`);
    for (const n of item.nodes.slice(0, 3)) {
      console.log(`      ${n.target.join(' ')} :: ${n.failureSummary}`);
    }
  }
  return v;
}

// Desktop hero + full page
const desk = await browser.newPage();
await desk.setViewport({ width: 1440, height: 900, deviceScaleFactor: 1 });
await desk.emulateMediaFeatures([{ name: 'prefers-reduced-motion', value: 'reduce' }]);
await desk.goto(`${BASE}/`, { waitUntil: 'networkidle0', timeout: 30000 });
await desk.screenshot({ path: path.join(OUT, 'v2-hero-desktop.png'), type: 'png' });
await desk.evaluate(() => { const b=document.getElementById('sticky-cta'); if(b){ b.classList.remove('on'); b.style.display='none'; } document.body.classList.remove('sticky-on'); });
await desk.screenshot({ path: path.join(OUT, 'v2-home-desktop-full.png'), type: 'png', fullPage: true });
await desk.evaluate(() => { const b=document.getElementById('sticky-cta'); if(b){ b.style.display=''; } });

const vHome = await axePage(desk, 'home-desktop');

// Quiz result on desktop
const answers = [true, true, false, true, true, false]; // mix so result is mid/high-ish
for (let i = 0; i < answers.length; i++) {
  const btn = answers[i] ? 'button.quiz-yes, .quiz-actions button:first-of-type' : 'button.quiz-no, .quiz-actions button:last-of-type';
  // click visible yes/no
  const clicked = await desk.evaluate((yes) => {
    const q = document.querySelector('.quiz-actions');
    const buttons = [...document.querySelectorAll('#check button, .quiz button, [data-quiz] button, .quiz-card button')];
    const visible = buttons.filter(b => b.offsetParent !== null && /yes|no/i.test(b.textContent));
    const target = visible.find(b => b.textContent.trim().toLowerCase() === (yes ? 'yes' : 'no'));
    if (target) { target.click(); return target.textContent.trim(); }
    return 'none:' + visible.map(b => b.textContent.trim()).join(',');
  }, answers[i]);
  console.log('quiz click', i, clicked);
  await new Promise(r => setTimeout(r, 200));
}
await desk.evaluate(() => document.getElementById('check')?.scrollIntoView({ block: 'start' }));
await new Promise(r => setTimeout(r, 300));
const quizEl = await desk.$('#check') || await desk.$('#quiz') || await desk.$('.quiz');
if (quizEl) {
  await quizEl.screenshot({ path: path.join(OUT, 'v2-quiz-result.png'), type: 'png' });
} else {
  await desk.screenshot({ path: path.join(OUT, 'v2-quiz-result.png'), type: 'png' });
}

// Guides + article axe
const guides = await browser.newPage();
await guides.setViewport({ width: 1440, height: 900 });
await guides.goto(`${BASE}/guides/`, { waitUntil: 'networkidle0' });
const vGuides = await axePage(guides, 'guides');

const article = await browser.newPage();
await article.setViewport({ width: 1440, height: 900 });
await article.goto(`${BASE}/articles/what-can-your-coding-agent-read.html`, { waitUntil: 'networkidle0' });
const vArticle = await axePage(article, 'article');

// Mobile full page
const mob = await browser.newPage();
await mob.setViewport({ width: 375, height: 812, deviceScaleFactor: 2, isMobile: true, hasTouch: true });
await mob.emulateMediaFeatures([{ name: 'prefers-reduced-motion', value: 'reduce' }]);
await mob.goto(`${BASE}/`, { waitUntil: 'networkidle0' });
await mob.evaluate(() => { const b=document.getElementById('sticky-cta'); if(b){ b.classList.remove('on'); b.style.display='none'; } document.body.classList.remove('sticky-on'); });
await mob.screenshot({ path: path.join(OUT, 'v2-home-mobile-375.png'), type: 'png', fullPage: true });

const vMob = await axePage(mob, 'home-mobile');

await browser.close();
const all = [...vHome, ...vGuides, ...vArticle, ...vMob];
const critical = all.filter(v => v.impact === 'critical' || v.impact === 'serious');
console.log(JSON.stringify({
  shots: fs.readdirSync(OUT).filter(f => f.startsWith('v2-')),
  totalViolations: all.length,
  seriousOrCritical: critical.map(v => v.id),
}));
if (critical.length) process.exit(1);
