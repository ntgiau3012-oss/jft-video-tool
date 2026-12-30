---
name: video-lai-xe
description: "Làm video dọc 1080×1920 về học lái xe ô tô bằng cảnh 3D như thật (Blender): giải thích biển báo, vạch kẻ đường, đèn tín hiệu, quy tắc nhường đường, các hạng bằng lái B, C1, C, D, thi lý thuyết, sa hình, đường trường, kỹ thuật lái và lái xe an toàn theo quy định Việt Nam hiện hành; có giọng đọc tiếng Việt, phụ đề, nhãn chỉ vào vật thể, nhạc và tiếng động. Dùng khi người dùng muốn viết kịch bản, làm mới hoặc sửa video, clip, tập về bằng lái ô tô, biển báo giao thông, luật giao thông, sát hạch, dạy lái xe, mẹo lái xe, kể cả khi không nhắc tên skill. Không dùng cho video bất động sản, hạ tầng hay đi Nhật."
---
# Video học lái xe 3D

Người dùng không chuyên kỹ thuật: trả lời tiếng Việt, xưng em gọi anh, nói về nội dung video.

Mã nguồn ở `laixe/` (trong kho mã; nếu cài từ gói zip thì nằm cạnh tệp này, chép ra thư mục làm việc). Cần `pip install -r laixe/requirements.txt`, ffmpeg, Node có Playwright + Chromium, mạng tới `speech.platform.bing.com`. Không cần card đồ họa.

Mỗi tập là một thư mục `laixe/episodes/<tên>/`: `script.json` (lời đọc), `scene.py` (con phố, xe, máy quay, chữ, tiếng động), `sources.md` (căn cứ). Tập mẫu: `nhan-dien-bien-bao` (biển báo, trên phố), `sa-hinh-1-xuat-phat`, `sa-hinh-2-nhuong-nguoi-di-bo`, `sa-hinh-3-ngang-doc`, `sa-hinh-4-vet-banh-xe` (đường hẹp, đánh lái trong xe) (thao tác trong xe + sân sát hạch, một cú máy liền).

Đọc trước khi làm:
- `references/phong-cach.md`: cách kể, chuyển cảnh, chữ, âm thanh rút ra từ video mẫu người dùng chọn. Đọc khi viết kịch bản.
- `references/kien-thuc.md`: khung kiến thức, quy định đang áp dụng, chỗ dễ sai, danh sách chủ đề. Đọc khi chọn nội dung và kiểm chứng.
- `references/dung-3d.md`: các khối 3D có sẵn, cách đặt máy quay, lỗi hay gặp. Đọc khi viết `scene.py`.

## Quy trình
1. **Chốt một ý chính.** Một video trả lời một câu hỏi. Người dùng chỉ đưa chủ đề rộng thì tự chọn ý hẹp và hay nhầm nhất.
2. **Kiểm chứng luật trước khi viết.** Luật giao thông Việt Nam đổi liên tục (riêng năm 2026 đã đổi đào tạo, sát hạch, xử phạt). Tra lại văn bản còn hiệu lực ở thời điểm làm, kể cả những gì ghi trong `kien-thuc.md`. Ghi vào `sources.md`: điều khoản, đường dẫn, ngày tra, đã đọc văn bản gốc hay chỉ nguồn dẫn lại. Không kiểm được thì bỏ khỏi video hoặc nói rõ với người dùng. Người xem đem điều này đi thi và lái xe thật.
3. **Viết lời** 50–65 giây, theo `phong-cach.md`; video thao tác, sa hình thì lời kiểu thầy chỉ học viên từng bước, tới 95 giây. `python3 build.py episodes/<tên> ../work/<tên>` cho ra mốc giây từng câu.
4. **Lấy biển báo thật:** `python3 tools/get_signs.py "P102 W225"`. Không tự vẽ biển theo trí nhớ. Xem lại từng biển bằng mắt: đúng số hiệu, đúng bản quy chuẩn, hình trên biển khớp với lời đọc.
5. **Viết `scene.py`**, chép từ tập mẫu rồi sửa.
6. **Xem trước, sửa, lặp lại** (dưới 1 phút mỗi lần): `./make.sh <tên> xem 1,5,9,14` rồi mở `work/<tên>/ov.jpg`. Lấy ít nhất một mốc cho mỗi câu đọc và một mốc giữa mỗi lần máy quay lướt. Đổi lời là đổi mốc giờ: cất `work/<tên>/frames` cũ đi trước khi xem, rồi soi lại đường bay bằng `tools/sweep.sh` bước 0,1 giây ở các cú lướt trong xe.
7. **Dựng thật:** `./make.sh <tên>` chạy nền, 3 tiến trình song song, khoảng 2 giờ cho 90 giây phim trên máy 4 nhân; bị ngắt thì chạy lại, khung đã có được giữ. Chỉ bắt đầu khi bản xem trước đã đạt. Sửa chữ hoặc tiếng thì không phải dựng lại 3D: `./make.sh <tên> ghep`. Sửa một đoạn 3D: xóa đúng các khung đó trong `work/<tên>/frames` rồi chạy lại.
8. **Kiểm tra bản cuối:** trích khung từ tệp mp4 và xem; đo âm lượng (`ffmpeg -nostats -i x.mp4 -af ebur128=peak=true -f null -`: khoảng −14 LUFS, đỉnh dưới −1 dB).
9. **Giao:** gửi mp4 kèm mô tả đăng bài và nói rõ điều chưa kiểm được. Không nghe được bằng tai nên nhờ người dùng nghe lại, nhất là số và ký hiệu.

## Danh sách soát lỗi luật giao thông trong hình
Hình sai luật thì hỏng cả video, dù lời đúng. Soát trên ảnh xem trước:
- Xe tập lái có 2 biển "TẬP LÁI" nền xanh chữ trắng, một trước một sau (`tap_lai=True`), biển số bình thường.
- Xe sát hạch khác xe tập lái: 2 biển "SÁT HẠCH" (`sat_hach='05'`), đèn 3 màu trên nóc, không gắn biển TẬP LÁI.
- Mọi vật có quy định riêng (biển trên xe, đồng phục, vạch, cọc tiêu, đèn) cũng phải tra mẫu trước khi dựng, không dựng theo ấn tượng.
- Xe đi bên phải; vòng xuyến chạy ngược chiều kim đồng hồ.
- Vạch vàng ngăn hai chiều ngược nhau, vạch trắng ngăn làn cùng chiều.
- Biển đặt bên phải theo chiều đi, mặt biển quay về phía người lái liên quan.
- Xe dừng trước vạch, không đè lên vạch; xe nhường người đi bộ ở vạch.
- Xi nhan đúng bên, đèn phanh sáng khi giảm tốc; người đi xe máy đội mũ bảo hiểm.
- Không xe nào xuyên qua nhau hoặc qua người.

## Thương hiệu
`brand` trong `script.json` là chữ ở góc trên; `logo` là đường dẫn ảnh logo thật trong thư mục phim. Chưa có thì để tên chung, không bịa tên trung tâm. Không dùng logo cơ quan nhà nước, không làm như video của CSGT hay sở ban ngành.

## Mô tả đăng TikTok
Một, hai dòng có câu hỏi, 4–5 hashtag, một bình luận ghim. Nhắc bật nhãn "Nội dung do AI tạo". Câu đố cuối video thì đưa đáp án kèm căn cứ để người dùng trả lời bình luận.

## Đóng gói
`cd laixe && python3 tools/pack_skill.py` → `output/video-lai-xe.zip`.
