// Source: Claude Sonnet 5
// Request: Generate a JS script to automatically parse markdown files in posts/
// into complete HTML pages, adhering to the template in weekly.html.

import { posts, finalProject } from "../../posts/manifest.js";
import { marked } from "./vendor/marked.esm.js"; // marked v18.0.14, vendored to skip a CDN round trip
// see extensions available: https://marked.js.org/using_advanced#extensions
import { markedHighlight } from "./vendor/marked-highlight.js"
import hljs from "./vendor/hljs/core.js"
import cpp from "./vendor/hljs/languages/cpp.js";
import python from "./vendor/hljs/languages/python.js";
import javascript from "./vendor/hljs/languages/javascript.js";
import bash from "./vendor/hljs/languages/bash.js";
import katex from "./vendor/katex.js"; // katex v0.19.0, vendored

// ===== Load post + parse front matter ========================================

function parseMetadata(raw_md) {
  // Search for metadata header
  // \r?\n so CRLF files (e.g. saved on Windows) parse too
  const match = raw_md.match(/^---\r?\n([\s\S]*?)\r?\n---\r?\n([\s\S]*)$/);
  if (!match) return { meta: {}, body: raw_md };

  // Grab metadata separately
  const meta = Object.fromEntries(
    match[1]
      .split(/\r?\n/)
      .filter(Boolean)
      .map((line) => {
        const [key, ...rest] = line.split(":");
        return [key.trim(), rest.join(":").trim()];
      }),
  );
  return { meta, body: match[2] };
}

const params = new URLSearchParams(location.search);
const slug = params.get("post"); // e.g. weekly.html?post=week-1 gives week-1

// Fetch was already started by the inline script in weekly.html
const raw_md = await (window.postMd ?? fetch(`./posts/${slug}.md`).then((r) => r.text()));
const { meta, body } = parseMetadata(raw_md);

// ===== Post header (title, dates, sources) ===================================

// Only support title and data metadata for now
document.getElementById("page-title").textContent =
  `Hector Astrom HTMAA: ${meta.title ?? "TITLE MISSING"}`;
document.getElementById("post-title").textContent =
  meta.title ?? "TITLE MISSING";
document.getElementById("post-crumb").textContent = meta.title ?? "";
document.querySelectorAll(".post-crumb").forEach((el) => (el.textContent = meta.title ?? ""));
document.getElementById("post-created").innerHTML = meta["post-created"]
  ? `<b>Created:</b> ${meta["post-created"]}`
  : "";
document.getElementById("post-updated").innerHTML = meta["post-updated"]
  ? `<b>Updated:</b> ${meta["post-updated"]}`
  : "";

// source: comma-separated URLs; each is labeled by its HTMAA class folder name
// (…/classes/computer_cutting/… -> "computer cutting"), else by hostname
const sources = (meta.source ?? "").split(",").map((s) => s.trim()).filter(Boolean);
document.getElementById("post-source").innerHTML = sources.length
  ? "<b>Source:</b> " +
    sources
      .map((url) => {
        const label =
          url.match(/\/classes\/([^/]+)/)?.[1].replaceAll("_", " ") ??
          new URL(url).hostname;
        return `<a href="${url}" target="_blank" rel="noopener">${label}</a>`;
      })
      .join(", ")
  : "";

// ===== Images: polaroid frames, tilt, tape ===================================

// Override marked image rendered for custom insertion (specify width / caption)
const sizeClasses = {
  "1/4": "img-w-25",
  "1/2": "img-w-50",
  1: "img-w-100",
};

// Insert images with ![caption](img_path "w=1/2 fit pos=top")
// -> {href=img_path, title="w=1/2 fit pos=top", text="caption"}
//   w=    overall frame size (1/4, 1/2, 1)
//   fit   show the whole photo, bars fill the rest of the window (default)
//   fill  crop to fill the frame instead (also implied by pos=)
//   pos=  which part of a cropped photo shows: top, left, "30% 20%", ... (default: center)
//   raw   no polaroid frame, tilt, or caption: just the plain image at full width
//   rot=  rotate the photo clockwise by 90, -90, 180 (the frame follows the new orientation)
const parseOpts = (title = "") => {
  const pos = title.match(/\bpos=(.+?)(?=\s+(?:w=|fit\b|fill\b|rot=)|$)/)?.[1];
  const rot = ((parseInt(title.match(/\brot=(-?\d+)/)?.[1] ?? "0", 10) % 360) + 360) % 360;
  return {
    rot: [90, 180, 270].includes(rot) ? rot : 0,
    cls: sizeClasses[title.match(/\bw=(\S+)/)?.[1] ?? "1"],
    pos,
    fit: !pos && !/(^|\s)fill(\s|$)/.test(title),
  };
};

// Stable pseudo-random tilt in [-2, 2] degrees, seeded by the image path
// Works by hashing path to image char by char with a polynomial rolling hash:
// each char gets multiplied by increasing powers of 31
// Varies per image name, but deterministic across computers and page loads
const hash = (str) => {
  let h = 0;
  for (const c of str) h = (h * 31 + c.charCodeAt(0)) | 0;
  return Math.abs(h);
};
const tilt = (src) => ((hash(src) % 401) / 100 - 2).toFixed(1);

