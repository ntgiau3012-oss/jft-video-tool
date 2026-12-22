import type {TEMPO} from './sounds.mjs';

/** Nội dung một tập. Mẫu và ràng buộc: .agent/skills/video-editor/SKILL.md, kiểm bằng scripts/check.mjs. */
export type Say = {ja: string; vi?: string};
export type Place = 'office' | 'shop' | 'restaurant' | 'clinic' | 'station' | 'home' | 'factory' | 'canteen' | 'izakaya' | 'dorm' | 'supermarket' | 'sightseeing' | 'festival';
export type PartnerLook = 'boss' | 'staff' | 'doctor' | 'neighbor' | 'friend';
export type PropKind = 'cup' | 'paper' | 'bag' | 'natto' | 'chopsticks' | 'udon' | 'sashimi' | 'yakitori' | 'icecream' | `emoji:${string}`;
export type Episode = {
  slug: string;
  source: {book: string; lesson: number; topic: string; kaiwa?: string; pattern?: string};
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

/** Cử chỉ của một nhân vật trong lúc một câu được nói. */
export type Act = 'idle' | 'talk' | 'offer' | 'shout' | 'joy' | 'freeze' | 'shock' | 'shy' | 'bow' | 'nod' | 'push' | 'point' | 'front' | 'laugh';
/** Một nhịp: một câu nói (hoặc một khoảng lặng) kèm cử chỉ, góc máy, đạo cụ. */
export type Music = keyof typeof TEMPO;
/** Tiếng đi kèm nhịp. Nguồn: scripts/voice.py (bell…) và public/sfx (tiếng người, câu nhạc). */
export type Sound = {
  /** Một trong CROWD hoặc CUES của src/sounds.mjs. */
  name: string;
  /** Trễ bao nhiêu khung so với đầu nhịp. */
  delay?: number;
  volume?: number;
};
export type Beat = {
  who?: 'bot' | 'partner';
  /** Câu tiếng Nhật, hiện trong bong bóng. */
  ja?: string;
  vi?: string;
  /** Lời Việt của robot; nên có `card` đi kèm. */
  say?: string;
  /** Khoảng lặng (số khung) khi không ai nói. */
  pause?: number;
  shot?: 'wide' | 'bot' | 'partner';
  bot?: Act;
  partner?: Act;
  /** Đồ trên tay; giữ nguyên tới khi đổi, null là cất đi, 'drop' là đánh rơi. */
  botHold?: PropKind | null;
  partnerHold?: PropKind | null | 'drop';
  /** Đồ trên bàn; giữ nguyên tới khi đổi. */
  table?: {kind: PropKind; count?: number} | null;
  card?: {tone: 'hook' | 'thought' | 'bad' | 'good'; lines?: string[]; answer?: boolean; credit?: boolean};
  row?: {icon: string; ja: string; text: string};
  /** Giữ thẻ hoặc bong bóng của nhịp trước. */
  keep?: boolean;
  stamp?: {text: string; ok: boolean};
  /** Nhịp cười: nhân vật cười thật, miệng khớp tiếng. Nhịp dài bằng tiếng cười. */
  laugh?: {who: 'bot' | 'partner'; sound: string};
  /** Có `sounds` thì con dấu không kêu ding/wrong nữa. */
  sounds?: Sound[];
  /** Tắt phụt nhạc nền từ đây tới hết cảnh, cho cú hẫng. */
  hush?: boolean;
};
export type Scene = {place: Place; /** Chữ trên biển, thay biển mặc định của nơi đó. */ sign?: string; partner?: PartnerLook; label?: string; helmets?: boolean; music?: Music; beats: Beat[]};
export type Story = {
  slug: string;
  format: 'story';
  /** Số thứ tự tập, npm run next cho biết. */
  no: number;
  /** Kiểu kể: thử 3 lần, một ngày, chọn A hay B, nhiệm vụ, hiểu lầm. */
  style: 'retry' | 'day' | 'choice' | 'mission' | 'mixup';
  source: Episode['source'];
  answer: {ja: string; romaji: string; vi: string};
  scenes: Scene[];
};
