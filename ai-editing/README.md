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

## Tập có nhân vật robot 3D
Tập mẫu là `RobotEpisode` (「いいです」). Xem trước bằng `npm.cmd run studio`, xuất video bằng:

```powershell
npx.cmd remotion render RobotEpisode out/robot-iidesu.mp4 --gl=angle
```

- Lời thoại và giọng: `episodes/iidesu.json`. Sửa xong thì tạo lại giọng (cần mạng):
  `.venv\Scripts\python.exe scripts\voice.py episodes\iidesu.json`. Mốc hình tự khớp theo độ dài giọng.
- Nhân vật: `src/robot/Robot.tsx` (biểu cảm, tay, cúi chào). Bối cảnh: `src/robot/Office.tsx`.
- Kịch bản hình, chữ trên thẻ: `src/RobotEpisode.tsx`. Logo trên bụng: `public/robot/`.
- Máy không có card đồ hoạ thì thay `--gl=angle` bằng `--gl=swangle`; dựng sẽ chậm hơn nhiều.
