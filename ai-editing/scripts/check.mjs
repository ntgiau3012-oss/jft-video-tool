// Kiểm nội dung tập trước khi tạo giọng: node scripts/check.mjs episodes/<tên>.json
import {readFileSync, readdirSync} from 'node:fs';
import path from 'node:path';
import {CROWD, CUES, TEMPO, VOICES} from '../src/sounds.mjs';
import {root} from './lib.mjs';

const PLACES = ['office', 'shop', 'restaurant', 'clinic', 'station', 'home', 'factory', 'canteen', 'izakaya', 'dorm', 'supermarket', 'sightseeing', 'festival'];
const PARTNERS = ['boss', 'staff', 'doctor', 'neighbor', 'friend'];
const PROPS = ['cup', 'paper', 'bag', 'natto', 'chopsticks', 'udon', 'sashimi', 'yakitori', 'icecream'];
const ACTS = ['idle', 'talk', 'offer', 'shout', 'joy', 'freeze', 'shock', 'shy', 'bow', 'nod', 'push', 'point', 'front', 'laugh'];
const MUSIC = Object.keys(TEMPO);
const SOUNDS = [...CROWD, ...CUES];
const MALE = ['boss', 'doctor', 'friend'];
const STYLES = ['retry', 'day', 'choice', 'mission', 'mixup'];
const okProp = (p) => PROPS.includes(p) || /^emoji:\p{Extended_Pictographic}/u.test(p);

export const check = (file) => {
  const e = JSON.parse(readFileSync(file, 'utf8'));
  const errors = [];
  const need = (ok, msg) => ok || errors.push(msg);
  const get = (key) => key.split('.').reduce((o, k) => o?.[k], e);
  const len = (key, max) => {
    const v = get(key);
    if (typeof v !== 'string' || !v.trim()) return errors.push(`${key}: thiếu`);
    const n = [...v.replace(/\[[^\]]*\]|[{}]/g, '')].length;
    need(n <= max, `${key}: ${n} ký tự, tối đa ${max}`);
  };
  const kana = (key) => {
    const v = get(key) ?? '';
    need(!/[一-龯々]/.test(v.replace(/[一-龯々]+\[[ぁ-ゖー]+\]/g, '')), `${key}: có kanji thiếu furigana (viết 飲[の]む)`);
  };

  need(e.slug === path.basename(file, '.json'), 'slug phải trùng tên tệp');
  need(/^[a-z0-9-]+$/.test(e.slug ?? ''), 'slug chỉ gồm a-z, 0-9, dấu -');
  need(typeof e.source?.book === 'string' && Number.isInteger(e.source?.lesson) && e.source?.topic, 'source: cần book, lesson, topic');
  if (e.format === 'story') {
    checkStory(e, {need, len, kana});
    checkRepeat(e, need);
    checkFresh(e, need);
    return errors;
  }
  need(PLACES.includes(e.place), `place phải là: ${PLACES.join(', ')}`);
  need(PARTNERS.includes(e.partner), `partner phải là: ${PARTNERS.join(', ')}`);
  need(e.prop === undefined || PROPS.includes(e.prop), `prop phải là: ${PROPS.join(', ')} hoặc bỏ trống`);

  const cards = e.hook?.card;
  need(Array.isArray(cards) && cards.length >= 1 && cards.length <= 3, 'hook.card: 1-3 dòng');
  cards?.forEach((_, i) => len(`hook.card.${i}`, 24));
  need(cards?.join('').includes('{'), 'hook.card: phải có cụm tô đỏ trong {...}');
  for (const [key, max] of Object.entries({
    'hook.ja': 16, 'hook.say': 60, 'situation.label': 28, 'situation.partner.ja': 22, 'situation.partner.vi': 36, 'situation.robot.ja': 20,
    'situation.thought.top': 22, 'situation.thought.bottom': 20, 'situation.thought.say': 60, 'twist.partner.ja': 22, 'twist.partner.vi': 36,
    'twist.say': 60, 'explain.word': 16, 'explain.when': 32, 'explain.meaning': 22, 'explain.say': 80, 'answer.intro': 50, 'answer.ja': 30,
    'answer.romaji': 60, 'answer.vi': 50, 'replay.partner.ja': 22, 'replay.robot.ja': 22, 'replay.reply.ja': 22, 'replay.reply.vi': 36,
    'outro.title': 26, 'outro.say': 50, 'outro.ja': 16,
  })) len(key, max);
  const rows = e.explain?.rows ?? [];
  need(rows.length >= 2 && rows.length <= 3, 'explain.rows: 2-3 dòng');
  rows.forEach((r, i) => {
    len(`explain.rows.${i}.say`, 70);
    // Chữ Nhật rộng gấp đôi chữ Việt; cả dòng phải vừa thẻ.
    const width = [...(r.text ?? '')].length + 2 * [...(r.ja ?? '').replace(/\[[^\]]*\]/g, '')].length;
    need(r.icon && r.text && width <= 29, `explain.rows.${i}: thiếu icon/text hoặc dài quá (${width}, tối đa 29)`);
    kana(`explain.rows.${i}.ja`);
  });
  for (const key of ['hook.ja', 'situation.partner.ja', 'situation.robot.ja', 'twist.partner.ja', 'explain.word', 'answer.ja',
    'replay.partner.ja', 'replay.robot.ja', 'replay.reply.ja', 'outro.ja']) kana(key);

  checkRepeat(e, need);
  return errors;
};

