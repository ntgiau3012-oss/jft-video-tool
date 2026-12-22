import {spawnSync} from 'node:child_process';
import {existsSync} from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';

export const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');

export const python = path.join(
  root,
  '.venv',
  ...(process.platform === 'win32' ? ['Scripts', 'python.exe'] : ['bin', 'python']),
);

export const run = (cmd, args) => {
  const r = spawnSync(cmd, args, {cwd: root, encoding: 'utf8', maxBuffer: 1 << 28});
  if (r.error) throw new Error(`Không chạy được ${cmd}: ${r.error.message}`);
  if (r.status !== 0) throw new Error(`${cmd} lỗi (mã ${r.status}):\n${(r.stderr + r.stdout).slice(-3000)}`);
  return r.stdout;
};

export const probe = (file) =>
  JSON.parse(run('ffprobe', ['-v', 'error', '-show_format', '-show_streams', '-of', 'json', file]));

export const requirePython = () => {
  if (!existsSync(python)) throw new Error('Chưa có .venv - hãy chạy setup.ps1');
};
