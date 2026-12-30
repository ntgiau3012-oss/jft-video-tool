# Dựng cảnh 3D

`lib3d.py`: đồ vật. `street.py`: đường phố, chuyển động, máy quay. Đơn vị mét; đường chính dọc trục y, xe đi về +y ở phía x dương.

## Đường phố: `S=Street(half=7, walk=4, y0, y1)`
Khai báo hết rồi mới gọi `S.build(seed, nohouse, notree)`; vỉa hè, bó vỉa bo góc, nhà, cây, cột điện tự né lòng đường.
- `side_road(y, bên, w)` bên: 1 phải, −1 trái, 0 cả hai. `roundabout(y, ri, ro)`. `bay(x0,x1,y0,y1)` khoét chỗ đỗ xe vào vỉa hè.
- Vạch: `solid`, `dash`, `zebra`, `rect`, `arrow`; màu `W_` trắng, `Y_` vàng. Thêm khoảng vào `S.cut` để vạch dọc tự ngắt.
- `notree=[(bên, y, bán kính)]` giữ khoảng trống quanh biển báo. `nohouse=[(x0,y0,x1,y1)]`.

## Đồ vật
- `Car(màu, 'sedan'|'suv', plate, tap_lai=True)` (`tap_lai` tự gắn 2 biển xanh đúng mẫu Nghị định 94/2026; đừng tự chế hộp chữ trên nóc), `Truck(màu)`, `Bike(màu, shirt, helmet)`, `Person(áo, quần, kid=True, hat=True)`, `house(seed)`, `tree(seed)`.
- Biển số xe để dạng `30A-000.00`, tránh trùng xe có thật.
- `sign(SIGN('P102'), (x,y,.13), góc, rộng, cao, sub=...)` trả về tâm biển để gắn nhãn. Góc 0: người đi về +y đọc được; −π/2: người đi về +x; π/2: người đi về −x; π: người đi về −y. Biển phóng to khoảng 1,3 lần thật để đọc được trên điện thoại.
- `Mover(vật, điểm, [(giây, quãng đường)], hold=False)`: xe tự bẻ lái, nghiêng, quay bánh, bật đèn phanh. `hold=False` thì ẩn ngoài khoảng giờ. `m.lamp=lambda t: dict(right=...)` cho xi nhan (`left`, `right`).
- `Chevrons(điểm, màu, từ, tới, tắt)`: mũi tên trên mặt đường hiện dần.
- Vật mới: ghép khối bằng `Build()` (`box`, `cyl`, `capsule`, `ball`, `rings`) rồi `obj(B.mesh('tên'), vị trí, bevel=.02)`. Thử riêng bằng `tools/test_asset.py`.

## Xe và người thật: `xehoi.py`, `nguoi.py`
`lib3d` đã nối sẵn, cứ gọi `Car(...)`, `Person(...)` như cũ.
- Xe 4,40×1,79×1,47 m, trục cơ sở 2,68 m; `trong=True` thì kính trong, thấy nội thất. Bộ phận rời (gương, tay nắm) dùng sơn `son(màu, True)`.
- Người lấy từ mẫu cơ thể MakeHuman (CC0) trong `nguoi/`: `nam` 1,70 m, `nam2`, `nu`, `embe`. `Person(..., nu=True)`, `ten='nam2'`. Đặt tư thế riêng: lớp `Nguoi` (`fk, chi, huong, tay, chan, dui`, rồi `ve()`). Tạo lại dữ liệu: `tools/make_people.py`.
- Người ngồi trên `Bike` vẫn là khối kiểu cũ: cận cảnh xe máy thì làm lại trước.
- Thử: `tools/test_xe.py OUT t,s,h`, `tools/test_nguoi.py OUT di,be,mat`, ghép xem bằng `tools/ghepanh.py`.

