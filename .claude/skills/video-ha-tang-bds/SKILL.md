---
name: video-ha-tang-bds
description: Làm video dọc 1080×1920 về bất động sản và hạ tầng bằng bản đồ vệ tinh, cảnh 3D, giọng đọc tiếng Việt, phụ đề karaoke. Dùng khi người dùng muốn làm hoặc sửa video giới thiệu tuyến metro, cao tốc, vành đai, khu công nghiệp, khu vực; hoặc video chào bán lô đất, đất nền có mô phỏng xây nhà ở, quán cà phê, khách sạn, phòng trọ, cửa hàng trên lô đất.
---
# Video hạ tầng – bất động sản

Mã nguồn ở `bds/` (trong kho mã, hoặc thư mục `bds/` nằm cạnh tệp này nếu cài từ gói zip: chép nó ra thư mục làm việc rồi chạy). Cài: `pip install -r bds/requirements.txt`, cần Node, Playwright + Chromium, ffmpeg. Một tập = `bds/episodes/<tên>.json` (kịch bản) + `<tên>.geo.json` (vùng bản đồ). Mẫu chuẩn:
- `metro-2s`: giới thiệu một tuyến.
- `metro-cu-chi`: so sánh nhiều tuyến và nhiều xã trên bản đồ.
- `vanh-dai-3`: chủ yếu là ảnh và cảnh quay thật, xen bản đồ vệ tinh mới.
- `tam-nhin-100-nam`: đọc một đồ án quy hoạch: trích trang quyết định có tô vàng, bản đồ tô màu theo xã, ảnh và cảnh quay thật.
- `san-bay-long-thanh`: phân tích một tin lớn, có mô hình 3D cả sân bay (máy bay cất cánh, nhà ga, ranh dự án).
- `tod-ben-thanh-thai-my`: video dài 4–5 phút về các khu TOD, có biểu đồ, so sánh với Nhật và khối nhà giả định quanh ga.
- `ben-thanh-can-gio`: video 6 phút về đường sắt tốc độ cao, có tàu, cầu dây văng, đào hầm TBM, đúc và lao dầm bằng 3D.
- `lo-dat-mau`: chào bán lô đất, mô phỏng công trình giả định.

## Phong cách
- Nền vệ tinh sáng ban ngày, trời xanh có mây; xanh tuyến `#3b7dff`; vàng nhấn `#ffb31a`; đỏ khoanh/ghim `#e5263b`.
- Tiêu đề: League Gothic in hoa; chữ viết tay: Great Vibes; phụ đề và ghi chú: Montserrat. Cả ba có đủ dấu tiếng Việt.
- Giọng mặc định (người dùng đã chốt): `vi-VN-NamMinhNeural` +16%, tự áp dụng khi tệp tập không ghi `voice`. Không tự đổi giọng nếu người dùng không yêu cầu. Khi được yêu cầu: giọng nữ `vi-VN-HoaiMyNeural`, hoặc kiểu bản tin `"voice":{"style":"tin-tuc"}` (thông số ở `STYLES` trong `bds/build.py`; nghe thử: `python3 tools/voice_test.py OUTDIR "câu đọc"`). Không sao chép (clone) giọng người khác từ video có sẵn; chỉ dùng giọng thu của chính người dùng hoặc người đã đồng ý. Kèm theo nhạc tự tạo 104 BPM, tự nhỏ khi có giọng; −12 LUFS (người dùng đã hai lần yêu cầu giọng to hơn: tập mới đặt `"lufs":-10`, `"music_gain":0.24`, `"vo_gain":2.0` và chuỗi `af` như `ben-thanh-can-gio.json`).
- Mặc định 65–85 giây, 10–13 cảnh; người dùng muốn "càng chi tiết càng tốt" thì 4–5 phút, khoảng 22 cảnh. Hook 3D → tư liệu → toàn tuyến → bay dọc tuyến → số liệu → trạng thái pháp lý → câu hỏi bình luận.

