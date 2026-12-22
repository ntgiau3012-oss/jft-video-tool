/** Kho âm thanh dùng cho tập nhiều cảnh. Tệp trong public/sfx, tạo bằng scripts/sounds.py. */

/** Nhạc nền và nhịp độ; mỗi bài 32 phách rồi nối vòng. */
export const TEMPO = {sneaky: 116, bouncy: 132, izakaya: 118, calm: 92, travel: 126, festival: 138, work: 112};
/** Tiếng của khán giả: tự nhỏ lại khi có người nói. */
export const CROWD = ['gasp', 'laugh-crowd', 'laugh-crowd-2', 'laugh-group', 'laugh-party', 'chuckle-crowd', 'chuckle-soft', 'cheer'];
/** Câu nhạc và tiếng động. */
export const CUES = ['bell', 'drop', 'whoosh', 'ding', 'wrong', 'fail', 'tada', 'climb', 'huh', 'sad', 'suspense', 'sparkle', 'drumroll'];
/** Tiếng cười của nhân vật: bot là Vina; m là boss, doctor, friend; f là staff, neighbor. */
export const VOICES = {
  bot: ['laugh-vina', 'laugh-vina-2', 'giggle-vina', 'giggle-vina-2'],
  m: ['laugh-boss', 'laugh-boss-2', 'laugh-friend', 'laugh-friend-2'],
  f: ['laugh-woman', 'laugh-woman-2'],
};
