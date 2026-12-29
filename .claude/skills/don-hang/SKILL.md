---
name: don-hang
description: Skill "Đơn hàng" – dựng video TikTok dọc cho Vinamex HR về tuyển dụng việc làm ở Nhật và các chủ đề Nhật Bản. Dùng khi người dùng gửi thông tin một đơn hàng (số người, độ tuổi, công việc, tỉnh ở Nhật, lương), nói "làm video đơn hàng", "đơn này tuyển…", "video tuyển dụng đi Nhật", hoặc muốn video giới thiệu một vùng, việc làm, cuộc sống ở Nhật có kèm liên hệ anh Giàu.
---
# Đơn hàng: video tuyển dụng việc làm Nhật Bản

Trả lời bằng tiếng Việt, xưng "em", gọi "anh Giàu".

## Chọn kiểu video
| Yêu cầu | Làm theo |
|---|---|
| Tuyển người cho một đơn hàng cụ thể | Mẫu đơn hàng dưới đây (30–45 giây) |
| Kể chuyện, so sánh vùng, lương, người Việt ở Nhật | Skill `map-story-video`, cuối video vẫn gắn liên hệ và đơn đang tuyển nếu có |
| Dạy tiếng Nhật, câu nói ở chỗ làm | Mẫu `episodes/` trong README |

Các quy tắc cố định dưới đây áp dụng cho cả ba kiểu.

## Quy tắc cố định của anh Giàu
1. **Tới địa điểm nào, trích dẫn gì cũng phải có ảnh đi kèm.**
2. **Đọc đủ "Công ty Vinamex HR"**, không đọc "Vina". Trong lời đọc viết `Công ty Vi na méc Hát rờ`, câu đó đọc chậm (`rate: -2%`).
3. **Liên hệ hiện suốt video và ở cảnh cuối**: Anh Giàu 0935 100 583. Thông tin công ty nằm ở `mapvideo/donhang/congty.json`; đổi số thì sửa một chỗ này (mẫu bản đồ `map01` ghi riêng trong `index.html` và `scene.js`).
4. **Chỉ ghi điều anh Giàu đã cho.** Không tự thêm lương, phí, quyền lợi, hạn nộp, tên xí nghiệp. Lương tối thiểu của tỉnh không phải lương của đơn, đừng để người xem nhầm.
5. Ảnh AI phải có chữ "Ảnh minh hoạ" (mẫu tự gắn). Không dùng ảnh AI giả làm địa danh thật hoặc xí nghiệp thật.

6. **Không để TikTok cắt hoặc che chữ.** Trên điện thoại, app phóng video cho đầy màn hình (mất ~54 px mỗi bên), ô tìm kiếm che phần trên, cột nút che mép phải, mô tả che phần dưới. Mọi chữ, ảnh, liên hệ phải nằm trong: x 95–985, y 250–1505; từ y 900 trở xuống thì x tối đa 890. `donhang/ui.js` (`SAFE`) tự ép vào vùng này cho mẫu bản đồ và đơn hàng.
   **Luôn chạy `python3 tiktok.py ../work/<slug>`** (hoặc đưa file MP4) để xem ảnh giả lập giao diện TikTok trước khi giao video.

## Cần hỏi gì
Bắt buộc: số người, nam/nữ, công việc, tỉnh ở Nhật. Thiếu một trong bốn mục này mới hỏi, gom vào một lần. Độ tuổi, lương, quyền lợi, ngày phỏng vấn, ảnh xưởng thật: có thì dùng, không có thì bỏ dòng đó và nhắc trong câu trả lời.

## Quy trình
Chạy trong `mapvideo/`.
1. Chép `stories/dh01_hiroshima-linh-kien` thành `stories/dhXX_<tinh>-<viec>`, sửa `donhang.json`.
2. Kiểm lời đọc: `LOI=1 ./donhang.sh stories/dhXX_...`
3. Kiếm ảnh (mục Ảnh).
4. Chụp thử: `PREVIEW=1.5,4,6,8,11,14,17,20,24,28,33 ./donhang.sh stories/dhXX_...`, rồi `python3 tiktok.py ../work/<slug>` và xem `tiktok.jpg`. Tỉnh mới tự tải ảnh vệ tinh, mất chừng 20 giây.
5. Dựng thật: `./donhang.sh stories/dhXX_...`, chạy nền, khoảng 5 phút cho 35 giây video. Ra `../output/<slug>.mp4`.
6. Kiểm bản cuối: tách khung hình xem lại, độ to khoảng −15 LUFS, không khung đen. Chép ngược lời bằng Whisper để soát tên công ty, số điện thoại, tên tỉnh; máy hay chép sai tên công ty nên nhờ anh Giàu nghe lại.
7. Commit, push, gửi video. Trả lời nêu: đã có gì, ảnh nào là minh hoạ, thông tin nào còn thiếu.

