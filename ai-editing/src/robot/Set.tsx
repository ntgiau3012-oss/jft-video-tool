import type {Place} from '../episode';
import {useThree} from '@react-three/fiber';
import {useLayoutEffect, useMemo} from 'react';
import {CanvasTexture, PMREMGenerator, RepeatWrapping, SRGBColorSpace} from 'three';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';

export type Shot = 'wide' | 'close' | 'bot' | 'partner';
const SHOTS: Record<Shot, [x: number, y: number, z: number, look: number]> = {
  wide: [0, 1.6, 11.2, 1.18], close: [0, 1.95, 8.9, 1.85], bot: [-0.82, 1.95, 7.4, 1.78], partner: [0.82, 1.95, 7.4, 1.78],
};

export const Camera = ({shot, lift = 0, push = 0}: {shot: Shot; lift?: number; push?: number}) => {
  const camera = useThree((s) => s.camera);
  const [x, y, z, look] = SHOTS[shot];
  // Nâng máy quay thì nhân vật lùi xuống, chừa chỗ cho thẻ chữ ở trên.
  camera.position.set(x, y + lift, z - push);
  camera.lookAt(x, look + lift, 0);
  camera.updateMatrixWorld();
  return null;
};

const paint = (w: number, h: number, draw: (g: CanvasRenderingContext2D) => void) => {
  const c = document.createElement('canvas');
  c.width = w;
  c.height = h;
  draw(c.getContext('2d')!);
  const t = new CanvasTexture(c);
  t.anisotropy = 16;
  t.colorSpace = SRGBColorSpace;
  return t;
};

