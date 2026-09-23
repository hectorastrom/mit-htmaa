// Source: Claude Sonnet 5
// Request: Generate a JS script to automatically parse markdown files in posts/
// into complete HTML pages, adhering to the template in weekly.html.

import { marked } from "https://cdn.jsdelivr.net/npm/marked/lib/marked.esm.js";
// see extensions available: https://marked.js.org/using_advanced#extensions

function parseMetadata(raw_md) {
  // Search for metadata header
  const match = raw_md.match(/^---\n([\s\S]*?)\n---\n([\s\S]*)$/);
  if (!match) return { meta: {}, body: raw_md };
  
  // Grab metadata separately
  const meta = Object.fromEntries(
    match[1]
      .split("\n")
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

const raw_md = await fetch(`./posts/${slug}.md`).then((r) => r.text());
const { meta, body } = parseMetadata(raw_md);

// Only support title and data metadata for now 
document.getElementById("page-title").textContent = `Hector Astrom HTMAA: {meta.title}` ?? "TITLE MISSING"; 
document.getElementById("post-title").textContent = meta.title ?? "TITLE MISSING";
document.getElementById("post-crumb").textContent = meta.title ?? "";
document.getElementById("post-created").textContent = meta["post-created"] ? `Created: ${meta["post-created"]}` : "";
document.getElementById("post-updated").textContent = meta["post-updated"] ? `Updated: ${meta["post-updated"]}` : "";

// Override marked image rendered for custom insertion (specify width / caption)
const sizeClasses = {
  "1/4": "img-w-25", 
  "1/2": "img-w-50",
  "1": "img-w-100"
};

// Insert images with ![caption](img_path "w=1/2") 
// -> {href=img_path, title="w=1/2", text="caption"}
const renderer = new marked.Renderer()
let figNum = 0;
renderer.image = ({href, title, text}) => { // inline method
  const src = `assets/img/${slug}/${href}`.split('.')[0]; // remove extension
  const cls = title ? sizeClasses[title.slice(2)] : sizeClasses["1"]; // default full width
  const caption = text ? `<figcaption><b>Figure ${++figNum}</b>: ${text}</figcaption>` : ""
  return `<figure class="${cls}"><img src="${src}.jpg" alt="${text}">${caption}</figure>`;
}
marked.use({ renderer });

// Side-by-side image group (max 3) sharing one caption & figure number:
//   {{group w=1 | Shared caption}}
//   ![](a)
//   ![](b)
//   {{end group}}
const group = {
  name: "group",
  level: "block",
  start: (src) => src.match(/\{\{\s*group/i)?.index,
  tokenizer(src) {
    const m = src.match(/^\{\{\s*group\s*(w=\S+)?\s*(?:\|\s*([\s\S]*?))?\s*\}\}\n([\s\S]*?)\{\{\s*end group\s*\}\}\n?/i);
    if (!m) return;
    let hrefs = [...m[3].matchAll(/!\[[^\]]*\]\(([^\s)]+)/g)].map((x) => x[1]);
    if (hrefs.length > 3) {
      console.warn(`{{group}} supports up to 3 images, dropping ${hrefs.length - 3}`);
      hrefs = hrefs.slice(0, 3);
    }
    return { type: "group", raw: m[0], width: m[1], caption: m[2] ?? "", hrefs };
  },
  renderer({ width, caption, hrefs }) {
    const cls = width ? sizeClasses[width.slice(2)] : sizeClasses["1"];
    const imgs = hrefs
      .map((h) => `<img src="assets/img/${slug}/${h.split(".")[0]}.jpg" alt="${caption}">`)
      .join("");
    const cap = caption ? `<figcaption><b>Figure ${++figNum}</b>: ${marked.parseInline(caption)}</figcaption>` : "";
    return `<figure class="${cls} img-group"><div class="img-row">${imgs}</div>${cap}</figure>`;
  },
};
marked.use({ extensions: [group] });

// Raw HTML escape hatches, pulled out before marked sees them:
//   {{start HTML}} ...arbitrary html... {{end HTML}}
//   {{fusion https://...autodesk360.com/shares/public/SH...}}
const rawBlocks = [];
const stash = (html) => `\n\n%%RAW${rawBlocks.push(html) - 1}%%\n\n`;

const fusionEmbed = (url) => {
  const src = url.includes("mode=embed") ? url : `${url}${url.includes("?") ? "&" : "?"}mode=embed`;
  return `<iframe src="${src}" width="640" height="480" allowfullscreen="true" webkitallowfullscreen="true" mozallowfullscreen="true" frameborder="0"></iframe>`;
};

const preprocessed = body
  .replace(/\{\{\s*start HTML\s*\}\}([\s\S]*?)\{\{\s*end HTML\s*\}\}/gi, (_, html) => stash(html))
  .replace(/\{\{\s*fusion\s+(\S+?)\s*\}\}/gi, (_, url) => stash(fusionEmbed(url)));

// Insert marked processing, then restore raw blocks
document.getElementById("post-body").innerHTML = marked
  .parse(preprocessed)
  .replace(/<p>%%RAW(\d+)%%<\/p>|%%RAW(\d+)%%/g, (_, a, b) => rawBlocks[a ?? b]);
