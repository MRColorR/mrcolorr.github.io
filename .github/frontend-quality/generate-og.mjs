// Refresh the source Open Graph image with the same pinned Chromium used in tests.
// No HTTP requests, external fonts, or production runtime dependencies.
import { readFile } from "node:fs/promises";
import { fileURLToPath } from "node:url";
import { chromium } from "@playwright/test";

const photo = await readFile(new URL("../../images/Mattia.jpg", import.meta.url));
const output = fileURLToPath(new URL("../../images/og-image.png", import.meta.url));
const browser = await chromium.launch();
try {
  const page = await browser.newPage({ viewport: { width: 1200, height: 630 }, deviceScaleFactor: 1 });
  await page.setContent(`<!doctype html><html lang="en"><head><meta charset="utf-8">
  <style>
  * { box-sizing: border-box; }
  body { margin: 0; width: 1200px; height: 630px; overflow: hidden; background: #111923; border-left: 14px solid #38bdf8; font-family: Arial, sans-serif; color: #f0f6fc; }
  .ring { position:absolute; border: 2px solid #1e2d41; border-radius:50%; transform: translate(-50%, -50%); top: 0; left: 640px; }
  .r1 { width:680px;height:680px; } .r2 { width:520px;height:520px; } .r3 { width:360px;height:360px; }
  img { position:absolute; left:700px; top:100px; width:430px; height:430px; object-fit:cover; border-radius:50%; border:6px solid #38bdf8; }
  p { position:absolute; left:70px; margin:0; max-width:620px; }
  .name { top:150px; font-size:72px; font-weight:bold; }
  .role { top:245px; font-size:44px; font-weight:bold; color:#38bdf8; }
  .focus { top:320px; font-size:32px; color:#b4c3d4; }
  .other { top:400px; font-size:32px; color:#b4c3d4; }
  .url { top:520px; font-size:28px; color:#8296aa; }
  </style></head><body><span class="ring r1"></span><span class="ring r2"></span><span class="ring r3"></span>
  <img alt="" src="data:image/jpeg;base64,${photo.toString("base64")}">
  <p class="name">Mattia Rengo</p><p class="role">DevSecOps Engineer</p><p class="focus">Kubernetes · GitOps · AI infrastructure</p>
  <p class="other">MLOps · Open source</p><p class="url">mrcolorr.github.io</p></body></html>`);
  await page.locator("img").evaluate(img => img.decode());
  await page.screenshot({ path: output, animations: "disabled" });
} finally {
  await browser.close();
}
console.log("Generated images/og-image.png (1200 × 630)");