type Block = [position: [number, number, number], size: [number, number, number], color: string];
const COUNTER: Block[] = [
  [[0, 0.5, -1.95], [3.1, 1.0, 0.8], '#e9e4da'],
  [[0, 1.03, -1.95], [3.3, 0.08, 0.95], '#5b6272'],
];
const SHELF: Block[] = [0.45, 1.05, 1.65, 2.25].flatMap((y, row): Block[] => [
  [[0, y - 0.25, -2.2], [4.4, 0.05, 0.5], '#8b93a0'],
  ...Array.from({length: 13}, (_, i): Block => [
    [-1.98 + i * 0.33, y - 0.05, -2.15], [0.24, 0.24 + ((i * 7 + row * 3) % 4) * 0.045, 0.24],
    ['#d9c9a3', '#9fb7c9', '#c9a79b', '#a9c0a6', '#e3dccb'][(i * 3 + row) % 5],
  ]),
]);
/** Mỗi nơi chỉ vài khối đơn giản, màu trầm, để thẻ chữ và robot nổi lên. */
type Poster = {text: string; color: string; background: string; position: [number, number, number]; size: [number, number]; vertical?: boolean};
const PLACES: Record<Place, {sign: string; wall: string; band: string; blocks: Block[]; posters?: Poster[]; lanterns?: number[]; floor?: string}> = {
  office: {sign: '事務所', wall: '#C1C5C9', band: '#84ACA2', blocks: [
    ...COUNTER, [[0, 1.42, -2.05], [0.62, 0.7, 0.5], '#2b3142'], [[0, 1.66, -1.76], [0.5, 0.16, 0.1], '#F9B233'],
  ]},
  shop: {sign: 'お店', wall: '#C6CACB', band: '#9DB4BE', blocks: SHELF},
  restaurant: {sign: '食堂', wall: '#CDC6BB', band: '#A98F76', blocks: [
    ...COUNTER,
    ...[-1.2, -0.4, 0.4, 1.2].map((x): Block => [[x, 2.35, -2.35], [0.74, 0.7, 0.04], '#5c7391']),
    [[0, 2.74, -2.35], [3.4, 0.05, 0.06], '#6e5a48'],
  ]},
  clinic: {sign: '受付', wall: '#CBD2D4', band: '#A3C0C4', blocks: [
    ...COUNTER, [[0, 1.75, -2.45], [0.2, 0.62, 0.05], '#5fa58f'], [[0, 1.75, -2.45], [0.62, 0.2, 0.05], '#5fa58f'],
  ]},
  station: {sign: '駅', wall: '#C4C8CC', band: '#7F9AB0', blocks: [
    ...[-1.8, -0.6, 0.6, 1.8].flatMap((x): Block[] => [
      [[x, 0.5, -1.9], [0.32, 1.0, 1.0], '#a7afba'], [[x, 1.03, -1.9], [0.34, 0.06, 1.02], '#4b566b'], [[x, 0.8, -1.39], [0.18, 0.1, 0.02], '#F9B233'],
    ]),
  ]},
  home: {sign: 'アパート', wall: '#CFCAC0', band: '#B3A58F', blocks: [
    [[0, 1.25, -2.45], [1.25, 2.5, 0.08], '#7d6a58'], [[0.45, 1.2, -2.38], [0.07, 0.22, 0.06], '#d8c27a'],
    [[-1.7, 0.35, -2.2], [0.9, 0.7, 0.45], '#a8937b'], [[1.7, 1.9, -2.48], [0.9, 1.1, 0.05], '#dfeaf0'],
  ]},
  factory: {sign: '工場', wall: '#BFC6CB', band: '#8CA0AC', floor: '#dfe3e4', blocks: [
    // Băng chuyền và thùng hàng
    [[0, 0.62, -1.75], [6, 0.1, 0.6], '#3f4757'], [[0, 0.5, -1.45], [6, 0.14, 0.04], '#F9B233'],
    ...[-1.9, -0.95, 0, 0.95, 1.9].map((x): Block => [[x, 0.28, -1.75], [0.1, 0.56, 0.5], '#8d97a5']),
    ...[-1.55, -0.1, 1.45].map((x, i): Block => [[x, 0.87, -1.75], [0.46, 0.4, 0.4], ['#c79a63', '#b98a55', '#cda36e'][i]]),
    // Máy
    [[-1.75, 1.5, -2.35], [1.0, 1.5, 0.3], '#5f8193'], [[-1.75, 1.85, -2.18], [0.62, 0.36, 0.04], '#1f2b3a'], [[-1.98, 1.4, -2.18], [0.1, 0.1, 0.05], '#D4443D'], [[-1.75, 1.4, -2.18], [0.1, 0.1, 0.05], '#2E9C59'],
    [[1.85, 1.4, -2.35], [0.9, 1.2, 0.3], '#6f8f9f'],
  ], posters: [{text: '安全第一', color: '#ffffff', background: '#2E9C59', position: [1.5, 2.75, -2.44], size: [0.34, 1.2], vertical: true}]},
  canteen: {sign: '社員食堂', wall: '#D8D0C2', band: '#B9A184', blocks: [
    ...COUNTER, [[0, 1.85, -2.5], [3.0, 1.0, 0.06], '#7f6a55'], [[0, 1.85, -2.46], [2.84, 0.86, 0.04], '#e8dfce'],
    [[-1.0, 1.17, -1.8], [0.34, 0.2, 0.34], '#b8bec7'], [[1.0, 1.15, -1.8], [0.44, 0.16, 0.34], '#b8bec7'],
  ], posters: ['うどん', 'カレー', '納豆', '定食'].map((text, i) => ({text, color: '#1F2330', background: '#fffdf5', position: [-1.05 + i * 0.7, 1.9, -2.42] as [number, number, number], size: [0.3, 0.74] as [number, number], vertical: true}))},
  izakaya: {sign: '居酒屋', wall: '#A88C72', band: '#6d5140', floor: '#c9a17a', lanterns: [-1.5, -0.5, 0.5, 1.5], blocks: [
    [[0, 0.5, -1.95], [3.4, 1.0, 0.8], '#8a6446'], [[0, 1.03, -1.95], [3.6, 0.08, 0.95], '#5a3f2c'],
    [[0, 2.0, -2.45], [3.4, 0.06, 0.3], '#5a3f2c'],
    ...[-1.4, -1.1, -0.8, -0.4, 0.1, 0.4, 0.9, 1.2, 1.45].map((x, i): Block => [[x, 2.2, -2.42], [0.13, 0.36, 0.13], ['#4f7a5c', '#d8c9a6', '#7a4636'][i % 3]]),
  ]},
  dorm: {sign: '寮', wall: '#D3CDC3', band: '#A8B5BE', floor: '#e8d9c0', blocks: [
    // Giường tầng, cửa sổ, tủ
    ...[0.55, 1.75].flatMap((y): Block[] => [[[-1.25, y, -2.0], [1.7, 0.12, 0.9], '#8d7458'], [[-1.25, y + 0.13, -2.0], [1.6, 0.16, 0.84], '#7f9bb3'], [[-1.88, y + 0.26, -2.0], [0.34, 0.14, 0.6], '#f3f0e8']]),
    ...[-2.08, -0.42].map((x): Block => [[x, 1.2, -2.0], [0.08, 2.4, 0.9], '#7a6249']),
    [[0.75, 2.15, -2.48], [1.2, 1.0, 0.05], '#f1f3f2'], [[0.75, 2.15, -2.45], [1.06, 0.86, 0.04], '#bcd6e4'], [[0.75, 2.15, -2.42], [0.05, 0.86, 0.04], '#f1f3f2'],
    [[1.75, 0.6, -2.1], [0.9, 1.2, 0.6], '#b59b7c'], [[1.75, 1.32, -2.1], [0.4, 0.26, 0.3], '#5b6272'],
  ]},
  supermarket: {sign: 'スーパー', wall: '#CDD2CE', band: '#93B09A', blocks: SHELF,
    posters: [['特売', '#ffffff', '#c9574c'], ['半額', '#8a5a00', '#F2C443'], ['新鮮', '#ffffff', '#5f9a72']].map(([text, color, background], i) => ({text, color, background, position: [-1.35 + i * 1.35, 2.82, -2.4] as [number, number, number], size: [0.86, 0.42] as [number, number]}))},
  sightseeing: {sign: '観光地', wall: '#B9CFDB', band: '#8FAF8B', floor: '#eee6d6', blocks: [
    // Núi xa và cổng torii
    ...Array.from({length: 9}, (_, i): Block => [[-0.0 + 1.25, 1.55 + i * 0.13, -2.5], [2.6 - i * 0.27, 0.13, 0.05], i > 5 ? '#eef3f5' : '#8fa6b5']),
    ...[-1.45, -0.35].map((x): Block => [[x, 1.2, -2.0], [0.14, 2.4, 0.14], '#b9574a']),
    [[-0.9, 2.42, -2.0], [1.75, 0.15, 0.2], '#b9574a'], [[-0.9, 2.53, -2.0], [1.9, 0.07, 0.24], '#4a4240'], [[-0.9, 2.02, -2.0], [1.3, 0.11, 0.12], '#b9574a'],
    ...[-2.3, 0.35, 2.2].flatMap((x, i): Block[] => [[[x, 0.35, -2.1], [0.6, 0.7 + i * 0.1, 0.4], '#7fa27a']]),
  ]},
  festival: {sign: 'お祭り', wall: '#59607F', band: '#454b66', floor: '#b9b4c4', lanterns: [-1.8, -0.9, 0, 0.9, 1.8], blocks: [
    // Hai sạp hàng mái sọc
    ...[-1.2, 1.2].flatMap((x): Block[] => [
      [[x, 0.5, -1.95], [1.7, 1.0, 0.7], '#a9835d'], [[x, 1.03, -1.95], [1.8, 0.07, 0.8], '#7a5a3c'],
      ...Array.from({length: 6}, (_, i): Block => [[x - 0.8 + i * 0.32, 2.3, -1.95], [0.32, 0.3, 0.8], i % 2 ? '#efe9dc' : '#b85a4e']),
      ...[-0.86, 0.86].map((d): Block => [[x + d, 1.4, -1.7], [0.06, 1.8, 0.06], '#7a5a3c']),
    ]),
  ], posters: [['たこ焼き', -1.2], ['かき氷', 1.2]].map(([text, x]) => ({text: text as string, color: '#1F2330', background: '#fffdf5', position: [x as number, 1.72, -2.3] as [number, number, number], size: [1.1, 0.36] as [number, number]}))},
};

