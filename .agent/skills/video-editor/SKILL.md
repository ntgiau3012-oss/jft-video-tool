---
name: video-editor
description: Quy chuẩn dựng video dọc TikTok dạy tiếng Nhật nơi làm việc cho Vinamex HR (màu sắc, font, bố cục, chuyển động, nhịp cắt, âm thanh). Dùng mỗi khi tạo, sửa, dựng hoặc kiểm tra video, thẻ chữ, phụ đề, bong bóng thoại trong dự án này, kể cả khi người dùng chỉ nói "làm tập mới" hay "dựng video".
---

# Quy chuẩn dựng video

Rút từ một video mẫu dài 32 giây, đã được duyệt ngày 2026-12-22. Đây là chuẩn mặc định.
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
| Kem | `#E4E4DA` | Lớp phủ cảnh giải thích |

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
- Cảnh giải thích: phủ kem 65–70% lên bối cảnh, thẻ rõ nét phía trên.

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
- Mốc thời gian lấy từ độ dài giọng đọc, không ép giọng theo hình.

## Âm thanh
- Giọng nói là chính, mỗi nhân vật một giọng. Không nhạc nền, trừ khi người dùng yêu cầu.
- Không để im lặng hoàn toàn quá 1 giây; đoạn danh sách phải có lời đọc hoặc tiếng động nhẹ.

## Thương hiệu
- Dùng logo Vinamex HR (`template/logo.png` trong repo jft-video-tool) và `www.vinamexhr.vn`.
- Không dùng nhân vật, tên series, tài khoản hay hình ảnh của kênh trong video mẫu. Chỉ học phong cách.

## Mã Remotion chuẩn
Dùng nguyên các thành phần dưới đây thay vì viết lại. Lưu thành `src/style.tsx` trong bộ `video-tools`
(thư mục `ai-editing` của repo) và chép `assets/fonts/` của skill này vào `public/fonts/`. Không cần mạng khi dựng.

