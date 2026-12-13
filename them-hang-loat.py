#!/usr/bin/env python3
"""them-hang-loat.py - them ca mot thu muc nhac vao kho + day len GitHub

Cach dung:
    ./them-hang-loat.py ~/Downloads
    ./them-hang-loat.py ~/Downloads bang-ten.txt

bang-ten.txt (khong bat buoc) - moi dong: ten-file.mp3|Ten Bai|tag1,tag2
Neu khong co bang ten, script tu dat ten tu ten file (bo "Official MV", ...).
"""

import json
import os
import re
import subprocess
import sys
import unicodedata

ROOT = os.path.dirname(os.path.abspath(__file__))
TARGET_BYTES = 3700 * 1024          # ~3,7 MB / bai
MIN_BR, MAX_BR = 48, 128            # kbps

JUNK = [
    r"official\s*music\s*video", r"official\s*m-?v", r"official\s*video",
    r"music\s*video", r"official\s*audio", r"lyrics?", r"việt\s*sub",
    r"viet\s*sub", r"full\s*tiếng\s*nga", r"chuẩn\s*hot\s*tiktok",
    r"hot\s*trend\s*tiktok", r"\bhd\b", r"\b4k\b", r"create\s*@\S+",
]


def strip_accents(s: str) -> str:
    s = s.replace("đ", "d").replace("Đ", "D")
    s = unicodedata.normalize("NFD", s)
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return s.lower()


def slugify(s: str) -> str:
    s = strip_accents(s)
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s or "track"


def clean_name(stem: str) -> str:
    s = stem
    s = re.sub(r"[\(\[][^\)\]]*[\)\]]", " ", s)      # bo (…), […]
    for pat in JUNK:
        s = re.sub(pat, " ", s, flags=re.IGNORECASE)
    s = re.sub(r"[_|]+", " ", s)
    s = re.sub(r"\s*-\s*$", "", s)
    s = re.sub(r"^\s*-\s*", "", s)
    s = re.sub(r"\s{2,}", " ", s).strip(" -_|")
    return s or stem


def duration(path: str) -> int:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", path],
        capture_output=True, text=True).stdout.strip()
    try:
        return int(float(out))
    except ValueError:
        return 0


def encode(src: str, dest: str, dur: int) -> int:
    br = MAX_BR if dur <= 0 else int(TARGET_BYTES * 8 / dur / 1000)
    br = max(MIN_BR, min(MAX_BR, br))
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", src, "-ac", "1",
         "-b:a", f"{br}k", dest],
        check=True)
    return br


def read_map(path):
    mapping = {}
    if not path or not os.path.isfile(path):
        return mapping
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts = line.split("|")
            if len(parts) < 2:
                continue
            fn, name = parts[0].strip(), parts[1].strip()
            tags = [t.strip() for t in parts[2].split(",")] if len(parts) > 2 else []
            mapping[fn] = (name, [t for t in tags if t])
    return mapping


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    folder = os.path.expanduser(sys.argv[1])
    mapping = read_map(sys.argv[2] if len(sys.argv) > 2 else None)

    files = sorted((f for f in os.listdir(folder) if f.lower().endswith(".mp3")),
                   key=lambda f: os.path.getmtime(os.path.join(folder, f)))
    if not files:
        print("Khong co file .mp3 nao trong:", folder)
        sys.exit(1)

    songs_dir = os.path.join(ROOT, "songs")
    os.makedirs(songs_dir, exist_ok=True)

    index_path = os.path.join(ROOT, "index.json")
    try:
        with open(index_path, encoding="utf-8") as f:
            data = json.load(f)
    except Exception:
        data = []

    by_path = {e.get("path"): e for e in data if isinstance(e, dict)}
    used_slugs = {e.get("path", "").split("/")[-1][:-4] for e in data}

    added = []
    for fn in files:
        src = os.path.join(folder, fn)
        if fn in mapping:
            name, tags = mapping[fn]
        else:
            name = clean_name(os.path.splitext(fn)[0])
            tags = [w for w in re.split(r"[^0-9A-Za-zÀ-ỹ]+", name) if len(w) > 2][:3]

        slug = slugify(name)
        base, n = slug, 1
        while slug in used_slugs and not os.path.exists(os.path.join(songs_dir, slug + ".mp3")):
            n += 1
            slug = f"{base}-{n}"
        used_slugs.add(slug)
        rel = f"songs/{slug}.mp3"
        dest = os.path.join(ROOT, rel)

        dur = duration(src)
        br = encode(src, dest, dur)
        size = os.path.getsize(dest)
        print(f"  {name}  ({dur}s, {br}kbps, {size//1024}KB)")

        entry = by_path.get(rel)
        if entry is None:
            entry = {"id": "", "name": name, "tags": tags,
                     "category": "song", "age": "", "path": rel}
            data.append(entry)
        else:
            entry["name"] = name
            entry["tags"] = tags
        added.append(name)

    # danh so id cho muc moi - tranh trung voi id da co
    def max_id_num(category, prefixes):
        best = 0
        for e in data:
            if e.get("category", "song") != category:
                continue
            eid = str(e.get("id", ""))
            for p in prefixes:
                if eid.startswith(p) and eid[len(p):].isdigit():
                    best = max(best, int(eid[len(p):]))
                elif p == "" and eid.isdigit():
                    best = max(best, int(eid))
        return best

    next_num = {"song": max_id_num("song", ["s"]), "story": max_id_num("story", ["", "t"])}
    prefix = {"song": "s", "story": "t"}
    for e in data:
        cat = e.get("category", "song")
        if cat not in next_num:
            cat = "song"
        if not e.get("id"):
            next_num[cat] += 1
            e["id"] = f"{prefix[cat]}{next_num[cat]:02d}"

    with open(index_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(f"\nindex.json: {len(data)} muc ({len(added)} bai moi)")

    if os.path.isdir(os.path.join(ROOT, ".git")):
        subprocess.run(["git", "add", "-A"], cwd=ROOT, check=True)
        if subprocess.run(["git", "diff", "--cached", "--quiet"], cwd=ROOT).returncode != 0:
            subprocess.run(
                ["git", "-c", "user.name=kira",
                 "-c", "user.email=kira@users.noreply.github.com",
                 "commit", "-q", "-m", f"Them {len(added)} bai hat"], cwd=ROOT, check=True)
            subprocess.run(["git", "push", "-q"], cwd=ROOT, check=True)
            print("Da day len GitHub.")
        else:
            print("Khong co thay doi nao.")


if __name__ == "__main__":
    main()
