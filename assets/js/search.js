// Vim-style "/" search over every post title and heading on the site.
// Fills the #search placeholder in the header breadcrumbs.

import { posts } from "../../posts/manifest.js";

// Same slug rule render.js uses to give headings their ids
const slugify = (s) => s.toLowerCase().trim().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");
const plain = (s) =>
  s.replace(/!?\[([^\]]*)\]\([^)]*\)/g, "$1").replace(/[*_`~]/g, "").replace(/\s+#+\s*$/, "").trim();

const box = document.getElementById("search");
if (box) {
  // ----- UI -----
  box.className = "search";
  box.innerHTML = `<label><span>/</span><input type="text" placeholder="search" autocomplete="off" spellcheck="false" aria-label="Search headings"></label><ul class="search-results" hidden></ul>`;
  const input = box.querySelector("input");
  const list = box.querySelector("ul");

  // ----- Index (built lazily on first focus) -----
  let entries = null;
  const build = async () => {
    const out = [
      { text: "Home", where: "hector-astrom/", href: "index.html", level: 0 },
      { text: "Hector Astrom", where: "home", href: "index.html", level: 0 },
      { text: "Weekly", where: "home", href: "index.html", level: 1 },
      { text: "Final Project", where: "home", href: "index.html", level: 1 },
    ];
    const all = [...posts, { slug: "final-project" }];
    const docs = await Promise.all(
      all.map((p) => fetch(`posts/${p.slug}.md`).then((r) => r.text()).catch(() => "")),
    );
    all.forEach((p, i) => {
      const raw = docs[i];
      const fm = raw.match(/^---\r?\n([\s\S]*?)\r?\n---\r?\n/);
      const title = fm?.[1].match(/^title:\s*(.+)$/m)?.[1].trim() ?? p.title ?? p.slug;
      const page = `weekly.html?post=${p.slug}`;
      out.push({ text: title, where: "post", href: page, level: 0 });
      const seen = {};
      let fence = false;
      for (const line of raw.slice(fm?.[0].length ?? 0).split(/\r?\n/)) {
        if (/^\s*(```|~~~)/.test(line)) fence = !fence;
        const h = !fence && line.match(/^(#{1,3})\s+(.+)$/);
        if (!h) continue;
        const text = plain(h[2]);
        let id = slugify(text);
        seen[id] = (seen[id] ?? 0) + 1;
        if (seen[id] > 1) id += `-${seen[id]}`;
        out.push({ text, where: title, href: `${page}#${id}`, level: h[1].length });
      }
    });
    return out;
  };

  // ----- Matching: substring beats in-order subsequence -----
  const score = (text, q) => {
    const t = text.toLowerCase();
    const at = t.indexOf(q);
    if (at >= 0) return 1000 - at - t.length / 100;
    let j = 0;
    for (const c of t) if (c === q[j]) j++;
    return j === q.length ? 100 - t.length / 100 : -1;
  };

  // Page-level entries beat h1 > h2 > h3; entries on the current page get a boost
  const here = () => location.pathname.split("/").pop() || "index.html";
  const onPage = (e) => e.href.split("#")[0] === here() + (here() === "index.html" ? "" : location.search);
  const levelBonus = [150, 100, 50, 0];
  const rank = (e, q) => {
    const m = score(e.text, q);
    return m < 0 ? -1 : m + levelBonus[e.level] + (onPage(e) ? 200 : 0);
  };

  let shown = [];
  let sel = 0;
  const render = () => {
    const q = input.value.trim().toLowerCase();
    shown = q
      ? entries
          .map((e) => [rank(e, q), e])
          .filter(([s]) => s >= 0)
          .sort((a, b) => b[0] - a[0])
          .slice(0, 8)
          .map(([, e]) => e)
      : [];
    sel = 0;
    const esc = (s) => s.replace(/[&<>]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;" })[c]);
    list.innerHTML = shown
      .map((e, i) => `<li data-i="${i}"${i === sel ? ' class="sel"' : ""}><span>${esc(e.text)}</span><small>${esc(e.where)}</small></li>`)
      .join("") || (q ? `<li class="none">no matches</li>` : "");
    list.hidden = !q;
  };
  const move = (d) => {
    if (!shown.length) return;
    list.children[sel]?.classList.remove("sel");
    sel = (sel + d + shown.length) % shown.length;
    list.children[sel].classList.add("sel");
    list.children[sel].scrollIntoView({ block: "nearest" });
  };

  const go = (e) => {
    if (!e) return;
    input.blur();
    const [path, hash] = e.href.split("#");
    if (onPage(e)) {
      if (hash) location.hash = hash;
      else scrollTo({ top: 0, behavior: "smooth" });
    } else location.href = e.href;
  };

  // ----- Events -----
  input.addEventListener("focus", async () => {
    entries ??= await build();
    render();
  });
  input.addEventListener("input", () => entries && render());
  input.addEventListener("keydown", (e) => {
    if (e.key === "Escape") input.blur();
    else if (e.key === "Enter") go(shown[sel]);
    else if (e.key === "ArrowDown" || (e.ctrlKey && e.key === "n")) (e.preventDefault(), move(1));
    else if (e.key === "ArrowUp" || (e.ctrlKey && e.key === "p")) (e.preventDefault(), move(-1));
  });
  input.addEventListener("blur", () => setTimeout(() => ((list.hidden = true), (input.value = "")), 120));
  list.addEventListener("mousedown", (e) => {
    const li = e.target.closest("li[data-i]");
    if (li) (e.preventDefault(), go(shown[li.dataset.i]));
  });
  addEventListener("keydown", (e) => {
    if (e.key !== "/" || e.metaKey || e.ctrlKey || e.altKey) return;
    if (/^(INPUT|TEXTAREA|SELECT)$/.test(document.activeElement?.tagName) || document.activeElement?.isContentEditable) return;
    e.preventDefault();
    input.focus();
  });
}

// j / k scroll down / up like vim (ignored while typing). Every keydown, including
// key-repeat from holding, moves a shared target; one loop eases toward it, so
// tapping fast and holding feel the same.
const STEP = 160;
let target = null;
let raf = 0;
const glide = () => {
  const max = document.documentElement.scrollHeight - innerHeight;
  target = Math.max(0, Math.min(max, target));
  const d = target - scrollY;
  if (Math.abs(d) < 0.5) return (raf = 0), (target = null);
  scrollTo(0, scrollY + d * 0.25);
  raf = requestAnimationFrame(glide);
};
addEventListener("keydown", (e) => {
  if ((e.key !== "j" && e.key !== "k") || e.metaKey || e.ctrlKey || e.altKey) return;
  if (/^(INPUT|TEXTAREA|SELECT)$/.test(document.activeElement?.tagName) || document.activeElement?.isContentEditable) return;
  e.preventDefault();
  target = (target ?? scrollY) + (e.key === "j" ? STEP : -STEP);
  if (!raf) raf = requestAnimationFrame(glide);
});
