#!/usr/bin/env bash
# them-bai.sh - tai nhac tu YouTube (hoac lay file co san) -> dua vao kho -> day len GitHub
#
#   ./them-bai.sh "https://youtube.com/watch?v=..." "Tên Bài Hát"
#   ./them-bai.sh "https://youtu.be/..." "Tên Bài Hát" story
#   ./them-bai.sh ~/Downloads/bai.mp3 "Tên Bài Hát"
#
# Tu dong: tai -> chuyen mp3 -> nen cho nho hon 3,8 MB -> dat ten dep -> push GitHub
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT"

SRC="${1:-}"
NAME="${2:-}"
CATEGORY="${3:-song}"

if [ -z "$SRC" ]; then
  echo "Cach dung:"
  echo "  ./them-bai.sh <link-youtube-hoac-file.mp3> \"Tên Bài Hát\" [song|story]"
  exit 1
fi

if [ "$CATEGORY" != "song" ] && [ "$CATEGORY" != "story" ]; then
  echo "Loai phai la 'song' hoac 'story'"
  exit 1
fi

TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

# --- 1. Lay file nguon ---
if [ -f "$SRC" ]; then
  echo ">> Dung file co san: $SRC"
  cp -f "$SRC" "$TMP/in.mp3"
  if [ -z "$NAME" ]; then NAME="$(basename "${SRC%.*}")"; fi
else
  echo ">> Dang tai tu Internet..."
  yt-dlp -x --audio-format mp3 --audio-quality 0 \
         -o "$TMP/in.%(ext)s" "$SRC"
  if [ -z "$NAME" ]; then
    NAME="$(yt-dlp --get-filename -o '%(title)s' "$SRC" 2>/dev/null | head -1 || true)"
  fi
fi

if [ ! -f "$TMP/in.mp3" ]; then
  echo "Loi: khong tai duoc nhac."
  exit 1
fi

# --- 2. Do dai + chon bitrate de file < 3,8 MB ---
DUR="$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$TMP/in.mp3" | cut -d. -f1)"
DUR="${DUR:-0}"
TARGET=$((3800 * 1024))   # 3,8 MB
if [ "$DUR" -gt 0 ]; then
  BR=$(( TARGET * 8 / DUR / 1000 ))
else
  BR=128
fi
[ "$BR" -gt 128 ] && BR=128
[ "$BR" -lt 48 ]  && BR=48
echo ">> Dai ${DUR}s -> nen mono ${BR} kbps"

# --- 3. Chuyen mp3 mono ---
ffmpeg -y -v error -i "$TMP/in.mp3" -ac 1 -b:a "${BR}k" "$TMP/out.mp3"

SIZE="$(stat -c%s "$TMP/out.mp3")"
echo ">> Kich thuoc: $(( SIZE / 1024 )) KB"

# --- 4. Dat ten file + copy vao kho ---
DIR="songs"; [ "$CATEGORY" = "story" ] && DIR="stories"
mkdir -p songs stories

if [ -z "$NAME" ]; then
  echo "Loi: chua co ten bai. Them ten vao lenh:"
  echo "  ./them-bai.sh \"$SRC\" \"Tên Bài Hát\""
  exit 1
fi

SLUG="$(python3 - "$NAME" <<'PY'
import sys, unicodedata, re
s = sys.argv[1]
s = s.replace('đ','d').replace('Đ','D')
s = unicodedata.normalize('NFD', s)
s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
s = s.lower()
s = re.sub(r'[^a-z0-9]+','-',s).strip('-')
print(s or 'track')
PY
)"
DEST="$DIR/$SLUG.mp3"
cp -f "$TMP/out.mp3" "$DEST"
echo ">> Da luu: $DEST"

# --- 5. Cap nhat index.json (giu ten tieng Viet co dau) ---
python3 - "$ROOT" "$DEST" "$NAME" "$CATEGORY" <<'PY'
import json, os, re, sys
root, rel, name, category = sys.argv[1:5]
p = os.path.join(root, "index.json")
try:
    with open(p, encoding="utf-8") as f: data = json.load(f)
except Exception:
    data = []

entry = next((e for e in data if e.get("path") == rel), None)
tags = [w for w in re.split(r"[^0-9A-Za-zÀ-ỹ]+", name) if len(w) > 2][:3]
if entry is None:
    n = sum(1 for e in data if e.get("category") == category) + 1
    prefix = "s" if category == "song" else "t"
    entry = {"id": f"{prefix}{n:02d}", "name": name, "tags": tags,
             "category": category, "age": "3-6" if category == "story" else "",
             "path": rel}
    data.append(entry)
else:
    entry["name"] = name
    entry["tags"] = tags
    entry["category"] = category

with open(p, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)
    f.write("\n")
print(f'>> index.json: {len(data)} muc')
PY

# --- 6. Day len GitHub ---
if [ -d .git ]; then
  git add -A
  if git diff --cached --quiet; then
    echo ">> Khong co thay doi."
  else
    git -c user.name="$(gh api user -q .login 2>/dev/null || echo kira)" \
        -c user.email="$(gh api user -q '.login + "@users.noreply.github.com"' 2>/dev/null || echo kira@example.com)" \
        commit -q -m "Them: $NAME"
    git push -q
    echo ">> Da day len GitHub."
    echo ""
    echo "XONG. Rut dien cam lai thiet bi de may doc danh sach moi."
  fi
fi