/** Biển chữ Nhật trên tường, ngang hoặc dọc. */
const Board = ({text, color, background, position, size, vertical}: Poster) => {
  const map = useMemo(() => {
    const w = Math.round(size[0] * 400);
    const h = Math.round(size[1] * 400);
    return paint(w, h, (g) => {
      g.fillStyle = background;
      g.fillRect(0, 0, w, h);
      g.fillStyle = color;
      g.textAlign = 'center';
      g.textBaseline = 'middle';
      const chars = vertical ? [...text] : [text];
      const px = vertical ? Math.min(w * 0.78, (h * 0.92) / chars.length) : Math.min(h * 0.72, (w * 0.9) / [...text].length);
      g.font = `700 ${px}px "Zen Kaku Gothic New"`;
      // Dấu trường âm viết dọc thì đứng thẳng.
      chars.forEach((c, i) => {
        g.save();
        g.translate(w / 2, h / 2 + (i - (chars.length - 1) / 2) * px);
        if (vertical && c === 'ー') g.rotate(Math.PI / 2);
        g.fillText(c, 0, px * 0.04);
        g.restore();
      });
    });
  }, [text, color, background, size, vertical]);
  return <mesh position={position}><planeGeometry args={size} /><meshBasicMaterial map={map} toneMapped={false} /></mesh>;
};

