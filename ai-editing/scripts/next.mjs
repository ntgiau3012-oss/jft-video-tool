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
console.log(JSON.stringify(lessons.find((l) => l.episodes.length === fewest), null, 2));
