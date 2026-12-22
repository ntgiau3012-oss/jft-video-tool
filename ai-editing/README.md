# Bộ công cụ dựng video: Remotion + Whisper + FFmpeg

## Cài trên Windows
Mở PowerShell trong thư mục này rồi chạy:

```powershell
powershell -ExecutionPolicy Bypass -File setup.ps1 -Target "D:\AI Editing"
```

Bỏ `-Target` thì script tự tìm thư mục `AI Editing` trên ổ D. Script chỉ cài phần còn thiếu
(Node.js, Python 3.12, FFmpeg qua winget), đặt bộ công cụ vào `<dự án>\video-tools`,
rồi tự kiểm tra toàn tuyến. Windows có thể hỏi quyền quản trị khi cài phần mềm.

## Dùng (trong thư mục `video-tools`)
1. Tách phụ đề: `npm.cmd run transcribe -- "D:\duong-dan\video.mp4" small vi`
   Model: `tiny`, `base`, `small` (mặc định), `medium`, `large-v3`. Ngôn ngữ: `auto`, `vi`, `ja`, `en`.
2. Sửa chữ nếu cần trong `public/captions.json`.
3. Xem trước: `npm.cmd run studio`
4. Xuất video 1080×1920 kèm phụ đề: `npm.cmd run render` → `out/video.mp4`

Kiểm tra lại bất cứ lúc nào: `npm.cmd run verify` (cần đổi tên `public/captions.json` nếu đang có).
Giao diện phụ đề: `src/Captioned.tsx`. Model tải về nằm trong `models/`.

`public/sample.flac` là bài diễn văn của John F. Kennedy, lấy từ bộ test của openai/whisper.
Remotion miễn phí cho cá nhân và công ty nhỏ; công ty lớn hơn cần giấy phép, xem https://remotion.dev/license.

## Series robot Vinamex theo giáo trình Irodori
Mỗi tập là một tệp trong `episodes/`. Quy chuẩn viết nội dung: `.agent/skills/video-editor/SKILL.md` ở gốc repo.

```powershell
npm.cmd run next                                   # bài Irodori cần làm tiếp
npm.cmd run check -- episodes/nm-b02-mou-ichido.json
npm.cmd run episode -- nm-b02-mou-ichido --stills  # ảnh kiểm tra 12 khung
npm.cmd run hear -- nm-b02-mou-ichido              # nghe lại giọng Nhật
npm.cmd run episode -- nm-b02-mou-ichido           # xuất out/nm-b02-mou-ichido.mp4
```

Tạo giọng đọc cần mạng. Máy Linux/cloud: chạy `source scripts/cloud.sh` để cài.
Chủ đề tham khảo giáo trình Irodori của The Japan Foundation; hội thoại tự viết. Video phải phát miễn phí và giữ dòng ghi nguồn.
