// node stills.mjs <outdir> <frame,frame,...> [scale]
import { bundle } from "@remotion/bundler";
import { openBrowser, renderStill, selectComposition } from "@remotion/renderer";
import path from "node:path";
const [out, list, scale = "0.5"] = process.argv.slice(2);
const serveUrl = await bundle({ entryPoint: path.resolve("src/index.ts") });
const browser = await openBrowser("chrome");
const composition = await selectComposition({ serveUrl, id: "Video", puppeteerInstance: browser });
const q = list.split(",").map(Number);
await Promise.all(Array.from({ length: 5 }, async () => {
  for (let f; (f = q.shift()) !== undefined; )
    await renderStill({ serveUrl, composition, frame: f, puppeteerInstance: browser, scale: Number(scale), imageFormat: "jpeg", output: path.join(out, `f${String(f).padStart(4, "0")}.jpg`) });
}));
await browser.close({ silent: true });
