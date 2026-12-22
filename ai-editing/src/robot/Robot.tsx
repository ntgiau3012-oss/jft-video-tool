import {useMemo} from 'react';
import type {PartnerLook, PropKind} from '../episode';
import {Emoji, Chopsticks, IceCream, Natto, Sashimi, Udon, Yakitori} from './Food';
import {continueRender, delayRender, staticFile} from 'remotion';
import {BufferGeometry, CanvasTexture, Euler, LatheGeometry, PlaneGeometry, SRGBColorSpace, SphereGeometry, Vector2, Vector3} from 'three';

export type Pose = {
  /** Quay đầu (radian): [ngang, dọc, nghiêng]. */
  head?: [number, number, number];
  /** Quay cả thân quanh trục đứng. */
  turn?: number;
  /** Cúi người. */
  bow?: number;
  /** Nhún theo trục y. */
  hop?: number;
  /** Tay [ra trước, dang ngang]. 0 là buông xuôi, 1.57 là vuông góc. */
  left?: [number, number];
  right?: [number, number];
  mouth?: number;
  blink?: number;
  mood?: 'happy' | 'neutral' | 'sad' | 'star' | 'shock' | 'laugh';
  /** Tay đang cầm vật. */
  hold?: {hand: 'left' | 'right'; kind: PropKind};
};

const loadImage = (file: string) => {
  const img = new Image();
  const handle = delayRender(`Nạp ${file}`);
  img.onload = () => continueRender(handle);
  img.src = staticFile(file);
  return img;
};
const icon = loadImage('robot/icon.png');
const word = loadImage('robot/word.png');

const texture = (w: number, h: number) => {
  const canvas = document.createElement('canvas');
  canvas.width = w;
  canvas.height = h;
  const map = new CanvasTexture(canvas);
  map.colorSpace = SRGBColorSpace;
  map.anisotropy = 8;
  return {ctx: canvas.getContext('2d')!, map};
};

const drawFace = (g: CanvasRenderingContext2D, glow: string, {mouth = 0, blink = 0, mood = 'happy'}: Pose) => {
  g.clearRect(0, 0, 512, 340);
  g.shadowBlur = 0;
  g.fillStyle = '#0c1222';
  g.beginPath();
  g.roundRect(3, 3, 506, 334, 150);
  g.fill();
  g.strokeStyle = g.fillStyle = glow;
  g.shadowColor = glow;
  g.shadowBlur = 18;
  g.lineCap = 'round';
  for (const x of [165, 347]) {
    const open = Math.max(0.06, 1 - blink);
    g.beginPath();
    if (mood === 'shock') {
      // Mắt tròn xoe, con ngươi bé xíu.
      g.lineWidth = 9;
      g.arc(x, 130, 46, 0, Math.PI * 2);
      g.stroke();
      g.beginPath();
      g.arc(x, 130, 9, 0, Math.PI * 2);
    } else if (mood === 'star') {
      for (let i = 0; i < 10; i++) {
        const r = i % 2 ? 22 : 50;
        const a = -Math.PI / 2 + (i * Math.PI) / 5;
        g.lineTo(x + r * Math.cos(a), 130 + r * Math.sin(a) * open);
      }
      g.closePath();
    } else if (mood === 'laugh') {
      // Mắt cười híp lại hình vòng cung.
      g.lineWidth = 17;
      g.arc(x, 158, 42, Math.PI * 1.12, Math.PI * 1.88);
      g.stroke();
      g.beginPath();
    } else {
      g.ellipse(x, 130, 29, 48 * open, 0, 0, Math.PI * 2);
    }
    g.fill();
    if (mood !== 'star' && mood !== 'shock' && mood !== 'laugh' && open > 0.5) {
      g.save();
      g.shadowBlur = 0;
      g.fillStyle = '#ffffff';
      g.beginPath();
      g.arc(x + 9, 110, 10, 0, Math.PI * 2);
      g.fill();
      g.restore();
    }
    if (mood === 'sad') {
      const s = x < 256 ? 1 : -1;
      g.lineWidth = 11;
      g.beginPath();
      g.moveTo(x - 36 * s, 66);
      g.lineTo(x + 30 * s, 44);
      g.stroke();
    }
  }
  g.lineWidth = 12;
  g.beginPath();
  if (mouth > 0.12) {
    g.ellipse(256, 226, 26 + 12 * mouth, 8 + 32 * mouth, 0, 0, Math.PI * 2);
    g.fill();
  } else if (mood === 'shock') {
    g.ellipse(256, 236, 15, 20, 0, 0, Math.PI * 2);
    g.stroke();
  } else if (mood === 'sad') {
    g.arc(256, 262, 34, Math.PI * 1.2, Math.PI * 1.8);
    g.stroke();
  } else if (mood === 'neutral') {
    g.moveTo(230, 228);
    g.lineTo(282, 228);
    g.stroke();
  } else {
    g.arc(256, 196, 44, Math.PI * 0.18, Math.PI * 0.82);
    g.stroke();
  }
  g.shadowBlur = 0;
  g.fillStyle = 'rgba(255,125,150,.6)';
  for (const x of [84, 428]) {
    g.beginPath();
    g.ellipse(x, 214, 34, 18, 0, 0, Math.PI * 2);
    g.fill();
  }
  if (mood === 'shock') {
    // Giọt mồ hôi
    g.fillStyle = '#9fd8ff';
    g.beginPath();
    g.moveTo(432, 44);
    g.quadraticCurveTo(466, 96, 432, 104);
    g.quadraticCurveTo(398, 96, 432, 44);
    g.fill();
  }
};

