---
name: video-editor
description: Quy chuẩn dựng video dọc TikTok dạy tiếng Nhật nơi làm việc cho Vinamex HR (màu sắc, font, bố cục, chuyển động, nhịp cắt, âm thanh). Gồm nhân vật robot Vinamex cố định, series theo giáo trình Irodori và quy trình ra tập mới mỗi ngày. Dùng mỗi khi tạo, sửa, dựng hoặc kiểm tra video, thẻ chữ, phụ đề, bong bóng thoại trong dự án này, kể cả khi người dùng chỉ nói "làm tập mới" hay "dựng video".
---

# Quy chuẩn dựng video

Phong cách rút từ một video mẫu 32 giây, được duyệt ngày 2026-12-22; nhân vật và quy trình được đóng khung cùng ngày.
**Chuẩn này đã khóa.** Làm tập mới chỉ thêm tệp `ai-editing/episodes/<slug>.json`; không sửa mã trong `src/`, màu, font hay nhân vật.
Khi yêu cầu của người dùng khác chuẩn, làm theo người dùng cho video đó; chỉ sửa file này khi họ bảo đổi chuẩn.
Kích thước tính trên khung 1080×1920 và suy từ bản 576×1024, nên là số gần đúng.

## Khung hình
- 1080×1920, 30 hình/giây, H.264 + AAC. Dài khoảng 30–35 giây cho mỗi điểm kiến thức.

## Màu sắc
Mỗi màu mang một nghĩa cố định; không dùng để trang trí.

| Tên | Mã | Dùng cho |
|---|---|---|
| Đỏ | `#D4443D` | Hook, câu sai, cảnh báo |
| Lục | `#2E9C59` | Câu đúng, câu nên nói |
| Vàng | `#F2C443` | Suy nghĩ, gạch chân cụm đang đọc, tên series |
| Mực | `#1F2330` | Chữ, viền bong bóng, nền nhãn |
| Xám | `#5A5D68` | Bản dịch, romaji, ghi chú |
| Trắng | `#FFFFFF` | Nền thẻ, bong bóng |
| Lục nhạt | `#EFF9F1` | Nền thẻ "Câu nên đáp" |

Bối cảnh trầm: tường `#C1C5C9`, dải lục `#84ACA2`. Màu mạnh chỉ nằm ở thẻ, bong bóng, con dấu.

## Font chữ
- Tiếng Việt: **Be Vietnam Pro**, 800 cho thẻ và nhãn, 600 cho bản dịch.
- Tiếng Nhật: **Zen Kaku Gothic New** 700 (font gần nhất với mẫu, không chắc là font gốc).
- Cỡ: hook 66, từ khoá 80, câu Nhật 52, nhãn 43, bản dịch 38, romaji 30, furigana 21 (px).
- Kanji luôn có furigana. Câu Nhật mới luôn có bản dịch Việt trong ngoặc kép, ít nhất ở lần xuất hiện đầu.
- Thẻ hook tối đa 3 dòng. Trong một thẻ chỉ tô màu cụm từ quan trọng nhất.

## Bố cục
- Chữ và thẻ nằm trong 15–75% chiều cao (y 290–1440). Phần dưới chừa cho giao diện TikTok.
- Thẻ chính: rộng 820 (76%), căn giữa, mép trên y ≈ 304, bo góc 34, viền 7, viền dưới 16.
- Bong bóng: viền mực 6, ngay trên đầu người nói, đuôi chỉ vào người đó. Tự giãn theo chữ, tối đa 800.
- Nhãn bối cảnh: chữ trắng trên nền mực, phía trên bong bóng. Tên series và số tập: chữ vàng trên nền mực, chỉ ở hook.
- Con dấu: nghiêng −8°, vùng trên cùng, không che bong bóng.
- Cảnh hội thoại: khung rộng, hai nhân vật cố định trái/phải. Hook và cảnh chốt: cận một nhân vật.
- Cảnh giải thích: không làm mờ nhân vật. Máy quay nâng dần để hai nhân vật đứng rõ dưới thẻ; robot chỉ lên thẻ, đổi tay và nhún theo từng ý, người kia quay sang nghe và gật đầu. Dòng đang đọc nổi vàng `#FFF3C9`, biểu tượng lắc.
- Câu nên đáp: cận robot dưới thẻ xanh, giơ tay giới thiệu rồi cúi chào khi đọc câu Nhật.

