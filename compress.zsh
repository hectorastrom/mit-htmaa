# Run before a commit to compress the images!
QUALITY=75

# Glob patterns to skip, one per line (# comments allowed)
ignore=()
[[ -f compress-ignore.txt ]] && ignore=(${${(f)"$(<compress-ignore.txt)"}:#(\#*|)})

before=0 after=0
for f in assets/**/*.(png|PNG|jpeg|JPEG|heic|HEIC|webp|WEBP|tif|tiff|gif)(N); do
  skip=0
  for pat in $ignore; do [[ $f == ${~pat} ]] && skip=1 && break; done
  (( skip )) && { echo "skip $f"; continue; }
  out="${f:r}.jpg"
  size=$(stat -f%z "$f")
  magick "$f" -quality $QUALITY "$out" || continue
  new=$(stat -f%z "$out")
  (( before += size, after += new ))
  printf "%-50s %8dK -> %8dK\n" "$f" $((size/1024)) $((new/1024))
  rm "$f"
done

(( before )) && printf "\nTotal: %dK -> %dK (%d%% smaller)\n" \
  $((before/1024)) $((after/1024)) $(( 100 - after*100/before ))
