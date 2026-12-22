// In bài Irodori cần làm tiếp: bài ít tập nhất, theo thứ tự giáo trình.
import {readFileSync, readdirSync} from 'node:fs';
import path from 'node:path';
import {root} from './lib.mjs';

const books = JSON.parse(readFileSync(path.join(root, 'curriculum.json'), 'utf8'));
const done = readdirSync(path.join(root, 'episodes')).filter((f) => f.endsWith('.json'))
  .map((f) => JSON.parse(readFileSync(path.join(root, 'episodes', f), 'utf8')));
const lessons = books.flatMap((b, bi) => b.lessons.map((l, i) => ({
  ...l, book: b.book, lesson: i + 1, code: `${['nm', 's1', 's2'][bi]}-b${String(i + 1).padStart(2, '0')}`,
  pdf: b.pdf.replace('%02d', String(i + 1).padStart(2, '0')), contents: b.contents,
  episodes: done.filter((e) => e.source.book === b.book && e.source.lesson === i + 1).map((e) => ({slug: e.slug, topic: e.source.topic, answer: e.answer.ja})),
})));
const fewest = Math.min(...lessons.map((l) => l.episodes.length));
// Các tập gần nhất, để tập mới không lặp lại kiểu kể, bối cảnh, âm thanh, trò đùa.
const uniq = (list) => [...new Set(list.filter(Boolean))];
const recent = done.filter((e) => e.no).sort((a, b) => b.no - a.no).slice(0, 4).map((e) => {
  const beats = e.scenes.flatMap((s) => s.beats);
  return {
    no: e.no, slug: e.slug, style: e.style, topic: e.source.topic, hook: beats[0].card?.lines, places: uniq(e.scenes.map((s) => s.place)), partners: uniq(e.scenes.map((s) => s.partner)),
    music: uniq(e.scenes.map((s) => s.music)), stamps: uniq(beats.map((b) => b.stamp?.text)), sounds: uniq(beats.flatMap((b) => [b.laugh?.sound, ...(b.sounds ?? []).map((x) => x.name)])),
  };
});
console.log(JSON.stringify({no: Math.max(...done.map((e) => e.no ?? 0)) + 1, lesson: lessons.find((l) => l.episodes.length === fewest), avoid: recent}, null, 2));
