import type {Place} from '../episode';
import {useThree} from '@react-three/fiber';
import {useLayoutEffect, useMemo} from 'react';
import {CanvasTexture, PMREMGenerator, RepeatWrapping, SRGBColorSpace} from 'three';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';

export type Shot = 'wide' | 'close';

export const Camera = ({shot, lift = 0}: {shot: Shot; lift?: number}) => {
  const camera = useThree((s) => s.camera);
  const [y, z, look] = shot === 'wide' ? [1.6, 11.2, 1.18] : [1.95, 8.9, 1.85];
  // Nâng máy quay thì nhân vật lùi xuống, chừa chỗ cho thẻ chữ ở trên.
  camera.position.set(0, y + lift, z);
  camera.lookAt(0, look + lift, 0);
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
const PLACES: Record<Place, {sign: string; wall: string; band: string; blocks: Block[]}> = {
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
};

export const Set = ({place, sign: showSign}: {place: Place; sign: boolean}) => {
  const {gl, scene} = useThree();
  const {sign, wall, band, blocks} = PLACES[place];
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
    g.font = '700 116px "Zen Kaku Gothic New"';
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
        <meshStandardMaterial map={tiles} roughness={0.6} />
      </mesh>
      {all.map(([position, size, color], i) => (
        <mesh key={i} position={position} castShadow={i > 2} receiveShadow>
          <boxGeometry args={size} />
          <meshStandardMaterial color={color} roughness={0.7} />
        </mesh>
      ))}
      {/* Cảnh cận thì thẻ hook che mất biển nên bỏ */}
      <mesh position={[0, 4.1, -2.5]} visible={showSign}>
        <planeGeometry args={[1.8, 0.45]} />
        <meshBasicMaterial map={board} transparent toneMapped={false} />
      </mesh>
    </>
  );
};
