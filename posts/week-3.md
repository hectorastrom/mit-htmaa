---
title: Week 3 - Embedded Programming
post-created: 2026-09-23
post-updated: 2026-09-28
source: https://academy.cba.mit.edu/classes/embedded_programming/index.html
---

# Tasks
- read datasheet for microcontroller
- write and test a program for an embedded system
    - we're given a little QPAD to for some input ideas

# Planning
- pick an architecture
- we have a XIAO RP2040

# Other work
A lot of this week was actually spent continuing to develop my website, so it
becomes a platform where I can freely compose my ideas not try to jam them into
constraints of HTML. The new features added to the website were:
1. Inline revisions{{later Sep 28 | I found last week that I would constantly be *wrong* in my assumptions of
       how to do something, and only be able to correct them later. I wanted a
       good syntax to do this that felt natural to me and the reader.}}
2. On-theme images (polariods + tape: all randomized in style)
3. Table of Contents, per-post (right side)
4. Weekly list of posts (left side)
5. `Code` syntax highlighting + boxing
6. Optimizations (image preloads, marked library local copy, pre-fretching `md`
   files)

## Using Javascript libraries locally
This section has more detailed notes on how exactly we set up code syntax
highlighting to work with our `marked` library — the library I currently use to
convert my weekly posts, writtin in `markdown`, into `HTML`.

The process of downloading a local copy of `marked`, which was optimization step
6 above, was very similar.

### 1. Download `marked-highlight` and `highlight-js` languages

```bash
# build a spot to download the library to
mkdir -p assets/js/vendor/hljs/languages assets/css/vendor

# use curl --silent --fail --output to quietly and safely download marked-highlight (code highlight support in marked) library to folder
curl -sfo assets/js/vendor/marked-highlight.js https://cdn.jsdelivr.net/npm/marked-highlight@2.2.4/src/index.js

# use curl to download highlight.js, the set of syntax highlighting rules we'll need to source to marked-highlight
curl -sfo assets/js/vendor/hljs/core.js https://cdn.jsdelivr.net/npm/@highlightjs/cdn-assets@11.12.0/es/core.min.js

# download C++, Python, JS, and Bash language support specifically
# full list here: https://highlightjs.org/download
for l in cpp python javascript bash; do curl -sfo assets/js/vendor/hljs/languages/$l.js https://cdn.jsdelivr.net/npm/@highlightjs/cdn-assets@11.12.0/es/languages/$l.min.js; done

# download GitHub color theme
curl -sfo assets/css/vendor/hljs-github.css https://cdn.jsdelivr.net/npm/@highlightjs/cdn-assets@11.12.0/styles/github.min.css
```

### 2. Connect libraries to `marked` in `render.js`
```js
// Core JS libraries
import { markedHighlight } from "./vendor/marked-highlight.js";
import hljs from "./vendor/hljs/core.js";
// Import specific languages
import cpp from "./vendor/hljs/languages/cpp.js";
import python from "./vendor/hljs/languages/python.js";
import javascript from "./vendor/hljs/languages/javascript.js";
import bash from "./vendor/hljs/languages/bash.js";

// Syntax highlighting for ```lang code blocks
Object.entries({ cpp, python, javascript, bash }).forEach(([name, lang]) =>
  hljs.registerLanguage(name, lang),
);
hljs.registerAliases(["arduino", "c", "ino"], { languageName: "cpp" });
// add markedHighlight to marked core
marked.use(
  markedHighlight({
    langPrefix: "hljs language-",
    highlight: (code, lang) =>
      hljs.getLanguage(lang) ? hljs.highlight(code, { language: lang }).value : code,
  }),
);
```

### 3. Preload libraries in `weekly.html` template
In `head.script`:
```html
<link rel="stylesheet" href="assets/css/vendor/hljs-github.css">
<link rel="modulepreload" href="assets/js/vendor/marked-highlight.js">
<link rel="modulepreload" href="assets/js/vendor/hljs/core.js">
```

### 4. Styling in styles.css
```css
/* Code blocks are the <pre> tag (AKA pre-formatted text) */
pre {
    background: #fbfaf3;
    border: 1px solid #ddd;
    border-radius: 6px;
    padding: 0.9rem 1rem;
    overflow-x: auto;
    /* long lines scroll instead of widening the page on mobile */
    line-height: 1.45;
}

/* #post-body beats the theme's own "pre code.hljs" padding, which loads later */
#post-body pre code.hljs {
    background: none;
    /* let the pre's background show */
    padding: 0;
    font-size: 0.7rem;
}
```