/** Tập nhiều cảnh. */
const checkStory = (e, {need, len, kana}) => {
  need(Number.isInteger(e.no), 'no: số thứ tự tập, xem npm run next');
  need(STYLES.includes(e.style), `style phải là: ${STYLES.join(', ')}`);
  len('source.kaiwa', 200);
  len('source.pattern', 60);
  len('answer.ja', 30);
  len('answer.romaji', 60);
  len('answer.vi', 50);
  kana('answer.ja');
  need(e.scenes?.length >= 4 && e.scenes.length <= 10, 'scenes: 4-10 cảnh');
  need(new Set(e.scenes?.map((s) => s.place)).size >= 2, 'scenes: cần ít nhất 2 nơi khác nhau');
  const all = (e.scenes ?? []).flatMap((s) => s.beats);
  need(all.some((b) => b.card?.answer), 'cần một thẻ câu nên đáp (card.answer)');
  need(e.scenes?.at(-1)?.beats.some((b) => b.card?.credit), 'cảnh cuối cần thẻ ghi nguồn (card.credit)');
  const laughs = all.flatMap((b) => [b.laugh?.sound, ...(b.sounds ?? []).map((x) => x.name)]).filter((n) => /laugh|giggle|chuckle/.test(n ?? ''));
  need(new Set(laughs).size === laughs.length, 'mỗi tiếng cười chỉ dùng một lần trong tập, lặp lại nghe giả');
  need(laughs.length <= 8, 'tối đa 8 tiếng cười, nhiều hơn là gượng');
  (e.scenes ?? []).forEach((s, i) => {
    const at = `scenes.${i}`;
    need(PLACES.includes(s.place), `${at}.place phải là: ${PLACES.join(', ')}`);
    need(s.partner === undefined || PARTNERS.includes(s.partner), `${at}.partner phải là: ${PARTNERS.join(', ')} hoặc bỏ trống`);
    need(MUSIC.includes(s.music), `${at}.music phải là: ${MUSIC.join(', ')}`);
    need(!s.sign || [...s.sign].length <= 9, `${at}.sign: tối đa 9 chữ`);
    if (s.label) len(`${at}.label`, 28);
    s.beats.forEach((b, j) => {
      const k = `${at}.beats.${j}`;
      need(!(b.ja && b.say), `${k}: mỗi nhịp chỉ một câu, ja hoặc say`);
      need([b.ja, b.say, b.pause, b.laugh].filter(Boolean).length === 1, `${k}: cần đúng một trong ja, say, pause, laugh`);
      const voices = b.laugh && VOICES[b.laugh.who === 'bot' ? 'bot' : MALE.includes(s.partner) ? 'm' : 'f'];
      need(!b.laugh || (voices.includes(b.laugh.sound) && (b.laugh.who === 'bot' || s.partner)), `${k}.laugh: sound phải là ${voices?.join(', ')}`);
      for (const x of b.sounds ?? []) need(SOUNDS.includes(x.name), `${k}.sounds: ${x.name} không có, chọn ${SOUNDS.join(', ')}`);
      need(!b.who || b.who === 'bot' || s.partner, `${k}: cảnh này không có người đối thoại`);
      if (b.ja) { len(`${k}.ja`, 24); kana(`${k}.ja`); }
      if (b.vi) len(`${k}.vi`, 36);
      if (b.say) { len(`${k}.say`, 80); need(!/[ぁ-んァ-ヶ一-龯]/.test(b.say), `${k}.say: lời Việt không viết chữ Nhật`); need(!/[āīūēō]/i.test(b.say), `${k}.say: giọng Việt đọc hụt chữ có gạch ngang, viết theo âm Việt (nattō -> nát-tô)`); }
      need(!b.say || b.card || b.keep || b.stamp, `${k}: lời Việt cần chữ trên màn hình (card, stamp hoặc keep)`);
      for (const who of ['bot', 'partner']) need(b[who] === undefined || ACTS.includes(b[who]), `${k}.${who} phải là: ${ACTS.join(', ')}`);
      for (const p of [b.botHold, b.partnerHold === 'drop' ? null : b.partnerHold, b.table?.kind]) need(!p || okProp(p), `${k}: đạo cụ phải là: ${PROPS.join(', ')} hoặc "emoji:🍔"`);
      b.card?.lines?.forEach((l, n) => { len(`${k}.card.lines.${n}`, 28); need(!/[一-龯\[]/.test(l), `${k}.card.lines.${n}: thẻ không có furigana, viết tiếng Nhật bằng kana`); });
      if (b.row) { len(`${k}.row.ja`, 14); len(`${k}.row.text`, 34); kana(`${k}.row.ja`); }
    });
  });
};

/** Không làm lại điều đã dạy. */
const checkRepeat = (e, need) => {
  const plain = (s) => (s ?? '').replace(/\[[^\]]*\]|[。、！？!?…\s]/g, '');
  const dir = path.join(root, 'episodes');
  for (const other of readdirSync(dir).filter((f) => f.endsWith('.json') && f !== `${e.slug}.json`)) {
    const o = JSON.parse(readFileSync(path.join(dir, other), 'utf8'));
    need(plain(o.answer?.ja) !== plain(e.answer?.ja), `answer.ja trùng với tập ${o.slug}`);
  }
};

