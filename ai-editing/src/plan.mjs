/**
 * Mọi mốc hình (số khung) đều suy ra từ độ dài giọng đọc. Dùng chung cho video và ảnh kiểm tra.
 * @param {Record<string, {frames: number}>} v
 */
export const plan = (v) => {
  /** @type {Record<string, number>} */
  const t = {};
  let now = 0;
  const say = (/** @type {string} */ id, /** @type {number} */ gap) => {
    t[id] = now + gap;
    now = t[id] + v[id].frames;
  };
  const cut = (/** @type {string} */ name, /** @type {number} */ hold) => {
    now += hold;
    t[name] = now;
  };
  t.hook = 0;
  say('h1', 4); say('h2', 5);
  cut('situation', 10);
  say('s1', 9); say('s2', 9); say('s3', 14);
  cut('twist', 6);
  say('t1', 8); t.stamp1 = now + 4; say('t2', 16);
  cut('explain', 12);
  say('e1', 8);
  for (let i = 0; v[`x${i}`]; i++) {
    say(`x${i}`, 9);
    if (v[`x${i}j`]) say(`x${i}j`, 3);
  }
  cut('answer', 14);
  say('c1', 7); say('c2', 6);
  cut('replay', 16);
  say('r1', 9); say('r2', 9); say('r3', 9); t.stamp2 = t.r3 + 10;
  cut('outro', 26);
  say('z1', 7);
  cut('end', 24);
  return t;
};