// Tape strips on each frame: one of 5 pngs per strip, jittered +- 5 degrees
// (same seeding trick, salted so it's independent of the tilt).
// Layout (top-only / top corners / four corners) is seeded separately so a
// group can pass one shared seed and keep all its frames consistent.
// Each spot: [x%, y%, base rotation]; the pngs are vertical, so 90 = horizontal.
// Weights are out of 100.
const tapeLayouts = [
  { weight: 45, spots: [[50, 0, 90]] },
  { weight: 45, spots: [[4, 5, 45], [96, 5, 135]] },
  { weight: 10, spots: [[4, 5, 45], [96, 5, 135], [4, 95, 135], [96, 95, 45]] },
];
const pickLayout = (seed) => {
  let r = hash(seed + "#tape-layout") % 100;
  return tapeLayouts.find(({ weight }) => (r -= weight) < 0).spots;
};
const tape = (src, layoutSeed = src) => {
  const layout = pickLayout(layoutSeed);
  return layout
    .map(([x, y, base], i) => {
      const n = (hash(`${src}#tape${i}`) % 5) + 1;
      const deg = base - 5 + (hash(`${src}#tape-rot${i}`) % 101) / 10;
      return `<img class="tape${layout.length > 1 ? " corner" : ""}" src="assets/img/frames/tape_${n}.webp" alt="" style="--tx: ${x}%; --ty: ${y}%; --tape-rot: ${deg.toFixed(1)}deg">`;
    })
    .join("");
};

// Frame every image in a polaroid; orientation picked from the photo's aspect ratio.
// Known up front from sizes.json (so the frame never flips and shifts the page),
// with the onload check as a fallback for images added since compress.zsh last ran.
const imgSizes = await (window.imgSizes ?? {});
// each page has its own image folder: week-1 -> assets/img/week-1/, final-project/modules -> assets/img/final-project/modules/
const imgDir = slug;
const isSvg = (href) => /\.svg$/i.test(href);
// SVGs are never compressed, so point straight at them; everything else tries .webp first
const imgSrc = (href) => isSvg(href) ? `assets/img/${imgDir}/${href}` : `assets/img/${imgDir}/${href.split(".")[0]}.webp`;
// If the .webp isn't there yet (not compressed), fall back to the extension written
// in the markdown, or png/jpg/jpeg/svg when none was written. Last resort: the draft
// copy in posts/ or posts/<folder>/ (the pre-commit hook moves those into assets/img/<slug>/).
const imgFallbacks = (href) => {
  if (isSvg(href)) return [`posts/${href}`, `posts/${imgDir}/${href}`, `posts/${slug.split("/").slice(0, -1).join("/")}/${href}`];
  const name = href.split(".")[0];
  const ext = href.includes(".") ? href.split(".").pop().toLowerCase() : "";
  const exts = ext && ext !== "webp" ? [ext] : ["png", "jpg", "jpeg", "svg"];
  return [`assets/img/${imgDir}/${name}`, `posts/${name}`, `posts/${imgDir}/${name}`, `posts/${slug.split("/").slice(0, -1).join("/")}/${name}`].flatMap((b) => exts.map((e) => `${b}.${e}`));
};
const onImgError =
  "const f=(this.dataset.fb||'').split('|').filter(Boolean);" +
  "if(f.length){this.src=f.shift();this.dataset.fb=f.join('|')}else this.onerror=null";
// Aspect (w/h) of the photo window in the horizontal and vertical frames
const WINDOW_ASPECT = { h: 1.521, v: 0.9005 };
// "fit" bars: paint each bar the average color of the photo edge it borders.
// sizes.json holds [w, h, left, right, top, bottom]; a hard 50% split puts one
// color behind each bar and the centered photo covers the rest.
const barFill = (w, h, [left, right, top, bottom] = [], win = WINDOW_ASPECT[w < h ? "v" : "h"]) => {
  if (!bottom) return "";
  return w / h > win
    ? `linear-gradient(to bottom, #${top} 50%, #${bottom} 50%)`
    : `linear-gradient(to right, #${left} 50%, #${right} 50%)`;
};
const polaroid = (href, alt, title, layoutSeed) => {
  const { fit, pos, rot } = parseOpts(title);
  const src = imgSrc(href);
  const [w, h, ...edges] = imgSizes[`${imgDir}/${href.split(".")[0]}`] ?? [];
  const swap = rot === 90 || rot === 270; // quarter turn: photo's width/height trade places
  const vert = swap ? w > h : w < h;
  // a quarter-turned img box is the window turned on its side, so bars use the inverse aspect
  const win = swap ? 1 / WINDOW_ASPECT[vert ? "v" : "h"] : WINDOW_ASPECT[vert ? "v" : "h"];
  const style = [
    pos && `object-position: ${pos}`,
    rot && `--rot: ${rot}deg`,
    fit && barFill(w, h, edges, win) && `background: ${barFill(w, h, edges, win)}`,
  ].filter(Boolean);
  const check = swap ? "this.naturalHeight < this.naturalWidth" : "this.naturalWidth < this.naturalHeight";
  return (
    `<div class="polaroid${fit ? " fit" : ""}${vert ? " v" : ""}" style="--tilt: ${tilt(src)}deg">` +
    `<img${rot ? ` class="rot${swap ? " swap" : ""}"` : ""} src="${src}" data-fb="${imgFallbacks(href).join("|")}" onerror="${onImgError}" alt="${alt}"${style.length ? ` style="${style.join("; ")}"` : ""} onload="this.parentNode.classList.toggle('v', ${check})">` +
    `${tape(src, layoutSeed)}</div>`
  );
};