## Quy trình
1. **Tìm số liệu**: kiểm tra tin trong 2 tuần gần nhất trước khi chốt trạng thái dự án; mỗi con số cần một nguồn đọc trực tiếp được. Ghi rõ "đề xuất / tham vấn / đã phê duyệt / đã khởi công". Nguồn vênh nhau thì ưu tiên hồ sơ chính thức và báo cho người dùng.
2. **Tư liệu**: tải ảnh gốc, sơ đồ, chụp bài báo vào `bds/assets/<slug>/`. Luôn hiện nguồn trên hình (`src`), không xóa logo báo. Không dựng ảnh giả làm tài liệu thật.
3. **Bản đồ**: viết `.geo.json`, rồi
   `python3 tools/fetch_geo.py episodes/x.geo.json GEO data/<slug>` → `python3 tools/prep_geo.py GEO data/<slug> episodes/x.json episodes/x.geo.json`.
   Đối chiếu chiều dài tuyến in ra với số báo nêu. Đặt `stations[].km` theo giao lộ có thật. Chạy lại `prep_geo.py` khi đổi `props`.
4. **Xem trước**: `python3 build.py episodes/x.json ../work/<slug>` → `node tools/check_safe.js ../work/<slug>` phải báo "Đạt" → `PREVIEW=3,12,25 ./make.sh episodes/x.json` → `python3 tools/mock_tiktok.py ../work/<slug> OUT.jpg` để nhìn chữ dưới giao diện TikTok. Xem đủ mọi cảnh.
5. **Render**: `JOBS=4 ./make.sh episodes/x.json` → `output/<slug>.mp4`. Chạy nền: video 4:43 mất khoảng 22 phút với 4 nhân; tập nhiều cảnh 3D nặng (6 phút, `hsr.js`) mất gần 2 giờ, đặt giới hạn chạy nền 2 giờ. Ngắt giữa chừng thì chạy lại lệnh cũ là tiếp tục; đổi nội dung thì khung cũ tự bị bỏ.
6. **Kiểm tra bản cuối**: âm lượng khoảng −12 LUFS, đỉnh không quá −1 dB (`ffmpeg -af ebur128=peak=true`); độ sáng trung bình từ 110/255; chạy `mock_tiktok.py` trên tệp mp4.
7. **Giao**: gửi bản nén khoảng 4,5 Mbps (`-b:v 4500k -maxrate 7000k`, 4:43 ≈ 167 MB) cùng ảnh bìa 9:16 và 4:5. Bản gốc chỉ nằm trên máy tạm, nói rõ cho người dùng. Ghi nguồn vào `<tên>.sources.md`, đánh dấu số liệu chỉ đọc được qua kết quả tìm kiếm.

## Kịch bản (JSON)
- `vo`: lời đọc; `{chữ hiện|cách đọc}` khi số/ký hiệu cần đọc khác, ví dụ `{2S|hai ét}`.
- Mốc `at`/`out`: số giây trong cảnh, `"s1"` (đầu câu 1), `"s1e"` (cuối câu 1), `"s1+0.4"`, `"end-1"`.
- `cam`: `ride` (km, back, side, up, ahead, ts, ty) bay dọc tuyến; `map` (c hoặc km, h, tilt, az) nhìn bản đồ. Khung hình rộng ≈ 0,48×h, cao ≈ 0,85×h.
- `els[].t`: `title` `count` `label` `pin` `line` `area` `wall` `dots` `ring` `mini` `north` `dim` `doc` (ảnh + `hl` tô vàng + `bx` khoanh đỏ + `pan`) `src` `stat` `clip` (ảnh/video toàn khung: tách khung jpg vào thư mục, đặt `dir`, `n`).
- `props`: `depot`, `kcn` (km, off: + bên phải / − bên trái hướng đi, w, d). `train`: {from,to} km.

- Tuyến khác trên bản đồ: `line` + `pts` [[kinh độ, vĩ độ],...] và màu `c`: b xanh, y vàng, w trắng, r đỏ, g lục, c lơ, p hồng. Hướng tuyến chưa công bố thì vẽ khái quát và ghi "minh họa". `area` nhận `a` (độ đậm viền).

