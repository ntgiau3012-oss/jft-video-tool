import {interpolate} from 'remotion';
import type {Act} from '../episode';
import type {Pose} from './Robot';

type XY = [number, number];
type XYZ = [number, number, number];
const ease = (x: number) => {
  const t = Math.min(1, Math.max(0, x));
  return t * t * (3 - 2 * t);
};

/** Tư thế theo cử chỉ. `i`: số khung từ đầu nhịp; `side`: 1 đứng bên trái (robot), -1 đứng bên phải; 0 đứng một mình. */
export const act = (name: Act, i: number, side: 1 | -1 | 0): Pose => {
  const s = side || 1;
  const face = 0.32 * side;
  const look = 0.12 * side;
  /** Tay phía người kia và tay phía ngoài. */
  const arms = (inner: [number, number], outer: [number, number]) => (s === 1 ? {left: inner, right: outer} : {right: inner, left: outer});
  const beat = Math.sin(i / 5);
  switch (name) {
    case 'talk':
      return {turn: face, head: [look, beat * 0.05, 0.05 * s], mood: 'happy', ...arms([0.75 + beat * 0.18, 0.15], [0.15, 0.1])};
    case 'offer':
      return {turn: face, head: [look, 0.05 + beat * 0.03, 0], mood: 'happy', ...arms([1.2 + beat * 0.05, 0], [0, 0.05])};
    case 'shout':
      return {turn: face * 0.7, head: [look, -0.1, 0.1 * s], mood: 'happy', hop: 0.16 * Math.max(0, Math.sin(Math.min(i, 14) / 14 * Math.PI)), ...arms([0.2, 2.25 + beat * 0.1], [0.3, 0.7])};
    case 'joy':
      return {turn: face * 0.4, head: [0, -0.1, 0.12 * beat], mood: 'star', hop: Math.abs(beat) * 0.12, left: [2.2, 0.12], right: [2.2, 0.12]};
    case 'freeze':
      // Đứng hình: ngả ra sau rồi rung nhẹ.
      return {turn: face * 0.5, head: [0, -0.14 * ease(i / 5), Math.sin(i * 1.9) * 0.012], bow: -0.1 * ease(i / 5), mood: 'shock', ...arms([0.5, 0.55], [0.3, 0.55])};
    case 'shock':
      return {turn: 0, head: [Math.sin(i / 2.2) * 0.16 * Math.exp(-i / 22), 0.04, 0], mood: 'shock', left: [1.9, 0.5 + Math.sin(i / 1.6) * 0.06], right: [1.9, 0.5 - Math.sin(i / 1.6) * 0.06]};
    case 'shy':
      // Gãi đầu, tay kia khua nhẹ.
      return {turn: face * 0.7, head: [look, 0.12, -0.15 * s], mood: 'happy', bow: 0.07, ...arms([1.35, 0.1 + Math.sin(i / 3.2) * 0.22], [0.5, 2.35 + Math.sin(i / 2.4) * 0.1])};
    case 'bow':
      return {turn: face, head: [look, 0, 0], mood: 'happy', bow: 0.4 * Math.sin(Math.PI * ease(i / 34))};
    case 'nod':
      return {turn: face, head: [look, Math.max(0, Math.sin(i / 4)) * 0.2 * Math.exp(-i / 40), 0], mood: 'happy'};
    case 'push':
      // Dúi đồ liên tục.
      return {turn: face, head: [look, Math.abs(Math.sin(i / 3.5)) * 0.08, 0], mood: 'star', left: [1.15 + Math.sin(i / 3.5) * 0.3, 0.02], right: [1.15 - Math.sin(i / 3.5) * 0.3, 0.02]};
    case 'laugh': {
      // Người rung theo tiếng cười, ngả ra sau rồi gập xuống.
      const shake = Math.abs(Math.sin(i / 1.9));
      return {turn: face * 0.6, head: [look, -0.16 + shake * 0.12, 0.07 * Math.sin(i / 7)], bow: 0.05 + 0.09 * Math.sin(i / 9), hop: shake * 0.045, mood: 'laugh', ...arms([0.95 + shake * 0.12, 0.05], [0.6 + shake * 0.12, 0.35])};
    }
    case 'point':
      return {turn: 0.05, head: [0, -0.06, 0.09 + Math.sin(i / 8) * 0.03], mood: 'happy', left: [0.35, 2.15 + beat * 0.14], right: [0.2, 0.35]};
    case 'front':
      return {turn: 0, head: [0, 0, Math.sin(i / 9) * 0.08], mood: 'happy', left: [0.5, 0.2], right: [0.5, 0.2]};
    default:
      return {turn: face, head: [look, 0, Math.sin(i / 16) * 0.02], mood: 'happy'};
  }
};

/** Chuyển mượt giữa hai tư thế; vẻ mặt đổi ngay. */
export const blend = (a: Pose, b: Pose, i: number): Pose => {
  const k = ease(i / 7);
  if (k >= 1) return b;
  const n = (x = 0, y = 0) => interpolate(k, [0, 1], [x, y]);
  const v = <T extends number[]>(x: T | undefined, y: T | undefined, zero: T): T => zero.map((_, j) => n((x ?? zero)[j], (y ?? zero)[j])) as T;
  return {
    ...b, turn: n(a.turn, b.turn), bow: n(a.bow, b.bow), hop: n(a.hop, b.hop),
    head: v<XYZ>(a.head, b.head, [0, 0, 0]), left: v<XY>(a.left, b.left, [0, 0]), right: v<XY>(a.right, b.right, [0, 0]),
  };
};
