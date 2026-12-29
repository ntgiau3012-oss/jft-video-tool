# Cú pháp kịch bản

Mẫu đầy đủ: `xaxu/episodes/mau-truoc-khi-bay.json` (chỉ dùng cảnh mẫu, nên chép từ đây). `hoi-that-dap-that.json` có cảnh vẽ riêng trong `template/vui.js`, gắn với đúng các từ trong lời thoại đó; muốn cảnh cầu kỳ hơn thì xem cách viết ở đấy.

## Đầu tệp
`slug` (trùng tên tệp), `"style":"vui"`, `logo`, `contact` {name, phone viết cách nhóm}, `series` (tên chương trình, tối đa khoảng 30 ký tự), `note`, `voices`: giữ nguyên như mẫu.

## Cảnh (`scenes[]`)
| Khóa | Ý nghĩa |
|---|---|
| `id` | tên ngắn không dấu, mỗi cảnh một tên |
| `title` | tiêu đề phía trên khung (khi không có `ask`) |
| `ask: 1` | câu đầu là câu hỏi của Huy: hiện trong bong bóng phía trên suốt cảnh, không hiện lại ở phụ đề |
| `color` | nền: `vang` `xanh` `luc` `cam` `tim` `hong`; bỏ trống thì tự luân phiên |
| `vo` | lời thoại: `{"v":"mai" hoặc "huy","t":"..."}` |
| `shots` | hình cho từng câu, đúng thứ tự `vo`; `{}` = để mặc định |
| `post` | giây nghỉ cuối cảnh; cảnh cuối nên 2 giây trở lên để kịp lưu số |

**Lời thoại:** `*từ nhấn*` tô màu; `{chữ hiện|cách đọc}` cho số, tên riêng, tiếng Nhật, ví dụ `{190.000|một trăm chín mươi nghìn} yên`, `{HR|hát rờ}`. Phụ đề tiếng Nhật không có khoảng trắng nên để trong một cụm ngắn. Mỗi câu 4–14 từ; dài hơn thì phụ đề thành ba dòng.

## Hình cho từng câu (`shots[]`)
| Khóa | Ý nghĩa |
|---|---|
| `bg` | bối cảnh; bỏ trống = nền tia màu |
| `who` | `mai` `huy` `both` `none`; mặc định là người đang nói |
| `pose` | `point` `left` `up` `wave` `hip` `cheer` `joy` (kèm pháo giấy) `worry` `oops` (đổ mồ hôi) |
| `wear` | Mai mặc `xuong` (đồ xưởng, mũ) `dong` (đồ mùa đông), `holy` (đồng phục hộ lý) hoặc `yta` (áo trắng, ống nghe) |
| `ba` | `1` = thêm bà cụ ngồi xe lăn cạnh Mai; có `bubble` thì bong bóng là lời bà. Không dùng với `num`, `items` |
| `big` | chữ lớn, `A|B` = hai dòng; `color`: `hong` `vang` `luc` `xanh` `cam` `den` |
| `num` | số đếm chạy: `{"to":190000,"pre":"≈","unit":"yên/tháng, chưa trừ","step":1000,"key":"190"}`; `plain:1` = không chấm hàng nghìn |
| `items` | 1–4 thẻ đánh số: `"CHỮ"` hoặc `{"t":"CHỮ","s":"ghi chú nhỏ","key":"từ"}` |
| `bubble` | bong bóng tiếng Nhật: `{"jp":"...","vn":"..."}` |
| `vs` | hai thẻ so sánh THỰC TẬP SINH – IKUSEI SHURO: `{"h":"CHỦ ĐỀ","l":["CHỮ LỚN","ghi chú"],"r":[...],"lk":"từ","rk":"từ","hot":"r"}`; `A\|B` = hai dòng, thiếu một bên thì hiện dấu hỏi. Lặp `vs` ở câu sau để thẻ cũ giữ nguyên |
| `tag` | nhãn dưới chữ lớn; `tagc` màu, `tagkey` |
| `src` | dòng "Nguồn: ..." cuối khung; dùng cho mọi con số thống kê |
| `fx: "giay"` | thêm pháo giấy |

`key` là đầu một từ **có trong câu đó** (theo chữ hiện): hình bật lên đúng lúc đọc tới từ ấy. Không tìm thấy thì hiện theo thứ tự.

`num` và `items` đưa nhân vật xuống góc dưới. Không dùng chung `num`, `items` và `bubble` trong một câu; `big` một dòng kết hợp được với từng loại, nhưng với `items` thì tối đa 3 thẻ.

**Bối cảnh:** `fuji` `sky` (thành phố, tháp) `street` `train` `factory` `market` (siêu thị) `room` (phòng trọ) `pho` (bàn ăn; hợp nhất với `who:"none"`) `konbini` `sakura` `hanabi` (lễ hội) `koyo` (lá đỏ) `snow` `vien` (viện dưỡng lão) `benhvien`.

## Cảnh cuối
`"id":"contact"`, không khai báo `shots`: câu 1 mời đăng ký, câu 2 đọc số (chia đúng các nhóm trong `contact.phone`), câu 3 tùy chọn của Huy. Chép từ mẫu.

## Ý tưởng tập tiếp theo
Trước khi bay; tháng lương đầu tiên; một ngày ở xưởng thực phẩm; học tiếng từ số 0; chọn đơn hàng; phân biệt công ty có phép và môi giới; ba điều ước gì biết sớm; về nước rồi làm gì.