## Ảnh và cảnh quay thật toàn khung
- Người dùng muốn "chân thật" thì ưu tiên kiểu này thay cho cảnh 3D: `{"t":"media","img":"assets/<slug>/a.jpg","pan":[0.2,0.6]}`; `pan` là vị trí khung nhìn đầu và cuối (0 trái, 1 phải), `zoom`, `dark` (0–1, làm tối khi đặt số liệu lên trên).
- Clip: tách khung 30 hình/giây vào `assets/<slug>/ten/0001.jpg...`, khai báo `"dir":"assets/<slug>/ten","n":250`. Cắt sẵn 1334×1440.
- Mỗi ảnh `a.jpg` (hoặc thư mục `ten`) cần thêm `a_b.jpg` (`ten_b.jpg`) 54×96 đã làm nhòe để làm nền.
- Ảnh nên cao từ 1300 px; ảnh nhỏ (720 px) thì dùng `doc` dạng thẻ. Luôn ghi ngày chụp và tác giả bằng `src`.
- Nhiều bài Tuổi Trẻ có tệp mp4 trong thuộc tính `data-vid`.
- Tập không có cảnh 3D: đặt `"light":true` trong tệp geo để bỏ qua nhà, cây, đường; chọn cảnh Sentinel-2 mới nhất ít mây để thấy hiện trạng công trường.

## Tông sáng (bắt buộc)
- Người xem xem trên điện thoại ngoài trời: mặc định là ban ngày, trời xanh, bản đồ sáng. Không phủ lớp tối lên hình; chữ dễ đọc nhờ viền xanh đậm, không nhờ nền tối.
- Ưu tiên ảnh chụp ban ngày; tránh ảnh đêm và `dark`. `mapBright` để 1.
- Sau khi render, đo độ sáng trung bình các khung hình: nên từ 110/255 trở lên.

## Lô đất (`props` loại `lots`)
```json
"rail": false,
"props":[{"type":"lots","km":26.0,"off":300,"road":8,"lots":[{"id":"A0","w":10,"d":25},{"id":"A1","w":12,"d":25}]}]
```
- `w` = ngang, `d` = sâu (mét), `road` = bề rộng đường trước đất. Các lô xếp cạnh nhau, dọc mặt đường.
- Vị trí: `km` + `off` (trong khoảng 900 m quanh trục đường của tệp geo), hoặc `geo:[kinh độ, vĩ độ]` + `az` (hướng mặt tiền: 0 bắc, 90 đông, 180 nam, 270 tây). Muốn vẽ sẵn nhà xung quanh có thật thì chọn `start`/`end`/`roads` trong tệp geo là con đường gần lô đất. `context:false` tắt nhà mẫu hai bên.
- `rail:false` bỏ cầu cạn metro. Luôn tắt nếu nơi đó chưa có metro, tránh gây hiểu nhầm.
- Camera: `{"k":"lot","lot":"A1","az":-30,"r":45,"up":26,"ty":5}`; az 0 nhìn thẳng mặt tiền; r khoảng cách, up độ cao, ty độ cao điểm nhìn (số âm đẩy lô đất lên cao trong khung).
- `{"t":"lot","lot":"A1"}`: viền sáng, kích thước, diện tích. Tắt sớm (`out`: 0.8) khi bắt đầu xây.
- `{"t":"build","lot":"A1","use":"cafe","at":0.15,"dur":1.9}`: công trình mọc lên. `use`: `biet-thu`, `nha-pho`, `cafe`, `khach-san`, `nha-tro`, `cua-hang`; `floors` đổi số tầng (nha-pho, khach-san, nha-tro). Muốn giữ công trình sang cảnh sau thì khai báo lại với `dur:0`. Mẫu mới: thêm hàm vào `USES` trong `template/lots.js`.
- Cảnh lô đất đặt `"shadow":75` để bóng đổ sắc nét. Thêm/đổi `lots` thì chạy lại `prep_geo.py` để dọn nhà và cây trên nền đất.
- Hỏi người dùng trước khi làm: ngang, sâu, vị trí, hướng, bề rộng đường, loại đất và quy hoạch, giá (nếu muốn nêu), ảnh hoặc clip thật.
- Luôn ghi "công trình giả định". Không nói được phép xây, số tầng, khả năng tăng giá hay khoảng cách tới metro nếu chưa có giấy tờ hoặc số đo. Lô mẫu phải ghi là lô mẫu.

