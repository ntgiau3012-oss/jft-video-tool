---
name: video-editor
description: Quy chuẩn dựng video dọc TikTok dạy tiếng Nhật nơi làm việc cho Vinamex HR (màu sắc, font, bố cục, chuyển động, nhịp cắt, nhạc, tiếng cười). Gồm nhân vật robot Vinamex cố định, series truyện nhiều cảnh theo giáo trình Irodori, luật chống lặp và quy trình ra tập mới mỗi ngày. Dùng mỗi khi tạo, sửa, dựng hoặc kiểm tra video, thẻ chữ, phụ đề, bong bóng thoại trong dự án này, kể cả khi người dùng chỉ nói "làm tập mới" hay "dựng video".
---

# Quy chuẩn dựng video

Phong cách rút từ một video mẫu 32 giây, được duyệt ngày 2026-12-22; nhân vật, kiểu truyện nhiều cảnh và âm thanh được duyệt qua tập mẫu `nm-b05-natto`.
**Chuẩn này đã khóa.** Làm tập mới chỉ thêm tệp `ai-editing/episodes/<slug>.json`; không sửa mã trong `src/`, màu, font hay nhân vật. Cái khóa là phong cách; **nội dung, kiểu kể, bối cảnh, trò đùa thì tập nào cũng phải khác**.
Khi yêu cầu của người dùng khác chuẩn, làm theo người dùng cho video đó; chỉ sửa file này khi họ bảo đổi chuẩn.
Kích thước tính trên khung 1080×1920 và suy từ bản 576×1024, nên là số gần đúng.

## Khung hình
- 1080×1920, 30 hình/giây, H.264 + AAC. Tập kiểu truyện dài 60–75 giây (cho phép 50–80), dạy **một** mẫu câu.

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
- Máy quay đứng yên trong một nhịp; chỉ cắt cận (`shot`) ở phản ứng buồn cười hoặc cú hẫng. Sự sống đến từ biểu cảm, khẩu hình, cử chỉ nhân vật.
- Sau mỗi điểm cắt, chờ 4–6 khung rồi mới bật phần tử đầu tiên. Riêng hook thì không chờ.

## Cấu trúc một tập truyện

| Đoạn | Thời lượng | Nội dung |
|---|---|---|
| Hook | ~3s | Thẻ đỏ đặt câu hỏi hoặc tình huống trớ trêu + tiếng nói gây chú ý. Đủ chữ ngay khung 0 |
| Truyện chính | 25–35s | 2–4 cảnh, 4–8 lượt thoại, có một cú hẫng buồn cười rồi mới ra cách nói đúng |
| Câu nên đáp | ~6s | Thẻ lục: câu Nhật, romaji, bản dịch; robot đọc mẫu và nói vì sao |
| Dùng ngoài đời | 10–18s | Cùng mẫu câu ở nơi khác (xưởng, siêu thị, ký túc xá, đi chơi…), hoặc 2–3 dòng thay từ |
| Kết | ~5s | Một cú bẻ lái hài liên quan đầu truyện + câu hỏi để người xem bình luận + dòng nguồn |

- Cắt cảnh mỗi 3–8 giây; cứ 1–2,5 giây có một thay đổi trên hình.
- Mốc thời gian do `src/story.mjs` tính từ độ dài giọng đọc, không ép giọng theo hình.

### Năm kiểu kể (`style`), xoay vòng, không dùng hai tập liền
- `retry` **Thử 3 lần**: nói thẳng → toang; nói quá đà → toang kiểu khác; nói khéo → được. Nhãn cảnh bắt đầu bằng `⏪` sẽ có hiệu ứng tua lại.
- `day` **Một ngày của Vina**: cùng một câu dùng ở 3–4 nơi trong ngày, mỗi nơi một kết quả, có lần lố.
- `choice` **Chọn A hay B**: thẻ hai lựa chọn, trống dồn (`drumroll`), cho người xem đoán, rồi diễn kết quả cả hai.
- `mission` **Nhiệm vụ**: phải mua được, hỏi được, đặt được một thứ; hỏng việc dần tới khi dùng đúng câu.
- `mixup` **Hiểu lầm**: hai bên hiểu hai nghĩa, càng nói càng lệch, cuối cùng vỡ lẽ.

