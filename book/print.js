// Print an HTML file to PDF with Chromium.
// Usage: node print.js in.html out.pdf [cover]
const { chromium } = require("playwright");
(async () => {
  const [inp, out, mode] = process.argv.slice(2);
  const browser = await chromium.launch();
  const page = await browser.newPage();
  await page.goto("file://" + inp, { waitUntil: "load" });
  await page.evaluate(() => document.fonts.ready);
  const cover = mode === "cover";
  await page.pdf({
    path: out, format: "A4", printBackground: true, outline: !cover, tagged: !cover,
    displayHeaderFooter: !cover,
    headerTemplate: "<span></span>",
    footerTemplate: `<div style="width:100%;padding:0 19mm;font:7.5pt Inter,sans-serif;color:#8a8f98;display:flex;justify-content:space-between">
      <span>High-frequency trading and market microstructure, applied to B3</span><span class="pageNumber"></span></div>`,
    margin: cover ? { top: "0", bottom: "0", left: "0", right: "0" } : { top: "19mm", bottom: "21mm", left: "19mm", right: "19mm" },
  });
  await browser.close();
})();