## Liên hệ
- Tên Facebook đặt trong `bds/contact.json`: `{"facebook":"Tên hiển thị","url":"link trang","phone":"số"}` (không đưa lên git). Có tệp này thì mọi video tự hiện tên góc trên bên trái (y 190; xem lại có chạm thanh tìm kiếm hoặc tiêu đề không).
- Thẻ cuối video: phần tử `{"t":"contact"}`; có `url` thì tự tạo mã QR, có `phone` thì hiện số. Giữ thẻ ít nhất 5 giây và thử giải mã QR từ khung hình trước khi giao; trong lời đọc, `@FB` được thay bằng tên. Không có tệp thì cả hai tự ẩn.

## Ảnh bìa
- Khai báo `cover` trong tệp tập phim (`t`, `tag`, `lines`, `chips`, `q`, `dy` đẩy hình nền xuống, `img` + `x` dùng ảnh thật làm nền), chạy make.sh rồi `cd bds && node cover.js ../work/<slug> ../output/bia.jpg [t]`. Ra bản 9:16 và bản 4:5 cắt giữa.
- Thử vài mốc `t`, chọn khung có tàu to, không bị chữ đè. Chỉ dùng cảnh 3D, không dùng ảnh báo.

## Đóng gói
- `cd bds && python3 tools/pack_skill.py` → `output/video-ha-tang-bds.zip` (không chứa thông tin liên hệ và ảnh báo).

## Khu TOD, biểu đồ, cảnh 3D chân thực
- Khối nhà TOD giả định: khai báo `tod` trong tệp tập, chạy `python3 tools/prep_tod.py GEO data/<slug> episodes/x.json episodes/x.geo.json`. Công cụ chỉ đặt nhà trên ô đất trống (không đè nhà, đường, nước có thật). Trong cảnh: `{"t":"tod","st":"S11","at":1,"dur":3}`; `dur:0` = đã mọc sẵn. Luôn ghi "giả định, chưa có đồ án được duyệt".
- Vòng bán kính quanh ga: `area` với `km` (hoặc `geo`) + `rad` (mét).
- Biểu đồ cột: phần tử `bars`. Xem mẫu ở cảnh `do` của `tod-ben-thanh-thai-my`.
- `railFrom`: km bắt đầu có cầu cạn. Ga ngầm ghi `u:1` để không dựng ga nổi.
- Cảnh 3D nhìn từ rất cao: đặt `high` cho cảnh. `shadowMap: 4096` cho bóng đổ nét.
- Không có ảnh thật đúng nơi được nhắc thì ghi rõ ảnh chụp ở đâu, hoặc vẽ sơ đồ và ghi "minh họa".

## Vùng an toàn TikTok (bắt buộc, người dùng đã yêu cầu)
- Trên điện thoại 19,5:9, TikTok phóng video đầy màn hình và cắt khoảng 54 px mỗi bên; thanh tìm kiếm che tới y 223; cột nút che từ x 905 khi y > 1000; tên kênh và mô tả che từ y 1650.
- Vẫn xuất 1080×1920, hình nền tràn khung. Chữ thì `engine.js` (hằng `SAFE`) tự dồn vào vùng nhìn thấy: tiêu đề từ y 245, rộng tối đa 880; thẻ số, biểu đồ, nguồn, phụ đề trong x 90–890; ghi chú và ghi công ngay dưới phụ đề. Không đặt thứ quan trọng của bản đồ (điểm đầu, cuối tuyến) sát mép: để cách mỗi bên ít nhất 60 px.
- `check_safe.js` dò chữ bị che, bị cắt và đè nhau ở cuối mỗi câu đọc.

