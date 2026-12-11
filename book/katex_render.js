// Replace pandoc's <span class="math inline|display">\(...\)</span> with
// KaTeX HTML, so the page needs no JavaScript to show math.
// Usage: node katex_render.js < in.html > out.html
const katex = require("katex");
const fs = require("fs");
const html = fs.readFileSync(0, "utf8");
const unescape = (s) => s.replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&quot;/g, '"')
  .replace(/&#39;/g, "'").replace(/&amp;/g, "&");
let n = 0, bad = 0;
const out = html.replace(/<span\s+class="math (inline|display)">([\s\S]*?)<\/span>/g, (m, kind, body) => {
  let tex = unescape(body).trim();
  tex = kind === "inline" ? tex.replace(/^\\\(/, "").replace(/\\\)$/, "") : tex.replace(/^\\\[/, "").replace(/\\\]$/, "");
  n++;
  try {
    return katex.renderToString(tex, { displayMode: kind === "display", throwOnError: true, output: "html" });
  } catch (e) {
    bad++;
    process.stderr.write(`KaTeX error: ${e.message.split("\n")[0]}  in: ${tex.slice(0, 120)}\n`);
    return katex.renderToString(tex, { displayMode: kind === "display", throwOnError: false, output: "html" });
  }
});
process.stderr.write(`math: ${n} expressions, ${bad} errors\n`);
process.stdout.write(out);
