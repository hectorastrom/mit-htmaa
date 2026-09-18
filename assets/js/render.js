// Source: Claude Sonnet 5
// Request: Generate a JS script to automatically parse markdown files in posts/
// into complete HTML pages, adhering to the template in weekly.html.

import { marked } from "https://cdn.jsdelivr.net/npm/marked/lib/marked.esm.js"

function parseFrontMatter(raw) {
  const match = raw.match(/^---\n([\s\S]*?)\n---\n([\s\S]*)$/);
  if (!match) return { meta: {}, body: raw };
  const meta = Object.fromEntries(
    match[1].split("\n").filter(Boolean).map(line => {
      const [key, ...rest] = line.split(":");
      return [key.trim(), rest.join(":").trim()];
    })
  );
  return { meta, body: match[2] };
}

const params = new URLSearchParams(location.search);
const slug = params.get("post"); // e.g. weekly.html?post=week-1

const raw = await fetch(`./posts/${slug}.md`).then(r => r.text());
const { meta, body } = parseFrontMatter(raw);

document.getElementById("page-title").textContent = meta.title ?? "Untitled";
document.getElementById("post-title").textContent = meta.title ?? "Untitled";
document.getElementById("post-date").textContent = meta.date ?? "";
document.getElementById("post-body").innerHTML = marked.parse(body);

