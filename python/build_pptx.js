// Build report/executive_brief.pptx from report/brief_content.json (written by build_brief.py).
// Text, KPI cards, insights and the top ten table are native and editable; charts are the validated chart images.
// Run: node python/build_pptx.js  (apply_theme.js writes the colour theme into the file)
const path = require("path");
const fs = require("fs");
const pptxgen = require("pptxgenjs");
const sharp = require("sharp");
const { applyTheme } = require(process.env.PPTX_SKILL ? process.env.PPTX_SKILL + "/scripts/apply_theme.js" : "./apply_theme.js");

const ROOT = path.resolve(__dirname, "..");
const D = JSON.parse(fs.readFileSync(path.join(ROOT, "report", "brief_content.json"), "utf8"));
const C = { indigo: "3F4CB0", navy: "17237C", peri: "BCC2FA", tint: "EEF0FD", story: "E6E9F4", line: "D9DCEC",
            copper: "C86F47", copperTint: "FBEDE6", copperStory: "F8E1D5", copperInk: "9C4A25", ink: "11141F",
            sub: "3A3F55", white: "FFFFFF", page: "F6F7FC", head: "DFE3F2" };
const HEAD = "Aptos Display", BODY = "Aptos";
const THEME = { name: "Automotive indigo", headFontFace: HEAD, bodyFontFace: BODY,
  colors: { dk1: C.ink, lt1: C.white, dk2: C.navy, lt2: C.page, accent1: C.indigo, accent2: "3EA2FF", accent3: C.copper,
            accent4: C.navy, accent5: C.peri, accent6: C.sub, hlink: C.indigo, folHlink: C.sub } };
const PW = 16, PH = 16.8, MX = 0.6, CW = PW - 2 * MX;

async function iconPng(name, color) {
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="256" height="256" fill="none" stroke="#${color}" ` +
              `stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">${D.icons[name]}</svg>`;
  return "image/png;base64," + (await sharp(Buffer.from(svg)).png().toBuffer()).toString("base64");
}

function text(slide, t, o) {
  slide.addText(t, Object.assign({ isTextBox: true, margin: 0, fontFace: BODY, color: C.ink, valign: "top" }, o));
}

function band(slide, pg) {
  slide.background = { color: C.page };
  text(slide, pg.where, { x: MX, y: 0.4, w: 8, h: 0.3, fontSize: 12, bold: true, color: C.sub });
  text(slide, [{ text: "Prepared by ", options: {} }, { text: "Charity Umoh", options: { bold: true, breakLine: true } },
               { text: "Business Analyst, Business Intelligence" }],
       { x: PW - MX - 4, y: 0.4, w: 4, h: 0.5, fontSize: 12, align: "right" });
  const two = pg.title.length > 70;
  text(slide, pg.title, { x: MX, y: 0.9, w: 14.2, h: two ? 1.15 : 0.62, fontFace: HEAD, fontSize: 30, bold: true, valign: "middle",
                          objectName: "Headline" });
  const ly = two ? 2.12 : 1.62;
  const lh = pg.lede.length > 330 ? 1.0 : 0.75;
  if (pg.lede) text(slide, pg.lede, { x: MX, y: ly, w: 14.6, h: lh, fontSize: 14, lineSpacingMultiple: 1.12 });
  return ly + (pg.lede ? lh + 0.2 : 0.15);
}

async function kpi(slide, k, x, y, w, h) {
  slide.addShape("roundRect", { x, y, w, h, rectRadius: 0.06, fill: { color: k.alert ? C.copperTint : C.white },
                                line: { color: C.line, width: 0.75 }, objectName: `KPI ${k.label}` });
  slide.addShape("rect", { x, y, w: 0.08, h, fill: { color: k.alert ? C.copper : C.indigo }, line: { type: "none" } });
  slide.addShape("ellipse", { x: x + w - 0.55, y: y + 0.14, w: 0.4, h: 0.4, fill: { color: k.alert ? "F6D8CA" : C.tint }, line: { type: "none" } });
  slide.addImage({ data: await iconPng(k.icon, k.alert ? C.copperInk : C.indigo), x: x + w - 0.48, y: y + 0.21, w: 0.26, h: 0.26, altText: k.label });
  text(slide, k.label, { x: x + 0.26, y: y + 0.16, w: w - 0.9, h: 0.28, fontSize: 12.5, bold: true });
  text(slide, k.value, { x: x + 0.26, y: y + 0.46, w: w - 0.4, h: 0.5, fontFace: HEAD, fontSize: 26, bold: true,
                         color: k.alert ? C.copperInk : C.ink });
  text(slide, k.sub, { x: x + 0.26, y: y + 0.98, w: w - 0.4, h: 0.26, fontSize: 11.5, bold: true, color: C.sub });
}

