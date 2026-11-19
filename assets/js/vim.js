// Vim-style keys: j/k scroll, gg/G top/bottom, :q goes home, Ctrl-o / Ctrl-i move
// back / forward through jumps (search jumps, :q, gg, G). Search imports pushJump to record those jumps.

const typing = () =>
  /^(INPUT|TEXTAREA|SELECT)$/.test(document.activeElement?.tagName) || document.activeElement?.isContentEditable;
const store = {
  get: (k) => { try { return JSON.parse(sessionStorage.getItem(k)); } catch { return null; } },
  set: (k, v) => { try { v == null ? sessionStorage.removeItem(k) : sessionStorage.setItem(k, JSON.stringify(v)); } catch {} },
};

// ===== Jump list (Ctrl-o) =====================================================

const page = () => location.pathname + location.search;

// Saved as {list, i}: i is where we are in the list, like vim's jumplist.
const here = () => ({ url: page() + location.hash, y: scrollY });
const load = () => {
  const j = store.get("jumps"); // an older array format may linger in this tab
  return Array.isArray(j?.list) ? j : { list: [], i: 0 };
};

// Remember where we are, before leaving it (drops any "forward" history)
export const pushJump = () => {
  const { list, i } = load();
  list.length = i;
  list.push(here());
  store.set("jumps", { list: list.slice(-50), i: Math.min(list.length, 50) });
};

const goTo = (j) => {
  if (j.url.split("#")[0] === page()) {
    history.replaceState(null, "", j.url);
    stopGlide(); // drop any in-flight j/k glide
    scrollTo(0, j.y);
  } else {
    store.set("restore", j.y);
    location.href = j.url;
  }
};

const jumpBack = () => {
  const j = load();
  if (j.i === 0) return;
  if (j.i === j.list.length) j.list.push(here()); // so Ctrl-i can come back
  store.set("jumps", { list: j.list, i: j.i - 1 });
  goTo(j.list[j.i - 1]);
};

const jumpForward = () => {
  const j = load();
  if (j.i + 1 >= j.list.length) return;
  store.set("jumps", { list: j.list, i: j.i + 1 });
  goTo(j.list[j.i + 1]);
};

// Arrived via Ctrl-o / Ctrl-i from another page: post content renders after load,
// so retry each frame until the page is tall enough to reach the saved spot
const restore = store.get("restore");
if (restore != null) {
  store.set("restore", null);
  const t0 = performance.now();
  const tick = () => {
    if (document.documentElement.scrollHeight - innerHeight >= restore || performance.now() - t0 > 3000) {
      scrollTo(0, restore);
    } else requestAnimationFrame(tick);
  };
  tick();
}

// ===== j / k scroll ==========================================================

// Every keydown, including key-repeat from holding, moves a shared target; one
// loop eases toward it, so tapping fast and holding feel the same.
const STEP = 160;
let target = null;
let raf = 0;
let expectedY = null; // where our last glide step left us; anything else is the user scrolling
const stopGlide = () => { target = null; expectedY = null; };
const glide = () => {
  if (target == null) return (raf = 0);
  if (expectedY != null && Math.abs(scrollY - expectedY) > 1.5) return (raf = 0), stopGlide();
  const max = document.documentElement.scrollHeight - innerHeight;
  target = Math.max(0, Math.min(max, target));
  const d = target - scrollY;
  if (Math.abs(d) < 0.5) return (raf = 0), stopGlide();
  scrollTo(0, scrollY + d * 0.25);
  expectedY = scrollY;
  raf = requestAnimationFrame(glide);
};

// Any other way of scrolling (wheel, touch, TOC/anchor click, scroll keys) takes over
for (const ev of ["wheel", "touchstart", "mousedown", "hashchange"]) addEventListener(ev, stopGlide, { passive: true });
addEventListener("click", (e) => { if (e.target.closest?.("a[href]")) stopGlide(); });

// ===== : command line ========================================================

const bar = document.createElement("form");
bar.id = "cmdline";
bar.hidden = true;
bar.innerHTML = `<span>:</span><input type="text" autocomplete="off" spellcheck="false" aria-label="Command">`;
document.body.append(bar);
const cmd = bar.querySelector("input");
const closeBar = () => { bar.hidden = true; bar.classList.remove("error"); cmd.value = ""; cmd.blur(); };

const commands = {
  q: () => { pushJump(); location.href = "index.html"; },
};
commands["q!"] = commands.q;

bar.addEventListener("submit", (e) => {
  e.preventDefault();
  const name = cmd.value.trim();
  if (!name) return closeBar();
  if (commands[name]) return (closeBar(), commands[name]());
  // Like vim: keep the bar up with an error until the next key
  bar.classList.add("error");
  cmd.value = `E492: Not an editor command: ${name}`;
  cmd.readOnly = true;
  cmd.focus();
});
cmd.addEventListener("keydown", (e) => {
  if (cmd.readOnly) {
    e.preventDefault();
    cmd.readOnly = false;
    return closeBar();
  }
  if (e.key === "Escape") closeBar();
});
cmd.addEventListener("blur", () => { cmd.readOnly = false; closeBar(); });

// ===== Keys ==================================================================

// gg is two keys: remember a lone g for a second
let pendingG = false;
let gTimer = 0;
addEventListener("keydown", (e) => {
  if (typing()) return;
  if (e.ctrlKey && (e.key === "o" || e.key === "i")) {
    e.preventDefault();
    return e.key === "o" ? jumpBack() : jumpForward();
  }
  if (e.metaKey || e.ctrlKey || e.altKey) return;
  if ([" ", "ArrowUp", "ArrowDown", "PageUp", "PageDown", "Home", "End"].includes(e.key)) stopGlide();
  const wasG = pendingG;
  pendingG = false;
  if (e.key === "G" || (e.key === "g" && wasG)) {
    e.preventDefault();
    pushJump();
    target = e.key === "G" ? document.documentElement.scrollHeight : 0;
    if (!raf) raf = requestAnimationFrame(glide);
  } else if (e.key === "g") {
    pendingG = true;
    clearTimeout(gTimer);
    gTimer = setTimeout(() => (pendingG = false), 1000);
  } else if (e.key === ":") {
    e.preventDefault();
    bar.hidden = false;
    cmd.focus();
  } else if (e.key === "j" || e.key === "k") {
    e.preventDefault();
    target = (target ?? scrollY) + (e.key === "j" ? STEP : -STEP);
    if (!raf) raf = requestAnimationFrame(glide);
  }
});
