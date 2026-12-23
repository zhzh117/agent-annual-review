// Optional CLI, for locally generated reports. Uses the same canvas as the download button.
const fs = require('node:fs');
const path = require('node:path');
const { pathToFileURL } = require('node:url');
const { chromium } = require('playwright');

async function main() {
  const [, , input, output, skin] = process.argv;
  if (!input || !output || !/\.png$/i.test(output) || path.resolve(input) === path.resolve(output)) {
    throw new Error('Usage: node export-receipt.cjs report.html receipt.png [editorial|pop|bento|noir]');
  }
  if (skin && !['editorial', 'pop', 'bento', 'noir'].includes(skin)) throw new Error('Unknown skin');
  const options = { headless: true };
  if (!fs.existsSync(chromium.executablePath())) options.channel = process.platform === 'win32' ? 'msedge' : 'chrome';
  const browser = await chromium.launch(options);
  try {
    const page = await browser.newPage({ offline: true });
    await page.goto(pathToFileURL(path.resolve(input)).href);
    const data = await page.evaluate(async sk => {
      await document.fonts.ready;
      const cv = window.AgentYearReview.drawPoster('receipt', sk);
      if (cv.width !== 1080 || cv.height !== 1920) throw new Error('Unexpected receipt size');
      return cv.toDataURL('image/png').split(',')[1];
    }, skin);
    fs.mkdirSync(path.dirname(path.resolve(output)), { recursive: true });
    fs.writeFileSync(output, Buffer.from(data, 'base64'));
    console.log('OK', output, '1080 x 1920');
  } finally {
    await browser.close();
  }
}
main().catch(error => { console.error(error.message); process.exitCode = 1; });
