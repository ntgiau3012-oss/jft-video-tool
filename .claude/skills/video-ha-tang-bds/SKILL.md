---
name: video-ha-tang-bds
description: Làm video dọc 1080×1920 giới thiệu hạ tầng/bất động sản (metro, cao tốc, vành đai, khu công nghiệp) bằng bản đồ vệ tinh, cảnh 3D, giọng đọc tiếng Việt, phụ đề karaoke và trích dẫn báo/quy hoạch. Dùng khi người dùng muốn làm hoặc sửa video về một tuyến đường, dự án, khu vực.
---
# Video hạ tầng – bất động sản

Mã nguồn ở `bds/`. Một tập = `bds/episodes/<tên>.json` (kịch bản) + `<tên>.geo.json` (vùng bản đồ). Mẫu chuẩn: `metro-2s`.

## Phong cách
- Nền vệ tinh tối, trời navy `#0b172b`; xanh tuyến `#3b7dff`; vàng nhấn `#ffb31a`; đỏ khoanh/ghim `#e5263b`.
- Tiêu đề: League Gothic in hoa; chữ viết tay: Great Vibes; phụ đề và ghi chú: Montserrat. Cả ba có đủ dấu tiếng Việt.
- Giọng `vi-VN-NamMinhNeural` +16% (nữ: `vi-VN-HoaiMyNeural`); nhạc tự tạo 104 BPM, tự nhỏ khi có giọng; −14 LUFS.
- 65–85 giây, 10–13 cảnh. Hook 3D → tư liệu → toàn tuyến → bay dọc tuyến → số liệu → trạng thái pháp lý → câu hỏi bình luận.

## Quy trình
1. **Tìm số liệu**: mỗi con số cần một nguồn đọc trực tiếp được. Ghi rõ "đề xuất / tham vấn / đã phê duyệt / đã khởi công". Nguồn vênh nhau thì ưu tiên hồ sơ chính thức và báo cho người dùng.
2. **Tư liệu**: tải ảnh gốc, sơ đồ, chụp bài báo vào `bds/assets/<slug>/`. Luôn hiện nguồn trên hình (`src`), không xóa logo báo. Không dựng ảnh giả làm tài liệu thật.
3. **Bản đồ**: viết `.geo.json`, rồi
   `python3 tools/fetch_geo.py episodes/x.geo.json GEO data/<slug>` → `python3 tools/prep_geo.py GEO data/<slug> episodes/x.json episodes/x.geo.json`.
   Đối chiếu chiều dài tuyến in ra với số báo nêu. Đặt `stations[].km` theo giao lộ có thật. Chạy lại `prep_geo.py` khi đổi `props`.
4. **Xem trước**: `PREVIEW=3,12,25 ./make.sh episodes/x.json` → `work/<slug>/preview_*.jpg`. Kiểm tra chữ đè nhau ở mọi cảnh.
5. **Render**: `./make.sh episodes/x.json` → `output/<slug>.mp4`. Đổi hình thì xóa `work/<slug>/frames` trước. `JOBS=4` để chạy song song.

## Kịch bản (JSON)
- `vo`: lời đọc; `{chữ hiện|cách đọc}` khi số/ký hiệu cần đọc khác, ví dụ `{2S|hai ét}`.
- Mốc `at`/`out`: số giây trong cảnh, `"s1"` (đầu câu 1), `"s1e"` (cuối câu 1), `"s1+0.4"`, `"end-1"`.
- `cam`: `ride` (km, back, side, up, ahead, ts, ty) bay dọc tuyến; `map` (c hoặc km, h, tilt, az) nhìn bản đồ. Khung hình rộng ≈ 0,48×h, cao ≈ 0,85×h.
- `els[].t`: `title` `count` `label` `pin` `line` `area` `wall` `dots` `ring` `mini` `north` `dim` `doc` (ảnh + `hl` tô vàng + `bx` khoanh đỏ + `pan`) `src` `stat` `clip` (ảnh/video toàn khung: tách khung jpg vào thư mục, đặt `dir`, `n`).
- `props`: `depot`, `kcn` (km, off: + bên phải / − bên trái hướng đi, w, d). `train`: {from,to} km.

## Liên hệ
- Tên Facebook đặt trong `bds/contact.json`: `{"facebook":"Tên hiển thị","url":"link trang","phone":"số"}` (không đưa lên git). Có tệp này thì mọi video tự hiện tên góc trên bên trái.
- Thẻ cuối video: phần tử `{"t":"contact"}`; có `url` thì tự tạo mã QR, có `phone` thì hiện số. Giữ thẻ ít nhất 5 giây và thử giải mã QR từ khung hình trước khi giao; trong lời đọc, `@FB` được thay bằng tên. Không có tệp thì cả hai tự ẩn.

## Ảnh bìa
- Khai báo `cover` trong tệp tập phim (`t`, `tag`, `lines`, `chips`, `q`), chạy make.sh rồi `cd bds && node cover.js ../work/<slug> ../output/bia.jpg [t]`. Ra bản 9:16 và bản 4:5 cắt giữa.
- Thử vài mốc `t`, chọn khung có tàu to, không bị chữ đè. Chỉ dùng cảnh 3D, không dùng ảnh báo.

## Lưu ý
- Cần mạng tới `speech.platform.bing.com`, `*.amazonaws.com` và các trang báo muốn trích.
- Cảnh 3D là mô phỏng: giữ dòng ghi chú "minh họa" ở chân hình.
- Ảnh báo có bản quyền: nhắc người dùng xin phép hoặc thay ảnh tự chụp trước khi chạy quảng cáo.
