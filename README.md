# Hector Astrom's HTMAA Page

## Structure
- Main page at `index.html`
- Each weekly post is written at `posts/week-#.md`
    - Posts are automatically processed into `.html` files according to
      `weekly.html` as the outline and `assets/js/render.js` as the utility

## Usage
- Use `zsh compress.zsh` to compress files and convert to JPG
    - Can modify compression ratio (current: 85%)
- Use `ncdu` utility to view file sizes