# Chuyện xa xứ – phim ngắn dọc 1080×1920

Hoạt hình vẽ hoàn toàn bằng mã (Canvas 2D), giọng đọc tiếng Việt, nhạc và tiếng động tự tổng hợp.

- Cài: `pip install numpy scipy edge-tts certifi`, cần Node + Playwright Chromium, ffmpeg.
- Dựng: `./make.sh episodes/tin-nhan-da-xoa.json` → `../output/tin-nhan-da-xoa.mp4`
- Xem trước: `PREVIEW=3,12,40 SHEET=../work/xem.jpg ./make.sh episodes/tin-nhan-da-xoa.json`
- Vẽ lại một đoạn (sau khi đã dựng đủ một lần, tổng thời lượng không đổi): `RANGE=77-87 ./make.sh ...`; chỉ đổi tiếng: `RANGE=0-0 ./make.sh ...`

| Tệp | Nội dung |
|---|---|
| `episodes/*.json` | lời đọc (`{chữ hiện\|cách đọc}`, `*nhấn*`), tin nhắn gõ/xóa/gửi, giờ Nhật/Việt, kiểu chuyển cảnh |
| `build.py`, `sound.py` | giọng đọc, mốc thời gian, nhạc, tiếng động |
| `template/lib.js` | ánh sáng, tuyết, nhân vật, điện thoại |
| `template/scenes.js` | 10 cảnh trong khung vuông |
| `template/main.js` | khung ngoài, 9 kiểu chuyển cảnh, phụ đề |

Tiền lương và khoản trừ trong tập là số minh họa; nhân vật hư cấu.