### Để không lặp, không chán
- `npm run next` in mục `avoid`: các tập gần nhất đã dùng gì. `npm run check` chặn nếu so với tập liền trước mà trùng kiểu kể, nơi mở đầu, nhạc mở đầu, con dấu, quá 2 tiếng cười, hoặc không có ít nhất 2 nơi mới.
- Tự kiểm thêm những thứ máy không bắt được: dạng câu hook, trò đùa (đừng lại "sếp dúi 6 món"), cách mở truyện, câu hỏi kết, người đối thoại chính.
- Trò đùa phải **nảy ra từ chính mẫu câu của bài**: hậu quả của việc nói sai, nói thiếu, nghe nhầm. Không ghép trò đùa rời.
- Nội dung quyết định hình thức: bài về giờ giấc thì hợp `day`, gọi món hợp `mission`, từ gần âm hợp `mixup`…

## Âm thanh
Nguyên tắc: **lời nói rõ nhất, tiếng cười thật và đúng lúc, nhạc chỉ nâng đỡ.** Nhạc và khán giả tự nhỏ khi có người nói (`src/Soundtrack.tsx`). Kho ở `public/sfx`, danh sách ở `src/sounds.mjs`.

- **Nhạc nền** (`music` của mỗi cảnh, bắt buộc): `sneaky` khó xử, rón rén · `bouncy` vui, giải thích · `work` xưởng, văn phòng · `calm` ký túc xá, buổi tối · `travel` đi chơi, mua sắm · `izakaya` quán ăn, quán nhậu · `festival` lễ hội. Đổi nhạc khi đổi tâm trạng, 2–4 bài một tập.
- **Cú hẫng** (`hush: true`): nhạc tắt phụt đúng lúc lỡ lời. Thứ tự tự nhiên: tắt nhạc → `gasp` hoặc im nửa giây → rồi mới cười (`delay` 20–30 khung).
- **Câu nhạc**: `fail` toang · `sad` tủi thân · `huh` ngơ ngác · `suspense` hồi hộp · `drumroll` chờ đáp án · `climb` đồ chất cao, tăng dần · `sparkle` nảy ý hay · `tada` thành công · `bell` `drop` `ding` `wrong` `whoosh`.
- **Khán giả** (`sounds`): `gasp` `laugh-crowd` `laugh-crowd-2` `laugh-group` `laugh-party` `chuckle-crowd` `chuckle-soft` `cheer`.
- **Nhân vật cười** (nhịp `laugh`, miệng khớp tiếng): bot `laugh-vina` `laugh-vina-2` `giggle-vina` `giggle-vina-2` · nam `laugh-boss` `laugh-boss-2` `laugh-friend` `laugh-friend-2` · nữ (`staff`, `neighbor`) `laugh-woman` `laugh-woman-2`.
- **Không gượng**: tiếng cười luôn đến *sau* câu gây cười, 4–7 tiếng một tập, mỗi tiếng dùng một lần. Không cười trên lời đang giải thích, không cười vào người học.
- **Lời Việt của robot** (`say`): từ Nhật phải viết theo âm Việt để đọc đủ tiếng: `nát-tô`, `chốt-tô`, không viết `nattō`. Chữ trên thẻ vẫn viết `nattō`. Từ Nhật quan trọng thì cho ngắt câu ngay sau đó.
- Không để im lặng hoàn toàn quá 1 giây.

## Thương hiệu
- Logo Vinamex HR trên bụng robot và nhãn dưới chân nhân vật, kèm `www.vinamexhr.vn`.
- Kênh TikTok: **Vina Đi Nhật**. Ảnh đại diện nền vàng: composition `Avatar`, `look: "yellow"`. Mô tả mỗi video có hashtag `#vinadinhat`.
- Không dùng nhân vật, tên series, tài khoản hay hình ảnh của kênh trong video mẫu. Chỉ học phong cách.

## Nhân vật
- **Robot Vinamex** (tên trong lời thoại: ビナ / Vina): vai chính, bên trái. Thân trắng thon, mặt kính đen cong, mắt xanh sáng, logo trên bụng (thuyền ở trên, chữ VINAMEX HR ở dưới). Nói cả tiếng Nhật và tiếng Việt, giọng nữ trong trẻo.
- **Người đối thoại**: cùng kiểu dáng, màu trầm, bên phải, chỉ nói tiếng Nhật. `boss` sếp · `staff` nhân viên cửa hàng, nhà ga · `doctor` bác sĩ · `neighbor` hàng xóm, quản lý nhà · `friend` đồng nghiệp, bạn.
- Robot mắc lỗi một cách đáng yêu rồi tự sửa. Không chế giễu người học, không lấy quốc tịch hay giọng nói làm trò cười.

