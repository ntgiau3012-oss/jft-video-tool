import {ThreeCanvas} from '@remotion/three';
import {useThree} from '@react-three/fiber';
import {useLayoutEffect} from 'react';
import {AbsoluteFill} from 'remotion';
import {PMREMGenerator} from 'three';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
import {Robot, type Pose} from './robot/Robot';

const LOOKS: Record<'yellow' | 'blue' | 'red', {background: string; pose: Pose}> = {
  yellow: {background: 'radial-gradient(circle at 50% 42%, #FFE48A 0%, #F9B233 62%, #F09A1A 100%)', pose: {turn: -0.08, head: [0.06, -0.04, 0.1], mood: 'laugh', mouth: 0.75, left: [0.35, 2.35], right: [0.2, 0.35]}},
  blue: {background: 'radial-gradient(circle at 50% 42%, #7CC4F2 0%, #2F7FC4 60%, #1F5C9E 100%)', pose: {turn: 0.05, head: [0, -0.04, -0.09], mood: 'star', mouth: 0.6, left: [0.35, 2.3], right: [0.35, 2.3]}},
  red: {background: 'radial-gradient(circle closest-side, #D4443D 0%, #D4443D 85%, #FFF6EC 85.5%, #FFF6EC 100%)', pose: {turn: -0.06, head: [0.04, -0.04, 0.09], mood: 'happy', mouth: 0.55, left: [0.35, 2.35], right: [0.2, 0.35]}},
};

const Studio = () => {
  const {gl, scene, camera} = useThree();
  useLayoutEffect(() => {
    const pmrem = new PMREMGenerator(gl);
    scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
    scene.environmentIntensity = 0.45;
    pmrem.dispose();
  }, [gl, scene]);
  camera.position.set(0, 1.5, 4.0);
  camera.lookAt(0, 1.4, 0);
  camera.updateMatrixWorld();
  return <><hemisphereLight args={['#ffffff', '#c9d6e6', 1.05]} /><directionalLight position={[-3, 5, 6]} intensity={1.6} /></>;
};

/** Ảnh đại diện kênh: npx remotion still src/index.ts Avatar out/avatar.png --props='{"look":"yellow"}' */
export const Avatar = ({look}: {look: keyof typeof LOOKS}) => {
  const {background, pose} = LOOKS[look];
  return (
    <AbsoluteFill style={{background}}>
      <ThreeCanvas flat width={1080} height={1080} camera={{fov: 30}} gl={{antialias: true, alpha: true}}>
        <Studio />
        <Robot pose={pose} />
      </ThreeCanvas>
    </AbsoluteFill>
  );
};
