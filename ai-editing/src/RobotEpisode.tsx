import {ThreeCanvas} from '@remotion/three';
import {Fragment, type ReactNode} from 'react';
import {AbsoluteFill, Html5Audio, Img, Sequence, interpolate, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import type {Episode, Say, Voice} from './episode';
import {plan} from './plan.mjs';
import {Camera, Set} from './robot/Set';
import {Prop, Robot, holdPosition, type Pose} from './robot/Robot';
import {Bubble, C, Card, JA, Label, Mark, R, Stamp, VI, usePop} from './style';

const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

/** "飲[の]む" -> kanji có furigana; "{...}" -> chữ Nhật màu đỏ trong thẻ tiếng Việt. */
const Ja = ({text}: {text: string}) => (
  <>{text.split(/([一-龯々]+\[[^\]]+\])/).map((part, i) => {
    const m = part.match(/^(.+)\[(.+)\]$/);
    return m ? <R key={i} k={m[1]} f={m[2]} /> : <Fragment key={i}>{part}</Fragment>;
  })}</>
);
const Rich = ({text}: {text: string}) => (
  <>{text.split(/(\{[^}]+\})/).map((part, i) => part.startsWith('{')
    ? <span key={i} style={{color: C.red}}>{part.slice(1, -1)}</span>
    : <Fragment key={i}>{part}</Fragment>)}</>
);
/** Bề rộng ước tính theo cỡ chữ: chữ Nhật và emoji rộng gần gấp đôi chữ Việt. */
const units = (text: string) =>
   [...text.replace(/\[[^\]]*\]|[{}]/g, '')].reduce((n, c) => n + (c.codePointAt(0)! > 0x2e80 ? 1 : /[A-ZĐÀ-Ỹ]/.test(c) ? 0.74 : 0.58), 0);
const fit = (text: string, max: number, width: number) => Math.min(max, Math.floor(width / units(text)));
/** Câu dài thì ngắt sau dấu câu đầu tiên, không để rớt một hai chữ xuống dòng. */
const split = (text: string) => (units(text) * 52 > 730 ? text.split(/(?<=[、。])(?=.)/) : [text]);

/** Dòng đang được đọc thì nổi vàng, biểu tượng lắc. */
const Row = ({at, icon, on, wiggle, children}: {at: number; icon: string; on: number; wiggle: number; children: ReactNode}) => (
  <div style={{
    ...VI, display: 'flex', alignItems: 'center', gap: 24, width: 820, boxSizing: 'border-box', fontSize: 43,
    background: on > 0.5 ? '#FFF3C9' : C.white, border: `6px solid ${C.ink}`, borderBottomWidth: 13, borderRadius: 30, padding: '16px 30px', scale: String(usePop(at) * (1 + 0.05 * on)),
  }}>
    <span style={{fontSize: 52, rotate: `${wiggle}deg`, scale: String(1 + 0.18 * on)}}>{icon}</span><span>{children}</span>
  </div>
);

const Pop = ({at, children}: {at: number; children: ReactNode}) => <div style={{scale: String(usePop(at))}}>{children}</div>;

const Speech = ({say, color, ...rest}: {say: Say; x: number; bottom: number; at?: number; color?: string}) => (
  <Bubble {...rest} color={color} sub={say.vi} width={84 + Math.max(units(say.ja) * fit(say.ja, 52, 700), units(say.vi ?? '') * 38)}>
    <span style={{fontSize: fit(say.ja, 52, 700), whiteSpace: 'nowrap'}}><Ja text={say.ja} /></span>
  </Bubble>
);

