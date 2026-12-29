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

## Video bản đồ vệ tinh (`mapvideo/`)
Kiểu video thứ hai: flycam trên bản đồ vệ tinh, giọng nam đọc liền mạch, vịnh/tỉnh phát sáng, số chạy.
- Render: `cd mapvideo && ./make.sh stories/map01`.
- Lần đầu tự tải dữ liệu bản đồ vào `mapvideo/cache/`. Cần mạng tới `*.amazonaws.com`, `commons.wikimedia.org`, `raw.githubusercontent.com`, `speech.platform.bing.com`.
- Công thức và cách làm tập mới: `.claude/skills/map-story-video/SKILL.md`.
- Map 1 – `stories/map01`: Nơi đông người Việt nhất nước Nhật. Có ảnh địa điểm, liên hệ anh Giàu suốt video và phần tuyển dụng Hiroshima. Nguồn ảnh: `stories/map01/photos.json`.

## Video đơn hàng (skill "Đơn hàng")
Điền phiếu `mapvideo/stories/dhXX/donhang.json`, máy tự viết lời đọc và dựng video tuyển dụng 30–45 giây: bay từ Việt Nam tới tỉnh ở Nhật, ảnh địa điểm, thông tin đơn, liên hệ anh Giàu.
- Render: `cd mapvideo && ./donhang.sh stories/dh01_hiroshima-linh-kien` (thêm `LOI=1` để chỉ xem lời đọc, `PREVIEW=2,9,20` để chỉ chụp khung hình).
- Hướng dẫn đầy đủ: `.claude/skills/don-hang/SKILL.md`. Đổi số điện thoại, giọng đọc: `mapvideo/donhang/congty.json`.
- Đơn 1 – `stories/dh01_hiroshima-linh-kien`: 10 nữ, 18–28 tuổi, lắp ráp linh kiện điện tử, Hiroshima