## Lưu ý
- Cần mạng tới `speech.platform.bing.com`, `*.amazonaws.com` và các trang báo muốn trích.
- Wikimedia Commons hay trả lỗi 429 khi tải ảnh gốc: chờ đúng thời gian máy chủ báo, không gọi dồn. Không được thì lấy ảnh báo ở các trang được phép (`cdn2.tuoitre.vn`, `images2.thanhnien.vn`, `cafefcdn.com`).
- Bản đồ có dải đen hoặc mảng một màu ở mép: thiếu cảnh Sentinel-2. Đặt thêm cảnh ngày khác lên đầu danh sách `sat` trong tệp geo để lấp chỗ trống.
- Ảnh gốc không lên git nên phiên sau không có: ghi link từng ảnh vào `<tên>.sources.md` để dựng lại được.
- Mô hình riêng của tập khác nằm ở nhánh chưa gộp: khu đô thị 3D `claude/beautiful-clarke-6upg6m`, sân vận động `claude/confident-ride-xdjeai`, cầu đi bộ `claude/dreamy-pascal-npq0x6`, mở rộng đường `claude/vibrant-planck-hx9ooa`. Cần thì lấy từ đó, giữ phần vùng an toàn của bản này.
- Cảnh 3D là mô phỏng: giữ dòng ghi chú "minh họa" ở chân hình.
- Ảnh báo có bản quyền: nhắc người dùng xin phép hoặc thay ảnh tự chụp trước khi chạy quảng cáo.

## Cảnh sân bay 3D
- Tập có `"airport": true` và tệp `data/<slug>/airport.json` do `tools/prep_airport.py INFRA.parquet BUILDING.parquet OUT.json` tạo (dữ liệu Overture: base/infrastructure, buildings/building). Tệp công cụ đang đặt mốc cho Long Thành; mái nhà ga trong `template/airport.js` cũng dựng riêng cho Long Thành.
- Camera: `{"k":"air","x":0,"z":-60,"r":720,"up":260,"az":25,"ty":15}`, mét. Gốc ở giữa mặt trước nhà ga; x dọc nhà ga, z âm ra đường băng. az 0 nhìn từ phía đường vào, 180 nhìn từ phía đường băng, 270 nhìn dọc đường băng.
- Trong cảnh: `"fly":[{"kind":"takeoff|land|taxi|cruise",...}]` máy bay chuyển động; `"border":{"at":1.6,"dur":2.4}` vẽ ranh dự án; `"shadow"`, `"sunAt":[x,z]` chỉnh vùng đổ bóng. Nhãn gắn vào mô hình: `"air":[x,y,z]`.
- Luôn ghi "Mô phỏng 3D" trên cảnh dựng, và nói rõ phần nào là minh họa.

## Đường sắt tốc độ cao 3D (`template/hsr.js`)
- Bật bằng khóa `hsr` trong tệp tập (xem `ben-thanh-can-gio.json`): `portal`, `deck`, `bridge`, `station`, `depot`, `sets`. Cầu cạn, cột điện, cầu dây văng, ga mái vòm, depot và tàu 7 toa tự dựng theo tuyến.
- Tuyến không trùng đường có sẵn: trong `.geo.json` khai báo `path` (các điểm kinh độ, vĩ độ) và `smooth` thay cho `roads`.
- Sân khấu cắt lớp: `"set":{"n":"tbm|ga|dam|lao",...}` trong cảnh; `stage` nhận mốc như `"s1+0.5"`. Camera: `{"k":"set","x","z","r","up","az","ty"}`; đi theo tàu: `{"k":"tr","back","side","up","tb","ty"}` (back âm là đứng phía trước đầu tàu).
- Phần tử mới: `rows` (danh sách hai dòng, màu g/o/b/r), `profile` (cắt dọc tuyến, số liệu của tuyến này nằm trong mã), `dim3` (đường kích thước gắn vào mô hình; `on:"tr"` để gắn vào tàu), `auth` (quãng đường tàu được phép chạy).
- Trang báo nén brotli (znews.vn): tải bằng `curl --compressed -H 'Accept-Encoding: gzip'`.