```tsx
import type {CSSProperties, ReactNode} from 'react';
import {continueRender, delayRender, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';

const vi = 'Be Vietnam Pro';
const ja = 'Zen Kaku Gothic New';
const fontsReady = delayRender('Nạp font');
Promise.all(
  [[vi, 'BeVietnamPro-SemiBold', '600'], [vi, 'BeVietnamPro-ExtraBold', '800'], [ja, 'ZenKakuGothicNew-Bold', '700']].map(
    async ([family, file, weight]) => {
      document.fonts.add(await new FontFace(family, `url(${staticFile(`fonts/${file}.ttf`)})`, {weight}).load());
    },
  ),
).then(() => continueRender(fontsReady)); // thiếu font thì dừng dựng, không âm thầm dùng font khác

export const C = {
  red: '#D4443D', green: '#2E9C59', yellow: '#F2C443', ink: '#1F2330',
  gray: '#5A5D68', white: '#FFFFFF', mint: '#EFF9F1', cream: '#E4E4DA',
};
export const VI: CSSProperties = {fontFamily: `"${vi}", "${ja}"`, fontWeight: 800, color: C.ink};
export const JA: CSSProperties = {fontFamily: `"${ja}", "${vi}"`, fontWeight: 700, color: C.ink, fontSize: 52};

/** 0 -> ~1.2 -> 1. `at` là khung bắt đầu, tính trong Sequence hiện tại. */
export const usePop = (at = 0) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  return spring({frame: frame - at, fps, config: {stiffness: 257, damping: 14.6, mass: 1}});
};

/** Bỏ `at` để thẻ hiện sẵn từ khung 0 (dùng cho hook). */
export const Card = ({children, color = C.red, background = C.white, at, top = 304}: {
  children: ReactNode; color?: string; background?: string; at?: number; top?: number;
}) => {
  const pop = usePop(at ?? 0);
  return (
    <div style={{
      ...VI, position: 'absolute', left: 130, width: 820, top, boxSizing: 'border-box',
      background, border: `7px solid ${color}`, borderBottomWidth: 16, borderRadius: 34,
      padding: '26px 36px', textAlign: 'center', fontSize: 66, lineHeight: 1.2,
      scale: String(at === undefined ? 1 : pop),
    }}>{children}</div>
  );
};

/** `x` là tâm đầu người nói, `bottom` là y của đỉnh đầu. Tự giãn nên chữ không tràn viền. */
export const Bubble = ({children, sub, x, bottom, at, color = C.ink}: {
  children: ReactNode; sub?: string; x: number; bottom: number; at?: number; color?: string;
}) => {
  const pop = usePop(at ?? 0);
  // Tâm bong bóng được kéo vào giữa để không sát mép; đuôi vẫn chỉ đúng người nói.
  const center = Math.min(Math.max(x, 440), 640);
  return (
    <div style={{
      position: 'absolute', left: center, top: bottom - 30, translate: '-50% -100%',
      width: 'max-content', maxWidth: 800, boxSizing: 'border-box',
      background: C.white, border: `6px solid ${C.ink}`, borderRadius: 30,
      boxShadow: '0 6px 0 rgba(31,35,48,.35)', padding: '20px 36px', textAlign: 'center',
      transformOrigin: `calc(50% + ${x - center}px) 100%`, scale: String(at === undefined ? 1 : pop),
    }}>
      <div style={{...JA, color, lineHeight: 1.5}}>{children}</div>
      {sub && <div style={{...VI, fontWeight: 600, fontSize: 38, color: C.gray}}>“{sub}”</div>}
      <div style={{
        position: 'absolute', left: `calc(50% + ${x - center}px)`, bottom: -36, translate: '-50% 0',
        borderLeft: '20px solid transparent', borderRight: '20px solid transparent', borderTop: `32px solid ${C.ink}`,
      }} />
    </div>
  );
};

export const Stamp = ({text, ok, at, top = 330}: {text: string; ok: boolean; at: number; top?: number}) => {
  const frame = useCurrentFrame();
  const color = ok ? C.green : C.red;
  const pop = usePop(at);
  return (
    <div style={{
      ...VI, position: 'absolute', left: '50%', top, translate: '-50% 0', rotate: '-8deg',
      scale: String(1.75 - 0.75 * pop), whiteSpace: 'nowrap',
      opacity: interpolate(frame, [at, at + 4], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}),
      color, border: `9px solid ${color}`, borderRadius: 20, padding: '8px 36px', fontSize: 84,
      background: 'rgba(255,255,255,.88)',
    }}>{text}</div>
  );
};

export const Label = ({text, top, color = C.white}: {text: string; top: number; color?: string}) => (
  <div style={{
    ...VI, position: 'absolute', left: '50%', top, translate: '-50% 0', whiteSpace: 'nowrap',
    background: C.ink, color, fontSize: 43, borderRadius: 14, padding: '12px 30px',
  }}>{text}</div>
);

/** Furigana: <R k="明日" f="あした" /> */
export const R = ({k, f}: {k: string; f: string}) => (
  <ruby>{k}<rt style={{fontSize: 21}}>{f}</rt></ruby>
);

/** Gạch chân vàng cho cụm đang đọc. */
export const Mark = ({children, on}: {children: ReactNode; on: boolean}) => (
  <span style={{background: on ? `linear-gradient(transparent 72%, ${C.yellow} 72% 92%, transparent 92%)` : undefined}}>
    {children}
  </span>
);
```

## Quy trình
1. Viết kịch bản theo 7 đoạn, cho người dùng xem lời thoại trước khi dựng.
2. Tạo giọng đọc, dùng Whisper (`npm run transcribe`) lấy mốc thời gian. Đọc lại phụ đề Việt và Nhật, vì Whisper có thể nghe sai.
3. Dựng cảnh bằng các thành phần ở trên.
4. Xuất ảnh tĩnh ở khung 0, giữa mỗi đoạn và khung cuối (`npx remotion still`), xem từng ảnh rồi mới xuất cả video.
5. Kiểm tra theo danh sách dưới, sửa xong mới giao.

## Kiểm tra trước khi giao
- [ ] Khung 0 đã đủ hook, đọc được khi tắt tiếng.
- [ ] Không chữ nào tràn viền (nhất là dấu `…`), bị che, hay nằm ngoài y 290–1440.
- [ ] Đỏ chỉ cho sai, lục chỉ cho đúng.
- [ ] Kanji có furigana; tiếng Việt đủ dấu, đúng font.
- [ ] Không đứng hình quá 3 giây, không im lặng hoàn toàn quá 1 giây.
- [ ] Khung cuối nối mượt về khung đầu.
- [ ] Có logo và website Vinamex HR; không còn dấu vết của kênh mẫu.
- [ ] `ffprobe`: 1080×1920, 30 hình/giây, có tiếng.
