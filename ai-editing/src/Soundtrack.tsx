import {Html5Audio, Sequence, interpolate, staticFile} from 'remotion';
import type {Beat, Music, Voice} from './episode';
import {storyPlan} from './story.mjs';

/** Độ dài đúng 8 ô nhịp, để nhạc nối vòng không vấp (scripts/sounds.py). */
const LOOP: Record<Music, number> = {sneaky: (32 * 1800) / 116, bouncy: (32 * 1800) / 132, izakaya: (32 * 1800) / 118};
const OWN = ['bell', 'drop', 'whoosh', 'ding', 'wrong', 'pop', 'stamp'];
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

/** Giọng nói luôn ở trên cùng: nhạc và tiếng cười khán giả tự nhỏ lại khi có người nói. */
export const Soundtrack = ({slug, plan, voice}: {slug: string; plan: ReturnType<typeof storyPlan>; voice: Voice}) => {
  const beats = plan.scenes.flatMap((s) => s.beats);
  const spoken = beats.filter((b) => voice[b.id] || b.beat.laugh);
  /** 1 lúc có người nói, 0 lúc im, chuyển trong 7 khung. */
  const talk = (f: number) => Math.max(0, ...spoken.map((b) => interpolate(f, [b.start - 7, b.start, b.end, b.end + 7], [0, 1, 1, 0], clamp)));
  const src = (name: string) => staticFile(OWN.includes(name) || voice[name] ? `voice/${slug}/${name}.wav` : `sfx/${name}.mp3`);
  const play = (key: string, name: string, at: number, volume: number | ((f: number) => number) = 1, frames?: number) => (
    <Sequence key={key} from={Math.max(0, Math.round(at))} durationInFrames={frames} layout="none"><Html5Audio src={src(name)} volume={volume} /></Sequence>
  );

  // Các cảnh liền nhau cùng bài thì nhạc chạy tiếp, trừ khi vừa bị tắt phụt.
  const music: {name: Music; from: number; end: number}[] = [];
  for (const {scene, from, end, beats: own} of plan.scenes) {
    if (!scene.music) continue;
    const stop = own.find((b) => b.beat.hush)?.start ?? end;
    const last = music.at(-1);
    if (last?.name === scene.music && last.end === from) last.end = stop;
    else music.push({name: scene.music, from, end: stop});
  }

  return (
    <>
      {music.flatMap((m, i) => Array.from({length: Math.ceil((m.end - m.from) / LOOP[m.name])}, (_, n) => {
        const at = Math.round(m.from + n * LOOP[m.name]);
        return play(`m${i}-${n}`, `music-${m.name}`, at, (f) => interpolate(talk(at + f), [0, 1], [0.42, 0.2]) * interpolate(at + f, [m.end - 4, m.end], [1, 0], clamp), m.end - at);
      }))}
      {plan.scenes.flatMap((x, i) => x.beats.flatMap((y, j) => {
        const beat: Beat = y.beat;
        const pops = beat.sounds?.some((s) => s.name === 'climb') ? 0 : (beat.table?.count ?? 1) - 1;
        return [
          voice[y.id] && play(y.id, y.id, y.start),
          beat.laugh && play(`${y.id}-laugh`, beat.laugh.sound, y.start),
          (beat.ja || beat.card || beat.row) && !(beat.keep && !beat.row) && i + j > 0 && play(`${y.id}-pop`, 'pop', y.start - 2, 0.6),
          beat.stamp && play(`${y.id}-stamp`, 'stamp', y.start + 3),
          beat.stamp && !beat.sounds && play(`${y.id}-mark`, beat.stamp.ok ? 'ding' : 'wrong', y.start + 6),
          ...(beat.sounds ?? []).map((s) => {
            const at = y.start + (s.delay ?? 0);
            return play(`${y.id}-${s.name}`, s.name, at, (f) => (s.volume ?? 1) * (/crowd|group/.test(s.name) ? interpolate(talk(at + f), [0, 1], [1, 0.4]) : 1));
          }),
          j === 0 && x.scene.label?.startsWith('⏪') && play(`${y.id}-rewind`, 'whoosh', x.from),
          ...Array.from({length: pops}, (_, n) => play(`${y.id}-pop${n}`, 'pop', y.start + (n + 1) * 5, 0.5)),
        ];
      }))}
    </>
  );
};
