# Run before a commit to compress the images!
# Only touches images that are new or edited relative to git (staged, unstaged,
# or untracked); everything already committed is left alone.
QUALITY=98
MAX_EDGE=2400  # longest side in px; larger images are shrunk, smaller ones untouched

# Glob patterns to skip, one per line (# comments allowed)
ignore=()
[[ -f compress-ignore.txt ]] && ignore=(${${(f)"$(<compress-ignore.txt)"}:#(\#*|)})

# New/edited files under assets/: staged + modified + untracked
changed=(${(f)"$(
  git -c core.quotepath=off diff --cached --name-only --diff-filter=AMR -- assets
  git -c core.quotepath=off ls-files -mo --exclude-standard -- assets
)"})
changed=(${(u)changed})

before=0 after=0
for f in ${(M)changed:#*.(png|PNG|jpg|JPG|jpeg|JPEG|heic|HEIC|tif|tiff|gif)}; do
  [[ -f $f ]] || continue
  skip=0
  for pat in $ignore; do [[ $f == ${~pat} ]] && skip=1 && break; done
  (( skip )) && { echo "skip $f"; continue; }
  out="${f:r}.webp"
  size=$(stat -f%z "$f")
  # GIFs are flat-color/palette animations: lossy WebP bloats them, so go lossless
  extra=()
  [[ ${f:e:l} == gif ]] && extra=(-define webp:lossless=true)
  magick "$f" -auto-orient -resize "${MAX_EDGE}x${MAX_EDGE}>" $extra -quality $QUALITY "$out" || continue
  new=$(stat -f%z "$out")
  (( before += size, after += new ))
  printf "%-50s %8dK -> %8dK\n" "$f" $((size/1024)) $((new/1024))
  rm "$f"
  changed+=("$out")
done

(( before )) && printf "\nTotal: %dK -> %dK (%d%% smaller)\n" \
  $((before/1024)) $((after/1024)) $(( 100 - after*100/before ))

# Record every post image's size so frames get the right orientation before
# the photo loads (no layout jump), plus the average color of its left, right,
# top and bottom edges (hex) to paint the "fit" bars. Read by render.js.
# Entries look like "week-1/photo": [w, h, "left", "right", "top", "bottom"].
# Reuses existing entries; only new/edited (or color-less) images are measured.
edge_color() {  # file gravity crop-geometry -> rrggbb of that 2% edge strip
  magick "${1}[0]" -auto-orient -background '#2b2b2b' -alpha remove -alpha off -depth 8 \
    -gravity $2 -crop "$3+0+0" +repage -scale 1x1! -format '%[hex:p{0,0}]' info:
}
typeset -A known
if [[ -f assets/img/sizes.json ]]; then
  for line in ${(f)"$(<assets/img/sizes.json)"}; do
    [[ $line =~ '"(.+)": \[(.+)\]' ]] && known[$match[1]]="$match[2]"
  done
fi

sizes=() measured=0
for f in assets/img/**/*.webp(N); do
  [[ $f == assets/img/frames/* ]] && continue
  key=${${f#assets/img/}:r}
  if [[ ${known[$key]} != *\"* || ${changed[(Ie)$f]} -gt 0 ]]; then
    wh=(${(s: :)"$(magick "${f}[0]" -auto-orient -format '%w %h' info:)"})
    known[$key]="${wh[1]}, ${wh[2]}, \"$(edge_color $f West 2%x100%)\", \"$(edge_color $f East 2%x100%)\", \"$(edge_color $f North 100%x2%)\", \"$(edge_color $f South 100%x2%)\""
    (( measured++ ))
  fi
  sizes+=("  \"$key\": [${known[$key]}]")
done
print -r -- "{
${(pj:,\n:)sizes}
}" > assets/img/sizes.json
echo "Wrote assets/img/sizes.json (${#sizes} images, $measured measured)"
