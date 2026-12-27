---
name: xkld-nhat
description: "XKLĐ Nhật: làm video dọc TikTok 1080×1920 về đi Nhật làm việc cho Vinamex HR, từ viết kịch bản đến tệp mp4 hoàn chỉnh (hoạt hình vui, sáng, nhanh; hai nhân vật Mai và Huy hỏi thật đáp thật; giọng đọc tiếng Việt, phụ đề chạy theo lời, nhạc, logo, cảnh đăng ký anh Giàu). Dùng skill này mỗi khi người dùng muốn làm, sửa hoặc viết kịch bản video, clip, tập mới về xuất khẩu lao động, đi Nhật, thực tập sinh, kỹ năng đặc định, ikusei shuro, điều dưỡng, đơn hàng, lương, chi phí, học tiếng Nhật, cuộc sống người Việt ở Nhật, Vinamex HR, hoặc xin mô tả, hashtag để đăng loại video này, kể cả khi họ không nhắc tên skill. Không dùng cho video bất động sản, hạ tầng."
---
# XKLĐ Nhật – video TikTok cho Vinamex HR

Người dùng là anh Giàu ở Vinamex HR, không chuyên kỹ thuật. Trả lời bằng tiếng Việt, xưng em gọi anh, nói về nội dung video, tránh thuật ngữ lập trình.

## Bắt đầu
Mã nguồn ở `xaxu/`: trong kho mã `jft-video-tool`, hoặc nằm cạnh tệp này nếu cài từ gói. Trường hợp sau, chép `xaxu/` ra một thư mục làm việc rồi chạy tại đó, vì phim ghi ra `../work` và `../output`.

Cần: `pip install -r requirements.txt`, ffmpeg, Node có Playwright + Chromium, mạng tới `speech.platform.bing.com` (giọng đọc).

## Điều người dùng đã chốt
- **Vui tươi, tích cực, sáng, nhanh, trung thực.** Người xem là bạn trẻ; mục đích là để họ mạnh dạn đăng ký. Vẫn nói cả chỗ khó, vì lời thật đáng tin hơn quảng cáo. Kiểu buồn, tối (tập `tin-nhan-da-xoa`) chỉ dùng khi được yêu cầu.
- **Kể chuyện trong khung vuông giữa**, nhiều hiệu ứng, chuyển cảnh theo nhịp nhạc.
- **Logo Vinamex HR suốt video** (`brand/vinamex-hr.png`, logo thật, không vẽ lại) và **cảnh cuối mời đăng ký: anh Giàu, 0935 100 583**.
- **Vừa khung TikTok:** nội dung nằm trong x 60–940, y 150–1540. Bộ dựng đã lo sẵn; cảnh vẽ riêng cũng phải giữ trong khung vuông.

## Quy trình
1. **Chốt chủ đề.** Người dùng đưa chủ đề là đủ để làm. Chỉ hỏi khi thiếu thứ không tự biết được, ví dụ chi tiết đơn hàng (ngành, lương, nơi làm, độ tuổi, hạn nộp, phí).
2. **Tìm số liệu.** Lương, luật, phí, số người thay đổi hằng năm, nên tra nguồn mới và ưu tiên cơ quan nhà nước. Ghi vào `episodes/<tên>.sources.md`: con số, đường dẫn, ngày tra, đã mở trang gốc hay chưa. Không kiểm được thì bỏ hoặc nói rõ với người dùng, vì video mang tên công ty. Lương luôn kèm "chưa trừ thuế, bảo hiểm, tiền nhà" nếu là lương trước trừ. Không hứa "bao đậu", "lương cao", "việc nhẹ".
3. **Viết kịch bản** `episodes/<tên>.json`: chép `episodes/mau-truoc-khi-bay.json` rồi sửa. Đọc `references/kich-ban.md` để biết mọi kiểu cảnh. Dài 45–80 giây, 6–10 cảnh: câu hỏi gây tò mò trong 2 giây đầu → hỏi đáp từng ý → cảnh `contact`.
4. **Xem trước** (vài chục giây): `PREVIEW=1,5,9,14 COLS=4 SHEET=../work/xem.jpg ./make.sh episodes/<tên>.json`, chọn ít nhất một mốc cho mỗi câu thoại rồi mở ảnh ra xem. Tìm chữ đè nhau, chữ che mặt, chữ sát mép.
5. **Dựng** (1–2 phút, chạy nền): `./make.sh episodes/<tên>.json` → `../output/<tên>.mp4`. Sửa một đoạn mà tổng thời lượng không đổi: `RANGE=12-15,40-43 ./make.sh ...`; chỉ đổi tiếng: `RANGE=0-0`.
6. **Kiểm tra:** `python3 check_tiktok.py ../output/<tên>.mp4 ../work/tt.jpg 1,8,20,40,70` phủ giao diện TikTok mô phỏng lên hình; đo âm lượng bằng `ffmpeg -i ... -af ebur128=peak=true -f null -` (cần khoảng −14 LUFS, đỉnh dưới −1 dB).
7. **Giao:** gửi mp4 kèm mô tả đăng bài. Nói thật những gì chưa kiểm được: không nghe được bằng tai nên nhờ người dùng nghe lại, nhất là tên riêng, số điện thoại, tiếng Nhật; số liệu nào chưa mở được nguồn gốc.

## Mô tả đăng TikTok
Một hoặc hai dòng (mô tả dài mở rộng lên sẽ che phụ đề) và 4–5 hashtag:
```
Đi Nhật có cực không? Hỏi thật, đáp thật! 🇯🇵
Đăng ký: anh Giàu 0935 100 583
#dinhat #xuatkhaulaodong #vinamexhr #kynangdacdinh #cuocsongnhatban
```
Kèm một bình luận ghim có câu hỏi mở. Nhắc bật nhãn "Nội dung do AI tạo", và nhắc người xem nhắn riêng thay vì để số điện thoại ở bình luận.

## Giới hạn
- Mai và Huy là nhân vật hư cấu: giữ dòng `note`, không trình bày như lời chứng của người lao động có thật.
- Không dùng logo, hình, giọng của công ty hay người khác khi chưa được phép.
- Có ảnh thật (phố, phòng trọ, xưởng) thì chép vào `assets/<tên>/`, đặt tên như bối cảnh (`room.jpg`, `factory.jpg`...), kèm `credits.json` `{"room":"tác giả"}`; ảnh tự thay hình vẽ. Ảnh có người nhận ra được mặt thì hỏi người dùng đã xin phép chưa.
- Đổi người liên hệ hoặc logo: sửa `contact`, `logo` và câu đọc số trong cảnh `contact`.