## Phiếu `donhang.json`
```json
{
 "slug": "dh02_fukuoka-thuc-pham",
 "so_luong": 15, "gioi_tinh": "Nam/Nữ", "tuoi": [18, 35],
 "cong_viec": "Chế biến thực phẩm", "cong_viec_ngan": "Thực phẩm", "cong_viec_doc": "chế biến thực phẩm",
 "noi": {"ten": "Fukuoka", "doc": "Phu cu ô ca", "lon": 130.40, "lat": 33.59, "tinh": "福岡県"},
 "canh": [{"chu": "Bạn sẽ làm việc ở<br><em>Fukuoka</em>", "doc": "Nơi làm việc là ...", "anh": [{"ten": "hakata", "nhan": "Phố Hakata"}]}],
 "anh_viec": "xuong",
 "chi_tiet": [{"nhan": "LƯƠNG", "chu": "...", "doc": "...", "noi_bat": true}],
 "hook": {"chu": "...", "doc": "..."}
}
```
- `gioi_tinh`: `Nữ`, `Nam` hoặc `Nam/Nữ`. Bỏ `tuoi` nếu không giới hạn.
- `noi.doc` và mọi `doc`: viết tên Nhật theo âm Việt, số viết bằng chữ. `noi.tinh`: tên tỉnh tiếng Nhật đủ hậu tố (広島県, 大阪府, 東京都, 北海道). `noi.gan` (mặc định 1): tăng lên 1,5–2 cho tỉnh rộng.
- `canh`: 1–3 cảnh về nơi làm việc, mỗi cảnh 1–2 ảnh, một câu ngắn. Chỉ nói điều kiểm chứng được. `<em>` là chữ vàng.
- `chi_tiet`: tối đa 5 dòng, **chỉ khi anh Giàu cho thông tin**. Không có thì để `[]`.
- `hook`: tuỳ chọn; bỏ trống thì máy tự viết "Cần tuyển ... đi Nhật làm ...". Vào thẳng việc, không chào hỏi.
- Mục tuỳ chọn, xem mẫu đủ ở `stories/dh02_hiroshima-kure-dien-tu/donhang.json`:
  - `gan`: có toạ độ nhà máy thật (tra Google Maps) thì đặt vào `noi.lon/lat`; `ga` là ga gần nhất, `den` là ga lớn. Khi đó `canh` có đúng 3 cảnh theo thứ tự: nơi làm việc, ra ga, đi ga lớn; cảnh 1–2 ghi `"ban_do": true` thay cho ảnh. Không ghi tên xí nghiệp lên phim nếu anh Giàu chưa bảo.
  - `luong`: lương cơ bản, thực nhận, tăng ca, quy đổi. Tra tỷ giá mới, làm tròn xuống, ghi rõ tỷ giá và tháng ở `ghi_chu`.
  - `chuong_trinh`: Ikusei hoặc chương trình khác, tối đa 2 ý. `dot`: lần tuyển thứ mấy.
  - Ảnh nền có mặt người: chừa khoảng 480 px trên cùng để tiêu đề không che mặt.
- `anh_viec`: ảnh công việc toàn màn hình, nên là ảnh dọc.
- Lời tuyển dụng, số điện thoại và cảnh cuối do `donhang/kichban.py` tự viết.

## Ảnh
Thứ tự ưu tiên: ảnh thật anh Giàu gửi → thư viện `stories/map01/ph` (Tokyo, Nagoya, Toyota, Osaka, Shinkansen, Miyazaki, Hiroshima, Miyajima, xưởng điện tử, nhà máy ô tô, nhà thuê, đồng yên; gọi thẳng tên là dùng được) → tìm ảnh CC BY → tạo bằng Canva cho cảnh chung chung.
- Tìm: `python3 anh.py tim "fukuoka|hakata"`, xem bảng ảnh, chạy lại để quét tiếp. Quét hết kho mất khoảng 8 phút. Bỏ ảnh không đúng chủ đề (từ khoá khớp chưa chắc ảnh khớp), ảnh trẻ em, ảnh rõ mặt người lạ.
- Lấy: `python3 anh.py lay <ID> <tên> stories/dhXX_...` (tự ghi tác giả).
- Ảnh gửi hoặc tạo: `python3 anh.py them <file> <tên> stories/dhXX_... "Canva AI"` (hoặc `"Ảnh Vinamex HR"`). Ảnh AI phải có chữ "AI" ở mục giấy phép để mẫu tự gắn nhãn minh hoạ.
- Canva: `generate-image` khổ dọc → `create-design` "Your Story" chỉ chứa ảnh đó → `export-design` jpg. Không đưa logo, tên xí nghiệp thật vào ảnh tạo.
- Ảnh chưa khai báo nguồn thì `kichban.py` báo lỗi và dừng. Đừng cắt dòng ghi nguồn ở cuối video.

## Lưu ý
- TikTok, Facebook có thể hạn chế tin tuyển dụng ghi giới tính hoặc độ tuổi, nhất là khi chạy quảng cáo. Nhắc anh Giàu một câu.
- Số liệu về Nhật (lương tối thiểu, số người Việt) đổi hằng năm: tìm lại số mới nhất, đối chiếu 2 nguồn, hiện nguồn trên hình.
- Khung hình có Biển Đông luôn ghi QĐ. Hoàng Sa, QĐ. Trường Sa (mẫu đã có).
- Mạng cần tới: `*.amazonaws.com`, `raw.githubusercontent.com`, `speech.platform.bing.com`, `huggingface.co`, `commons.wikimedia.org` (lần đầu), `export-download.canva.com` (nếu dùng Canva).

## Cấu trúc
`mapvideo/donhang.sh` (chạy tất cả) · `donhang/kichban.py` (phiếu → lời đọc) · `donhang/scene.js`, `ui.js`, `index.html` (hình) · `donhang/congty.json` (công ty, liên hệ, giọng) · `geo/spot.py` (cận cảnh và viền tỉnh) · `anh.py` (ảnh) · `tiktok.py` (giả lập TikTok).
