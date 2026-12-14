# Đài radio

Toàn bộ đài nằm trong **một** file [`index.json`](../index.json) ở gốc repo,
mỗi đài là một mục có `"category": "radio"` và `path` là link luồng phát.
Thư mục này chỉ là bản danh sách để dễ xem — máy đọc `index.json`, không đọc file ở đây.

Tổng cộng: **15 đài**.

## Phân loại

| Nhóm | Số đài |
|---|---|
| [Nhạc](nhac/danh-sach.md) | 9 |
| [Nhạc trữ tình](tru-tinh/danh-sach.md) | 1 |
| [Nhạc 80s – 90s](80s-90s/danh-sach.md) | 1 |
| [Tin tức](tin-tuc/danh-sach.md) | 4 |
| [Thời sự](thoi-su/danh-sach.md) | 2 |
| [Cộng đồng](cong-dong/danh-sach.md) | 5 |
| [Hải ngoại](hai-ngoai/danh-sach.md) | 8 |

Một đài có thể nằm trong nhiều nhóm, nên tổng các nhóm lớn hơn tổng số đài.

## Thêm đài mới

Sửa `index.json`, thêm một mục:

```json
{
  "id": "r16",
  "name": "Tên đài",
  "tags": ["từ khoá", "để", "tìm"],
  "category": "radio",
  "groups": ["nhac"],
  "age": "",
  "path": "https://link-luong-phat.mp3"
}
```

Rồi chạy `python3 radio/tao-danh-sach.py` để cập nhật lại danh sách này,
và đẩy lên GitHub. Không cần nạp lại firmware.
