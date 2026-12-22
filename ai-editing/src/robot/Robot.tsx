import {useMemo} from 'react';
import {continueRender, delayRender, staticFile} from 'remotion';
import {CanvasTexture, SRGBColorSpace} from 'three';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';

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
  mood?: 'happy' | 'neutral' | 'sad' | 'star';
  /** Tay phải cầm cốc cà phê. */
  cup?: boolean;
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
  g.strokeStyle = g.fillStyle = glow;
  g.shadowColor = glow;
  g.shadowBlur = 18;
  g.lineCap = 'round';
  for (const x of [148, 364]) {
    const open = Math.max(0.06, 1 - blink);
    g.beginPath();
    if (mood === 'star') {
      for (let i = 0; i < 10; i++) {
        const r = i % 2 ? 24 : 54;
        const a = -Math.PI / 2 + (i * Math.PI) / 5;
        g.lineTo(x + r * Math.cos(a), 130 + r * Math.sin(a) * open);
      }
      g.closePath();
    } else {
      g.ellipse(x, 130, 34, 48 * open, 0, 0, Math.PI * 2);
    }
    g.fill();
    if (mood !== 'star' && open > 0.5) {
      g.save();
      g.shadowBlur = 0;
      g.fillStyle = '#ffffff';
      g.beginPath();
      g.arc(x + 11, 110, 11, 0, Math.PI * 2);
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
  for (const x of [72, 440]) {
    g.beginPath();
    g.ellipse(x, 214, 34, 18, 0, 0, Math.PI * 2);
    g.fill();
  }
};

const Box = ({size, r, color, rough = 0.3, gloss = 1, ...rest}: {
  size: [number, number, number]; r: number; color: string; rough?: number; gloss?: number;
  position?: [number, number, number]; rotation?: [number, number, number];
}) => {
  const geometry = useMemo(() => new RoundedBoxGeometry(...size, 8, r), [...size, r]);
  return (
    <mesh geometry={geometry} castShadow receiveShadow {...rest}>
      <meshPhysicalMaterial color={color} roughness={rough} envMapIntensity={gloss} specularIntensity={gloss} clearcoat={0.6 * gloss} clearcoatRoughness={0.25} />
    </mesh>
  );
};

export const Cup = (props: {position?: [number, number, number]; rotation?: [number, number, number]}) => (
  <group {...props}>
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

const Arm = ({side, swing, color, hand, cup}: {
  side: 1 | -1; swing: [number, number]; color: string; hand: string; cup?: boolean;
}) => (
  <group position={[0.5 * side, 0.93, 0]} rotation={[-swing[0], 0, (0.22 + swing[1]) * side]}>
    <mesh castShadow>
      <sphereGeometry args={[0.13, 32, 24]} />
      <meshPhysicalMaterial color={hand} roughness={0.35} clearcoat={0.5} />
    </mesh>
    <mesh position={[0, -0.2, 0]} castShadow>
      <capsuleGeometry args={[0.085, 0.2, 8, 24]} />
      <meshPhysicalMaterial color={color} roughness={0.3} clearcoat={0.6} />
    </mesh>
    <group position={[0, -0.42, 0]}>
      <mesh castShadow>
        <sphereGeometry args={[0.13, 32, 24]} />
        <meshPhysicalMaterial color={hand} roughness={0.35} clearcoat={0.5} />
      </mesh>
      {/* Bù góc tay để cốc luôn đứng thẳng */}
      {cup && (
        <group rotation={[swing[0], 0, 0]}>
          <Cup position={[0, 0.2, 0.06]} />
        </group>
      )}
    </group>
  </group>
);

/** Cao khoảng 2.1 đơn vị, chân ở y = 0. `boss` là phiên bản sếp: đeo kính, thắt cà vạt. */
export const Robot = ({pose, boss = false, position = [0, 0, 0]}: {
  pose: Pose; boss?: boolean; position?: [number, number, number];
}) => {
  const face = useMemo(() => texture(512, 340), []);
  const belly = useMemo(() => texture(1024, 760), []);
  drawFace(face.ctx, boss ? '#ffe3a3' : '#6ff0ff', pose);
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

  const shell = boss ? '#3b4a68' : '#fbfcff';
  const accent = boss ? '#8d99ae' : '#2860A8';
  const [yaw, pitch, tilt] = pose.head ?? [0, 0, 0];

  return (
    <group position={[position[0], position[1] + (pose.hop ?? 0), position[2]]} rotation={[0, pose.turn ?? 0, 0]}>
      {[-1, 1].map((s) => (
        <group key={s} position={[0.2 * s, 0, 0]}>
          <Box size={[0.17, 0.3, 0.17]} r={0.08} color={accent} position={[0, 0.25, 0]} />
          <Box size={[0.29, 0.17, 0.4]} r={0.08} color={shell} position={[0, 0.085, 0.05]} />
        </group>
      ))}
      <group position={[0, 0.35, 0]} rotation={[pose.bow ?? 0, 0, 0]}>
        <group position={[0, -0.35, 0]}>
          <Box size={[0.92, 0.78, 0.68]} r={0.27} color={shell} position={[0, 0.72, 0]} />
          {boss ? (
            <>
              <Box size={[0.4, 0.5, 0.05]} r={0.024} color="#ffffff" position={[0, 0.76, 0.335]} />
              <Box size={[0.12, 0.1, 0.06]} r={0.028} color="#F9B233" position={[0, 0.95, 0.365]} />
              <mesh position={[0, 0.74, 0.37]} scale={[1, 1, 0.3]} castShadow>
                <coneGeometry args={[0.1, 0.36, 4]} />
                <meshStandardMaterial color="#F9B233" roughness={0.5} />
              </mesh>
            </>
          ) : (
            <>
              <Box size={[0.75, 0.57, 0.07]} r={0.034} color="#dfe8f5" position={[0, 0.72, 0.325]} />
              <Box size={[0.7, 0.52, 0.07]} r={0.034} color="#ffffff" position={[0, 0.72, 0.335]} />
              <mesh position={[0, 0.72, 0.3745]}>
                <planeGeometry args={[0.62, 0.46]} />
                <meshBasicMaterial map={belly.map} transparent toneMapped={false} />
              </mesh>
            </>
          )}
          <Arm side={-1} swing={pose.right ?? [0, 0]} color={shell} hand={accent} cup={pose.cup} />
          <Arm side={1} swing={pose.left ?? [0, 0]} color={shell} hand={accent} />
          <mesh position={[0, 1.13, 0]}>
            <cylinderGeometry args={[0.17, 0.2, 0.12, 32]} />
            <meshStandardMaterial color={accent} roughness={0.4} />
          </mesh>
          <group position={[0, 1.15, 0]} rotation={[pitch, yaw, tilt]}>
            <Box size={[1.24, 0.92, 0.86]} r={0.34} color={shell} position={[0, 0.46, 0]} />
            <Box size={[1.0, 0.68, 0.12]} r={0.058} color="#141b2e" rough={0.4} gloss={0.12} position={[0, 0.45, 0.4]} />
            <mesh position={[0, 0.45, 0.463]}>
              <planeGeometry args={[0.94, 0.624]} />
              <meshBasicMaterial map={face.map} transparent toneMapped={false} />
            </mesh>
            {[-1, 1].map((s) => (
              <group key={s} position={[0.63 * s, 0.46, 0]} rotation={[0, 0, Math.PI / 2]}>
                <mesh castShadow>
                  <cylinderGeometry args={[0.19, 0.19, 0.1, 40]} />
                  <meshPhysicalMaterial color={accent} roughness={0.35} clearcoat={0.5} />
                </mesh>
                <mesh>
                  <cylinderGeometry args={[0.1, 0.1, 0.13, 32]} />
                  <meshStandardMaterial color="#F9B233" roughness={0.4} />
                </mesh>
              </group>
            ))}
            {boss ? (
              <group position={[0, 0.51, 0.485]}>
                {[-0.2, 0.2].map((x) => (
                  <mesh key={x} position={[x, 0, 0]} castShadow>
                    <torusGeometry args={[0.15, 0.018, 12, 40]} />
                    <meshStandardMaterial color="#F9B233" roughness={0.3} metalness={0.4} />
                  </mesh>
                ))}
                <mesh rotation={[0, 0, Math.PI / 2]}>
                  <cylinderGeometry args={[0.016, 0.016, 0.1, 12]} />
                  <meshStandardMaterial color="#F9B233" roughness={0.3} metalness={0.4} />
                </mesh>
              </group>
            ) : (
              <>
                <mesh position={[0, 0.99, 0]} castShadow>
                  <cylinderGeometry args={[0.022, 0.03, 0.18, 16]} />
                  <meshStandardMaterial color={accent} roughness={0.4} />
                </mesh>
                <mesh position={[0, 1.12, 0]} castShadow>
                  <sphereGeometry args={[0.085, 32, 24]} />
                  <meshStandardMaterial color="#F9B233" emissive="#F9B233" emissiveIntensity={0.35} roughness={0.3} />
                </mesh>
              </>
            )}
          </group>
        </group>
      </group>
    </group>
  );
};
