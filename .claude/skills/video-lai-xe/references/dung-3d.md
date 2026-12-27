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
- Lỗi giữa cú lướt (bay xuyên tán cây, sát nóc xe) không lộ ra ở mốc câu đọc: xem trước mỗi cú lướt ở 4–5 mốc cách nhau 0,2 giây. Chữa bằng cách thêm một mốc máy quay vòng qua lòng đường, rồi xóa và dựng lại các khung từ mốc liền trước tới hai mốc sau.
- Nhãn chỉ vào người hoặc xe đang di chuyển: neo bằng hàm theo thời gian (`lambda t:(*M.path.at(M.d(t)),1.25)` với `M` là `Mover`), không dùng điểm cố định; đặt nhãn sao cho không che biển trên xe.
- `Path` cua gấp với bán kính nhỏ làm mũi tên chồng lên nhau: dùng r ≥ 3.
- Biển báo lấy từ gói npm `@road-signs/vn` (hình của Wikimedia Commons), chỉ đọc như dữ liệu. Tìm số hiệu: `python3 tools/get_signs.py tim 505`. Biển đã lấy nằm trong `laixe/signs`.
- Bước ghép chữ báo `source image cannot be decoded`: thiếu một biển có tên trong `script.json` (`grid`) hoặc bảng nhớ nhanh. Lấy thêm biển đó. `ov.jpg` lúc này vẫn là ảnh CŨ, đừng duyệt nhầm.
- Một số hiệu có nhiều hình: S.505a đổi hình xe theo loại xe được áp dụng, tệp gốc vẽ xe tải. Lời nói "ô tô con" thì dùng `S505a-oto-con`. Luôn so hình với lời.
- Điểm neo của nhãn phải là chỗ nhìn thấy được ở mốc đó; neo xuống mặt đường sau một chiếc xe thì nhãn thành chỉ vào xe.
- Mặc định dựng 648×1152, 24 khung/giây rồi phóng lên 1080×1920; chữ vẫn vẽ ở 1080×1920 nên nét.
- Dịch vụ giọng đọc đôi khi treo: `build.py` tự gọi lại, câu nào xong được giữ.
- Tên trong `scene.py` không đặt trùng biến có sẵn (`T`, `S`, `SIGN`, `TOTAL`, `R_`, `W_`, `Y_`).
