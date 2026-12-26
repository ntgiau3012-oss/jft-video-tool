---
name: map-story-video
description: Dựng video dọc TikTok kiểu "flycam trên bản đồ vệ tinh" (quả địa cầu → bay vào vịnh/tỉnh phát sáng → số chạy → chia khung so sánh → CTA) cho Vinamex HR. Dùng khi người dùng muốn video bản đồ, so sánh vùng/tỉnh ở Nhật, hoặc "giống video Vịnh Gành Rái / map01".
---
# Video kể chuyện trên bản đồ vệ tinh

Video tuyển người cho một đơn hàng cụ thể: dùng skill `don-hang`.

Mã nguồn ở `mapvideo/`. Mẫu hoàn chỉnh: `mapvideo/stories/map01/`. Lệnh: `cd mapvideo && ./make.sh stories/map01` (thêm `PREVIEW=2,9,20` để chỉ chụp khung hình).

## Công thức học từ video mẫu (@vietnambuildandinvest, 2:33)
1. **Hook 0–6 giây**: câu nói lật kỳ vọng; hình là quả địa cầu lao xuống bản đồ. Không chào hỏi.
2. **Mở vòng tò mò**: hé "vị trí số 1" nhưng để sau mới trả lời.
3. **So sánh bằng hình**: chia ngang 3 khung, mỗi khung một vùng vịnh; dùng lại ở gần cuối để khép vòng.
4. **Mỗi ý một chuyển động camera**: toàn cảnh → nghiêng → áp sát → lùi ra. Camera không bao giờ đứng yên; bay liền mạch thay vì cắt cảnh. Mẫu chỉ bắt đầu cắt cứng khi sang phần ảnh toàn màn hình.
5. **Chỉ một thứ sáng**: vịnh xanh ngọc viền phát sáng, tỉnh viền vàng, phần còn lại tối đi.
6. **Chữ rất ít**: không phụ đề nguyên câu; chỉ nhãn kính mờ, bật lên đúng lúc giọng đọc nhắc tới. Số luôn chạy từ 0.
7. **3 ô biểu tượng + dấu ✓ xanh** cho danh sách 3 ý.
8. **Cung đường phát sáng có chấm chạy** cho kết nối giữa các nơi, kèm số phút.
9. **Giọng nam đều, nhanh vừa** (~4 giây/câu), nhạc nền nhẹ, giảm nhạc khi có giọng; độ to khoảng −15 đến −17 LUFS.
10. **Kết**: quay lại câu hỏi đầu, mời comment một lựa chọn cụ thể.

## Mẫu thứ hai: "hai nơi lên bàn cân" (`mapvideo/stories/map02`)
Dùng khi so sánh hai thành phố hoặc hai nước, hoặc khi anh Giàu gửi video kiểu @assetzone.app. Trình tự: bìa chia đôi kèm nghịch lý → cân đĩa với 3 tiêu chí → mỗi tiêu chí một hình riêng (bản đồ cùng tỉ lệ, cân thăng bằng, chồng tiền, hai khung lương giờ) → "vì sao" → chỗ lật (điều bên mạnh đang thiếu) → câu hỏi comment → đơn đang tuyển và liên hệ.
- Hàm dùng lại trong `scene.js`: `scale` (cân), `stack` (chồng tiền), `man` (hình người tô theo phần trăm), `duo` (hai bản đồ trên/dưới), `tokyoAt` (đặt hình một nơi lên bản đồ nơi khác đúng tỉ lệ), `at`/`pic` (đặt chữ, ảnh theo toạ độ thật).
- Nơi ngoài Nhật: thêm `ax` vào camera để bù bề ngang (TP.HCM 1.21), giữ góc xoay bằng 0. Lớp ảnh và viền TP.HCM mới: `geo/hcm.py`. Tập cần lớp riêng thì viết `geo.sh` trong thư mục tập, `make.sh` tự chạy.
- Video tham khảo chỉ để học cách kể; không dùng lại lời, hình, số liệu chưa kiểm của họ.

