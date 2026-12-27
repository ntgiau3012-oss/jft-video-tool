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

## Phong cách "vui" (`"style":"vui"`)
Tập `hoi-that-dap-that`: tông sáng, cắt cảnh theo nhịp 126 BPM, kiểu hỏi nhanh đáp thật.
- `template/vui.js`: nhân vật nhãn dán, cảnh, khung ngoài, 5 kiểu chuyển cảnh; `template/places.js`: 13 bối cảnh Nhật; `sound_vui.py`: nhạc và tiếng động.
- `template/shots.js`: cảnh mẫu dùng chung, tập mới chỉ cần khai báo `shots` (mẫu `episodes/mau-truoc-khi-bay.json`, cú pháp ở `.claude/skills/xkld-nhat/references/kich-ban.md`).
- Đóng gói skill: `./pack_skill.sh` → `../output/xkld-nhat.skill`.
- Logo và liên hệ: `"logo"` và `"contact"` trong tệp tập phim; logo hiện góc trên suốt phim, cảnh `contact` là lời mời đăng ký.
- Vùng an toàn TikTok: nội dung nằm trong x 60-940, y 150-1540; kiểm tra bằng `python3 check_tiktok.py PHIM.mp4 RA.jpg 1,20,70`.
- Dùng ảnh thật: đặt `street.jpg`, `train.jpg`, `room.jpg`, `factory.jpg`, `market.jpg`... vào `assets/hoi-that-dap-that/`, kèm `credits.json` dạng `{"street":"tên tác giả"}`. Ảnh thật tự thay hình vẽ cùng tên.

Trong tập `tin-nhan-da-xoa`, tiền lương và khoản trừ là số minh họa; nhân vật hư cấu.
