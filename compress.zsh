# Run before a commit to compress the images!
QUALITY=75

# Glob patterns to skip, one per line (# comments allowed)
ignore=()
[[ -f compress-ignore.txt ]] && ignore=(${${(f)"$(<compress-ignore.txt)"}:#(\#*|)})

before=0 after=0
for f in assets/**/*.(png|PNG|jpg|JPG|jpeg|JPEG|heic|HEIC|tif|tiff|gif)(N); do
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
done

(( before )) && printf "\nTotal: %dK -> %dK (%d%% smaller)\n" \
  $((before/1024)) $((after/1024)) $(( 100 - after*100/before ))

# Record every post image's size so frames get the right orientation before
# the photo loads (no layout jump). Read by render.js.
sizes=()
for f in assets/img/*/*.webp(N); do
  [[ $f == assets/img/frames/* ]] && continue
  wh=(${(s: :)"$(magick "$f" -auto-orient -format '%w %h' info:)"})
  sizes+=("  \"${${f#assets/img/}:r}\": [${wh[1]}, ${wh[2]}]")
done
print -r -- "{
${(pj:,\n:)sizes}
}" > assets/img/sizes.json
echo "Wrote assets/img/sizes.json (${#sizes} images)"