## Chuyển động
- Thẻ, bong bóng, dòng danh sách: bật 0 → ~120% → 100%, ổn định sau khoảng 0,45 giây.
- Con dấu: đập từ 175% xuống ~84% rồi về 100%, hiện rõ trong 4 khung đầu.
- Danh sách: các dòng cách nhau 8 khung (~0,25 giây).
- Câu nên đáp: gạch chân vàng chạy theo cụm đang được đọc.
- Biến mất: cắt thẳng. Không mờ dần, không trượt, không hiệu ứng chuyển cảnh.
- Máy quay đứng yên. Sự sống đến từ biểu cảm, khẩu hình, cử chỉ nhân vật.
- Sau mỗi điểm cắt, chờ 4–6 khung rồi mới bật phần tử đầu tiên. Riêng hook thì không chờ.

## Cấu trúc và nhịp

| # | Đoạn | Thời lượng | Nội dung |
|---|---|---|---|
| 1 | Hook | ~3s | Thẻ đỏ nêu hiểu lầm + câu gây tò mò. Đủ chữ ngay khung 0 |
| 2 | Tình huống | ~6,5s | Hội thoại, rồi thẻ vàng nêu suy nghĩ sai |
| 3 | Cú lật | ~3s | Phản ứng + con dấu đỏ "SAI RỒI!" |
| 4 | Giải thích | ~5s | Thẻ đỏ nêu nghĩa thật + tối đa 3 dấu hiệu |
| 5 | Câu nên đáp | ~4,5s | Thẻ lục: câu Nhật, romaji, bản dịch |
| 6 | Diễn lại đúng | ~7s | Hội thoại đúng + con dấu lục "ĐÚNG RỒI!" |
| 7 | Chốt | ~1,5s | Câu ngắn, hình giống hook để nối vòng |

- Cắt cảnh khi đổi đoạn, thường 3–7 giây.
- Cứ 1–2,5 giây có một thay đổi trên hình; không để hình đứng quá 3 giây.
- Các mốc trên do `src/plan.mjs` tự tính. Mốc thời gian lấy từ độ dài giọng đọc, không ép giọng theo hình.

## Âm thanh
- Giọng nói là chính, mỗi nhân vật một giọng. Không nhạc nền, trừ khi người dùng yêu cầu.
- Không để im lặng hoàn toàn quá 1 giây; đoạn danh sách phải có lời đọc hoặc tiếng động nhẹ.

## Thương hiệu
- Logo Vinamex HR trên bụng robot và nhãn dưới chân nhân vật, kèm `www.vinamexhr.vn`.
- Không dùng nhân vật, tên series, tài khoản hay hình ảnh của kênh trong video mẫu. Chỉ học phong cách.

## Nhân vật
- **Robot Vinamex** (tên trong lời thoại: ビナ / Vina): vai chính, bên trái. Thân trắng thon, mặt kính đen cong, mắt xanh sáng, logo trên bụng (thuyền ở trên, chữ VINAMEX HR ở dưới). Nói cả tiếng Nhật và tiếng Việt, giọng nữ trong trẻo.
- **Người đối thoại**: cùng kiểu dáng, màu trầm, bên phải, chỉ nói tiếng Nhật. `boss` sếp · `staff` nhân viên cửa hàng, nhà ga · `doctor` bác sĩ · `neighbor` hàng xóm, quản lý nhà · `friend` đồng nghiệp, bạn.
- Robot mắc lỗi một cách đáng yêu rồi tự sửa. Không chế giễu người học, không lấy quốc tịch hay giọng nói làm trò cười.

## Mã nguồn (trong `ai-editing/`)
- `src/style.tsx`: màu, font, thẻ, bong bóng, con dấu · `src/robot/`: nhân vật, bối cảnh · `src/plan.mjs`: mốc thời gian
- `src/episode.ts`: cấu trúc một tập · `episodes/*.json`: nội dung từng tập · `curriculum.json`: 54 bài Irodori

## Nội dung một tập
Chép `episodes/nm-b02-mou-ichido.json` làm khuôn. Các trường:

