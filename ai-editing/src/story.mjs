import {LAUGHS} from './laughs.mjs';

/**
 * Mốc hình của một tập nhiều cảnh, suy ra từ độ dài giọng đọc.
 * @param {import('./episode').Story} story
 * @param {import('./episode').Voice} voice
 */
export const storyPlan = (story, voice) => {
  let now = 0;
  const scenes = story.scenes.map((scene, s) => {
    const from = now;
    const beats = scene.beats.map((beat, b) => {
      const id = `s${s}b${b}`;
      const start = now + (b === 0 ? (s === 0 ? 3 : 9) : beat.keep ? 5 : 8);
      now = start + (voice[id]?.frames ?? (beat.laugh && LAUGHS[beat.laugh.sound].length) ?? beat.pause ?? 24);
      return {id, beat, start, end: now, from: b === 0 ? from : start - 3};
    });
    now += s === story.scenes.length - 1 ? 18 : 11;
    return {scene, from, end: now, beats};
  });
  return {scenes, end: now};
};
