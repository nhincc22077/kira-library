# Kho nhạc & truyện cho Kira (XiaoZhi)

Thiết bị **không chứa** nhạc — nó tải `index.json` rồi tải từng bài `.mp3` khi được yêu cầu.

Cấu trúc:

```
index.json      danh sách bài (máy đọc file này)
songs/          file .mp3 của bài hát
stories/        file .mp3 của truyện/truyện cổ tích
```

## Thêm nhạc bằng 1 lệnh

Trên máy tính (đã cài `gh`, đã đăng nhập):

```bash
cd ~/kira-library

# thêm 1 bài hát
./cap-nhat-kho.sh ~/Downloads/bai-hat.mp3

# thêm 1 truyện
./cap-nhat-kho.sh ~/Downloads/truyen.mp3 story

# chỉ quét lại thư mục (khi bạn tự copy file vào songs/ hoặc stories/)
./cap-nhat-kho.sh
```

Script sẽ: đổi tên file thành không dấu (an toàn cho URL), chép vào đúng thư mục,
cập nhật `index.json`, rồi `git commit` + `git push`.

## Cấu trúc 1 mục trong index.json

```json
{
  "id": "s01",
  "name": "Tên bài",
  "tags": ["Sơn Tùng", "nhạc"],
  "category": "song",
  "age": "3-6",
  "path": "songs/ten-bai.mp3"
}
```

- `category`: `song` (bài hát) hoặc `story` (truyện). Máy dùng đúng trường này để
  biết `self.music.play` được phép phát bài nào.
- `tags` và `age`: giúp máy tìm đúng khi bạn nói tên gần đúng / theo độ tuổi.

## Giới hạn cần biết

- **Mỗi bài ≤ 4 MB** (nhạc 128 kbps dài ~4 phút là vừa). Bài dài hơn thì phải
  giảm bitrate hoặc tăng giới hạn trong firmware.
- Định dạng: **MP3** (mono/stereo, 16–48 kHz đều được; máy tự đổi về 16 kHz).
- File phải tải được ẩn danh → repo **public**.
- Tên file nên **không dấu, không khoảng trắng** (script đã tự lo).

## Đổi kho khác

Địa chỉ kho được lưu trong bộ nhớ thiết bị (`base_url`). Đổi sang repo khác thì
phải trỏ lại: sửa `base_url` mặc định trong firmware rồi nạp, hoặc gọi tool
`self.story.set_base_url` từ tài khoản quản lý thiết bị.
