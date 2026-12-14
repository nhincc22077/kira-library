#!/usr/bin/env bash
# cap-nhat-kho.sh - them nhac/truyen vao kho va cap nhat index.json
#
#   ./cap-nhat-kho.sh                       # quet lai songs/ + stories/, cap nhat index.json
#   ./cap-nhat-kho.sh file.mp3              # them 1 bai hat
#   ./cap-nhat-kho.sh file.mp3 story        # them 1 truyen
#
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT"
mkdir -p songs stories

slugify() {
  python3 - "$1" <<'PY'
import sys, unicodedata, re
s = sys.argv[1]
s = s.replace('đ', 'd').replace('Đ', 'D')
s = unicodedata.normalize('NFD', s)
s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
s = s.lower()
s = re.sub(r'[^a-z0-9]+', '-', s).strip('-')
print(s or 'track')
PY
}

add_file() {
  local src="$1" category="${2:-song}"
  [ -f "$src" ] || { echo "Khong thay file: $src"; exit 1; }
  local base ext slug dest
  base="$(basename "$src")"
  ext="${base##*.}"; ext="$(echo "$ext" | tr 'A-Z' 'a-z')"
  if [ "$ext" != "mp3" ]; then
    echo "Chi nhan file .mp3 (file cua ban: .$ext)"
    exit 1
  fi
  slug="$(slugify "${base%.*}")"
  if [ "$category" = "story" ]; then dest="stories/$slug.mp3"; else dest="songs/$slug.mp3"; fi
  cp -f "$src" "$dest"
  echo "Da them: $dest"
}

if [ $# -ge 1 ]; then
  add_file "$1" "${2:-song}"
fi

python3 - "$ROOT" <<'PY'
import json, os, re, sys, unicodedata

root = sys.argv[1]
index_path = os.path.join(root, "index.json")

try:
    with open(index_path, encoding="utf-8") as f:
        old = json.load(f)
except Exception:
    old = []

by_path = {e.get("path"): e for e in old if isinstance(e, dict)}

def title_of(slug):
    return " ".join(w.capitalize() for w in re.split(r"[-_]+", slug) if w)

def tags_of(name):
    words = [w for w in re.split(r"[^0-9A-Za-zÀ-ỹ]+", name) if len(w) > 2]
    return words[:3]

# Giu nguyen cac dai radio (khong nam trong songs/ hay stories/, nen neu
# khong chep lai thi moi lan cap nhat kho se xoa mat dai)
entries = [e for e in old
           if isinstance(e, dict) and e.get("category") == "radio"]
counters = {"song": 0, "story": 0}
prefix = {"song": "s", "story": "t"}

# Bat dau dem tu id lon nhat da co, tranh trung id giua bai cu va bai moi
for e in old:
    cat = e.get("category", "song")
    eid = str(e.get("id", ""))
    if cat not in counters:
        continue
    for p in (prefix[cat], ""):
        if p and eid.startswith(p) and eid[len(p):].isdigit():
            counters[cat] = max(counters[cat], int(eid[len(p):]))
        elif not p and eid.isdigit():
            counters[cat] = max(counters[cat], int(eid))

for folder, category in (("songs", "song"), ("stories", "story")):
    d = os.path.join(root, folder)
    files = sorted(f for f in os.listdir(d) if f.lower().endswith(".mp3"))
    for fn in files:
        rel = f"{folder}/{fn}"
        slug = fn[:-4]
        e = by_path.get(rel)
        if e is None:
            name = title_of(slug)
            e = {
                "id": "",
                "name": name,
                "tags": tags_of(name),
                "category": category,
                "age": "3-6" if category == "story" else "",
                "path": rel,
            }
        counters[category] += 1
        if not e.get("id"):
            e["id"] = f"{prefix[category]}{counters[category]:02d}"
        e["category"] = category
        entries.append(e)

with open(index_path, "w", encoding="utf-8") as f:
    json.dump(entries, f, ensure_ascii=False, indent=2)
    f.write("\n")

songs = sum(1 for e in entries if e["category"] == "song")
stories = sum(1 for e in entries if e["category"] == "story")
radios = sum(1 for e in entries if e.get("category") == "radio")
print(f"index.json: {len(entries)} muc ({songs} bai hat, {stories} truyen, {radios} dai)")
PY

# Cap nhat lai cac file danh sach dai radio (radio/*/danh-sach.md)
python3 radio/tao-danh-sach.py

if [ -d .git ]; then
  git add -A
  if git diff --cached --quiet; then
    echo "Khong co thay doi nao."
  else
    msg="Cap nhat kho: $(date '+%Y-%m-%d %H:%M')"
    git -c user.name="${GIT_AUTHOR_NAME:-$(gh api user -q .login 2>/dev/null || echo kira)}" \
        -c user.email="${GIT_AUTHOR_EMAIL:-$(gh api user -q '.login + "@users.noreply.github.com"' 2>/dev/null || echo kira@example.com)}" \
        commit -q -m "$msg"
    git push -q
    echo "Da day len GitHub."
  fi
fi