## Mã nguồn (trong `ai-editing/`)
- `src/StoryEpisode.tsx`, `src/story.mjs`, `src/Soundtrack.tsx`: tập truyện · `src/style.tsx`: màu, font, thẻ · `src/robot/`: nhân vật, bối cảnh, đạo cụ
- `src/episode.ts`: cấu trúc một tập · `episodes/*.json`: nội dung · `curriculum.json`: 54 bài Irodori
- Kiểu ngắn 30–35 giây của 4 tập đầu (`RobotEpisode`, mẫu `nm-b02-mou-ichido.json`) vẫn dựng được, chỉ dùng khi người dùng yêu cầu.

## Nội dung một tập
Xem `episodes/nm-b05-natto.json` để hiểu **cấu trúc**, đừng chép cốt truyện. Trường đầu tệp: `slug` (`nm-b06-goi-mon`, trùng tên tệp), `format: "story"`, `no` (từ `npm run next`), `style`, `source`, `answer` (`ja` câu đúng, `romaji`, `vi`), `scenes` (4–9 cảnh).

- `source`: `book`, `lesson`, `topic` (tình huống của tập), `kaiwa` (hội thoại gốc nói về việc gì, tóm bằng lời mình), `pattern` (mẫu câu của bài).
- **Cảnh**: `place`, `music`, `partner` (bỏ trống nếu robot đứng một mình nói với người xem), `label` (nhãn bối cảnh), `helmets` (đội mũ bảo hộ, chỉ dùng ở xưởng), `beats`.
- `sign`: đổi chữ trên biển cho đúng chỗ, vd `restaurant` + `"sign": "バーガー屋"` (tối đa 9 chữ).
- **Nơi**: `factory` xưởng · `canteen` nhà ăn · `office` · `dorm` ký túc xá · `supermarket` · `shop` · `restaurant` · `izakaya` · `station` · `clinic` · `home` · `sightseeing` điểm du lịch · `festival` lễ hội.
- **Nhịp** có đúng một trong: `ja` (+`vi`, câu thoại), `say` (lời Việt, cần `card`, `stamp` hoặc `keep`), `pause` (số khung im), `laugh` (`{who, sound}`).
  - Hình: `who` (`bot`/`partner`), cử chỉ `bot` và `partner` (`idle talk offer shout joy freeze shock shy bow nod push point front laugh`), `shot` (`wide`, cận `bot`, cận `partner`).
  - Đạo cụ: `table: {kind, count}`, `botHold`, `partnerHold`: `cup paper bag natto chopsticks udon sashimi yakitori icecream` hoặc **bất kỳ emoji**, vd `"emoji:🍔"`. Giữ nguyên tới khi đổi; `null` là cất; `partnerHold: "drop"` là đánh rơi đũa.
  - Chữ: `card` (`tone`: `hook` đỏ, `bad` đỏ, `thought` vàng, `good` lục; `lines`, `answer: true`, `credit: true`), `row` (dòng thay từ), `stamp` (`text`, `ok`), `keep` (giữ thẻ hoặc bong bóng của nhịp trước).
  - Tiếng: `sounds: [{name, delay, volume}]`, `hush`. Có `sounds` thì con dấu không tự kêu ding/wrong.
- Kanji viết kèm cách đọc: `飲[の]む`; riêng `card.lines` không có furigana nên viết kana. `answer.ja` ngắt tối đa 2 dòng (mỗi `、` hay `。` là một dòng), dài hơn sẽ che đầu robot. Trong `say` không viết chữ Nhật.
- `answer.ja` không trùng tập trước.

