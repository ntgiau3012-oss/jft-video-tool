import {ThreeCanvas} from '@remotion/three';
import {AbsoluteFill, Html5Audio, Img, Sequence, interpolate, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import type {Beat, PropKind, Story, Voice} from './episode';
import {act, blend} from './robot/acts';
import {Camera, Set, TABLE_TOP, Table, type Shot} from './robot/Set';
import {Prop, Robot, holdPosition, type Pose} from './robot/Robot';
import {storyPlan} from './story.mjs';
import {C, Card, JA, Label, Mark, Stamp, VI, usePop} from './style';
import {Ja, Rich, Row, Speech, fit, split} from './text';

const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const HEIGHT: Partial<Record<PropKind, number>> = {natto: 0.115};
const TONES = {hook: [C.red, C.white], thought: [C.yellow, '#FFFBE6'], bad: [C.red, C.white], good: [C.green, C.mint]} as const;

/** Bay nhanh vào vị trí, nảy nhẹ. */
const OnTable = ({kind, count = 1, at}: {kind: PropKind; count?: number; at: number}) => {
  const f = useCurrentFrame();
  return (
    <group position={[0, TABLE_TOP + 0.06, 0.45]}>
      {Array.from({length: count}, (_, n) => {
        const k = interpolate(f - at - n * 5, [0, 7], [0, 1], clamp);
        return k > 0 && (
          <group key={n} position={[Math.sin(n * 2.3) * 0.02, n * (HEIGHT[kind] ?? 0.12) + (1 - k) ** 2 * 0.9, 0]} rotation={[0, Math.sin(n * 3.1) * 0.12, 0]}>
            <Prop kind={kind} />
          </group>
        );
      })}
    </group>
  );
};

const Rewind = ({at}: {at: number}) => {
  const f = useCurrentFrame() - at;
  const pop = usePop(at);
  if (f > 13) return null;
  return (
    <AbsoluteFill style={{background: `repeating-linear-gradient(rgba(255,255,255,.34) 0 6px, rgba(31,35,48,.16) 6px 20px)`, backgroundPositionY: f * 31, alignItems: 'center', justifyContent: 'center'}}>
      <div style={{fontSize: 260, scale: String(pop)}}>⏪</div>
    </AbsoluteFill>
  );
};

export const StoryEpisode = ({story, voice}: {slug: string; story: Story | null; voice: Voice | null}) => {
  const f = useCurrentFrame();
  const {width, height} = useVideoConfig();
  if (!voice || !story) return null;
  const plan = storyPlan(story, voice);
  const s = Math.max(0, plan.scenes.findIndex((x) => f < x.end));
  const {scene, from, beats} = plan.scenes[s];
  const b = Math.max(0, beats.findLastIndex((x) => f >= x.from));
  const now = beats[b];
  const {beat} = now;
  const solo = !scene.partner;
  const shot: Shot = solo ? 'close' : (beat.shot ?? 'wide');
  const file = (name: string) => staticFile(`voice/${story.slug}/${name}.wav`);

  // Đồ trên tay, trên bàn giữ nguyên tới khi có nhịp đổi.
  const last = <K extends keyof Beat>(key: K) => beats.slice(0, b + 1).findLast((x) => x.beat[key] !== undefined);
  const botHold = last('botHold')?.beat.botHold;
  const held = last('partnerHold');
  const table = last('table');

  const mouth = (who: Beat['who']) => {
    const i = f - now.start;
    return (beat.who ?? 'bot') === who && voice[now.id] && i >= 0 && i < voice[now.id].frames ? voice[now.id].mouth[i] : 0;
  };
  const poseOf = (who: 'bot' | 'partner', side: 1 | -1 | 0): Pose => {
    const at = (n: number) => {
      const x = beats[n];
      const name = x.beat[who] ?? ((x.beat.who ?? 'bot') === who ? 'talk' : 'idle');
      return {name, start: x.from};
    };
    // Giữ cùng cử chỉ qua nhiều nhịp thì không khởi động lại.
    let n = b;
    while (n > 0 && at(n - 1).name === at(b).name) n--;
    const pose = act(at(b).name, f - at(n).start, side);
    const cut = b > 0 && (beats[b - 1].beat.shot ?? 'wide') !== (beat.shot ?? 'wide');
    return n > 0 && n === b && !cut ? blend(act(at(b - 1).name, f - at(b - 1).start, side), pose, f - now.from) : pose;
  };
  const blinkAt = (offset: number) => {
    const p = (f + offset) % 83;
    return p < 6 ? 1 - Math.abs(p - 3) / 3 : 0;
  };
  const breathe = Math.sin(f / 9) * 0.012;
  const bot = poseOf('bot', solo ? 0 : 1);
  bot.mouth = mouth('bot');
  bot.blink = blinkAt(20);
  bot.hop = (bot.hop ?? 0) + breathe;
  if (botHold) bot.hold = {hand: 'left', kind: botHold};
  const partner = scene.partner ? poseOf('partner', -1) : null;
  let falling: {position: [number, number, number]; spin: number} | null = null;
  if (partner) {
    const frozen = (beat.partner ?? '') === 'freeze';
    partner.mouth = mouth('partner');
    partner.blink = frozen ? 0 : blinkAt(60);
    partner.hop = (partner.hop ?? 0) - (frozen ? 0 : breathe);
    if (held?.beat.partnerHold === 'drop') {
      const k = Math.min(1, (f - held.from - 4) / 11);
      if (k <= 0) partner.hold = {hand: 'right', kind: 'chopsticks'};
      else {
        const p = holdPosition([0.82, 0, 0], -0.2, -1, [1.0, 0]);
        falling = {position: [p.x - 0.1 * k, Math.max(0.05, p.y + 0.15 - (p.y + 0.1) * k * k), p.z + 0.25 * k], spin: k * 2.1};
      }
    } else if (held?.beat.partnerHold) partner.hold = {hand: 'right', kind: held.beat.partnerHold};
  }

  // Thẻ và bong bóng: nhịp có `keep` thì dùng của nhịp trước.
  let c = b;
  while (c > 0 && beats[c].beat.keep) c--;
  const shown = beats[c];
  const {card} = shown.beat;
  const cardAt = s === 0 && c === 0 ? undefined : shown.start - 3;
  const rows = beats.slice(0, b + 1).filter((x) => x.beat.row);
  const lift = solo ? rows.reduce((sum, x, i) => sum + (i === 0 ? 0 : 0.36) * interpolate(f, [x.from - 6, x.from + 4], [0, 1], clamp), 0) : 0;
  const raise = scene.helmets ? 46 : 0;
  const spot = shot === 'wide'
    ? (shown.beat.who === 'partner' ? {x: 808, bottom: 690 - raise} : {x: 272, bottom: 620 - raise})
    : {x: 540, bottom: solo ? 790 : 770 - raise};
  const [color, background] = card ? TONES[card.tone] : [C.red, C.white];
  const stamped = beats.slice(0, b + 1).find((x) => x.beat.stamp);
  const push = shot === 'wide' ? 0 : interpolate(f - now.from, [0, 90], [0, 0.45], clamp);

  return (
    <AbsoluteFill style={{background: '#C1C5C9'}}>
      <ThreeCanvas flat width={width} height={height} shadows camera={{fov: 30}} gl={{antialias: true}}>
        <Camera shot={shot} lift={lift} push={solo ? 0 : push} />
        <Set key={scene.place} place={scene.place} sign={shot === 'wide'} />
        {table?.beat.table && <Table />}
        {table?.beat.table && <OnTable {...table.beat.table} at={table === beats[0] ? from - 60 : table.start} />}
        {partner && <Robot key={scene.partner} look={scene.partner} pose={partner} helmet={scene.helmets} position={[0.82, 0, 0]} />}
        {falling && <group position={falling.position} rotation={[0, 0, falling.spin]}><Prop kind="chopsticks" /></group>}
        <Robot pose={bot} helmet={scene.helmets} position={[solo ? 0 : -0.82, 0, 0]} />
      </ThreeCanvas>

      {scene.label && !card && !stamped && <Label text={scene.label} top={300 - raise} />}
      {shown.beat.ja && (!card || card.tone === 'hook') && !shown.beat.row && (
        <Speech key={`b${shown.id}`} {...spot} at={cardAt} say={{ja: shown.beat.ja, vi: shown.beat.vi}} color={stamped && !stamped.beat.stamp!.ok ? C.red : undefined} />
      )}
      {card && (
        <Card key={`c${shown.id}`} color={color} background={background} at={cardAt}>
          {card.answer && <>
            <div style={{fontSize: 43, color: C.green}}>CÂU NÊN ĐÁP</div>
            {split(story.answer.ja).map((line, _, all) => (
              <div key={line} style={{...JA, fontSize: Math.min(...all.map((l) => fit(l, 80, 730))), lineHeight: 1.6, whiteSpace: 'nowrap'}}>
                <Mark on={beats.slice(0, b + 1).some((x) => x.beat.ja && x.beat.keep)}><Ja text={line} /></Mark>
              </div>
            ))}
            <div style={{fontWeight: 600, fontSize: 30, color: C.gray}}>{story.answer.romaji}</div>
            <div style={{fontWeight: 600, fontSize: 40}}>“{story.answer.vi}”</div>
          </>}
          {card.lines?.map((line, i) => (
            <div key={line} style={{fontSize: fit(line, i === 0 && card.tone !== 'hook' ? 58 : 66, 730), whiteSpace: 'nowrap'}}><Rich text={line} color={card.tone === 'thought' ? C.green : color} /></div>
          ))}
          {card.credit && <>
            <div style={{fontSize: 38, color: '#2860A8'}}>www.vinamexhr.vn</div>
            <div style={{fontWeight: 600, fontSize: 26, color: C.gray}}>Chủ đề tham khảo: Irodori {story.source.book}, Bài {story.source.lesson}</div>
          </>}
        </Card>
      )}
      {rows.length > 0 && (
        <div style={{position: 'absolute', left: 130, top: 530, display: 'flex', flexDirection: 'column', gap: 18}}>
          {rows.map((x, i) => (
            <Row key={`r${x.id}`} at={x.start - 3} icon={x.beat.row!.icon} on={i === rows.length - 1 ? 1 : 0}
              wiggle={i === rows.length - 1 ? Math.sin((f - x.start) / 2.2) * 14 * Math.exp(-(f - x.start) / 24) : 0}>
              <span style={{...JA, fontSize: 48, color: C.green}}><Ja text={x.beat.row!.ja} /></span>
              <span style={{display: 'block', fontWeight: 600, fontSize: 32, color: C.gray}}>{x.beat.row!.text}</span>
            </Row>
          ))}
        </div>
      )}
      {stamped && !card && <Stamp key={`t${stamped.id}`} text={stamped.beat.stamp!.text} ok={stamped.beat.stamp!.ok} at={stamped.start + 2} {...(shown.beat.ja ? {x: spot.x < 540 ? 755 : 325, top: 275} : {top: 290})} />}

      {shot === 'wide' && <div style={{
        ...VI, position: 'absolute', left: '50%', top: 1364, translate: '-50% 0', display: 'flex', alignItems: 'center', gap: 22,
        background: 'rgba(255,255,255,.92)', borderRadius: 18, padding: '12px 26px', fontSize: 32, color: '#2860A8', whiteSpace: 'nowrap',
      }}>
        <Img src={staticFile('logo.png')} style={{height: 56}} />www.vinamexhr.vn
      </div>}
      {scene.label?.startsWith('⏪') && <Rewind at={from} />}

      {plan.scenes.flatMap((x, i) => x.beats.flatMap((y, j) => {
        const sound = (name: string, at: number, volume = 1) => <Sequence key={`${name}${at}`} from={Math.max(0, at)} layout="none"><Html5Audio src={file(name)} volume={volume} /></Sequence>;
        return [
          voice[y.id] && sound(y.id, y.start),
          (y.beat.ja || y.beat.card || y.beat.row) && !(y.beat.keep && !y.beat.row) && i + j > 0 && sound('pop', y.start - 2, 0.6),
          y.beat.stamp && sound('stamp', y.start + 3),
          y.beat.stamp && sound(y.beat.stamp.ok ? 'ding' : 'wrong', y.start + 6),
          y.beat.sound && sound(y.beat.sound, y.start),
          j === 0 && x.scene.label?.startsWith('⏪') && sound('whoosh', x.from),
          ...Array.from({length: (y.beat.table?.count ?? 1) - 1}, (_, n) => sound('pop', y.start + (n + 1) * 5, 0.5)),
        ];
      }))}
    </AbsoluteFill>
  );
};