## Quy trình tập mới
1. **Số liệu trước, kịch bản sau.** Tìm số mới nhất, đối chiếu ít nhất 2 nguồn, ghi vào `sources` trong story.json và hiện nguồn trên khung hình. Thứ hạng đổi rất nhanh (6/2026 Osaka vượt Aichi) nên luôn tìm lại.
2. Chép `stories/map01` → `stories/mapXX`, sửa `story.json`. Số trong `vo` viết bằng chữ.
3. Sửa `scene.js`: mảng `CAM` = `[giây, kinh độ, vĩ độ, khoảng cách (độ), nghiêng, xoay]`. Mốc thời gian lấy từ lời đọc: `s('c1')`, `e('c1')`, `w('c1','cụm từ')`; đổi lời mà thiếu cụm từ thì báo lỗi ngay.
4. Xem trước khoảng 20 khung hình rải đều, sửa, rồi mới render.
5. Render xong, tách khung hình của MP4 để soát lại và kiểm độ to.

## Ảnh bìa TikTok
`node bia.js stories/mapXX/bia.json ../output/<slug>_bia.jpg` (mẫu: `stories/map02/bia.json`; hai ảnh lấy trong `ph/`). Bìa ít chữ, đọc được khi thu nhỏ; có liên hệ và logo. Luôn xem thử bản cắt 3:4 ở giữa thu còn khoảng 240 px (khung trang cá nhân).

## Ảnh, liên hệ, tuyển dụng (yêu cầu cố định của anh Giàu)
- **Tới địa điểm nào hoặc nêu số liệu nào cũng phải có ảnh.** Đặt ảnh ở `stories/mapXX/ph/<tên>.jpg`, khai báo tác giả trong `photos.json` (`by`, `lic`, `src`), gọi `card(id,'tên','nhãn',t,bắt đầu,kết thúc)` hoặc `full(...)` cho ảnh toàn màn hình. Dòng ghi nguồn cuối video tự lấy từ `photos.json`.
- Nguồn ảnh dùng được: YFCC100M (siêu dữ liệu trên huggingface `dalle-mini/YFCC100M_OpenAI_subset`, ảnh ở `multimedia-commons.s3-us-west-2.amazonaws.com/data/images/<3 ký tự đầu của key>/<3 ký tự sau>/<key>.jpg`). Chỉ lấy CC BY; bỏ NC, ND. Cảnh chung chung (xưởng, nhà thuê) có thể tạo bằng Canva và **phải ghi "Ảnh minh hoạ"**; không dùng ảnh AI giả làm địa danh thật.
- Ô đỏ `#call` (Anh Giàu 0935 100 583) hiện suốt video; cảnh cuối là thẻ liên hệ lớn.
- Tên công ty phải đọc đủ "Công ty Vinamex HR": viết `Vi na méc Hát rờ` trong `vo` và đặt `"rate": "-2%"` cho câu đó để đọc chậm, rõ.
- Đơn hàng: chỉ ghi thông tin anh Giàu đã cho, không tự thêm lương hay quyền lợi.

## Vùng mới
- Có sẵn: toàn Nhật (L1), Kansai–Kanto (L2), cận cảnh 3 vịnh Tokyo/Osaka/Ise và Hiroshima.
- Thêm cận cảnh: khai báo cùng tên và cùng khung toạ độ ở `geo/fetch.py`, `geo/bake.py`, `engine.js` (LAYERS). Thêm viền tỉnh hoặc vịnh: sửa `P`/`B` trong `geo/bake.py`.

## Lỗi hay gặp
- Nhãn lọt khung: hai điểm xa nhau cần khoảng cách camera ≥ bề ngang / 0,39.
- Vùng an toàn TikTok: x 95–985, y 250–1505, từ y 900 trở xuống x tối đa 890. `donhang/ui.js` tự ép chữ và ảnh vào vùng này; soát bằng `python3 tiktok.py <WORK hoặc file mp4>`.
- Khung có Biển Đông: luôn ghi QĐ. Hoàng Sa, QĐ. Trường Sa.
- Ghi nguồn ảnh cuối video: ESA WorldCover · Copernicus · NASA.
- Wikimedia hay chặn tạm (429): xem mục Ảnh để lấy nguồn khác.
- Tên Nhật dễ bị giọng Việt đọc kiểu tiếng Anh: viết theo âm trong `vo` ("I sê", "Ai chi"), chữ trên hình giữ nguyên. Sau khi tạo giọng nên chép lại lời bằng Whisper để soát.
- Render 116 giây mất khoảng 15 phút trên máy 4 nhân, nên gom hết lỗi qua ảnh xem trước rồi mới render.
