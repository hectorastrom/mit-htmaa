# Moves draft images from posts/ (and posts/<slug>/) into assets/img/<post-slug>/ for the post being
# edited, so compress.zsh can pick them up. Runs from the pre-commit hook.
# One edited post -> images go there. Several -> asks which one (via /dev/tty).
# While drafting, render.js falls back to posts/<name>.<ext> for missing assets.
exts='(png|PNG|jpg|JPG|jpeg|JPEG|svg|SVG|gif|GIF|webp|WEBP|heic|HEIC|tif|tiff)'

# Images in a post's own folder (posts/<slug>/x.png) go to assets/img/<slug>/
# automatically, no prompt needed since the folder names the post.
subimgs=(${(f)"$(git -c core.quotepath=off ls-files -co --exclude-standard -- posts | grep -E "^posts/[^/]+/[^/]+\.${exts}\$")"})
for f in $subimgs; do
  [[ -f $f ]] || continue
  target=assets/img/${${f:h}:t}/${f:t}
  if [[ -e $target ]]; then
    echo "skip $f ($target already exists)"
    continue
  fi
  mkdir -p ${target:h}
  if git ls-files --error-unmatch -- "$f" >/dev/null 2>&1; then
    git mv -- "$f" "$target"
  else
    mv -- "$f" "$target"
  fi
  echo "moved $f -> $target"
done

imgs=(${(f)"$(git -c core.quotepath=off ls-files -co --exclude-standard -- posts | grep -E "^posts/[^/]+\.${exts}\$")"})
(( ${#imgs} )) || exit 0

# Posts with staged or unstaged edits (template/guide aren't posts)
edited=(${(f)"$(
  git -c core.quotepath=off diff --cached --name-only --diff-filter=AMR -- 'posts/*.md'
  git -c core.quotepath=off diff --name-only --diff-filter=AMR -- 'posts/*.md'
  git -c core.quotepath=off ls-files -o --exclude-standard -- 'posts/*.md'
)"})
slugs=(${(u)${${edited:t:r}:#template}})

if (( ${#slugs} == 0 )); then
  echo "posts/ has images but no edited post; leaving them in place:"
  print -l -- "  "$imgs
  exit 0
elif (( ${#slugs} == 1 )); then
  dest=$slugs[1]
else
  [[ -r /dev/tty ]] || { echo "Images in posts/ and several posts edited, but no terminal to ask; leaving them."; exit 0; }
  echo "\nImages in posts/ to move into assets/img/:"
  print -l -- "  "$imgs
  echo "\nMultiple posts edited. Move them to:"
  i=1; for s in $slugs; do echo "  $i) $s"; (( i++ )); done
  echo "  s) skip (leave in posts/)"
  while true; do
    read -r "?Choice: " ans < /dev/tty
    [[ $ans == s ]] && exit 0
    [[ $ans == <-> ]] && (( ans >= 1 && ans <= ${#slugs} )) && { dest=$slugs[ans]; break; }
  done
fi

mkdir -p assets/img/$dest
for f in $imgs; do
  target=assets/img/$dest/${f:t}
  if [[ -e $target ]]; then
    echo "skip $f ($target already exists)"
    continue
  fi
  if git ls-files --error-unmatch -- "$f" >/dev/null 2>&1; then
    git mv -- "$f" "$target"
  else
    mv -- "$f" "$target"
  fi
  echo "moved $f -> $target"
done
