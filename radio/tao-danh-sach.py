#!/usr/bin/env python3
"""Sinh danh sach dai radio tu index.json ra cac thu muc phan loai.

Chay: python3 radio/tao-danh-sach.py
Moi dai co the nam trong nhieu nhom (truong "groups"), nen mot dai co the
xuat hien o nhieu thu muc - trung nhau la binh thuong.
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RADIO_DIR = os.path.join(ROOT, "radio")
INDEX = os.path.join(ROOT, "index.json")

# (key, thu muc, ten hien thi, mo ta)
GROUPS = [
    ("nhac", "nhac", "Nhạc", "Đài phát nhạc liên tục: nhạc Việt, nhạc trẻ, acoustic, bolero..."),
    ("tru-tinh", "tru-tinh", "Nhạc trữ tình", "Nhạc trữ tình, bolero, tình ca."),
    ("80s-90s", "80s-90s", "Nhạc 80s – 90s", "Nhạc xưa thập niên 80, 90."),
    ("tin-tuc", "tin-tuc", "Tin tức", "Đài tin tức, bản tin lặp vòng."),
    ("thoi-su", "thoi-su", "Thời sự", "Đài thời sự, chính luận."),
    ("cong-dong", "cong-dong", "Cộng đồng", "Đài cộng đồng người Việt, talkshow."),
    ("hai-ngoai", "hai-ngoai", "Hải ngoại", "Đài của người Việt ở nước ngoài."),
]


def load_radios():
    with open(INDEX, encoding="utf-8") as f:
        data = json.load(f)
    return [e for e in data if isinstance(e, dict) and e.get("category") == "radio"]


def main():
    radios = load_radios()
    os.makedirs(RADIO_DIR, exist_ok=True)

    for key, folder, title, desc in GROUPS:
        items = [r for r in radios if key in (r.get("groups") or [])]
        path = os.path.join(RADIO_DIR, folder)
        os.makedirs(path, exist_ok=True)
        lines = [f"# {title}", "", desc, ""]
        if items:
            lines.append(f"Tổng: **{len(items)} đài**")
            lines.append("")
            lines.append("| Mã | Đài | Nghe thử |")
            lines.append("|---|---|---|")
            for r in items:
                lines.append(f"| `{r['id']}` | {r['name']} | <{r['path']}> |")
        else:
            lines.append("_Chưa có đài nào trong nhóm này._")
        lines.append("")
        with open(os.path.join(path, "danh-sach.md"), "w", encoding="utf-8") as f:
            f.write("\n".join(lines))

    # README tong
    lines = [
        "# Đài radio",
        "",
        "Toàn bộ đài nằm trong **một** file [`index.json`](../index.json) ở gốc repo,",
        "mỗi đài là một mục có `\"category\": \"radio\"` và `path` là link luồng phát.",
        "Thư mục này chỉ là bản danh sách để dễ xem — máy đọc `index.json`, không đọc file ở đây.",
        "",
        f"Tổng cộng: **{len(radios)} đài**.",
        "",
        "## Phân loại",
        "",
        "| Nhóm | Số đài |",
        "|---|---|",
    ]
    for key, folder, title, _ in GROUPS:
        n = len([r for r in radios if key in (r.get("groups") or [])])
        lines.append(f"| [{title}]({folder}/danh-sach.md) | {n} |")
    lines += [
        "",
        "Một đài có thể nằm trong nhiều nhóm, nên tổng các nhóm lớn hơn tổng số đài.",
        "",
        "## Thêm đài mới",
        "",
        "Sửa `index.json`, thêm một mục:",
        "",
        "```json",
        '{',
        '  "id": "r16",',
        '  "name": "Tên đài",',
        '  "tags": ["từ khoá", "để", "tìm"],',
        '  "category": "radio",',
        '  "groups": ["nhac"],',
        '  "age": "",',
        '  "path": "https://link-luong-phat.mp3"',
        "}",
        "```",
        "",
        "Rồi chạy `python3 radio/tao-danh-sach.py` để cập nhật lại danh sách này,",
        "và đẩy lên GitHub. Không cần nạp lại firmware.",
        "",
    ]
    with open(os.path.join(RADIO_DIR, "README.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    print(f"radio: {len(radios)} dai, {len(GROUPS)} nhom")


if __name__ == "__main__":
    main()