function storyHeight(t, w) {
  const perLine = w * 12.5;                     // characters per line at 13pt bold Calibri
  return Math.ceil(t.length / perLine) * 0.235 + 0.3;
}

function card(slide, c, x, y, w, h, table) {
  slide.addShape("roundRect", { x, y, w, h, rectRadius: 0.07, fill: { color: C.white }, line: { color: C.line, width: 1.25 },
                                objectName: `Visual ${c.kicker}` });
  text(slide, c.kicker, { x: x + 0.22, y: y + 0.16, w: w - 0.44, h: 0.25, fontSize: 12, bold: true, color: c.alert ? C.copperInk : C.sub });
  const tH = c.title.length * 0.105 > w - 0.44 ? 0.78 : 0.42;
  text(slide, c.title, { x: x + 0.22, y: y + 0.42, w: w - 0.44, h: tH, fontFace: HEAD, fontSize: 19, bold: true });
  text(slide, c.sub, { x: x + 0.22, y: y + 0.44 + tH, w: w - 0.44, h: 0.26, fontSize: 11, color: C.sub });
  const sh = storyHeight(c.story, w - 0.75);
  const sy = y + h - sh - 0.2;
  slide.addShape("roundRect", { x: x + 0.18, y: sy, w: w - 0.36, h: sh, rectRadius: 0.05,
                                fill: { color: c.alert ? C.copperStory : C.story }, line: { type: "none" } });
  text(slide, c.story, { x: x + 0.34, y: sy, w: w - 0.68, h: sh, fontSize: 13, bold: true, valign: "middle", lineSpacingMultiple: 1.05 });
  const top = y + 0.8 + tH, avail = sy - top - 0.12;
  if (table) { table(top, avail); return; }
  const iw = Math.min(w - 0.36, avail / c.aspect), ih = iw * c.aspect;
  slide.addImage({ path: path.join(ROOT, "images", "dashboard", c.img), x: x + (w - iw) / 2, y: top + (avail - ih) / 2, w: iw, h: ih,
                   altText: c.title });
}

function footer(slide, t, n) {
  text(slide, t, { x: MX, y: PH - 0.42, w: 13, h: 0.26, fontSize: 9.5, color: C.sub });
  text(slide, `Page ${n} of 3`, { x: PW - MX - 1.5, y: PH - 0.42, w: 1.5, h: 0.26, fontSize: 9.5, color: C.sub, align: "right" });
}