type XYZ = [number, number, number];

/** Khối cầu hơi vuông, mềm: dùng cho đầu và mặt kính ôm theo đầu. */
const HEAD: XYZ = [0.66, 0.48, 0.54];
const soften = (g: BufferGeometry, grow = 1) => {
  const pos = g.attributes.position;
  const v = new Vector3();
  for (let i = 0; i < pos.count; i++) {
    v.fromBufferAttribute(pos, i).normalize();
    const n = 2.5;
    const k = (Math.abs(v.x) ** n + Math.abs(v.y) ** n + Math.abs(v.z) ** n) ** (-1 / n) * grow;
    pos.setXYZ(i, v.x * k * HEAD[0], v.y * k * HEAD[1], v.z * k * HEAD[2]);
  }
  g.computeVertexNormals();
  return g;
};

/** Thân thon: bán kính theo chiều cao, vai rộng, thu dần xuống hông. */
const BODY_LOW = 0.3;
const BODY_HIGH = 1.13;
const DEPTH = 0.82;
const bodyRadius = (y: number) => {
  const t = Math.min(1, Math.max(0, (y - BODY_LOW) / (BODY_HIGH - BODY_LOW)));
  const cap = Math.min(1, (1 - Math.max(0, 1 - t / 0.22) ** 2.4) ** (1 / 2.4)) * Math.min(1, (1 - Math.max(0, (t - 0.6) / 0.4) ** 2.4) ** (1 / 2.4));
  return (0.31 + 0.12 * Math.sin(Math.min(1, t / 0.62) * (Math.PI / 2))) * cap;
};
/** Tấm phẳng uốn ôm sát mặt trước của thân. */
const onBody = (w: number, h: number, y: number, lift: number) => {
  const g = new PlaneGeometry(w, h, 40, 40);
  const pos = g.attributes.position;
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i);
    const py = pos.getY(i) + y;
    pos.setXYZ(i, x, py, Math.sqrt(Math.max(0, bodyRadius(py) ** 2 - x * x)) * DEPTH + lift);
  }
  g.computeVertexNormals();
  return g;
};

const Gloss = ({color}: {color: string}) => (
  <meshPhysicalMaterial color={color} roughness={0.22} clearcoat={1} clearcoatRoughness={0.08} />
);

const SHOULDER = 0.47;
const armAngles = (side: 1 | -1, swing: [number, number]): XYZ => [-swing[0], 0, (0.16 + swing[1]) * side];
/** Vị trí vật trong cảnh khi nằm trên tay, để đưa vật từ tay này sang tay kia. */
export const holdPosition = (position: XYZ, turn: number, side: 1 | -1, swing: [number, number]) =>
  new Vector3(0, -0.45, 0)
    .applyEuler(new Euler(...armAngles(side, swing)))
    .add(new Vector3(SHOULDER * side, 0.94 + 0.19, 0.05))
    .applyEuler(new Euler(0, turn, 0))
    .add(new Vector3(...position));

