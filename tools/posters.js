#!/usr/bin/env node
/* Takes the pictures on the template cards: each template's opening, for each occasion it is offered for; and the ones
   the home page's phone shows (PHONE below; app/views/marketing.py lists them in order).
   Run it again after changing a design. It needs Node with Playwright, and the site running:

       PORT=8040 python3 run.py &
       node tools/posters.js http://127.0.0.1:8040            # every template
       node tools/posters.js http://127.0.0.1:8040 festive    # only these

   The pictures go to static/img/posters/<template>-<occasion>.webp and <template>-phone.webp. A card without one shows
   the live website instead. */
const { chromium } = require("playwright"), fs = require("fs"), path = require("path");
const PHONE = { nguni: "weddings", glitter: "parties", teddy: "baby", heritage: "weddings&palette=zulu", cheers: "parties" };
const [base = "http://127.0.0.1:8040", ...only] = process.argv.slice(2), dir = path.join(__dirname, "..", "static", "img", "posters");
(async () => {
  const jobs = new Map(), browser = await chromium.launch();
  for (const g of ["weddings", "baby", "parties", "other"]) {
    const html = await (await fetch(`${base}/templates?category=${g}`)).text();
    for (const card of html.split("<article").slice(1)) {
      const m = card.match(/\/templates\/([a-z-]+)\/preview\?group=([a-z]+)[^"]*/);
      if (m && m[2] === g && (!only.length || only.includes(m[1]))) jobs.set(`${m[1]}-${g}`, m[0].replace(/&amp;/g, "&").replace(/&card=1/, "") + "&card=1");
    }
  }
  for (const [slug, q] of Object.entries(PHONE)) if (!only.length || only.includes(slug)) jobs.set(`${slug}-phone`, `/templates/${slug}/preview?group=${q}&thumb=1&card=1`);
  fs.mkdirSync(dir, { recursive: true });
  const queue = [...jobs];
  await Promise.all([0, 1, 2].map(async () => {
    const card = await browser.newPage({ viewport: { width: 1280, height: 992 } }), phone = await browser.newPage({ viewport: { width: 390, height: 838 }, isMobile: true, hasTouch: true });
    for (let job; (job = queue.shift());) {
      const page = job[0].endsWith("-phone") ? phone : card, size = page.viewportSize(), cdp = await page.context().newCDPSession(page);
      await page.goto(base + job[1], { waitUntil: "load" });
      await page.evaluate(() => document.fonts.ready);
      await page.evaluate(() => window.sxRun && window.sxRun(true));
      await page.waitForTimeout(1500);
      const shot = await cdp.send("Page.captureScreenshot", { format: "webp", quality: 82, clip: { x: 0, y: 0, ...size, scale: page === phone ? 1.4 : .8 } });
      fs.writeFileSync(path.join(dir, job[0] + ".webp"), Buffer.from(shot.data, "base64"));
      console.log(job[0], Math.round(shot.data.length * .75 / 1024) + " KB");
    }
  }));
  await browser.close();
})();
