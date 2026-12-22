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
export const Bubble = ({children, sub, x, bottom, at, color = C.ink, width = 400}: {
  children: ReactNode; sub?: string; x: number; width?: number; bottom: number; at?: number; color?: string;
}) => {
  const pop = usePop(at ?? 0);
  // `width` là bề rộng ước tính: đẩy bong bóng vào trong cho khỏi sát mép, nhưng đuôi luôn nằm dưới bong bóng.
  const inside = Math.min(Math.max(x, width / 2 + 60), 1020 - width / 2);
  const reach = Math.max(0, width / 2 - 70);
  const center = Math.min(Math.max(inside, x - reach), x + reach);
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