const Cup = () => (
  <group>
    <mesh castShadow>
      <cylinderGeometry args={[0.13, 0.105, 0.24, 32]} />
      <meshStandardMaterial color="#ffffff" roughness={0.35} />
    </mesh>
    <mesh position={[0, 0.122, 0]}>
      <cylinderGeometry args={[0.112, 0.112, 0.004, 32]} />
      <meshStandardMaterial color="#4a2a18" roughness={0.25} />
    </mesh>
    <mesh position={[0.14, 0, 0]} castShadow>
      <torusGeometry args={[0.065, 0.02, 12, 24]} />
      <meshStandardMaterial color="#ffffff" roughness={0.35} />
    </mesh>
    <mesh position={[0, -0.02, 0]}>
      <cylinderGeometry args={[0.1275, 0.119, 0.06, 32]} />
      <meshStandardMaterial color="#2860A8" roughness={0.4} />
    </mesh>
  </group>
);

const Paper = () => (
  <group rotation={[-0.25, 0, 0]} position={[0, 0.06, 0]}>
    <mesh castShadow><boxGeometry args={[0.3, 0.4, 0.012]} /><meshStandardMaterial color="#ffffff" roughness={0.7} /></mesh>
    {[0.12, 0.05, -0.02, -0.09].map((y, i) => (
      <mesh key={y} position={[i === 3 ? -0.05 : 0, y, 0.008]}>
        <boxGeometry args={[i === 3 ? 0.12 : 0.22, 0.022, 0.002]} />
        <meshStandardMaterial color={i === 0 ? '#2860A8' : '#9aa3b2'} />
      </mesh>
    ))}
  </group>
);

const Bag = () => (
  <group position={[0, 0.02, 0]}>
    <mesh castShadow><boxGeometry args={[0.3, 0.32, 0.18]} /><meshStandardMaterial color="#f4ead6" roughness={0.8} /></mesh>
    <mesh position={[0, 0, 0.092]}><boxGeometry args={[0.3, 0.07, 0.002]} /><meshStandardMaterial color="#F9B233" /></mesh>
    <mesh position={[0, 0.17, 0]}><torusGeometry args={[0.07, 0.01, 8, 24, Math.PI]} /><meshStandardMaterial color="#c9b48c" /></mesh>
  </group>
);

const PROPS = {cup: Cup, paper: Paper, bag: Bag, natto: Natto, chopsticks: Chopsticks, udon: Udon, sashimi: Sashimi, yakitori: Yakitori, icecream: IceCream};
export const Prop = ({kind, position}: {kind: PropKind; position?: XYZ}) => {
  if (kind.startsWith('emoji:')) return <group position={position}><Emoji text={kind.slice(6)} /></group>;
  const Item = PROPS[kind as keyof typeof PROPS];
  return <group position={position}><Item /></group>;
};

/** Màu trầm cho người đối thoại, để robot Vinamex luôn nổi nhất. */
const LOOKS: Record<PartnerLook, {shell: string; accent: string; glasses?: boolean; tie?: boolean}> = {
  boss: {shell: '#3b4a68', accent: '#8d99ae', glasses: true, tie: true},
  staff: {shell: '#4f8a80', accent: '#dfe9e5'},
  doctor: {shell: '#c3cfdc', accent: '#5f7f9e', glasses: true},
  neighbor: {shell: '#8b7391', accent: '#e3d8e6'},
  friend: {shell: '#7f8f6a', accent: '#e6eadb'},
};