## Đường xe trong hình hẹp: `duongxe.py`
`LoXe(điểm bánh sau)`: `.pose(d)` trả tâm xe, góc thân, góc bánh (dương = trái). `tich(bảng đánh lái)` lăn bánh theo vô lăng, `ho(...)` đo khoảng hở 4 bánh tới vạch (âm là đè). Tính hở trước, rồi mới viết lời về khoảng cách. `lo4()` là lộ trình bài 4. Vô lăng: `X.pose(..., steer=st, vl=-st*12.3)`.

## Khoang lái: `cabin.py`
Dây an toàn (`day=1`) tự nằm sát ngoài áo: luôn soi một khung nhìn từ ngoài vào để chắc là thấy dây. `vl` là góc vô lăng, hai tay tự kéo đẩy theo.
`X=Khoang('05')`, mỗi khung gọi `X.pose(tâm, góc, quãng đường, ...)` với `day, so, phanhtay, con, phanh, ga, xn` từ 0 tới 1, `nhay`, `den='xanh'`, `man='tên màn hình'` (tạo bằng `X.man(...)`), `tayP`/`tayT` là thế tay `volang, keo, canso, phanhtay, xinhan` hoặc `(thế A, thế B, 0..1)` để chuyển. Xem hàm `tay()` trong tập mẫu. Góc cận đã thử (tọa độ theo xe): khóa dây (.08,.18,1.02); chân côn, phanh (−.43,.50,.61); cần số (.33,−.04,1.03); phanh tay (.36,.10,1.0); cần xi nhan (−.69,.10,1.04); màn hình + đèn (−.03,.08,1.15).
- Thử thế tay mới: `tools/cabview.sh OUT so,pt,xn` (góc khai trong `tools/test_cabin.py`).
- Trong xe tối hơn ngoài trời: `EXPO(t)` nâng phơi sáng khoảng +0,5 khi máy quay ở trong. `clip_start=.03`.
- Ra vào xe qua cửa kính bên, tránh gương và đầu người lái. Đừng vào qua kính lái rồi quay đầu 180 độ: máy sẽ chui qua màn hình và táp-lô. Từ cửa kính trái xuống bàn đạp: chép dãy mốc của cảnh `giam` trong tập 2.
- Góc mắt người lái nhìn gương trái (canh vạch): (−.36,−.24,1.235) nhìn tới (−1.0,.62,.98), ẩn đầu người lái (`X.hd`) trong đoạn đó.
- Cho thấy lỗi thí sinh: dùng xe thứ hai (xe 07) làm sai ở phần dặn lỗi, xe chính luôn làm đúng.

## Sân sát hạch: `sahinh.py`
`S=San(SIGN)` dựng đủ 11 bài, vạch, bảng tên bài, biển, dốc, đèn, đường ray, nhà điều hành. Vạch xuất phát y=0, xe ở x=1,75 chạy lên +y; vạch dừng bài 2 ở y=20; tâm xe tới thanh cản trước 2,2 m. Xem sân: `tools/sanview.sh OUT "cao,xp do,ga"`.
- Trên dốc: xe `pose((x,y,cao), ..., doc=góc)`, lấy cao và góc bằng `mat_doc(y)`; máy quay theo xe dùng hàm `l` đã xoay theo dốc, vật trên mặt dốc dùng `h(x,y,cao)` (xem tập 3).
- Chuyển chân giữa hai bàn đạp: `chanP=('phanh','ga',0..1)`.

## Tiếng và chữ cho bài thi
Cảnh `"loa": 1` trong `script.json` đọc bằng giọng `loa`, lọc như loa trên xe, phụ đề vàng. SFX: `bingbong, tach, keoday, gat, vaoso, phanhtay, role`; `ENG=[(giây, vòng tua, độ to)]` là tiếng máy; `NHAC` độ to nhạc. Lớp chữ `clock`: đồng hồ 20 giây, đổi bằng `lim=30`; `table` nhận `-5`, `LOẠI` thay cho hình biển.

