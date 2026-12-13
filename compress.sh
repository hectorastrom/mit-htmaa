#!/usr/bin/env bash

# Enable nullglob to safely match file globs without throwing errors if empty
shopt -s nullglob

# Run before a commit to compress the images!
QUALITY=98

# Glob patterns to skip, one per line (# comments allowed)
ignore=()
if [[ -f compress-ignore.txt ]]; then
  while IFS= read -r line; do
    # Remove comments and trim whitespace
    line="${line%%#*}"
    line="${line##[[:space:]]}"
    line="${line%%[[:space:]]}"
    [[ -n "$line" ]] && ignore+=("$line")
  done < compress-ignore.txt
fi

# New/edited files under assets/: staged + modified + untracked
mapfile -t raw_changed < <(
  git -c core.quotepath=off diff --cached --name-only --diff-filter=AMR -- assets
  git -c core.quotepath=off ls-files -mo --exclude-standard -- assets
)

# Uniqify the array using a Bash associative array
declare -A unique_changed
for item in "${raw_changed[@]}"; do
  unique_changed["$item"]=1
done
changed=("${!unique_changed[@]}")

# Setup a quick tracking map for changed outputs
declare -A changed_map
for item in "${changed[@]}"; do
  changed_map["$item"]=1
done

before=0 after=0
for f in "${changed[@]}"; do
  # Check if the file matches target image extensions (case-insensitive)
  if [[ ! "${f,,}" =~ \.(png|jpg|jpeg|heic|tif|tiff|gif)$ ]]; then
    continue
  fi
  [[ -f "$f" ]] || continue

  skip=0
  for pat in "${ignore[@]}"; do 
    if [[ "$f" == $pat ]]; then skip=1; break; fi
  done
  (( skip )) && { echo "skip $f"; continue; }

  # Strip extension (${f%.*}) and append .webp
  out="${f%.*}.webp"
  
  # Windows/Git Bash uses GNU stat (-c%s gets size in bytes)
  size=$(stat -c%s "$f")
  # GIFs are flat-color/palette animations: lossy WebP bloats them, so go lossless
  extra=()
  [[ "${f,,}" == *.gif ]] && extra=(-define webp:lossless=true)
  magick "$f" "${extra[@]}" -quality $QUALITY "$out" || continue
  new=$(stat -c%s "$out")
  
  (( before += size, after += new ))
  printf "%-50s %8dK -> %8dK\n" "$f" $((size/1024)) $((new/1024))
  rm "$f"
  
  # Track the generated webp as changed
  changed_map["$out"]=1
done

(( before )) && printf "\nTotal: %dK -> %dK (%d%% smaller)\n" \
  $((before/1024)) $((after/1024)) $(( 100 - after*100/before ))

# Record every post image's size, plus the average color of its left, right,
# top and bottom edges (hex) to paint the "fit" bars.
# Entries look like "week-1/photo": [w, h, "left", "right", "top", "bottom"].
edge_color() {  # file gravity crop-geometry -> rrggbb of that 2% edge strip
  magick "${1}[0]" -auto-orient -background '#2b2b2b' -alpha remove -alpha off -depth 8 \
    -gravity "$2" -crop "$3+0+0" +repage -scale 1x1! -format '%[hex:p{0,0}]' info:
}

declare -A known
size_regex='"([^"]+)": \[(.+)\]'

if [[ -f assets/img/sizes.json ]]; then
  while IFS= read -r line; do
    if [[ "$line" =~ $size_regex ]]; then
      known["${BASH_REMATCH[1]}"]="${BASH_REMATCH[2]}"
    fi
  done < assets/img/sizes.json
fi

sizes=() measured=0
shopt -s globstar; for f in assets/img/**/*.webp; do
  [[ $f == assets/img/frames/* ]] && continue
  
  # Mimic nested zsh manipulation
  key="${f#assets/img/}"
  key="${key%.*}"

  if [[ "${known[$key]}" != *\"* || -n "${changed_map[$f]}" ]]; then
    # Use read to split the width and height safely from magick
    read -r w h < <(magick "${f}[0]" -auto-orient -format '%w %h' info:)
    known["$key"]="$w, $h, \"$(edge_color "$f" West 2%x100%)\", \"$(edge_color "$f" East 2%x100%)\", \"$(edge_color "$f" North 100%x2%)\", \"$(edge_color "$f" South 100%x2%)\""
    (( measured++ ))
  fi
  sizes+=("  \"$key\": [${known[$key]}]")
done

# Output valid JSON format manually since Bash lacks a built-in array joiner
printf "{\n" > assets/img/sizes.json
for i in "${!sizes[@]}"; do
  if (( i == ${#sizes[@]} - 1 )); then
    printf "%s\n" "${sizes[$i]}" >> assets/img/sizes.json
  else
    printf "%s,\n" "${sizes[$i]}" >> assets/img/sizes.json
  fi
done
printf "}\n" >> assets/img/sizes.json

echo "Wrote assets/img/sizes.json (${#sizes} images, $measured measured)"