const Arm = ({side, swing = [0, 0], color, hand, item}: {
  side: 1 | -1; swing?: [number, number]; color: string; hand: string; item?: PropKind;
}) => {
  const angles = armAngles(side, swing);
  return (
    <group position={[SHOULDER * side, 0.94, 0]} rotation={angles}>
      <mesh position={[0, -0.17, 0]} castShadow>
        <capsuleGeometry args={[0.078, 0.28, 12, 32]} />
        <Gloss color={color} />
      </mesh>
      <mesh position={[0, -0.43, 0]} scale={[1, 1.12, 1]} castShadow>
        <sphereGeometry args={[0.095, 32, 24]} />
        <Gloss color={hand} />
      </mesh>
      {/* Bù góc tay để vật luôn đứng thẳng */}
      {item && (
        <group position={[0, -0.45, 0]} rotation={[0, 0, -angles[2]]}>
          <group rotation={[-angles[0], 0, 0]}>
            <Prop kind={item} position={[0, 0.19, 0.05]} />
          </group>
        </group>
      )}
    </group>
  );
};

/** Cao khoảng 2.1 đơn vị, chân ở y = 0. Có `look` là người đối thoại, không có là robot Vinamex. */
export const Robot = ({pose, look, helmet = false, position = [0, 0, 0]}: {
  pose: Pose; look?: PartnerLook; helmet?: boolean; position?: XYZ;
}) => {
  const partner = look && LOOKS[look];
  const face = useMemo(() => texture(512, 340), []);
  const belly = useMemo(() => texture(1024, 760), []);
  const geo = useMemo(() => {
    const profile = Array.from({length: 49}, (_, i) => {
      const y = BODY_LOW + ((BODY_HIGH - BODY_LOW) * i) / 48;
      return new Vector2(bodyRadius(y), y);
    });
    return {
      head: soften(new SphereGeometry(1, 96, 64)),
      // Mặt kính: mảng cầu phía trước, rộng hơn nửa vòng đầu một chút.
      visor: soften(new SphereGeometry(1, 80, 48, Math.PI / 2 - 1.12, 2.24, Math.PI / 2 - 0.66, 1.32), 1.012),
      body: new LatheGeometry(profile, 96),
      logo: onBody(0.6, 0.445, 0.76, 0.004),
      tie: onBody(0.1, 0.3, 0.83, 0.012),
      knot: onBody(0.13, 0.07, 1.0, 0.016),
    };
  }, []);
  drawFace(face.ctx, partner ? '#ffe3a3' : '#6ff0ff', pose);
  face.map.needsUpdate = true;
  useMemo(() => {
    const g = belly.ctx;
    g.clearRect(0, 0, 1024, 760);
    g.imageSmoothingQuality = 'high';
    const h = 500;
    const w = (h * icon.width) / icon.height;
    g.drawImage(icon, 512 - w / 2, 20, w, h);
    g.drawImage(word, 52, 570, 920, (920 * word.height) / word.width);
    belly.map.needsUpdate = true;
  }, [belly]);

  const shell = partner ? partner.shell : '#fbfcff';
  const accent = partner ? partner.accent : '#2860A8';
  const light = partner ? '#F9B233' : '#6ff0ff';
  const [yaw, pitch, tilt] = pose.head ?? [0, 0, 0];

  return (
    <group position={[position[0], position[1] + (pose.hop ?? 0), position[2]]} rotation={[0, pose.turn ?? 0, 0]}>
      {[-1, 1].map((s) => (
        <group key={s} position={[0.155 * s, 0, 0]}>
          <mesh position={[0, 0.24, 0]} castShadow>
            <capsuleGeometry args={[0.085, 0.2, 12, 32]} />
            <Gloss color={shell} />
          </mesh>
          <mesh position={[0, 0.075, 0.05]} scale={[0.13, 0.078, 0.19]} castShadow>
            <sphereGeometry args={[1, 40, 24]} />
            <Gloss color={accent} />
          </mesh>
        </group>
      ))}
      <group position={[0, 0.35, 0]} rotation={[pose.bow ?? 0, 0, 0]}>
        <group position={[0, -0.35, 0]}>
          <mesh geometry={geo.body} scale={[1, 1, DEPTH]} castShadow receiveShadow>
            <Gloss color={shell} />
          </mesh>
          {partner ? (
            partner.tie && [geo.tie, geo.knot].map((g, i) => (
              <mesh key={i} geometry={g}><meshStandardMaterial color="#F9B233" roughness={0.45} /></mesh>
            ))
          ) : (
            <mesh geometry={geo.logo}>
              <meshBasicMaterial map={belly.map} transparent toneMapped={false} />
            </mesh>
          )}
          <Arm side={-1} swing={pose.right} color={shell} hand={accent} item={pose.hold?.hand === 'right' ? pose.hold.kind : undefined} />
          <Arm side={1} swing={pose.left} color={shell} hand={accent} item={pose.hold?.hand === 'left' ? pose.hold.kind : undefined} />
          {/* Cổ là một vòng sáng mảnh */}
          <mesh position={[0, 1.155, 0]}>
            <cylinderGeometry args={[0.13, 0.13, 0.1, 40]} />
            <meshStandardMaterial color="#1b2338" roughness={0.4} />
          </mesh>
          <mesh position={[0, 1.15, 0]} rotation={[Math.PI / 2, 0, 0]}>
            <torusGeometry args={[0.135, 0.014, 12, 48]} />
            <meshBasicMaterial color={light} />
          </mesh>
          <group position={[0, 1.17, 0]} rotation={[pitch, yaw, tilt]}>
            <group position={[0, 0.48, 0]}>
              <mesh geometry={geo.head} castShadow receiveShadow>
                <Gloss color={shell} />
              </mesh>
              <mesh geometry={geo.visor}>
                <meshPhysicalMaterial
                  map={face.map} emissiveMap={face.map} emissive="#ffffff" emissiveIntensity={0.85} transparent
                  roughness={0.25} envMapIntensity={0.3} specularIntensity={0.35}
                />
              </mesh>
              {[-1, 1].map((s) => (
                <group key={s} position={[0.655 * s, 0, 0]} rotation={[0, 0, Math.PI / 2]}>
                  <mesh castShadow>
                    <cylinderGeometry args={[0.15, 0.15, 0.06, 48]} />
                    <Gloss color={accent} />
                  </mesh>
                  <mesh position={[0, -0.032 * s, 0]} rotation={[Math.PI / 2, 0, 0]}>
                    <torusGeometry args={[0.1, 0.012, 12, 48]} />
                    <meshBasicMaterial color="#F9B233" />
                  </mesh>
                </group>
              ))}
              {helmet && (
                <group position={[0, 0.23, -0.02]}>
                  <mesh scale={[0.69, 0.36, 0.6]} castShadow>
                    <sphereGeometry args={[1, 64, 32, 0, Math.PI * 2, 0, Math.PI / 2]} />
                    <Gloss color="#F9B233" />
                  </mesh>
                  <mesh position={[0, 0.01, 0.06]} scale={[0.73, 1, 0.68]} castShadow>
                    <cylinderGeometry args={[1, 1, 0.035, 64]} />
                    <Gloss color="#F9B233" />
                  </mesh>
                  <mesh position={[0, 0.17, 0.545]} rotation={[-0.42, 0, 0]}>
                    <boxGeometry args={[0.2, 0.06, 0.02]} />
                    <meshStandardMaterial color="#2E9C59" />
                  </mesh>
                  <mesh position={[0, 0.17, 0.547]} rotation={[-0.42, 0, 0]}>
                    <boxGeometry args={[0.06, 0.18, 0.02]} />
                    <meshStandardMaterial color="#2E9C59" />
                  </mesh>
                </group>
              )}
              {partner?.glasses && (
                <group position={[0, 0.082, 0.55]}>
                  {[-0.27, 0.27].map((x) => (
                    <mesh key={x} position={[x, 0, 0]} rotation={[0, x * 1.1, 0]}>
                      <torusGeometry args={[0.155, 0.013, 12, 48]} />
                      <meshStandardMaterial color="#F9B233" roughness={0.3} />
                    </mesh>
                  ))}
                  <mesh position={[0, 0, 0.045]} rotation={[0, 0, Math.PI / 2]}>
                    <cylinderGeometry args={[0.011, 0.011, 0.24, 12]} />
                    <meshStandardMaterial color="#F9B233" roughness={0.3} />
                  </mesh>
                </group>
              )}
            </group>
          </group>
        </group>
      </group>
    </group>
  );
};
