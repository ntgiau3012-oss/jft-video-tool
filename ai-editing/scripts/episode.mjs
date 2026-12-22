// Làm trọn một tập: npm run episode -- <slug> [--stills]
//   --stills: chỉ tạo ảnh kiểm tra out/<slug>.png, chưa xuất video.
import {spawn, spawnSync} from 'node:child_process';
import {existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync} from 'node:fs';
import {tmpdir} from 'node:os';
import path from 'node:path';
import {plan} from '../src/plan.mjs';
import {storyPlan} from '../src/story.mjs';
import {check} from './check.mjs';
import {probe, python, requirePython, root, run} from './lib.mjs';

const args = process.argv.slice(2);
const slug = args.find((a) => !a.startsWith('--'));
const file = path.join(root, 'episodes', `${slug}.json`);
if (!slug || !existsSync(file)) throw new Error('Cách dùng: npm run episode -- <slug> (cần có episodes/<slug>.json)');

const errors = check(file);
if (errors.length) {
  console.error(errors.map((m) => `[LỖI] ${m}`).join('\n'));
  process.exit(1);
}
requirePython();
const voice = path.join(root, 'public', 'voice', slug, 'voice.json');
const fresh = existsSync(voice) && JSON.stringify(JSON.parse(readFileSync(voice, 'utf8')).episode) === JSON.stringify(JSON.parse(readFileSync(file, 'utf8')));
console.log(fresh ? 'Giọng đọc: dùng lại' : run(python, ['scripts/voice.py', file]).trim());

mkdirSync(path.join(root, 'out'), {recursive: true});
const cli = path.join(root, 'node_modules', '@remotion', 'cli', 'remotion-cli.js');
const gl = `--gl=${process.env.REMOTION_GL ?? (process.platform === 'linux' ? 'swangle' : 'angle')}`;
const props = `--props=${JSON.stringify({slug})}`;
const story = JSON.parse(readFileSync(file, 'utf8'));
const isStory = story.format === 'story';
const id = isStory ? 'StoryEpisode' : 'RobotEpisode';
const lines = JSON.parse(readFileSync(voice, 'utf8')).lines;

if (isStory) {
  const long = storyPlan(story, lines).end / 30;
  console.log(`Độ dài: ${long.toFixed(1)}s${long < 50 || long > 80 ? ' [CHÚ Ý] chuẩn là 50-80s, chỉnh nội dung trước khi dựng' : ''}`);
}

if (args.includes('--stills')) {
  const tmp = mkdtempSync(path.join(tmpdir(), 'ep-'));
  const bundle = path.join(tmp, 'bundle');
  run(process.execPath, [cli, 'bundle', 'src/index.ts', `--out-dir=${bundle}`]);
  const t = isStory ? {} : plan(lines);
  const last = Object.keys(t).filter((k) => /^x\d$/.test(k)).pop();
  const at = isStory ? storyPlan(story, lines).scenes.flatMap((s) => s.beats.map((b) => Math.round(b.start * 0.4 + b.end * 0.6))) : [0, t.s1 + 16, t.s2 + 12, t.s3 + 16, t.stamp1 + 18, t.x0 + 16, t[last] + 18, t.c2 + 10, t.r2 + 10, t.stamp2 + 24, t.outro + 20, t.end - 1];
  const cols = isStory ? 8 : 6;
  const pics = at.map((_, i) => path.join(tmp, `${i}.png`));
  // Ba ảnh một lúc cho nhanh.
  const queue = at.map((f, i) => [cli, 'still', bundle, id, pics[i], `--frame=${f}`, '--scale=0.5', gl, props]);
  await Promise.all([0, 1, 2].map(async () => {
    for (let job = queue.shift(); job; job = queue.shift()) {
      await new Promise((ok, fail) => {
        let log = '';
        const p = spawn(process.execPath, job, {cwd: root});
        for (const s of [p.stdout, p.stderr]) s.on('data', (d) => { log += d; });
        p.on('close', (code) => (code === 0 ? ok() : fail(new Error(log.slice(-2000)))));
      });
    }
  }));
  run('ffmpeg', ['-v', 'error', '-y', ...pics.flatMap((p) => ['-i', p]), '-filter_complex', `${pics.map((_, i) => `[${i}]scale=360:-1[s${i}]`).join(';')};${pics.map((_, i) => `[s${i}]`).join('')}xstack=inputs=${pics.length}:fill=white:layout=${pics.map((_, i) => `${(i % cols) * 360}_${Math.floor(i / cols) * 640}`).join('|')}`, `out/${slug}.png`]);
  rmSync(tmp, {recursive: true, force: true});
  console.log(`Ảnh kiểm tra: out/${slug}.png`);
  process.exit(0);
}

const out = `out/${slug}.mp4`;
const r = spawnSync(process.execPath, [cli, 'render', 'src/index.ts', id, out, gl, props, '--crf=18', '--log=error', ...(process.platform === 'linux' ? ['--concurrency=100%'] : [])], {cwd: root, stdio: 'inherit'});
if (r.status !== 0) process.exit(r.status ?? 1);
const {streams, format} = probe(out);
const v = streams.find((s) => s.codec_type === 'video');
const seconds = Number(format.duration);
if (v?.width !== 1080 || v?.height !== 1920 || !streams.some((s) => s.codec_type === 'audio')) throw new Error('Video sai kích thước hoặc thiếu tiếng');
const [min, max] = isStory ? [50, 80] : [24, 45];
if (seconds < min || seconds > max) console.warn(`[CHÚ Ý] Video dài ${seconds.toFixed(1)}s, chuẩn là ${min}-${max}s`);
// Ảnh mỗi giây một khung và các đoạn đứng hình, mất tiếng để soát lần cuối.
run('ffmpeg', ['-v', 'error', '-y', '-i', out, '-vf', `fps=1,scale=170:-1,tile=13x${Math.ceil((seconds + 1) / 13)}`, '-frames:v', '1', `out/${slug}-soat.png`]);
const scan = spawnSync('ffmpeg', ['-hide_banner', '-nostats', '-i', out, '-vf', 'scale=360:-1,freezedetect=n=0.0003:d=0.3', '-af', 'silencedetect=n=-45dB:d=1', '-f', 'null', '-'], {cwd: root, encoding: 'utf8'}).stderr;
const bad = scan.match(/(freeze|silence)_(start|duration): [\d.]+/g) ?? [];
console.log(bad.length ? `[CHÚ Ý] ${bad.join(', ')}` : 'Không đứng hình, không mất tiếng');
console.log(`Ảnh soát: out/${slug}-soat.png`);
console.log(`[OK]  ${out}: ${seconds.toFixed(1)}s, ${v.width}x${v.height}`);
