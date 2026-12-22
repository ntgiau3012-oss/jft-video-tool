import {ThreeCanvas} from '@remotion/three';
import type {ReactNode} from 'react';
import {AbsoluteFill, Html5Audio, Img, Sequence, interpolate, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {Camera, Office} from './robot/Office';
import {Cup, Robot, cupPosition, type Pose} from './robot/Robot';
import {Bubble, C, Card, JA, Label, Mark, R, Stamp, VI, usePop} from './style';

export type Voice = Record<string, {frames: number; mouth: number[]}>;

/** Mọi mốc hình đều suy ra từ độ dài giọng đọc. */
export const plan = (v: Voice) => {
  const t: Record<string, number> = {};
  let now = 0;
  const say = (id: string, gap: number) => {
    t[id] = now + gap;
    now = t[id] + v[id].frames;
  };
  const cut = (name: string, hold: number) => {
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
  say('e1', 8); say('e2', 9); say('e3', 9); say('e4', 3);
  cut('answer', 14);
  say('c1', 7); say('c2', 6);
  cut('replay', 16);
  say('r1', 9); say('r2', 9); say('r3', 9); t.stamp2 = t.r3 + 10;
  cut('outro', 26);
  say('z1', 7);
  cut('end', 24);
  return t;
};

const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

const Row = ({at, icon, children}: {at: number; icon: string; children: ReactNode}) => (
  <div style={{
    ...VI, display: 'flex', alignItems: 'center', gap: 24, width: 820, boxSizing: 'border-box', fontSize: 43,
    background: C.white, border: `6px solid ${C.ink}`, borderBottomWidth: 13, borderRadius: 30, padding: '16px 30px', scale: String(usePop(at)),
  }}>
    <span style={{fontSize: 52}}>{icon}</span><span>{children}</span>
  </div>
);

export const RobotEpisode = ({voice}: {voice: Voice | null}) => {
  const f = useCurrentFrame();
  const {width, height} = useVideoConfig();
  if (!voice) return null;
  const t = plan(voice);
  const file = (name: string) => staticFile(`iidesu/${name}.wav`);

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
  const close = f < t.situation || f >= t.outro;
  const bossMouth = talking(['s1', 't1', 'r1', 'r3']);
  const botMouth = talking(['h1', 'h2', 's2', 's3', 't2', 'e1', 'e2', 'e3', 'e4', 'c1', 'c2', 'r2', 'z1']);
  const breathe = Math.sin(f / 9) * 0.012;

  let bot: Pose = {turn: 0.32, head: [0.12, 0, 0], mood: 'happy'};
  let boss: Pose = {turn: -0.32, head: [-0.12, 0, 0], mood: 'happy', cup: 'right', right: [1.15, 0]};

  let cup: [number, number, number] | null = null;

  if (close) {
    // Hook và cảnh chốt dùng chung tư thế để khung cuối nối về khung đầu.
    const k = f >= t.outro ? 1 - move(t.end - 14, 12) : f < t.h2 ? 0 : move(t.h2);
    const wave = f >= t.outro ? Math.sin((f - t.outro) / 2.6) * 0.25 * k : 0;
    bot = {turn: 0.12, head: [0, 0, 0.05 + 0.13 * k], mood: 'happy', left: [0.35, 1.9 + wave], right: [0.2, 0.25 + 0.3 * k]};
  } else if (f < t.twist) {
    const joy = move(t.s3 - 2);
    boss.right = [mix(0.3, 1.25, move(t.s1)), 0];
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
    boss = {turn: mix(-0.32, 0.75, away), head: [mix(-0.12, 0.1, away), 0.05, 0], mood: 'neutral', cup: 'right', right: [1.25, 0]};
    const sad = move(t.stamp1, 6);
    bot = {turn: 0.32, head: [0.12, 0.16 * sad, -0.12 * sad], mood: sad > 0.4 ? 'sad' : 'happy', right: [0.9 * sad, 0], left: [0.9 * sad, 0]};
  } else if (f < t.answer) {
    bot = {head: [0.1, 0, 0], mood: 'happy'};
    boss = {head: [-0.1, 0, 0], mood: 'neutral', left: [1.6, 0.3 + (f > t.e2 ? Math.sin(f / 2.5) * 0.35 : 0)]};
  } else if (f < t.replay) {
    bot = {head: [0, 0, 0.06], mood: 'happy', left: [0.4, 1.8]};
    boss = {mood: 'happy'};
  } else {
    const bow = move(t.r2, 7) * (1 - move(t.r2 + voice.r2.frames - 4, 8));
    boss.right = [mix(0.3, 1.25, move(t.r1)), 0];
    boss.head = [-0.12, f >= t.r3 ? Math.max(0, Math.sin((f - t.r3) / 4)) * 0.16 : 0, 0];
    bot.bow = 0.42 * bow;
    // Trao cốc: robot đưa tay ra, cốc đi từ tay sếp sang tay robot, rồi robot nâng lên mừng.
    const pass = t.r3 + 6;
    bot.left = [mix(0, 1.25, move(t.r3 - 2)), 0];
    const k = move(pass, 9);
    if (k > 0) {
      const joy = move(pass + 10);
      const a = cupPosition([0.82, 0, 0], -0.32, -1, [1.25, 0]);
      const b = cupPosition([-0.82, 0, 0], 0.32, 1, [1.25, 0]);
      boss.cup = undefined;
      boss.right = [mix(1.25, 0, move(pass + 10)), 0];
      if (k < 1) cup = a.lerp(b, k).toArray();
      else bot.cup = 'left';
      bot.mood = 'star';
      bot.turn = mix(0.32, 0.1, joy);
      bot.head = [0.05, -0.05 * joy, 0.1 * joy];
      bot.left = [mix(1.25, 1.45, joy), 0];
      bot.right = [2.2 * joy, 0.12];
      bot.hop = Math.abs(Math.sin((f - pass - 10) / 5)) * 0.08 * joy;
    }
  }
  bot = {...bot, mouth: botMouth, blink: blinkAt(20), hop: (bot.hop ?? 0) + breathe};
  boss = {...boss, mouth: bossMouth, blink: blinkAt(60), hop: -breathe};

  const lesson = f >= t.explain && f < t.replay;
  const scene = (from: number, to: number, children: ReactNode) => (
    <Sequence from={from} durationInFrames={to - from} layout="none">{children}</Sequence>
  );
  const sound = (name: string, at: number, volume = 1) => (
    <Sequence key={`${name}${at}`} from={at} layout="none"><Html5Audio src={file(name)} volume={volume} /></Sequence>
  );
  const coffee = <>コーヒー、<R k="飲" f="の" />む？</>;
  const rows = [t.e1 + Math.round(voice.e1.frames * 0.62), t.e2, t.e3];
  const pops = [t.s1, t.s2, t.s3, t.t1, t.explain + 4, ...rows, t.answer + 4, t.r1, t.r2, t.r3, t.outro + 4];

  return (
    <AbsoluteFill style={{background: '#C1C5C9'}}>
      <ThreeCanvas flat width={width} height={height} shadows camera={{fov: 30}} gl={{antialias: true}}>
        <Camera shot={close ? 'close' : 'wide'} />
        <Office />
        {!close && <Robot boss pose={boss} position={[0.82, 0, 0]} />}
        {cup && <Cup position={cup} />}
        <Robot pose={bot} position={[close ? 0 : -0.82, 0, 0]} />
      </ThreeCanvas>
      {lesson && <AbsoluteFill style={{background: C.cream, opacity: 0.68}} />}

      {scene(0, t.situation, <>
        <Card>Nghe <span style={{color: C.red}}>「いいです」</span><br />= ĐỒNG Ý à??</Card>
        <Bubble x={540} bottom={790}>いいです！</Bubble>
      </>)}

      {scene(t.situation, t.twist, <>
        {f < t.s2 && <Label text="Sếp mời cà phê:" top={300} />}
        {f < t.s2 && <Bubble x={808} bottom={690} at={t.s1 - t.situation - 2} sub="Uống cà phê không?">{coffee}</Bubble>}
        {f >= t.s2 - 2 && f < t.s3 - 4 && <Bubble x={272} bottom={620} at={t.s2 - t.situation - 2}>いいです！</Bubble>}
        {f >= t.s3 - 2 && <Card color={C.yellow} background="#FFFBE6" at={t.s3 - t.situation - 2}>
          <div style={{fontSize: 56}}>💭 いい = tốt</div><div style={{color: C.green}}>→ ĐỒNG Ý!</div>
        </Card>}
      </>)}

      {scene(t.twist, t.explain, <>
        <Bubble x={808} bottom={690} at={t.t1 - t.twist - 2} sub="À, không uống à." color={C.red}>あ、いらないのね。</Bubble>
        <Stamp text="SAI RỒI!" ok={false} at={t.stamp1 - t.twist} top={300} />
      </>)}

      {scene(t.explain, t.answer, <>
        <Card at={4}>
          <div style={{...JA, fontSize: 80, color: C.red, lineHeight: 1.2}}>「いいです」</div>
          <div style={{fontSize: 43}}>khi được mời</div>
          <div style={{fontSize: 74, color: C.red}}>= THÔI, KHỎI Ạ</div>
        </Card>
        <div style={{position: 'absolute', left: 130, top: 680, display: 'flex', flexDirection: 'column', gap: 18}}>
          <Row at={rows[0] - t.explain} icon="☕">Là lời từ chối nhẹ nhàng</Row>
          <Row at={rows[1] - t.explain} icon="✋">Hay kèm xua tay</Row>
          <Row at={rows[2] - t.explain} icon="👍">Khen hay: <span style={{...JA, fontSize: 46, color: C.green}}>いいですね！</span></Row>
        </div>
      </>)}

      {scene(t.answer, t.replay, <Card color={C.green} background={C.mint} at={4}>
        <div style={{fontSize: 43, color: C.green}}>CÂU NÊN ĐÁP</div>
        <div style={{...JA, fontSize: 68, lineHeight: 1.6}}><Mark on={f >= t.c2}>はい、いただきます。</Mark></div>
        <div style={{...VI, fontWeight: 600, fontSize: 30, color: C.gray}}>hai, itadakimasu.</div>
        <div style={{...VI, fontWeight: 600, fontSize: 40}}>“Dạ, cho em xin ạ.”</div>
      </Card>)}

      {scene(t.replay, t.outro, <>
        {f < t.r2 - 2 && <Bubble x={808} bottom={690} at={t.r1 - t.replay - 2}>{coffee}</Bubble>}
        {f >= t.r2 - 2 && f < t.r3 - 2 && <Bubble x={272} bottom={620} at={t.r2 - t.replay - 2}>はい、いただきます！</Bubble>}
        {f >= t.r3 - 2 && <Bubble x={808} bottom={690} at={t.r3 - t.replay - 2} sub="Đây, mời em." color={C.green}>はい、どうぞ。</Bubble>}
        <Stamp text="ĐÚNG RỒI!" ok at={t.stamp2 - t.replay} top={300} />
      </>)}

      {scene(t.outro, t.end, <>
        <Card at={4}>Nhớ chưa nào?<div style={{fontSize: 38, color: '#2860A8'}}>www.vinamexhr.vn</div></Card>
        {f >= t.end - 14 && <Bubble x={540} bottom={790} at={t.end - t.outro - 14}>いいです…？</Bubble>}
      </>)}

      {/* Cảnh cận đã có logo trên bụng robot nên không cần nhãn */}
      {!close && <div style={{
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
