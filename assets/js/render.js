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
document.getElementById("page-title").textContent =
  `Hector Astrom HTMAA: ${meta.title ?? "TITLE MISSING"}`;
document.getElementById("post-title").textContent =
  meta.title ?? "TITLE MISSING";
document.getElementById("post-crumb").textContent = meta.title ?? "";
document.querySelectorAll(".post-crumb").forEach((el) => (el.textContent = meta.title ?? ""));
document.getElementById("post-created").textContent = meta["post-created"]
  ? `Created: ${meta["post-created"]}`
  : "";
document.getElementById("post-updated").textContent = meta["post-updated"]
  ? `Updated: ${meta["post-updated"]}`
  : "";

// Override marked image rendered for custom insertion (specify width / caption)
const sizeClasses = {
  "1/4": "img-w-25",
  "1/2": "img-w-50",
  1: "img-w-100",
};

// Insert images with ![caption](img_path "w=1/2 fit pos=top")
// -> {href=img_path, title="w=1/2 fit pos=top", text="caption"}
//   w=    overall frame size (1/4, 1/2, 1)
//   fit   show the whole photo, bars fill the rest of the window (default: crop to fill)
//   pos=  which part of a cropped photo shows: top, left, "30% 20%", ... (default: center)
const parseOpts = (title = "") => ({
  // regex matching
  cls: sizeClasses[title.match(/\bw=(\S+)/)?.[1] ?? "1"],
  fit: /(^|\s)fit(\s|$)/.test(title),
  pos: title.match(/\bpos=(.+?)(?=\s+(?:w=|fit\b)|$)/)?.[1],
});

// Stable pseudo-random tilt in [-2, 2] degrees, seeded by the image path
// Works by hashing path to image char by char with a polynomial rolling hash:
// each char gets multiplied by increasing powers of 31
// Varies per image name, but deterministic across computers and page loads
const tilt = (src) => {
  let h = 0;
  for (const c of src) h = (h * 31 + c.charCodeAt(0)) | 0;
  return ((Math.abs(h) % 401) / 100 - 2).toFixed(1);
};

// Frame every image in a polaroid; orientation picked from the photo's aspect ratio
const imgSrc = (href) => `assets/img/${slug}/${href.split(".")[0]}.jpg`; // force .jpg
const polaroid = (href, alt, title) => {
  const { fit, pos } = parseOpts(title);
  const src = imgSrc(href);
  const style = pos ? ` style="object-position: ${pos}"` : "";
  return (
    `<div class="polaroid${fit ? " fit" : ""}" style="--tilt: ${tilt(src)}deg">` +
    `<img src="${src}" alt="${alt}"${style} onload="this.parentNode.classList.toggle('v', this.naturalWidth < this.naturalHeight)"></div>`
  );
};

const renderer = new marked.Renderer();
let figNum = 0;
renderer.image = ({ href, title, text }) => {
  // inline method
  const caption = text
    ? `<figcaption><b>Figure ${++figNum}</b>: ${text}</figcaption>`
    : "";
  return `<figure class="${parseOpts(title ?? "").cls}">${polaroid(href, text, title ?? "")}${caption}</figure>`;
};
marked.use({ renderer });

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
    const imgs = images
      .map(({ href, title }) => polaroid(href, caption, title))
      .join("");
    const cap = caption
      ? `<figcaption><b>Figure ${++figNum}</b>: ${marked.parseInline(caption)}</figcaption>`
      : "";
    return `<figure class="${parseOpts(width).cls} img-group"><div class="img-row">${imgs}</div>${cap}</figure>`;
  },
};
marked.use({ extensions: [group] });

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
  return `<div class="fusion-embed" data-src="${src}"><button type="button">View CAD</button></div>`;
};

const preprocessed = body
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

document.querySelectorAll(".fusion-embed button").forEach((btn) =>
  btn.addEventListener("click", () => {
    const box = btn.parentElement;
    box.innerHTML = `<iframe src="${box.dataset.src}" allowfullscreen="true" webkitallowfullscreen="true" mozallowfullscreen="true" frameborder="0"></iframe>`;
  }),
);