(async () => {
  const pres = new pptxgen();
  pres.defineLayout({ name: "BRIEF", width: PW, height: PH });
  pres.layout = "BRIEF";
  pres.theme = { headFontFace: HEAD, bodyFontFace: BODY };
  pres.author = "Charity Umoh";
  pres.title = "Automotive Sales Analytics";
  const GAP = 0.18, BOTTOM = PH - 0.6;

  // Page 1: five KPIs, a wide revenue chart beside the fuel donut, then three visuals
  {
    const pg = D.pages[0], s = pres.addSlide();
    let y = band(s, pg);
    const kw = (CW - GAP * 4) / 5;
    for (let i = 0; i < 5; i++) await kpi(s, pg.kpis[i], MX + i * (kw + GAP), y, kw, 1.32);
    y += 1.32 + 0.22;
    const h1 = 5.55, wBig = (CW - GAP) * 2 / 3, wSmall = CW - GAP - wBig;
    card(s, pg.cards[0], MX, y, wBig, h1);
    card(s, pg.cards[1], MX + wBig + GAP, y, wSmall, h1);
    y += h1 + GAP;
    const w3 = (CW - 2 * GAP) / 3, h2 = BOTTOM - y;
    for (let i = 0; i < 3; i++) card(s, pg.cards[2 + i], MX + i * (w3 + GAP), y, w3, h2);
    footer(s, D.footers[0], 1);
  }

  // Page 2: three callouts, then the top ten table, dealer by city, deal size and customers
  {
    const pg = D.pages[1], s = pres.addSlide();
    let y = band(s, pg);
    const kw = (CW - GAP * 2) / 3;
    for (let i = 0; i < 3; i++) await kpi(s, pg.kpis[i], MX + i * (kw + GAP), y, kw, 1.32);
    y += 1.32 + 0.22;
    const w2 = (CW - GAP) / 2, h = (BOTTOM - y - GAP) / 2;
    card(s, pg.cards[0], MX, y, w2, h, (top, avail) => {
      const hdr = ["", "Model", "Vehicles", "Revenue", "Avg price"].map((t, i) => ({ text: t,
        options: { bold: true, fill: { color: C.head }, align: i > 1 ? "right" : "left" } }));
      const rows = pg.top10.map(r => [r[0], `${r[1]} ${r[2]}`, r[3], r[4], r[5]].map((t, i) => ({ text: t,
        options: { bold: true, align: i > 1 ? "right" : "left", fill: { color: C.white } } })));
      s.addTable([hdr, ...rows], { x: MX + 0.22, y: top, w: w2 - 0.44, colW: [0.45, 2.75, 0.95, 1.4, 1.25].map(v => v * (w2 - 0.44) / 6.8),
        fontFace: BODY, fontSize: 12, color: C.ink, rowH: Math.min(0.34, avail / 11), margin: [0.02, 0.1, 0.02, 0.1],
        border: { type: "solid", color: C.line, pt: 0.75 }, objectName: "Top ten models" });
    });
    card(s, pg.cards[1], MX + w2 + GAP, y, w2, h);
    card(s, pg.cards[2], MX, y + h + GAP, w2, h);
    card(s, pg.cards[3], MX + w2 + GAP, y + h + GAP, w2, h);
    footer(s, D.footers[1], 2);
  }

  // Page 3: findings and proposed actions, how it was built, data notes, data model
  {
    const pg = D.pages[2], s = pres.addSlide();
    let y = band(s, pg) + 0.1;
    text(s, "Finding", { x: MX + 0.22, y, w: 5, h: 0.4, fontFace: HEAD, fontSize: 19, bold: true });
    text(s, "Proposed action", { x: MX + 5.6, y, w: 6, h: 0.4, fontFace: HEAD, fontSize: 19, bold: true });
    y += 0.5;
    for (const p of pg.pairs) {
      const h = p.action.length > 190 ? 0.98 : 0.8;
      s.addShape("roundRect", { x: MX, y, w: CW, h, rectRadius: 0.06, fill: { color: C.white }, line: { color: C.line, width: 1.25 } });
      s.addShape("rect", { x: MX + 0.02, y: y + 0.02, w: 5.4, h: h - 0.04, fill: { color: p.alert ? C.copperStory : C.story }, line: { type: "none" } });
      text(s, p.finding, { x: MX + 0.22, y, w: 5.05, h, fontSize: 13, bold: true, valign: "middle" });
      text(s, p.action, { x: MX + 5.6, y, w: CW - 5.8, h, fontSize: 13, bold: true, valign: "middle", color: C.sub });
      y += h + 0.12;
    }
    const y2 = y + 0.15, colW = (CW - 0.3) / 2;
    s.addShape("roundRect", { x: MX, y: y2, w: colW, h: 3.0, rectRadius: 0.07, fill: { color: C.white }, line: { color: C.line, width: 1.25 } });
    text(s, "How I built it", { x: MX + 0.25, y: y2 + 0.2, w: colW - 0.5, h: 0.45, fontFace: HEAD, fontSize: 21, bold: true });
    text(s, pg.how.map((h, i) => ({ text: h, options: { breakLine: i < pg.how.length - 1, paraSpaceAfter: 6 } })),
         { x: MX + 0.25, y: y2 + 0.75, w: colW - 0.5, h: 2.1, fontSize: 13, lineSpacingMultiple: 1.08 });
    const ny = y2 + 3.2;
    s.addShape("roundRect", { x: MX, y: ny, w: colW, h: 3.0, rectRadius: 0.07, fill: { color: C.copperTint }, line: { color: "F0CDBB", width: 1.25 } });
    text(s, "Data note", { x: MX + 0.25, y: ny + 0.2, w: colW - 0.5, h: 0.45, fontFace: HEAD, fontSize: 21, bold: true });
    text(s, pg.note.map((h, i) => ({ text: h, options: { breakLine: i < pg.note.length - 1, paraSpaceAfter: 6 } })),
         { x: MX + 0.25, y: ny + 0.75, w: colW - 0.5, h: 2.1, fontSize: 13, lineSpacingMultiple: 1.08 });
    const mx = MX + colW + 0.3, mw = colW - 0.5, mh = mw * D.model_aspect;
    s.addShape("roundRect", { x: mx, y: y2, w: colW, h: 1.25 + mh + 0.3, rectRadius: 0.07, fill: { color: C.white }, line: { color: C.line, width: 1.25 } });
    text(s, "Data model", { x: mx + 0.25, y: y2 + 0.2, w: colW - 0.5, h: 0.45, fontFace: HEAD, fontSize: 21, bold: true });
    text(s, "Star schema as it appears in Power BI model view: one fact table of sales, five dimensions, one-to-many relationships.",
         { x: mx + 0.25, y: y2 + 0.68, w: colW - 0.5, h: 0.48, fontSize: 11, color: C.sub });
    s.addImage({ path: path.join(ROOT, "images", "model_automotive.png"), x: mx + 0.25, y: y2 + 1.25, w: mw, h: mh, altText: "Data model" });
    footer(s, D.footers[2], 3);
  }

  const out = path.join(ROOT, "report", "executive_brief.pptx");
  await pres.writeFile({ fileName: out });
  await applyTheme(out, THEME);
  console.log("wrote", out);
})();