/** Bàn tròn nhỏ giữa hai nhân vật, đủ hẹp để không che logo trên bụng. */
export const TABLE_TOP = 0.6;
export const Table = () => (
  <group position={[0, 0, 0.45]}>
    <mesh position={[0, TABLE_TOP - 0.025, 0]} castShadow receiveShadow><cylinderGeometry args={[0.38, 0.38, 0.05, 48]} /><meshStandardMaterial color="#c49a6c" roughness={0.5} /></mesh>
    <mesh position={[0, TABLE_TOP / 2, 0]} castShadow><cylinderGeometry args={[0.045, 0.045, TABLE_TOP, 20]} /><meshStandardMaterial color="#5b6272" /></mesh>
    <mesh position={[0, 0.02, 0]}><cylinderGeometry args={[0.22, 0.24, 0.04, 40]} /><meshStandardMaterial color="#5b6272" /></mesh>
  </group>
);

export const Set = ({place, name, sign: showSign}: {place: Place; name?: string; sign: boolean}) => {
  const {gl, scene} = useThree();
  const {sign: usual, wall, band, blocks, posters = [], lanterns = [], floor = '#ffffff'} = PLACES[place];
  const sign = name ?? usual;
  useLayoutEffect(() => {
    const pmrem = new PMREMGenerator(gl);
    scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
    scene.environmentIntensity = 0.35;
    pmrem.dispose();
  }, [gl, scene]);
  const tiles = useMemo(() => {
    const t = paint(256, 256, (g) => {
      g.fillStyle = '#b9c6c1';
      g.fillRect(0, 0, 256, 256);
      g.strokeStyle = '#a3b3ad';
      g.lineWidth = 5;
      g.strokeRect(0, 0, 256, 256);
    });
    t.wrapS = t.wrapT = RepeatWrapping;
    t.repeat.set(20, 20);
    return t;
  }, []);
  const board = useMemo(() => paint(768, 192, (g) => {
    g.fillStyle = '#4b566b';
    g.beginPath();
    g.roundRect(0, 0, 768, 192, 40);
    g.fill();
    g.fillStyle = '#ffffff';
    g.font = `700 ${Math.min(116, 690 / [...sign].length)}px "Zen Kaku Gothic New"`;
    g.textAlign = 'center';
    g.textBaseline = 'middle';
    g.fillText(sign, 384, 100);
  }), [sign]);
  const all: Block[] = [
    [[0, 4, -2.6], [20, 8, 0.1], wall], [[0, 0.75, -2.53], [20, 1.5, 0.06], band], [[0, 1.53, -2.5], [20, 0.06, 0.08], '#f1f3f2'], ...blocks,
  ];
  return (
    <>
      <hemisphereLight args={['#ffffff', '#a9b8b2', 0.95]} />
      <directionalLight
        position={[-3.5, 6.5, 6]} intensity={1.5} castShadow shadow-mapSize={[2048, 2048]} shadow-radius={6} shadow-bias={-0.0005}
        shadow-camera-left={-5} shadow-camera-right={5} shadow-camera-top={5} shadow-camera-bottom={-3}
      />
      <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
        <planeGeometry args={[20, 20]} />
        <meshStandardMaterial map={tiles} color={floor} roughness={0.6} />
      </mesh>
      {all.map(([position, size, color], i) => (
        <mesh key={i} position={position} castShadow={i > 2} receiveShadow>
          <boxGeometry args={size} />
          <meshStandardMaterial color={color} roughness={0.7} />
        </mesh>
      ))}
      {posters.map((p) => <Board key={p.text} {...p} />)}
      {lanterns.map((x) => (
        <group key={x} position={[x, 2.95, -2.1]}>
          <mesh scale={[0.24, 0.3, 0.24]}><sphereGeometry args={[1, 32, 24]} /><meshStandardMaterial color="#d8432f" emissive="#d8432f" emissiveIntensity={0.55} roughness={0.7} /></mesh>
          {[-0.28, 0.28].map((y) => <mesh key={y} position={[0, y, 0]}><cylinderGeometry args={[0.12, 0.12, 0.06, 24]} /><meshStandardMaterial color="#2b2320" /></mesh>)}
        </group>
      ))}
      {/* Cảnh cận thì thẻ hook che mất biển nên bỏ */}
      <mesh position={[0, 4.1, -2.5]} visible={showSign}>
        <planeGeometry args={[1.8, 0.45]} />
        <meshBasicMaterial map={board} transparent toneMapped={false} />
      </mesh>
    </>
  );
};
