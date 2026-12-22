// npm run transcribe -- <video|audio> [model=small] [ngôn ngữ=auto|vi|ja|en]
import {copyFileSync, writeFileSync} from 'node:fs';
import path from 'node:path';
import {probe, python, requirePython, root, run} from './lib.mjs';

const [input, model = 'small', language = 'auto'] = process.argv.slice(2);
if (!input) {
  console.error('Cách dùng: npm run transcribe -- <file> [model] [ngôn ngữ]');
  process.exit(1);
}
requirePython();
const source = path.resolve(input);
const info = probe(source);
const publicDir = path.join(root, 'public');
const media = path.dirname(source) === publicDir ? path.basename(source) : `input${path.extname(source)}`;
if (path.join(publicDir, media) !== source) copyFileSync(source, path.join(publicDir, media));

const result = JSON.parse(run(python, ['scripts/transcribe.py', source, model, language]));
const data = {
  media,
  hasVideo: info.streams.some((s) => s.codec_type === 'video' && !s.disposition?.attached_pic),
  duration: Number(info.format.duration),
  ...result,
};
writeFileSync(path.join(publicDir, 'captions.json'), JSON.stringify(data, null, 2));
console.log(`Ngôn ngữ: ${data.language}, ${data.segments.length} câu -> public/captions.json`);
for (const s of data.segments) console.log(`  [${s.start.toFixed(1)}-${s.end.toFixed(1)}] ${s.text}`);