| Trường | Ý nghĩa |
|---|---|
| `slug` | `<mã bài>-<từ khóa>`, vd `nm-b04-kazoku`; trùng tên tệp |
| `source` | `book` (Nhập môn / Sơ cấp 1 / Sơ cấp 2), `lesson`, `topic` (tình huống cụ thể) |
| `place` | `office` `shop` `restaurant` `clinic` `station` `home`: đúng ngữ cảnh của bài |
| `partner`, `prop` | Người đối thoại; vật trao tay `cup` `paper` `bag` hoặc bỏ trống |
| `hook` | Thẻ 1–3 dòng nêu hiểu lầm, cụm Nhật để trong `{…}`; `ja` câu sai; `say` lời Việt |
| `situation` | Người kia nói → robot đáp sai → `thought` lý do robot tưởng là đúng |
| `twist` | Phản ứng của người kia cho thấy câu đó bị hiểu khác đi, rồi robot ngơ ngác |
| `explain` | `word`, `when`, `meaning`, 2–3 `rows` |
| `answer` | Câu đúng, romaji, bản dịch |
| `replay` | Diễn lại đúng; `reply` là kết quả tốt đẹp |
| `outro` | Câu chốt; `ja` nhắc lại câu sai kèm `…？` để nối về hook |

- Kanji viết kèm cách đọc: `飲[の]む`. Trong `say` tiếng Việt không viết chữ Nhật; cần thì phiên âm.
- `answer.ja` không trùng tập trước. `scripts/check.mjs` kiểm độ dài, furigana và trùng lặp.

## Bám giáo trình Irodori
1. `npm run next` cho biết bài cần làm. Đọc mục của bài đó trong PDF mục lục (`contents`) và PDF bài (`pdf`) để nắm ngữ cảnh, can-do, mẫu câu của hội thoại (Kaiwa).
2. Chọn **một** hội thoại và **một** hiểu lầm có thật mà người Việt hay mắc trong tình huống đó. Câu nên đáp phải dùng mẫu câu của bài, cấp độ không vượt bài.
3. Lỗi phải là lỗi thật: nếu câu "sai" vẫn dùng được trong tình huống đó thì chọn ý khác. Không chắc về sắc thái thì tra thêm, đừng đoán.

**Bản quyền** (điều khoản tại irodori.jpf.go.jp, đọc ngày 2026-12-22): tài liệu dựa trên Irodori mà công bố thì phải miễn phí và ghi nguồn; cấm dùng cho mục đích thương mại.
- Tự viết hội thoại mới. Không chép nguyên lời thoại, tranh, âm thanh hay tên nhân vật của giáo trình.
- Giữ dòng "Chủ đề tham khảo: Irodori …" ở cảnh chốt (tự hiện từ `source`) và ghi nguồn trong phần mô tả. Không viết như thể Japan Foundation hợp tác hay bảo trợ.
- Không bán video, không đặt sau tường phí.

## Quy trình
Chạy trong `ai-editing/`. Trên cloud: `source scripts/cloud.sh` trước (mỗi lần mở shell mới chỉ cần đặt lại các biến `export` ở đầu tệp đó).

1. `npm run next` → đọc bài → viết `episodes/<slug>.json`.
2. `npm run check -- episodes/<slug>.json` tới khi hợp lệ.
3. `npm run episode -- <slug> --stills` → xem `out/<slug>.png` (12 khung), sửa nội dung nếu chữ xấu, sai hoặc lạc ngữ cảnh.
4. `npm run hear -- <slug>` → so câu viết và câu nghe. Khác chữ nhưng cùng âm thì bỏ qua; đọc sai kanji thì viết từ đó bằng kana.
5. `npm run episode -- <slug>` → `out/<slug>.mp4`. Trên cloud mất 15–20 phút: chạy nền, chờ báo xong.
6. Kiểm tra theo danh sách dưới, gửi video kèm mô tả TikTok (2–3 câu, nguồn Irodori, 4–6 hashtag).
7. Commit tệp nội dung. Không commit video hay giọng đọc.

## Kiểm tra trước khi giao
- [ ] Khung 0 đã đủ hook, đọc được khi tắt tiếng.
- [ ] Không chữ nào tràn viền (nhất là dấu `…`), bị che, hay nằm ngoài y 290–1440.
- [ ] Đỏ chỉ cho sai, lục chỉ cho đúng.
- [ ] Kanji có furigana; tiếng Việt đủ dấu, đúng font.
- [ ] Không đứng hình quá 3 giây, không im lặng hoàn toàn quá 1 giây.
- [ ] Khung cuối nối mượt về khung đầu.
- [ ] Có logo và website Vinamex HR; không còn dấu vết của kênh mẫu.
- [ ] Câu đúng đúng ngữ pháp, đúng mức lịch sự với người đối thoại; bản dịch sát nghĩa.
- [ ] Cảnh chốt có dòng nguồn Irodori.
- [ ] `ffprobe`: 1080×1920, 30 hình/giây, có tiếng.
