// The picture shown when a link of the site is shared: assets/logo/share-group.jpg, 1200 x 630.
//
//   node generator/art/share_picture.cjs     (needs playwright; run it after generator/art/logo.py)
//
// Browsers keep images for a year: when the picture changes, give it a new name here and in tools/.
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const ROOT = path.resolve(__dirname, '../..');
const inline = (file, type) => `data:${type};base64,${fs.readFileSync(path.join(ROOT, file)).toString('base64')}`;
const font = (family, file, style, weight) => `@font-face{font-family:'${family}';font-style:${style};font-weight:${weight};
  src:url(${inline(`site/assets/fonts/${file}.woff2`, 'font/woff2')})}`;

const PAGE = `<!doctype html><meta charset="utf-8"><style>
${font('Barlow Condensed', 'BarlowCondensed-BlackItalic', 'italic', 900)}
${font('Inter Tight', 'InterTight', 'normal', '100 900')}
body{margin:0;width:1200px;height:630px;position:relative;overflow:hidden;color:#fff;border-bottom:14px solid #e60046;box-sizing:border-box;
  background:radial-gradient(900px 620px at 36% 30%,#2a50e0,#0f23a0 62%,transparent),linear-gradient(120deg,#0f23a0 60%,#000f3c)}
.logo{position:absolute;left:92px;top:58px;width:430px}
h1{position:absolute;left:90px;top:246px;margin:0;font:italic 900 94px/.9 'Barlow Condensed';text-transform:uppercase}
h1 span{color:#ff4778}
p{position:absolute;left:92px;top:470px;margin:0;width:940px;font:500 28px/1.25 'Inter Tight';color:#e6ebff}
</style><img class="logo" src="${inline('assets/logo/svg/logo-A-main-white.svg', 'image/svg+xml')}">
<h1>Every jump counts.<br><span>So does every voice.</span></h1>
<p>Results, records, rankings and history of trampoline, double mini and tumbling, by athletes.</p>`;

async function main() {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1200, height: 630 } });
  await page.setContent(PAGE);
  await page.evaluate(() => document.fonts.ready);
  await page.screenshot({ path: path.join(ROOT, 'assets/logo/share-group.jpg'), type: 'jpeg', quality: 90 });
  await browser.close();
}

main();
