// Kiểm tra toàn tuyến: FFmpeg -> Whisper -> Remotion -> soi lại file MP4.
// Tham số thêm được chuyển cho Remotion, vd: npm run verify -- --browser-executable=...
import {existsSync, readFileSync, rmSync} from 'node:fs';
import path from 'node:path';
import {probe, requirePython, root, run} from './lib.mjs';

const extra = process.argv.slice(2);
const captions = path.join(root, 'public', 'captions.json');
if (existsSync(captions)) {
  console.error('Đang có public/captions.json của bạn; hãy đổi tên hoặc xoá nó rồi chạy lại để khỏi bị ghi đè.');
  process.exit(1);
}
const node = process.execPath;
const remotion = 'node_modules/@remotion/cli/remotion-cli.js';
const out = 'out/verify.mp4';

const step = (name, fn) => {
  const t = Date.now();
  try {
    const detail = fn();
    console.log(`[OK]  ${name}: ${detail} (${((Date.now() - t) / 1000).toFixed(1)}s)`);
  } catch (e) {
    console.error(`[LỖI] ${name}: ${e.message}`);
    process.exitCode = 1;
    throw e;
  }
};

try {
  step('FFmpeg', () => {
    if (!run('ffmpeg', ['-hide_banner', '-encoders']).includes('libx264')) throw new Error('thiếu libx264');
    return run('ffmpeg', ['-version']).split('\n')[0];
  });
  step('Whisper', () => {
    requirePython();
    run(node, ['scripts/transcribe.mjs', 'public/sample.flac', 'tiny', 'en']);
    const text = JSON.parse(readFileSync(captions, 'utf8')).segments.map((s) => s.text).join(' ');
    if (!/your country can do for you/i.test(text)) throw new Error(`nhận dạng sai: "${text}"`);
    return `"${text}"`;
  });
  step('Remotion', () => {
    run(node, [remotion, 'render', 'Captioned', out, ...extra]);
    return out;
  });
  step('Video xuất ra', () => {
    const {streams, format} = probe(out);
    const v = streams.find((s) => s.codec_type === 'video');
    const a = streams.find((s) => s.codec_type === 'audio');
    const want = Number(probe('public/sample.flac').format.duration);
    if (v?.width !== 1080 || v?.height !== 1920) throw new Error('sai kích thước');
    if (!a) throw new Error('thiếu tiếng');
    if (Math.abs(format.duration - want) > 0.3) throw new Error(`sai độ dài: ${format.duration}s, cần ${want}s`);
    run('ffmpeg', ['-v', 'error', '-xerror', '-i', out, '-f', 'null', '-']);
    return `${v.width}x${v.height}, ${Number(format.duration).toFixed(1)}s, ${v.codec_name}+${a.codec_name}`;
  });
  console.log('\nTất cả đều chạy ổn định.');
} catch {
  // step() đã in lỗi
} finally {
  rmSync(captions, {force: true});
}