// ===== Code syntax highlighting ==============================================

// Syntax highlighting for ```lang code blocks; unknown languages stay default
Object.entries({ cpp, python, javascript, bash }).forEach(([name, lang]) =>
  hljs.registerLanguage(name, lang),
);
hljs.registerAliases(["arduino", "c", "ino"], { languageName: "cpp" });
marked.use(
  markedHighlight({
    langPrefix: "hljs language-",
    highlight: (code, lang) =>
      hljs.getLanguage(lang) ? hljs.highlight(code, { language: lang }).value : code,
  }),
);

// ===== Math (KaTeX) ==========================================================

// LaTeX math via KaTeX: $inline$ and $$display$$ (display may span lines).
const tex = (src, displayMode) =>
  katex.renderToString(src, { displayMode, throwOnError: false });
const mathBlock = {
  name: "mathBlock",
  level: "block",
  start: (src) => src.match(/\$\$/)?.index,
  tokenizer(src) {
    const m = src.match(/^\$\$([\s\S]+?)\$\$(?:\n|$)/);
    if (m) return { type: "mathBlock", raw: m[0], text: m[1].trim() };
  },
  renderer: ({ text }) => `<div class="math-display">${tex(text, true)}</div>`,
};
const mathInline = {
  name: "mathInline",
  level: "inline",
  start: (src) => src.match(/\$/)?.index,
  tokenizer(src) {
    // Math may wrap across a single newline (not a blank line, which ends the paragraph)
    const m =
      src.match(/^\$\$((?:[^\n]|\n(?![ \t]*\n))+?)\$\$/) ??
      src.match(/^\$(?=\S)((?:[^\n$]|\n(?![ \t]*\n))*?\S)\$(?!\d)/);
    if (m)
      return { type: "mathInline", raw: m[0], text: m[1].replace(/\s*\n\s*/g, " "), display: m[0].startsWith("$$") };
  },
  renderer: ({ text, display }) => tex(text, display),
};
marked.use({ extensions: [mathBlock, mathInline] });

// ===== Strikethrough =========================================================

// --text-- renders as <del>. Needs non-space just inside both pairs, so a
// spaced " -- " dash or a lone --flag is left alone
const strike = {
  name: "strike",
  level: "inline",
  start: (src) => src.indexOf("--"),
  tokenizer(src) {
    const m = src.match(/^--(?=[^\s-])((?:[^\n]|\n(?!\s*\n))*?[^\s-])--(?!-)/);
    if (m) return { type: "strike", raw: m[0], text: m[1], tokens: this.lexer.inlineTokens(m[1]) };
  },
  renderer({ tokens }) {
    return `<del>${this.parser.parseInline(tokens)}</del>`;
  },
};
marked.use({ extensions: [strike] });

// ===== Image renderer (photos + video embeds) ================================

