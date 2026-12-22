import {useThree} from '@react-three/fiber';
import {useLayoutEffect, useMemo} from 'react';
import {CanvasTexture, PMREMGenerator, RepeatWrapping, SRGBColorSpace} from 'three';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';

export type Shot = 'wide' | 'close';

export const Camera = ({shot}: {shot: Shot}) => {
  const camera = useThree((s) => s.camera);
  const [y, z, look] = shot === 'wide' ? [1.6, 11.2, 1.18] : [1.95, 8.9, 1.85];
  camera.position.set(0, y, z);
  camera.lookAt(0, look, 0);
  camera.updateMatrixWorld();
  return null;
};

export const Office = () => {
  const {gl, scene} = useThree();
  useLayoutEffect(() => {
    const pmrem = new PMREMGenerator(gl);
    scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
    scene.environmentIntensity = 0.35;
    pmrem.dispose();
  }, [gl, scene]);
  const tiles = useMemo(() => {
    const c = document.createElement('canvas');
    c.width = c.height = 256;
    const g = c.getContext('2d')!;
    g.fillStyle = '#b9c6c1';
    g.fillRect(0, 0, 256, 256);
    g.strokeStyle = '#a3b3ad';
    g.lineWidth = 5;
    g.strokeRect(0, 0, 256, 256);
    const t = new CanvasTexture(c);
    t.wrapS = t.wrapT = RepeatWrapping;
    t.repeat.set(20, 20);
    t.anisotropy = 16;
    t.colorSpace = SRGBColorSpace;
    return t;
  }, []);
  const box = (p: [number, number, number], s: [number, number, number], color: string) => (
    <mesh key={p.join()} position={p} castShadow receiveShadow>
      <boxGeometry args={s} />
      <meshStandardMaterial color={color} roughness={0.7} />
    </mesh>
  );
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
      {box([0, 4, -2.6], [20, 8, 0.1], '#C1C5C9')}
      {box([0, 0.75, -2.53], [20, 1.5, 0.06], '#84ACA2')}
      {box([0, 1.53, -2.5], [20, 0.06, 0.08], '#f1f3f2')}
      {/* Quầy pha cà phê */}
      {box([0, 0.5, -1.95], [3.1, 1.0, 0.8], '#e9e4da')}
      {box([0, 1.03, -1.95], [3.3, 0.08, 0.95], '#5b6272')}
      {box([0, 1.42, -2.05], [0.62, 0.7, 0.5], '#2b3142')}
      {box([0, 1.66, -1.76], [0.5, 0.16, 0.1], '#F9B233')}
    </>
  );
};
