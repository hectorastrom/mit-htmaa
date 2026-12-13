# Moves draft images from posts/ into assets/img/<page-slug>/ for the post being edited,
# so compress.zsh can pick them up. Runs from the pre-commit hook.
# Every page has its own image folder: week-1 -> assets/img/week-1/,
# final-project/modules -> assets/img/final-project/modules/.
#   posts/x.png              -> top-level post being edited (asks if several)
#   posts/<folder>/x.png     -> sub-page of <folder> being edited (asks if several)
#   posts/<folder>/<page>/x.png -> assets/img/<folder>/<page>/ automatically
# While drafting, render.js falls back to the draft copy in posts/ for missing assets.
exts='(png|PNG|jpg|JPG|jpeg|JPEG|svg|SVG|gif|GIF|webp|WEBP|heic|HEIC|tif|tiff)'

move_img() {  # file dest-dir
  local f=$1 target=$2/${1:t}
  if [[ -e $target ]]; then
    echo "skip $f ($target already exists)"
    return
  fi
  mkdir -p ${target:h}
  if git ls-files --error-unmatch -- "$f" >/dev/null 2>&1; then
    git mv -- "$f" "$target"
  else
    mv -- "$f" "$target"
  fi
  echo "moved $f -> $target"
}

# all draft images under posts/
allimgs=(${(f)"$(git -c core.quotepath=off ls-files -co --exclude-standard -- posts | grep -E "\.${exts}\$")"})
(( ${#allimgs} )) || exit 0

# Images already in a per-page folder (posts/<folder>/<page>/x.png): no prompt needed
for f in $allimgs; do
  [[ -f $f ]] || continue
  [[ ${f:h} == posts/*/* ]] && move_img $f assets/img/${${f:h}#posts/}
done

# Posts with staged or unstaged edits (template/guide aren't posts)
edited=(${(f)"$(
  git -c core.quotepath=off diff --cached --name-only --diff-filter=AMR -- 'posts/*.md'
  git -c core.quotepath=off diff --name-only --diff-filter=AMR -- 'posts/*.md'
  git -c core.quotepath=off ls-files -o --exclude-standard -- 'posts/*.md'
)"})
edited=(${(u)edited:#posts/template.md})

# Remaining loose images, grouped by the folder they sit in (posts or posts/<folder>)
dirs=(${(u)${(f)"$(for f in $allimgs; do [[ -f $f && ${f:h} != posts/*/* ]] && echo ${f:h}; done)"}})
for d in $dirs; do
  imgs=(${(f)"$(for f in $allimgs; do [[ -f $f && ${f:h} == $d ]] && echo $f; done)"})
  # slugs of edited posts living in this same folder
  slugs=(${${${(M)edited:#$d/*.md}#posts/}%.md})
  slugs=(${slugs:#*/*/*})
  if (( ${#slugs} == 0 )); then
    echo "$d has images but no edited post; leaving them in place:"
    print -l -- "  "$imgs
    continue
  elif (( ${#slugs} == 1 )); then
    dest=$slugs[1]
  else
    [[ -r /dev/tty ]] || { echo "Images in $d and several posts edited, but no terminal to ask; leaving them."; continue; }
    echo "\nImages in $d to move into assets/img/:"
    print -l -- "  "$imgs
    echo "\nMultiple posts edited. Move them to:"
    i=1; for s in $slugs; do echo "  $i) $s"; (( i++ )); done
    echo "  s) skip (leave in place)"
    dest=
    while true; do
      read -r "?Choice: " ans < /dev/tty
      [[ $ans == s ]] && break
      [[ $ans == <-> ]] && (( ans >= 1 && ans <= ${#slugs} )) && { dest=$slugs[ans]; break; }
    done
    [[ -n $dest ]] || continue
  fi
  for f in $imgs; do move_img $f assets/img/$dest; done
done
