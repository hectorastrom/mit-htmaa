# Hector Astrom's HTMAA Page

## Structure
- Main page at `index.html`
- Each weekly post is written at `posts/week-#.md`
    - Posts are automatically processed into `.html` files according to
      `weekly.html` as the outline and `assets/js/render.js` as the utility
- Code for each week lives in `week-artifacts/<week-or-project>/`
    - Published with the site, so posts can link to files directly
    - Build output (`.pio/`, `build/`, firmware binaries) is gitignored
    - The site itself stays at the repo root: the class publish workflow
      publishes the root, so moving it would change the site's URL

## Usage
- Use `zsh compress.zsh` to compress files and convert to JPG
    - Can modify compression ratio (current: 85%)
- Use `ncdu` utility to view file sizes