export const RobotEpisode = ({episode: ep, voice}: {slug: string; episode: Episode | null; voice: Voice | null}) => {
  const f = useCurrentFrame();
  const {width, height} = useVideoConfig();
  if (!voice || !ep) return null;
  const t = plan(voice);
  const file = (name: string) => staticFile(`voice/${ep.slug}/${name}.wav`);

  const talking = (ids: string[]) => {
    for (const id of ids) {
      const i = f - t[id];
      if (i >= 0 && i < voice[id].frames) return voice[id].mouth[i];
    }
    return 0;
  };
  const move = (at: number, len = 8) => {
    const x = interpolate(f, [at, at + len], [0, 1], clamp);
    return x * x * (3 - 2 * x);
  };
  const mix = (a: number, b: number, k: number) => a + (b - a) * k;
  const blinkAt = (offset: number) => {
    const p = (f + offset) % 83;
    return p < 6 ? 1 - Math.abs(p - 3) / 3 : 0;
  };
  const answering = f >= t.answer && f < t.replay;
  const explaining = f >= t.explain && f < t.answer;
  const close = f < t.situation || answering || f >= t.outro;
  const bossMouth = talking(['s1', 't1', 'r1', 'r3']);
  const botMouth = talking(Object.keys(voice).filter((id) => !['s1', 't1', 'r1', 'r3'].includes(id)));
  const breathe = Math.sin(f / 9) * 0.012;

  const hold = ep.prop && ({hand: 'right', kind: ep.prop} as const);
  // Không cầm gì thì chỉ đưa tay mời nhẹ.
  const holdArm = (x: number) => (hold ? x : x * 0.45);
  let bot: Pose = {turn: 0.32, head: [0.12, 0, 0], mood: 'happy'};
  let boss: Pose = {turn: -0.32, head: [-0.12, 0, 0], mood: 'happy', hold, right: [holdArm(1.15), 0]};

  // Đoạn giải thích: dòng thứ mấy đang được đọc, và máy quay nhường chỗ cho từng dòng mới.
  const rows = ep.explain.rows.map((_, i) => t[`x${i}`]);
  const active = rows.filter((at) => f >= at).length - 1;
  const lift = explaining ? rows.reduce((sum, at) => sum + 0.47 * move(at - 9, 10), 0.34) : 0;

  let flying: [number, number, number] | null = null;

  if (answering) {
    // Robot đọc câu đúng: giơ tay giới thiệu, rồi cúi chào khi đọc câu tiếng Nhật.
    const say = move(t.c2);
    bot = {
      turn: 0.1, head: [0, 0, mix(0.1, Math.sin((f - t.c2) / 7) * 0.08, say)], mood: say > 0.5 ? 'star' : 'happy',
      left: [mix(0.35, 1.25, say), mix(2.2, 0, say)], right: [mix(0.2, 1.25, say), mix(0.3, 0, say)],
      bow: 0.2 * Math.max(0, Math.sin(interpolate(f, [t.c2, t.c2 + voice.c2.frames], [0, Math.PI], clamp))),
    };
  } else if (close) {
    // Hook và cảnh chốt dùng chung tư thế để khung cuối nối về khung đầu.
    const k = f >= t.outro ? 1 - move(t.end - 14, 12) : f < t.h2 ? 0 : move(t.h2);
    const wave = f >= t.outro ? Math.sin((f - t.outro) / 2.6) * 0.25 * k : 0;
    bot = {turn: 0.12, head: [0, 0, 0.05 + 0.13 * k], mood: 'happy', left: [0.35, 1.9 + wave], right: [0.2, 0.25 + 0.3 * k]};
  } else if (f < t.twist) {
    const joy = move(t.s3 - 2);
    boss.right = [mix(0.3, holdArm(1.25), move(t.s1)), 0];
    if (f >= t.s2) {
      bot.left = [mix(0, 2.2, move(t.s2)), 0];
      bot.head = [0.12, -0.06 * move(t.s2), 0.1 * move(t.s2)];
    }
    if (f >= t.s3 - 2) {
      bot = {turn: mix(0.32, 0, joy), head: [0, -0.1, 0.12 * Math.sin((f - t.s3) / 5)], mood: 'star', hop: Math.abs(Math.sin((f - t.s3) / 5)) * 0.12, left: [2.2, 0.12], right: [2.2, 0.12]};
      boss.mood = 'neutral';
    }
  } else if (f < t.explain) {
    const away = move(t.t1 + 14, 14);
    boss = {turn: mix(-0.32, 0.75, away), head: [mix(-0.12, 0.1, away), 0.05, 0], mood: 'neutral', hold, right: [holdArm(1.25), 0]};
    const sad = move(t.stamp1, 6);
    bot = {turn: 0.32, head: [0.12, 0.16 * sad, -0.12 * sad], mood: sad > 0.4 ? 'sad' : 'happy', right: [0.9 * sad, 0], left: [0.9 * sad, 0]};
  } else if (f < t.answer) {
    // Robot làm cô giáo: mỗi ý đổi tay chỉ lên thẻ, nhún theo; người kia quay sang nghe và gật đầu.
    const at = active < 0 ? t.e1 : rows[active];
    const k = move(at - 3, 9);
    const right = active >= 0 && active % 2 === 0;
    const point = 2.3 + Math.sin((f - at) / 4) * 0.16;
    const up: [number, number] = [0.3, mix(0.3, point, k)];
    const down: [number, number] = [mix(0.3, 0.55, k), mix(active < 0 ? 0.3 : point, 0.25, k)];
    const jump = interpolate(f, [at, at + 6, at + 12], [0, 1, 0], clamp);
    bot = {
      turn: mix(right ? 0.28 : -0.05, right ? -0.05 : 0.28, k), head: [0.04, -0.12, (right ? -1 : 1) * 0.13 * k + Math.sin(f / 8) * 0.03],
      mood: active === rows.length - 1 ? 'star' : 'happy', hop: 0.13 * jump, left: right ? down : up, right: right ? up : down,
    };
    const nod = active < 0 ? 0 : Math.max(0, Math.sin((f - at - 10) / 4.5)) * (f - at > 10 && f - at < 38 ? 0.2 : 0);
    boss = {
      turn: -0.5, head: [-0.2, nod - 0.05, active < 0 ? 0.14 * k : 0], mood: active < 0 ? 'neutral' : 'happy', hold,
      right: [holdArm(1.0), 0], left: [active < 0 ? 0 : 0.5 + 0.5 * nod, active < 0 ? 0 : 0.3],
    };
  } else {
    const bow = move(t.r2, 7) * (1 - move(t.r2 + voice.r2.frames - 4, 8));
    boss.right = [mix(0.3, holdArm(1.25), move(t.r1)), 0];
    boss.head = [-0.12, f >= t.r3 ? Math.max(0, Math.sin((f - t.r3) / 4)) * 0.16 : 0, 0];
    bot.bow = 0.42 * bow;
    // Trao vật: robot đưa tay ra, vật đi từ tay sếp sang tay robot, rồi robot nâng lên mừng.
    const pass = t.r3 + 6;
    if (hold) bot.left = [mix(0, 1.25, move(t.r3 - 2)), 0];
    const k = move(pass, 9);
    if (k > 0) {
      const joy = move(pass + 10);
      const a = holdPosition([0.82, 0, 0], -0.32, -1, [1.25, 0]);
      const b = holdPosition([-0.82, 0, 0], 0.32, 1, [1.25, 0]);
      boss.hold = undefined;
      boss.right = [mix(holdArm(1.25), 0, move(pass + 10)), 0];
      if (hold && k < 1) flying = a.lerp(b, k).toArray();
      if (hold && k === 1) bot.hold = {hand: 'left', kind: hold.kind};
      bot.mood = 'star';
      bot.turn = mix(0.32, 0.1, joy);
      bot.head = [0.05, -0.05 * joy, 0.1 * joy];
      bot.left = hold ? [mix(1.25, 1.45, joy), 0] : [2.2 * joy, 0.12];
      bot.right = [2.2 * joy, 0.12];
      bot.hop = Math.abs(Math.sin((f - pass - 10) / 5)) * 0.08 * joy;
    }
  }
  bot = {...bot, mouth: botMouth, blink: blinkAt(20), hop: (bot.hop ?? 0) + breathe};
  boss = {...boss, mouth: bossMouth, blink: blinkAt(60), hop: -breathe};

  const scene = (from: number, to: number, children: ReactNode) => (
    <Sequence from={from} durationInFrames={to - from} layout="none">{children}</Sequence>
  );
  const sound = (name: string, at: number, volume = 1) => (
    <Sequence key={`${name}${at}`} from={at} layout="none"><Html5Audio src={file(name)} volume={volume} /></Sequence>
  );
  const meaning = t.e1 + Math.round(voice.e1.frames * 0.45);
  const pops = [t.s1, t.s2, t.s3, t.t1, t.explain + 4, meaning, ...rows, t.answer + 4, t.r1, t.r2, t.r3, t.outro + 4];

  return (
    <AbsoluteFill style={{background: '#C1C5C9'}}>
      <ThreeCanvas flat width={width} height={height} shadows camera={{fov: 30}} gl={{antialias: true}}>
        <Camera shot={close ? 'close' : 'wide'} lift={lift} />
        <Set place={ep.place} sign={!close && !explaining} />
        {!close && <Robot look={ep.partner} pose={boss} position={[0.82, 0, 0]} />}
        {flying && ep.prop && <Prop kind={ep.prop} position={flying} />}
        <Robot pose={bot} position={[close ? 0 : -0.82, 0, 0]} />
      </ThreeCanvas>

      {scene(0, t.situation, <>
        <Card>{ep.hook.card.map((line) => (
          <div key={line} style={{fontSize: fit(line, 66, 730), whiteSpace: 'nowrap'}}><Rich text={line} /></div>
        ))}</Card>
        <Speech x={540} bottom={790} say={{ja: ep.hook.ja}} />
      </>)}

      {scene(t.situation, t.twist, <>
        {f < t.s2 && <Label text={ep.situation.label} top={300} />}
        {f < t.s2 && <Speech x={808} bottom={690} at={t.s1 - t.situation - 2} say={ep.situation.partner} />}
        {f >= t.s2 - 2 && f < t.s3 - 4 && <Speech x={272} bottom={620} at={t.s2 - t.situation - 2} say={ep.situation.robot} />}
        {f >= t.s3 - 2 && <Card color={C.yellow} background="#FFFBE6" at={t.s3 - t.situation - 2}>
          <div style={{fontSize: fit(ep.situation.thought.top, 56, 730), whiteSpace: 'nowrap'}}>{ep.situation.thought.top}</div>
          <div style={{fontSize: fit(ep.situation.thought.bottom, 66, 730), whiteSpace: 'nowrap', color: C.green}}>{ep.situation.thought.bottom}</div>
        </Card>}
      </>)}

      {scene(t.twist, t.explain, <>
        <Speech x={808} bottom={690} at={t.t1 - t.twist - 2} say={ep.twist.partner} color={C.red} />
        <Stamp text="SAI RỒI!" ok={false} at={t.stamp1 - t.twist} top={290} />
      </>)}

      {scene(t.explain, t.answer, <>
        <Card at={4}>
          <div style={{...JA, fontSize: fit(`「${ep.explain.word}」`, 80, 730), whiteSpace: 'nowrap', color: C.red, lineHeight: 1.35}}>「<Ja text={ep.explain.word} />」</div>
          <div style={{fontSize: 43}}>{ep.explain.when}</div>
          <Pop at={meaning - t.explain}><div style={{fontSize: fit(ep.explain.meaning, 74, 730), whiteSpace: 'nowrap', color: C.red}}>{ep.explain.meaning}</div></Pop>
        </Card>
        <div style={{position: 'absolute', left: 130, top: 690, display: 'flex', flexDirection: 'column', gap: 18}}>
          {ep.explain.rows.map((row, i) => (
            <Row key={i} at={rows[i] - t.explain} icon={row.icon}
              on={move(rows[i], 6) * (rows[i + 1] ? 1 - move(rows[i + 1], 6) : 1)}
              wiggle={i === active ? Math.sin((f - rows[i]) / 2.2) * 14 * (1 - move(rows[i] + 24, 12)) : 0}>
              {row.text}{row.ja && <> <span style={{...JA, fontSize: 44, color: C.green}}><Ja text={row.ja} /></span></>}
            </Row>
          ))}
        </div>
      </>)}

      {scene(t.answer, t.replay, <Card color={C.green} background={C.mint} at={4}>
        <div style={{fontSize: 43, color: C.green}}>CÂU NÊN ĐÁP</div>
        {split(ep.answer.ja).map((line, _, all) => (
          <div key={line} style={{...JA, fontSize: Math.min(...all.map((l) => fit(l, 68, 730))), lineHeight: 1.6, whiteSpace: 'nowrap'}}>
            <Mark on={f >= t.c2}><Ja text={line} /></Mark>
          </div>
        ))}
        <div style={{...VI, fontWeight: 600, fontSize: 30, color: C.gray}}>{ep.answer.romaji}</div>
        <div style={{...VI, fontWeight: 600, fontSize: 40}}>“{ep.answer.vi}”</div>
      </Card>)}

      {scene(t.replay, t.outro, <>
        {f < t.r2 - 2 && <Speech x={808} bottom={690} at={t.r1 - t.replay - 2} say={ep.replay.partner} />}
        {f >= t.r2 - 2 && f < t.r3 - 2 && <Speech x={272} bottom={620} at={t.r2 - t.replay - 2} say={ep.replay.robot} />}
        {f >= t.r3 - 2 && <Speech x={808} bottom={690} at={t.r3 - t.replay - 2} say={ep.replay.reply} color={C.green} />}
        <Stamp text="ĐÚNG RỒI!" ok at={t.stamp2 - t.replay} top={290} />
      </>)}

      {scene(t.outro, t.end, <>
        <Card at={4}>
          <div style={{fontSize: fit(ep.outro.title, 66, 730), whiteSpace: 'nowrap'}}>{ep.outro.title}</div>
          <div style={{fontSize: 38, color: '#2860A8'}}>www.vinamexhr.vn</div>
          {ep.source.book && <div style={{fontWeight: 600, fontSize: 26, color: C.gray}}>Chủ đề tham khảo: Irodori {ep.source.book}, Bài {ep.source.lesson}</div>}
        </Card>
        {f >= t.end - 14 && <Speech x={540} bottom={790} at={t.end - t.outro - 14} say={{ja: ep.outro.ja}} />}
      </>)}

      {/* Cảnh cận đã có logo trên bụng robot nên không cần nhãn */}
      {!close && !explaining && <div style={{
        ...VI, position: 'absolute', left: '50%', top: 1364, translate: '-50% 0', display: 'flex', alignItems: 'center', gap: 22,
        background: 'rgba(255,255,255,.92)', borderRadius: 18, padding: '12px 26px', fontSize: 32, color: '#2860A8', whiteSpace: 'nowrap',
      }}>
        <Img src={staticFile('logo.png')} style={{height: 56}} />www.vinamexhr.vn
      </div>}

      {Object.keys(voice).map((id) => sound(id, t[id]))}
      {pops.map((at) => sound('pop', at - 2, 0.7))}
      {sound('stamp', t.stamp1 + 3)}{sound('wrong', t.stamp1 + 6)}
      {sound('stamp', t.stamp2 + 3)}{sound('ding', t.stamp2 + 5)}
    </AbsoluteFill>
  );
};