/** Tập sau phải khác tập liền trước: kiểu kể, nơi mở đầu, nhạc, tiếng cười, con dấu. */
const checkFresh = (e, need) => {
  const dir = path.join(root, 'episodes');
  const last = readdirSync(dir).filter((f) => f.endsWith('.json')).map((f) => JSON.parse(readFileSync(path.join(dir, f), 'utf8'))).find((o) => o.no === e.no - 1);
  if (!last || last.format !== 'story') return;
  const beats = (o) => (o.scenes ?? []).flatMap((s) => s.beats);
  const common = (pick) => { const old = new Set(pick(last)); return [...new Set(pick(e))].filter((x) => old.has(x)); };
  const laughs = common((o) => beats(o).flatMap((b) => [b.laugh?.sound, ...(b.sounds ?? []).map((x) => x.name)]).filter((n) => /laugh|giggle|chuckle/.test(n ?? '')));
  const stamps = common((o) => beats(o).map((b) => b.stamp?.text).filter((x) => x && x !== 'ĐÚNG RỒI!'));
  const fresh = [...new Set((e.scenes ?? []).map((s) => s.place))].filter((p) => !last.scenes.some((s) => s.place === p));
  const was = `tập trước (${last.slug})`;
  need(e.style !== last.style, `style trùng ${was}: ${last.style}`);
  need(e.scenes?.[0]?.place !== last.scenes[0].place, `cảnh mở đầu cùng nơi với ${was}: ${last.scenes[0].place}`);
  need(fresh.length >= 2, `cần ít nhất 2 nơi mà ${was} không có`);
  need(e.scenes?.[0]?.music !== last.scenes[0].music, `nhạc mở đầu trùng ${was}: ${last.scenes[0].music}`);
  need(laughs.length <= 2, `quá nhiều tiếng cười trùng ${was}: ${laughs.join(', ')}`);
  need(stamps.length === 0, `con dấu trùng ${was}: ${stamps.join(', ')}`);
};

if (process.argv[1] && path.resolve(process.argv[1]) === path.join(root, 'scripts', 'check.mjs')) {
  const errors = process.argv.slice(2).flatMap((f) => check(f).map((m) => `${path.basename(f)} - ${m}`));
  console.log(errors.length ? errors.map((m) => `[LỖI] ${m}`).join('\n') : '[OK]  Nội dung hợp lệ');
  process.exit(errors.length ? 1 : 0);
}