## Máy quay: `Camera([(giây, vị trí, điểm nhìn, góc mở)])`
- Giây lấy theo lời: `T('cảnh', câu, end, d)`. Mỗi ý hai mốc gần giống nhau (đầu và cuối đoạn giảng) thì máy quay đứng gần yên; khoảng giữa hai ý chính là cú lướt.
- Khung dọc chỉ rộng khoảng 27° khi góc mở 46°: vật muốn thấy cùng lúc phải nằm trong ±12° quanh hướng nhìn. Cận biển: cách 9–11 m, lệch sang trái biển 2–3 m, cao 2,6 m.
- Biển nên nằm ở y 35–55% khung hình, dưới thẻ chữ. Biển bị thẻ che thì **nâng** z của điểm nhìn.
- Bám xe: vị trí là hàm `lambda t: (...)`.

## Ánh sáng
Nắng từ phía tây nam (`setup(sun=(52,-130))`): mặt biển quay về −y và −x sáng đẹp, quay về +x bị tối. Đặt nhánh đường có biển cần cận ở phía hợp lý.

## Lỗi đã gặp
- Hai xe chồng nhau khi cùng làn khác tốc độ: kiểm tra ở các mốc xem trước, nhất là lúc xe dừng chờ.
- Đường bay máy quay đi xuyên nhà: nâng z trên 16 m khi vượt qua dãy nhà.
- Lỗi giữa cú lướt (bay xuyên tán cây, sát nóc xe) không lộ ra ở mốc câu đọc: soi cả đoạn bằng `tools/sweep.sh <tên> "3:7 12:16" 0.4`. Chữa bằng cách thêm một mốc máy quay vòng qua lòng đường, rồi xóa và dựng lại các khung từ mốc liền trước tới hai mốc sau.
- Nhãn chỉ vào người hoặc xe đang di chuyển: neo bằng hàm theo thời gian (`lambda t:(*M.path.at(M.d(t)),1.25)` với `M` là `Mover`), không dùng điểm cố định; đặt nhãn sao cho không che biển trên xe.
- `Path` cua gấp với bán kính nhỏ làm mũi tên chồng lên nhau: dùng r ≥ 3.
- Biển báo lấy từ gói npm `@road-signs/vn` (hình của Wikimedia Commons), chỉ đọc như dữ liệu. Tìm số hiệu: `python3 tools/get_signs.py tim 505`. Biển đã lấy nằm trong `laixe/signs`.
- Bước ghép chữ báo `source image cannot be decoded`: thiếu một biển có tên trong `script.json` (`grid`) hoặc bảng nhớ nhanh. Lấy thêm biển đó. `ov.jpg` lúc này vẫn là ảnh CŨ, đừng duyệt nhầm.
- Một số hiệu có nhiều hình: S.505a đổi hình xe theo loại xe được áp dụng, tệp gốc vẽ xe tải. Lời nói "ô tô con" thì dùng `S505a-oto-con`. Luôn so hình với lời.
- Điểm neo của nhãn phải là chỗ nhìn thấy được ở mốc đó; neo xuống mặt đường sau một chiếc xe thì nhãn thành chỉ vào xe.
- Mặc định dựng 648×1152, 24 khung/giây rồi phóng lên 1080×1920; chữ vẫn vẽ ở 1080×1920 nên nét.
- Ảnh ra màu hồng: tiến trình khác đang ghi dở tệp ảnh. `lib3d` đã ghi tệp tạm rồi đổi tên; ảnh mới cũng lưu qua `Image.save`.
- Cảnh góc nhìn người lái: ẩn `X.hd` tới khi máy ra HẲN ngoài cửa, không thì lướt xuyên mặt.
- Dịch vụ giọng đọc đôi khi treo: `build.py` tự gọi lại, câu nào xong được giữ.
- Tên trong `scene.py` không đặt trùng biến có sẵn (`T`, `S`, `SIGN`, `TOTAL`, `R_`, `W_`, `Y_`).
