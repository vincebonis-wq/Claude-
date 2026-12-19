const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  for (const v of ['diplome', 'comprendre']) {
    await p.goto('file://' + path.join(__dirname, 'story.html') + '?v=' + v);
    await p.waitForSelector('body[data-ready]');
    await p.waitForTimeout(300);
    await p.screenshot({ path: path.join(process.argv[2], `story-chakras-${v}.png`) });
  }
  await b.close();
})();
