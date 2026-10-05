# Run before a commit to compress the images!
# Only touches images that are new or edited relative to git (staged, unstaged,
# or untracked); everything already committed is left alone.
QUALITY=90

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
  magick "$f" -quality $QUALITY "$out" || continue
  new=$(stat -f%z "$out")
  (( before += size, after += new ))
  printf "%-50s %8dK -> %8dK\n" "$f" $((size/1024)) $((new/1024))
  rm "$f"
  changed+=("$out")
done

(( before )) && printf "\nTotal: %dK -> %dK (%d%% smaller)\n" \
  $((before/1024)) $((after/1024)) $(( 100 - after*100/before ))

# Record every post image's size so frames get the right orientation before
# the photo loads (no layout jump). Read by render.js.
# Reuses existing entries; only new/edited images are measured with magick.
typeset -A known
if [[ -f assets/img/sizes.json ]]; then
  for line in ${(f)"$(<assets/img/sizes.json)"}; do
    [[ $line =~ '"(.+)": \[([0-9]+), ([0-9]+)\]' ]] && known[$match[1]]="$match[2], $match[3]"
  done
fi

sizes=() measured=0
for f in assets/img/*/*.webp(N); do
  [[ $f == assets/img/frames/* ]] && continue
  key=${${f#assets/img/}:r}
  if [[ -z ${known[$key]} || ${changed[(Ie)$f]} -gt 0 ]]; then
    wh=(${(s: :)"$(magick "$f" -auto-orient -format '%w %h' info:)"})
    known[$key]="${wh[1]}, ${wh[2]}"
    (( measured++ ))
  fi
  sizes+=("  \"$key\": [${known[$key]}]")
done
print -r -- "{
${(pj:,\n:)sizes}
}" > assets/img/sizes.json
echo "Wrote assets/img/sizes.json (${#sizes} images, $measured measured)"
