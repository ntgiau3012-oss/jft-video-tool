/** Nội dung một tập. Mẫu và ràng buộc: .agent/skills/video-editor/SKILL.md, kiểm bằng scripts/check.mjs. */
export type Say = {ja: string; vi?: string};
export type Place = 'office' | 'shop' | 'restaurant' | 'clinic' | 'station' | 'home';
export type PartnerLook = 'boss' | 'staff' | 'doctor' | 'neighbor' | 'friend';
export type PropKind = 'cup' | 'paper' | 'bag';
export type Episode = {
  slug: string;
  source: {book: string; lesson: number; topic: string};
  place: Place;
  partner: PartnerLook;
  /** Vật người đối thoại cầm; cất đi ở cú lật và trao cho robot ở cuối. */
  prop?: PropKind;
  hook: {card: string[]; ja: string; say: string};
  situation: {label: string; partner: Say; robot: Say; thought: {top: string; bottom: string; say: string}};
  twist: {partner: Say; say: string};
  explain: {word: string; when: string; meaning: string; say: string; rows: {icon: string; text: string; ja?: string; say: string}[]};
  answer: {intro: string; ja: string; romaji: string; vi: string};
  replay: {partner: Say; robot: Say; reply: Say};
  outro: {title: string; say: string; ja: string};
};
export type Voice = Record<string, {frames: number; mouth: number[]}>;
