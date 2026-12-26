# Công cụ làm video TikTok học tiếng Nhật (series "Nói đúng ở chỗ làm" – Vinamex HR)

Video dọc 1080×1920, 30fps: hook mở đầu → 5 tình huống "Hay nói ✕ / Nên nói ✓" → màn kêu gọi comment & follow.
Giọng đọc tiếng Việt + tiếng Nhật (Google TTS), nhạc nền & hiệu ứng âm thanh tự tạo, logo + www.vinamexhr.vn suốt video.

## Cần có
python3 + numpy, ffmpeg, curl, node + playwright (chromium). Mạng phải tới được
`translate.googleapis.com` (giọng đọc) và `fonts.googleapis.com` / `fonts.gstatic.com` (font).

## Làm 1 tập mới
1. Chép `episodes/ep01.json` thành `episodes/epXX.json`, sửa `episode`, `slug` và nội dung.
2. Xem trước vài khung hình (không render cả video):
   `PREVIEW=2,9,20 ./make.sh episodes/epXX.json` → ảnh ở `work/<slug>/preview_*.png`
3. Render: `./make.sh episodes/epXX.json` → `output/<slug>.mp4` (~2 phút).

## Các trường trong file tập
- `hook.line1/line2/line3` (HTML: `<span>` = chữ đỏ, `<i>` = nền vàng), `hook.stamp` (con dấu đỏ), `hook.emoji`,
  `hook.vo1` (đọc trước con dấu), `hook.vo2` (đọc sau con dấu).
- `items[]`: `sit` (tình huống, `<em>` = chữ đỏ), `w`/`wr` câu sai + romaji, `r`/`rr` câu đúng + romaji,
  `tip` (ô mẹo, HTML), `vo_sit` / `vo_tip` (lời giọng Việt). Câu `w` và `r` được giọng Nhật đọc tự động.
- `cta.title/sub/button/footer` (chữ màn cuối), `cta.vo1/vo2` (lời đọc màn cuối).

## Danh sách tập
- Tập 1 – `ep01.json`: 5 câu nói sai ở chỗ làm
- Tập 2 – `ep02.json`: 5 câu xin phép & nhờ vả
- Tập 3 – `ep03.json`: 5 câu nói sai khi nghe điện thoại
- Tập 4 – `ep04.json`: 5 câu xin lỗi dễ nói sai
- Tập 5 – `ep05.json`: 5 câu chào hỏi đầu giờ & tan ca
- Tập 6 – `ep06.json`: 5 câu nói sai khi nhận việc từ sếp
- Tập 7 – `ep07.json`: 5 câu mời & từ chối đồng nghiệp
- Tập 8 – `ep08.json`: 5 câu báo cáo tiến độ với sếp
- Tập 9 (đã hé lộ ở cuối Tập 8): 5 câu khi ốm, mệt ở chỗ làm

## Mẹo
- Chữ con dấu (`hook.stamp`) tự thu nhỏ theo độ dài; vẫn nên giữ ngắn (≤ 10 ký tự) cho mạnh.
- Lời đọc tiếng Việt (`vo_*`) nên tránh chữ Nhật/romaji; nếu cần, viết theo cách đọc tiếng Việt (vd "san" → "xan").
- Mọi mốc hoạt hình tự khớp theo độ dài giọng đọc (file `work/<slug>/timeline.js`).
- Đổi logo: thay `template/logo.png` (PNG nền trong suốt). Đổi màu/bố cục: sửa CSS trong `template/index.html`.

## Video truyền động lực (`motivation/`)
Khung vuông ở giữa (ảnh 2.5D có mây/nước/mưa/pháo hoa chuyển động), phụ đề chạy theo từng chữ kèm nét bút dạ,
thanh 12 tháng, logo góc phải trên. Giọng đọc `vi-VN-NamMinhNeural`, nhạc nền tự sáng tác.
- Chạy: `./motivation/make.sh` (xem trước: `PREVIEW=1,5,20 ./motivation/make.sh`). Cần mạng tới `speech.platform.bing.com`.
- `script.json`: `t` lời đọc, `s` tên cảnh trong `assets/img`, `hl` từ khóa tô bút dạ, `rate` tốc độ, `gap` nghỉ sau câu (giây).
- Mỗi cảnh gồm `ten.jpg` (1200×1200) và `ten_d.jpg` (bản đồ chiều sâu, sáng = gần). Chuyển động từng cảnh chỉnh ở `CAM`, `FLOW`, `RIP`, `MASKS` trong `render.py`.
- Mốc nhạc (`music.py`) và câu quote cuối (`render.py`) đang gắn với thứ tự câu của kịch bản này; đổi kịch bản thì chỉnh lại.
