import {Fragment, type ReactNode} from 'react';
import type {Say} from './episode';
import {Bubble, C, JA, R, VI, usePop} from './style';

/** "飲[の]む" -> kanji có furigana; "{...}" -> chữ Nhật màu đỏ trong thẻ tiếng Việt. */
export const Ja = ({text}: {text: string}) => (
  <>{text.split(/([一-龯々]+\[[^\]]+\])/).map((part, i) => {
    const m = part.match(/^(.+)\[(.+)\]$/);
    return m ? <R key={i} k={m[1]} f={m[2]} /> : <Fragment key={i}>{part}</Fragment>;
  })}</>
);
export const Rich = ({text, color = C.red}: {text: string; color?: string}) => (
  <>{text.split(/(\{[^}]+\})/).map((part, i) => part.startsWith('{')
    ? <span key={i} style={{color}}>{part.slice(1, -1)}</span>
    : <Fragment key={i}>{part}</Fragment>)}</>
);
/** Bề rộng ước tính theo cỡ chữ: chữ Nhật và emoji rộng gần gấp đôi chữ Việt. */
export const units = (text: string) =>
   [...text.replace(/\[[^\]]*\]|[{}]/g, '')].reduce((n, c) => n + (c.codePointAt(0)! > 0x2e80 ? 1 : /[A-ZĐÀ-Ỹ]/.test(c) ? 0.74 : 0.58), 0);
export const fit = (text: string, max: number, width: number) => Math.min(max, Math.floor(width / units(text)));
/** Câu dài thì ngắt sau dấu câu đầu tiên, không để rớt một hai chữ xuống dòng. */
export const split = (text: string) => (units(text) * 52 > 730 ? text.split(/(?<=[、。])(?=.)/) : [text]);

/** Dòng đang được đọc thì nổi vàng, biểu tượng lắc. */
export const Row = ({at, icon, on, wiggle, children}: {at: number; icon: string; on: number; wiggle: number; children: ReactNode}) => (
  <div style={{
    ...VI, display: 'flex', alignItems: 'center', gap: 24, width: 820, boxSizing: 'border-box', fontSize: 43,
    background: on > 0.5 ? '#FFF3C9' : C.white, border: `6px solid ${C.ink}`, borderBottomWidth: 13, borderRadius: 30, padding: '16px 30px', scale: String(usePop(at) * (1 + 0.05 * on)),
  }}>
    <span style={{fontSize: 52, rotate: `${wiggle}deg`, scale: String(1 + 0.18 * on)}}>{icon}</span><span>{children}</span>
  </div>
);

export const Pop = ({at, children}: {at: number; children: ReactNode}) => <div style={{scale: String(usePop(at))}}>{children}</div>;

export const Speech = ({say, color, ...rest}: {say: Say; x: number; bottom: number; at?: number; color?: string}) => (
  <Bubble {...rest} color={color} sub={say.vi} width={84 + Math.max(units(say.ja) * fit(say.ja, 52, 700), units(say.vi ?? '') * 38)}>
    <span style={{fontSize: fit(say.ja, 52, 700), whiteSpace: 'nowrap'}}><Ja text={say.ja} /></span>
  </Bubble>
);