// Drive / YouTube links in ![caption](url) become click-to-play video embeds
const videoSrc = (url) => {
  if (/drive\.google\.com\/file\/d\//.test(url))
    return url.replace(/\/(view|edit)(\?.*)?$/, "/preview");
  const yt = url.match(
    /(?:youtube\.com\/(?:watch\?v=|shorts\/|embed\/)|youtu\.be\/)([\w-]{11})/,
  );
  return yt && `https://www.youtube.com/embed/${yt[1]}`;
};

const renderer = new marked.Renderer();
let figNum = 0;
renderer.image = ({ href, title, text }) => {
  // inline method
  const caption = text
    ? `<figcaption><b>Figure ${++figNum}</b>: ${text}</figcaption>`
    : "";
  const video = videoSrc(href);
  if (!video && /(^|\s)raw(\s|$)/.test(title ?? ""))
    return `<img class="raw-img" src="${imgSrc(href)}" data-fb="${imgFallbacks(href).join("|")}" onerror="${onImgError}" alt="${text.replace(/"/g, "&quot;")}">`;
  if (video)
    return `<figure class="video-embed"><div><iframe src="${video}" allow="fullscreen" allowfullscreen loading="lazy" title="${text || "Video"}"></iframe></div>${caption}</figure>`;
  return `<figure class="${parseOpts(title ?? "").cls}">${polaroid(href, text, title ?? "")}${caption}</figure>`;
};
marked.use({ renderer });

// ===== Image groups: {{group}} ===============================================

// Side-by-side image group (max 3) sharing one caption & figure number.
// Each image takes its own fit/pos options; w= on the group sets the row size.
//   {{group w=1 | Shared caption}}
//   ![](a "fit")
//   ![](b "pos=top")
//   {{end group}}
const group = {
  name: "group",
  level: "block",
  start: (src) => src.match(/\{\{\s*group/i)?.index,
  tokenizer(src) {
    const m = src.match(
      /^\{\{\s*group\s*(w=\S+)?\s*(?:\|\s*([\s\S]*?))?\s*\}\}\n([\s\S]*?)\{\{\s*end group\s*\}\}\n?/i,
    );
    if (!m) return;
    let images = [
      ...m[3].matchAll(/!\[[^\]]*\]\(([^\s)]+)(?:\s+"([^"]*)")?\)/g),
    ].map(([, href, title]) => ({ href, title: title ?? "" }));
    if (images.length > 3) {
      console.warn(
        `{{group}} supports up to 3 images, dropping ${images.length - 3}`,
      );
      images = images.slice(0, 3);
    }
    return {
      type: "group",
      raw: m[0],
      width: m[1] ?? "",
      caption: m[2] ?? "",
      images,
    };
  },
  renderer({ width, caption, images }) {
    // one tape layout for the whole group, seeded by its first image
    const seed = imgSrc(images[0]?.href ?? "");
    const imgs = images
      .map(({ href, title }) => polaroid(href, caption, title, seed))
      .join("");
    const cap = caption
      ? `<figcaption><b>Figure ${++figNum}</b>: ${marked.parseInline(caption)}</figcaption>`
      : "";
    return `<figure class="${parseOpts(width).cls} img-group"><div class="img-row">${imgs}</div>${cap}</figure>`;
  },
};
marked.use({ extensions: [group] });

// ===== Collages: {{collage}} =================================================

// Densely packed, pseudo-randomly arranged photos with a little overlap and no
// frames. Captions show on hover. Each image's caption is its own ![caption];
// an optional shared caption after | gets a figure number like a group does.
//   {{collage w=1 | Optional shared caption}}
//   ![Hover caption](a)
//   ![Another](b)
//   {{end collage}}
// The arrangement is seeded by the first image, so it's the same on every load.
const collage = {
  name: "collage",
  level: "block",
  start: (src) => src.match(/\{\{\s*collage/i)?.index,
  tokenizer(src) {
    const m = src.match(
      /^\{\{\s*collage\s*(w=\S+)?\s*(?:\|\s*([\s\S]*?))?\s*\}\}\n([\s\S]*?)\{\{\s*end collage\s*\}\}\n?/i,
    );
    if (!m) return;
    const images = [
      ...m[3].matchAll(/!\[([^\]]*)\]\(([^\s)]+)(?:\s+"([^"]*)")?\)/g),
    ].map(([, text, href]) => ({ text, href }));
    return { type: "collage", raw: m[0], width: m[1] ?? "", caption: m[2] ?? "", images };
  },
  renderer({ width, caption, images }) {
    const items = images
      .map(({ text, href }) => {
        const src = imgSrc(href);
        const [w, h] = imgSizes[`${imgDir}/${href.split(".")[0]}`] ?? [];
        const cap = text ? `<span class="collage-cap">${marked.parseInline(text)}</span>` : "";
        return (
          `<div class="collage-item" tabindex="0"${w ? ` data-aspect="${w / h}"` : ""}>` +
          `<img src="${src}" data-fb="${imgFallbacks(href).join("|")}" onerror="${onImgError}" alt="${text.replace(/"/g, "&quot;")}">${cap}</div>`
        );
      })
      .join("");
    const cap = caption
      ? `<figcaption><b>Figure ${++figNum}</b>: ${marked.parseInline(caption)}</figcaption>`
      : "";
    const seed = imgSrc(images[0]?.href ?? "");
    return `<figure class="${parseOpts(width).cls} img-group"><div class="collage" data-seed="${seed}">${items}</div>${cap}</figure>`;
  },
};
marked.use({ extensions: [collage] });

// ===== Dropdowns: {{dropdown}} ==============================================

// Collapsible section, closed by default; body is regular markdown.
//   {{dropdown Summary text}}
//   - anything
//   {{end dropdown}}
const dropdown = {
  name: "dropdown",
  level: "block",
  start: (src) => src.match(/\{\{\s*dropdown/i)?.index,
  tokenizer(src) {
    const m = src.match(
      /^\{\{\s*dropdown\s*([^}]*?)\s*\}\}\n([\s\S]*?)\{\{\s*end dropdown\s*\}\}\n?/i,
    );
    if (!m) return;
    return {
      type: "dropdown",
      raw: m[0],
      summary: m[1] || "Details",
      tokens: this.lexer.blockTokens(m[2]),
    };
  },
  renderer({ summary, tokens }) {
    return `<details class="dropdown"><summary>${marked.parseInline(summary)}</summary>${this.parser.parse(tokens)}</details>`;
  },
};
marked.use({ extensions: [dropdown] });

// ===== Hindsight notes: {{later}} ============================================

// Hindsight note, written inline where the old claim is:
//   ...should work out of the box{{later Sep 26 | It did not.}}, so...
// Leaves a † in the text; the note is moved below its paragraph after render.
// Date is optional ({{later | ...}}) and falls back to post-updated.
const later = {
  name: "later",
  level: "inline",
  start: (src) => src.match(/\{\{\s*later\b/i)?.index,
  tokenizer(src) {
    const m = src.match(/^\{\{\s*later\b\s*([^|}]*?)\s*\|\s*([\s\S]*?)\s*\}\}/i);
    if (!m) return;
    return {
      type: "later",
      raw: m[0],
      date: m[1] || meta["post-updated"] || "",
      tokens: this.lexer.inlineTokens(m[2]),
    };
  },
  renderer({ date, tokens }) {
    const note = this.parser.parseInline(tokens);
    return `<sup class="later-ref"></sup><span class="later-note" hidden data-date="${date}">${note}</span>`;
  },
};
marked.use({ extensions: [later] });

// Repo path helpers. ROOT/ = this post's code folder (week-artifacts/<week-or-project>/, where
// final-project/* posts share week-artifacts/final-project/). ARTIFACTS/ = week-artifacts/ itself,
// for linking into other weeks: ARTIFACTS/week-9/wave-test/blank.py
const artifactDir = slug.split("/")[0];
const resolveArtifact = (href, full) => {
  const base = full ? "https://forge.cba.mit.edu/863.26/hector.astrom/src/branch/main/week-artifacts/" : "week-artifacts/";
  href = href.replace(/^\//, "");
  if (href.startsWith("ROOT/")) return `${base}${artifactDir}/${href.slice(5)}`;
  if (href.startsWith("ARTIFACTS/")) return base + href.slice(10);
  return null;
};

// ===== Downloads: {{downloads}} =============================================

// Row of rounded download buttons, one per markdown link:
//   {{downloads}}
//   [RandomTreeTargets.py](ROOT/RandomTreeTargets/RandomTreeTargets.py)
//   [Support forest](https://a360.co/476DJss)
//   {{end downloads}}
// Repo paths (ROOT/ = week-artifacts/<slug>/) are served by the published site itself,
// so they download straight away; external links open in a new tab.
// Icon picked from the extension / host.
const pythonIcon =
  `<svg viewBox="0 0 24 24"><path id="py-snake" fill="#3776ab" d="M11.9 1C6.4 1 6.7 3.4 6.7 3.4v2.5H12v.8H4.5S1 6.3 1 11.9s3.1 5.4 3.1 5.4h1.8v-2.6s-.1-3.1 3-3.1h5.2s2.9 0 2.9-2.8V4.1S17.4 1 11.9 1z"/>` +
  `<use href="#py-snake" fill="#ffd43b" transform="rotate(180 12 12)"/>` +
  `<circle cx="8.9" cy="3.6" r=".9" fill="#fff"/><circle cx="15.1" cy="20.4" r=".9" fill="#fff"/></svg>`;
const fileIcon = (ext) =>
  `<svg viewBox="0 0 24 24"><path d="M6 2h8l5 5v14a1 1 0 0 1-1 1H6a1 1 0 0 1-1-1V3a1 1 0 0 1 1-1z" fill="#fff" stroke="#888" stroke-width="1.2"/>` +
  `<path d="M14 2v5h5" fill="none" stroke="#888" stroke-width="1.2"/>` +
  `<text x="12" y="17" text-anchor="middle" font-size="5" font-family="sans-serif" font-weight="bold" fill="#ff746c">${ext.slice(0, 4).toUpperCase()}</text></svg>`;
const downloadIcon = (href) => {
  const ext = href.split(/[?#]/)[0].match(/\.(\w+)$/)?.[1]?.toLowerCase() ?? "";
  if (ext === "py") return pythonIcon;
  if (/a360\.co|autodesk360\.com/.test(href) || ["f3d", "f3z"].includes(ext))
    return `<img src="assets/img/fusion-logo.svg" alt="">`;
  return fileIcon(ext || "link");
};
const downloads = {
  name: "downloads",
  level: "block",
  start: (src) => src.match(/\{\{\s*downloads/i)?.index,
  tokenizer(src) {
    const m = src.match(/^\{\{\s*downloads\s*\}\}\n([\s\S]*?)\{\{\s*end downloads\s*\}\}\n?/i);
    if (!m) return;
    const items = [...m[1].matchAll(/\[([^\]]+)\]\(([^\s)]+)\)/g)].map(([, label, href]) => ({
      label,
      href: resolveArtifact(href, false) ?? href,
    }));
    return { type: "downloads", raw: m[0], items };
  },
  renderer({ items }) {
    const buttons = items.map(({ label, href }) => {
      const external = /^https?:\/\//.test(href);
      const attrs = external ? `target="_blank" rel="noopener"` : `download`;
      return `<a class="download-btn" href="${href}" ${attrs}>${downloadIcon(href)}<span>${marked.parseInline(label)}</span></a>`;
    });
    return `<div class="downloads">${buttons.join("")}</div>`;
  },
};
marked.use({ extensions: [downloads] });

// ===== ROOT/ code links + .md post links ====================================

// Links into this post's code folder: [main](ROOT/fluid-sim/src/main.cpp), or another week's:
// [blank.py](ARTIFACTS/week-9/wave-test/blank.py)
// -> https://forge.cba.mit.edu/863.26/hector.astrom/src/branch/main/week-artifacts/<slug>/fluid-sim/src/main.cpp
marked.use({
  walkTokens(token) {
    if (token.type === "link" && resolveArtifact(token.href, true))
      token.href = resolveArtifact(token.href, true);
    // Links to other posts: [week 1](week-1.md#cad) -> weekly.html?post=week-1#cad
    else if (token.type === "link") {
      const m = token.href.match(/^(?:\.\/)?(?:posts\/)?([\w/-]+)\.md(#.*)?$/);
      if (m) token.href = `weekly.html?post=${m[1]}${m[2] ?? ""}`;
    }
  },
});

// Mark post links (rendered below) so CSS can give them a block highlight
const markPostLinks = () =>
  document
    .querySelectorAll('#post-body a[href^="weekly.html?post="]:not(.spot-cap a)')
    .forEach((a) => a.classList.add("post-link"));

// ===== Raw HTML + Fusion embeds, then render =================================

// Raw HTML escape hatches, pulled out before marked sees them:
//   {{start HTML}} ...arbitrary html... {{end HTML}}
//   {{fusion https://...autodesk360.com/shares/public/SH...}}
const rawBlocks = [];
const stash = (html) => `\n\n%%RAW${rawBlocks.push(html) - 1}%%\n\n`;

const fusionEmbed = (url) => {
  const src = url.includes("mode=embed")
    ? url
    : `${url}${url.includes("?") ? "&" : "?"}mode=embed`;
  // Click-to-load placeholder so the viewer doesn't boot while scrolling past
  return `<div class="fusion-embed" data-src="${src}"><button type="button" aria-label="View CAD" title="View CAD"><img src="assets/img/fusion-logo.svg" alt=""></button></div>`;
};

// Fix: md tables sensitive to auto-wrapping
// Table rows hard-wrapped by an editor (e.g. at 80 chars): a row starts with `|`
// and isn't finished until a line ends in an unescaped `|`, so glue the
// continuation lines back on. Fenced code is left alone.
const joinWrappedRows = (src) => {
  const out = [];
  let fence = false;
  let row = null; // table row being accumulated
  for (const line of src.split("\n")) {
    if (row === null && /^\s*(```|~~~)/.test(line)) fence = !fence;
    if (fence) { out.push(line); continue; }
    if (row !== null) {
      // a blank line ends the table: give up on the unterminated row
      if (!line.trim()) { out.push(row, line); row = null; continue; }
      row += " " + line.trim();
    } else if (/^\s*\|/.test(line)) row = line.trimEnd();
    else { out.push(line); continue; }
    if (/(^|[^\\])\|$/.test(row)) { out.push(row); row = null; }
  }
  if (row !== null) out.push(row);
  return out.join("\n");
};

// {{hide}} ... {{end hide}}: drop a section entirely (kept in the .md for later)
const preprocessed = joinWrappedRows(
  body.replace(/\{\{\s*hide\s*\}\}[\s\S]*?\{\{\s*end hide\s*\}\}/gi, ""),
)
  .replace(
    /\{\{\s*start HTML\s*\}\}([\s\S]*?)\{\{\s*end HTML\s*\}\}/gi,
    (_, html) => stash(html),
  )
  .replace(/\{\{\s*fusion\s+(\S+?)\s*\}\}/gi, (_, url) =>
    stash(fusionEmbed(url)),
  );

// Insert marked processing, then restore raw blocks
document.getElementById("post-body").innerHTML = marked
  .parse(preprocessed)
  .replace(
    /<p>%%RAW(\d+)%%<\/p>|%%RAW(\d+)%%/g,
    (_, a, b) => rawBlocks[a ?? b],
  );
markPostLinks();

// ===== Post-render: place {{later}} notes ====================================

// Move each {{later}} note below the block it was written in, marked †, ‡, §...
const marks = ["†", "‡", "§", "¶"];
const laterSel = "p, li, td, figcaption, blockquote";
const laterBlocks = new Set(
  [...document.querySelectorAll("#post-body .later-note")].map(
    (n) => n.closest(laterSel) ?? n.parentElement,
  ),
);
laterBlocks.forEach((block) => {
  const notes = [...block.querySelectorAll(".later-note")].filter(
    (n) => (n.closest(laterSel) ?? n.parentElement) === block,
  );
  const asides = notes.map((n, i) => {
    const mark = marks[i % marks.length].repeat(Math.floor(i / marks.length) + 1);
    n.previousElementSibling.textContent = mark;
    const aside = document.createElement("aside");
    aside.className = "later";
    aside.innerHTML = `<b>${mark} ${n.dataset.date ? `${n.dataset.date}, later` : "Later"}:</b> ${n.innerHTML}`;
    n.remove();
    return aside;
  });
  // li keeps notes inside itself so list structure stays valid
  block.tagName === "LI" ? block.append(...asides) : block.after(...asides);
});

// ===== Post-render: click-to-load Fusion viewer ==============================

document.querySelectorAll(".fusion-embed button").forEach((btn) =>
  btn.addEventListener("click", () => {
    const box = btn.parentElement;
    box.innerHTML = `<iframe src="${box.dataset.src}" allowfullscreen="true" webkitallowfullscreen="true" mozallowfullscreen="true" frameborder="0"></iframe>`;
  }),
);

// ===== Post-render: collage packing ==========================================

// Seeded psuedo-rng for collage (same every load)
const rng = (seed) => () => {
  seed = (seed + 0x6d2b79f5) | 0;
  let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
  t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
  return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
};

// Pack rects (unit width) top-down: each goes to the highest, then leftmost,
// spot where it overlaps neighbours by at most `slack` along an edge. Candidate
// spots are the edges of what's already placed, so gaps get filled as they open.
const packCollage = (aspects, rand) => {
  const n = aspects.length;
  const base = n <= 2 ? 0.4 : n <= 4 ? 0.33 : 0.27;
  const slack = -0.015;
  const rects = [];
  const order = aspects.map((_, i) => i).sort(() => rand() - 0.5);
  for (const i of order) {
    const w = Math.min(base * (0.85 + rand() * 0.35), 0.45 * aspects[i]);
    const h = w / aspects[i];
    const xs = [0, 1 - w];
    const ys = [0];
    for (const r of rects) {
      xs.push(r.x + r.w, r.x + r.w - slack, r.x - w, r.x - w + slack);
      ys.push(r.y, r.y + r.h, r.y + r.h - slack, r.y - h, r.y - h + slack);
    }
    let best;
    for (const y of ys) for (const x of xs) {
      if (x < 0 || x + w > 1 + 1e-9 || y < 0) continue;
      const clash = rects.some(
        (r) =>
          Math.min(x + w, r.x + r.w) - Math.max(x, r.x) > slack &&
          Math.min(y + h, r.y + r.h) - Math.max(y, r.y) > slack,
      );
      if (clash) continue;
      const score = y + x * 0.05 + rand() * 0.01; // highest spot first so gaps fill before a new row starts
      if (!best || score < best.score) best = { x, y, w, h, score, i };
    }
    rects.push(best ?? { x: 0, y: Math.max(0, ...rects.map((r) => r.y + r.h)), w, h, i });
  }
  return rects;
};

// Aspect (w/h) from sizes.json when known, else wait for the photo to load
const photoAspect = (item) => {
  if (item.dataset.aspect) return +item.dataset.aspect;
  const img = item.querySelector("img");
  return new Promise((done) => {
    const read = () => done(img.naturalWidth / img.naturalHeight || 1.5);
    if (img.complete && img.naturalWidth) read();
    else {
      img.addEventListener("load", read, { once: true });
      setTimeout(() => done(1.5), 5000);
    }
  });
};

document.querySelectorAll(".collage").forEach(async (box) => {
  const items = [...box.querySelectorAll(".collage-item")];
  const aspects = await Promise.all(items.map(photoAspect));
  const rects = packCollage(aspects, rng(hash(box.dataset.seed)));
  const height = Math.max(...rects.map((r) => r.y + r.h));
  box.style.aspectRatio = `1 / ${height}`;
  rects.forEach(({ i, x, y, w, h }, z) => {
    const s = items[i].style;
    s.left = `${(x * 100).toFixed(3)}%`;
    s.top = `${((y / height) * 100).toFixed(3)}%`;
    s.width = `${(w * 100).toFixed(3)}%`;
    s.aspectRatio = aspects[i];
    s.zIndex = z + 1;
  });
  box.classList.add("laid-out");
});

// ===== Lightbox photo enlargement ============================================

// Lightbox: click a photo to view it large; any click (or Esc) closes
const lightbox = document.createElement("dialog");
lightbox.id = "lightbox";
lightbox.innerHTML = `<img alt="">`;
document.body.append(lightbox);
const lightboxImg = lightbox.querySelector("img");
lightbox.addEventListener("click", () => lightbox.close());
document.querySelectorAll(".polaroid img:not(.tape), .collage-item img, img.raw-img").forEach((img) =>
  img.addEventListener("click", () => {
    lightboxImg.src = img.src;
    lightboxImg.alt = img.alt;
    lightboxImg.style.transform = img.style.getPropertyValue("--rot") ? `rotate(${img.style.getPropertyValue("--rot")})` : "";
    lightbox.showModal();
  }),
);

// ===== Table of contents =====================================================

// Sticky right table of contents built from the post's h1/h2 headings.
// Highlights the section currently being read.
// h3s get ids too (for site search), but stay out of the TOC
const allHeadings = [...document.querySelectorAll("#post-body h1, #post-body h2, #post-body h3")];
const headings = allHeadings.filter((h) => h.tagName !== "H3");
{
  const seen = {};
  allHeadings.forEach((h) => {
    let id = h.textContent.toLowerCase().trim().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");
    seen[id] = (seen[id] ?? 0) + 1;
    if (seen[id] > 1) id += `-${seen[id]}`;
    h.id ||= id;
  });
}
if (headings.length) {
  const toc = document.createElement("nav");
  toc.id = "toc";
  toc.innerHTML =
    `<h2>Contents</h2><ul>` +
    headings
      .map((h) => `<li class="toc-${h.tagName.toLowerCase()}"><a href="#${h.id}">${h.textContent}</a></li>`)
      .join("") +
    `</ul>`;
  document.body.append(toc);

  // Click an entry: ease-in-out scroll to its heading (clears the sticky breadcrumbs)
  const ease = (t) => (t < 0.5 ? 4 * t ** 3 : 1 - (-2 * t + 2) ** 3 / 2);
  toc.addEventListener("click", (e) => {
    const a = e.target.closest("a");
    if (!a) return;
    e.preventDefault();
    const target = document.getElementById(a.hash.slice(1));
    const offset = document.querySelector(".breadcrumbs")?.offsetHeight ?? 0;
    // destination re-measured every frame in case images above it finish loading
    const dest = () => target.getBoundingClientRect().top + scrollY - offset - 16;
    const from = scrollY;
    const duration = Math.min(1200, 400 + Math.abs(dest() - from) / 8);
    const start = performance.now();
    const step = (now) => {
      const t = Math.min(1, (now - start) / duration);
      scrollTo(0, from + (dest() - from) * ease(t));
      if (t < 1) requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
    history.replaceState(null, "", a.hash);
  });

  // Active section: the last heading scrolled past the top of the viewport
  // (or the final one once the page bottom is reached) gets a bar on the track.
  const items = toc.querySelectorAll("li");
  let active = -1;
  const mark = () => {
    const line = parseFloat(getComputedStyle(document.documentElement).scrollPaddingTop) + 16;
    let i = 0;
    headings.forEach((h, j) => { if (h.getBoundingClientRect().top <= line + 1) i = j; });
    if (innerHeight + scrollY >= document.documentElement.scrollHeight - 2) i = headings.length - 1;
    if (i === active) return;
    items[active]?.classList.remove("active");
    items[(active = i)].classList.add("active");
  };
  // Scroll the list in step with the page: top of page = top of list,
  // halfway = list centered, bottom = list bottom.
  const list = toc.querySelector("ul");
  const follow = () => {
    const max = document.documentElement.scrollHeight - innerHeight;
    const p = max > 0 ? Math.min(1, Math.max(0, scrollY / max)) : 0;
    list.scrollTop = p * (list.scrollHeight - list.clientHeight);
  };
  const update = () => { mark(); follow(); };
  addEventListener("scroll", update, { passive: true });
  addEventListener("resize", update);
  addEventListener("load", update); // images above headings shift them
  update();
}

// ===== Weeks sidebar =========================================================

// Weekly posts, current one highlighted : a mirror of the TOC
const weeks = document.createElement("nav");
weeks.id = "weeks";
weeks.innerHTML =
  `<h2>Weeks</h2><ul>` +
  posts
    .map((p) =>
      p.slug === slug
        ? `<li class="current">${p.title}</li>`
        : `<li><a href="./weekly.html?post=${p.slug}">${p.title}</a></li>`,
    )
    .join("") +
  `</ul><hr>` +
  `<ul>` +
  finalProject
    .map(({ slug: s, title }, i) => {
      const label = i === 0 ? "Final Project" : title;
      const sub = i ? ` class="sub"` : "";
      return s === slug
        ? `<li class="current${i ? " sub" : ""}">${label}</li>`
        : `<li${sub}><a href="./weekly.html?post=${s}">${label}</a></li>`;
    })
    .join("") +
  `</ul>`;
document.body.append(weeks);

// Start both sidebars level with the first line of content, then let them
// stick once that line scrolls up to their usual 6rem offset
const contentStart = document.getElementById("post-body").firstElementChild;
const placeSidebars = () => {
  const pad = parseFloat(getComputedStyle(weeks).paddingTop);
  const top = Math.max(0, (contentStart?.getBoundingClientRect().top ?? 0) - pad);
  document.documentElement.style.setProperty("--sidebar-top", `${top}px`);
};
addEventListener("scroll", placeSidebars, { passive: true });
addEventListener("resize", placeSidebars);
addEventListener("load", placeSidebars); // fonts can shift the header
placeSidebars();

// Land on a heading linked from another page (content renders after load, so the browser can't)
if (location.hash) {
  const el = document.getElementById(decodeURIComponent(location.hash.slice(1)));
  const offset = document.querySelector(".breadcrumbs")?.offsetHeight ?? 0;
  if (el) scrollTo(0, el.getBoundingClientRect().top + scrollY - offset - 16);
}

// ===== Unit conversion tooltips ==============================================

// Hovering a `1.5 in` / `0.4mm` / `cm` / `mil` value in inline code shows it in
// the other three units; `"` is an alias for in, and `'` / `ft` (feet) convert
// to the same units
const MM_PER = { mm: 1, cm: 10, in: 25.4, mil: 0.0254 };
const UNIT_ALIAS = { '"': "in", "'": "ft", ft: "ft" };
const FT_MM = 304.8;
// number = mixed (`1 1/2`), fraction (`1/32`), or decimal
const unitRe =
  /((?:\d+\s+)?\d+\/\d+|\d*\.?\d+)\s*((?:mm|cm|in|mil|ft)\b|["'])/g;
const parseNum = (s) => {
  const m = s.match(/^(?:(\d+)\s+)?(\d+)\/(\d+)$/);
  return m ? +(m[1] ?? 0) + m[2] / m[3] : parseFloat(s);
};
const toMm = (num, unit) =>
  parseNum(num) * (unit === "ft" ? FT_MM : MM_PER[unit]);
const fmt = (n, u) => String(parseFloat(n.toFixed(u === "mil" ? 2 : 4)));

for (const code of document.querySelectorAll("#post-body :not(pre) > code")) {
  if (code.children.length || !unitRe.test(code.textContent)) continue;
  unitRe.lastIndex = 0;
  code.innerHTML = code.textContent
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(
      unitRe,
      (m, num, unit) => {
        const u = UNIT_ALIAS[unit] ?? unit;
        return `<span class="unit-val" data-mm="${toMm(num, u)}" data-unit="${u}">${m}</span>`;
      },
    );
}

const unitTip = document.createElement("div");
unitTip.id = "unit-tip";
document.body.append(unitTip);

document.addEventListener("mouseover", (e) => {
  const el = e.target.closest?.(".unit-val");
  if (!el) return;
  const mm = parseFloat(el.dataset.mm);
  unitTip.textContent = Object.keys(MM_PER)
    .filter((u) => u !== el.dataset.unit)
    .map((u) => `${fmt(mm / MM_PER[u], u)} ${u}`)
    .join(" · ");
  const r = el.getBoundingClientRect();
  unitTip.style.display = "block";
  const w = unitTip.offsetWidth;
  unitTip.style.left = `${Math.max(8, Math.min(innerWidth - w - 8, r.left + r.width / 2 - w / 2))}px`;
  unitTip.style.top = `${r.top - unitTip.offsetHeight - 6}px`;
});
document.addEventListener("mouseout", (e) => {
  if (e.target.closest?.(".unit-val")) unitTip.style.display = "none";
});
