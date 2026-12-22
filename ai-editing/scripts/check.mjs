// Kiểm nội dung tập trước khi tạo giọng: node scripts/check.mjs episodes/<tên>.json
import {readFileSync, readdirSync} from 'node:fs';
import path from 'node:path';
import {root} from './lib.mjs';

const PLACES = ['office', 'shop', 'restaurant', 'clinic', 'station', 'home'];
const PARTNERS = ['boss', 'staff', 'doctor', 'neighbor', 'friend'];
const PROPS = ['cup', 'paper', 'bag'];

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
  need(PLACES.includes(e.place), `place phải là: ${PLACES.join(', ')}`);
  need(PARTNERS.includes(e.partner), `partner phải là: ${PARTNERS.join(', ')}`);
  need(e.prop === undefined || PROPS.includes(e.prop), `prop phải là: ${PROPS.join(', ')} hoặc bỏ trống`);
  need(typeof e.source?.book === 'string' && Number.isInteger(e.source?.lesson) && e.source?.topic, 'source: cần book, lesson, topic');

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

  // Không làm lại điều đã dạy.
  const plain = (s) => (s ?? '').replace(/\[[^\]]*\]|[。、！？!?…\s]/g, '');
  const dir = path.join(root, 'episodes');
  for (const other of readdirSync(dir).filter((f) => f.endsWith('.json') && f !== `${e.slug}.json`)) {
    const o = JSON.parse(readFileSync(path.join(dir, other), 'utf8'));
    need(plain(o.answer?.ja) !== plain(e.answer?.ja), `answer.ja trùng với tập ${o.slug}`);
  }
  return errors;
};

if (process.argv[1] && path.resolve(process.argv[1]) === path.join(root, 'scripts', 'check.mjs')) {
  const errors = process.argv.slice(2).flatMap((f) => check(f).map((m) => `${path.basename(f)} - ${m}`));
  console.log(errors.length ? errors.map((m) => `[LỖI] ${m}`).join('\n') : '[OK]  Nội dung hợp lệ');
  process.exit(errors.length ? 1 : 0);
}