## Bám giáo trình Irodori
1. `npm run next` cho biết bài cần làm. Đọc mục của bài đó trong PDF mục lục (`contents`) và PDF bài (`pdf`) để nắm ngữ cảnh, can-do, mẫu câu của hội thoại (Kaiwa).
2. Chọn **một** hội thoại của bài. Cảnh chính của truyện phải cùng tình huống, cùng mục đích giao tiếp và cùng mẫu câu với hội thoại đó; các cảnh sau mới mang mẫu câu ra ngoài đời (công ty, xưởng, mua sắm, sinh hoạt, đi chơi).
3. Cú hẫng dựa trên một lỗi có thật người Việt hay mắc. Câu nên đáp dùng mẫu câu của bài, từ vựng không vượt cấp độ bài quá xa.
4. Lỗi phải là lỗi thật: nếu câu "sai" vẫn dùng được trong tình huống đó thì chọn ý khác. Không chắc về sắc thái thì tra thêm, đừng đoán.

**Bản quyền** (điều khoản tại irodori.jpf.go.jp, đọc ngày 2026-12-22): tài liệu dựa trên Irodori mà công bố thì phải miễn phí và ghi nguồn; cấm dùng cho mục đích thương mại.
- Tự viết hội thoại mới. Không chép nguyên lời thoại, tranh, âm thanh hay tên nhân vật của giáo trình.
- Giữ dòng "Chủ đề tham khảo: Irodori …" ở cảnh chốt (tự hiện từ `source`) và ghi nguồn trong phần mô tả. Không viết như thể Japan Foundation hợp tác hay bảo trợ.
- Không bán video, không đặt sau tường phí.

## Quy trình
Chạy trong `ai-editing/`. Trên cloud: `source scripts/cloud.sh` trước (mỗi lần mở shell mới chỉ cần đặt lại các biến `export` ở đầu tệp đó).

1. `npm run next` → bài cần làm, số tập, và mục `avoid`. Đọc PDF bài.
2. Trước khi viết JSON, phác 3 ý truyện khác nhau, mỗi ý một câu; chọn ý vừa sát hội thoại của bài, vừa khác `avoid` nhất.
3. Viết `episodes/<slug>.json` → `npm run check -- episodes/<slug>.json` tới khi hợp lệ.
4. `npm run episode -- <slug> --stills` → báo độ dài, tạo `out/<slug>.png` (mỗi nhịp một khung). Mở xem kỹ: chữ, bong bóng, con dấu có đè nhau không, đạo cụ và nơi chốn đúng truyện không.
5. `npm run hear -- <slug>` → so câu viết và câu nghe, cả Nhật lẫn Việt. Khác chữ nhưng cùng âm thì bỏ qua. Đọc sai kanji thì viết bằng kana; từ mượn trong lời Việt bị nuốt tiếng thì viết lại theo âm.
6. `npm run episode -- <slug>` → `out/<slug>.mp4`. Trên cloud mất 30–40 phút: **chạy nền** với thời hạn 2 giờ, chờ báo xong, không chạy việc nặng khác cùng lúc.
7. Xem `out/<slug>-soat.png` (mỗi giây một khung) để bắt lỗi chỉ hiện khi video chạy, như bong bóng kẹt lại. Có lỗi thì sửa rồi dựng lại, không gửi bản lỗi.
8. Gửi video kèm mô tả TikTok (2–3 câu, nguồn Irodori, 4–6 hashtag). Commit tệp nội dung; không commit video hay giọng đọc.

## Kiểm tra trước khi giao
- [ ] Khung 0 đã đủ hook, đọc được khi tắt tiếng.
- [ ] Không chữ nào tràn viền (nhất là dấu `…`), bị che, hay nằm ngoài y 290–1440.
- [ ] Đỏ chỉ cho sai, lục chỉ cho đúng.
- [ ] Kanji có furigana; tiếng Việt đủ dấu, đúng font.
- [ ] Không đứng hình quá 3 giây, không im lặng hoàn toàn quá 1 giây.
- [ ] Bong bóng, thẻ, con dấu biến mất đúng lúc, không kẹt sang cảnh sau.
- [ ] Lời nói rõ từng tiếng trên nền nhạc; tiếng cười đến sau câu gây cười.
- [ ] Cảnh chính đúng tình huống hội thoại của bài; kiểu kể, trò đùa, hook khác các tập gần đây.
- [ ] Có logo và website Vinamex HR; không còn dấu vết của kênh mẫu.
- [ ] Câu đúng đúng ngữ pháp, đúng mức lịch sự với người đối thoại; bản dịch sát nghĩa.
- [ ] Cảnh chốt có dòng nguồn Irodori.
- [ ] `ffprobe`: 1080×1920, 30 hình/giây, có tiếng.
