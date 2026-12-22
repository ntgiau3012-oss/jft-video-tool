import {useMemo} from 'react';
import {CanvasTexture, DoubleSide, SRGBColorSpace} from 'three';

const Mat = ({color, roughness = 0.5}: {color: string; roughness?: number}) => <meshStandardMaterial color={color} roughness={roughness} />;

/** Hộp nattō xốp trắng, nhãn vàng đỏ. Đáy ở y = -0.055. */
export const Natto = () => {
  const label = useMemo(() => {
    const c = document.createElement('canvas');
    c.width = 256;
    c.height = 80;
    const g = c.getContext('2d')!;
    g.fillStyle = '#F2C443';
    g.fillRect(0, 0, 256, 80);
    g.fillStyle = '#b3261e';
    g.font = '700 66px "Zen Kaku Gothic New"';
    g.textAlign = 'center';
    g.textBaseline = 'middle';
    g.fillText('納豆', 128, 43);
    const t = new CanvasTexture(c);
    t.colorSpace = SRGBColorSpace;
    return t;
  }, []);
  return (
    <group>
      <mesh castShadow receiveShadow><boxGeometry args={[0.36, 0.11, 0.3]} /><Mat color="#fbfaf4" roughness={0.8} /></mesh>
      <mesh position={[0, 0.057, 0]}><boxGeometry args={[0.3, 0.006, 0.31]} /><Mat color="#F2C443" /></mesh>
      <mesh position={[0, 0, 0.152]}><planeGeometry args={[0.3, 0.1]} /><meshBasicMaterial map={label} toneMapped={false} /></mesh>
    </group>
  );
};

export const Chopsticks = () => (
  <group rotation={[0.15, 0, -0.5]}>
    {[-0.022, 0.022].map((x) => (
      <mesh key={x} position={[x, 0.05, 0]} rotation={[0, 0, x * 1.6]} castShadow>
        <cylinderGeometry args={[0.014, 0.008, 0.5, 12]} /><Mat color="#a63d2f" />
      </mesh>
    ))}
  </group>
);

const Bowl = ({color, soup}: {color: string; soup: string}) => (
  <>
    <mesh castShadow><cylinderGeometry args={[0.21, 0.11, 0.16, 40]} /><Mat color={color} roughness={0.3} /></mesh>
    <mesh position={[0, 0.076, 0]}><cylinderGeometry args={[0.19, 0.19, 0.012, 40]} /><Mat color={soup} roughness={0.2} /></mesh>
  </>
);
export const Udon = () => (
  <group position={[0, 0.03, 0]}>
    <Bowl color="#2f4a6d" soup="#d9a45b" />
    {[0, 1, 2, 3, 4].map((i) => (
      <mesh key={i} position={[-0.07 + i * 0.035, 0.085, 0.02]} rotation={[Math.PI / 2, 0, i * 0.5]}>
        <torusGeometry args={[0.07, 0.013, 8, 24, 4]} /><Mat color="#fff6e2" />
      </mesh>
    ))}
    <mesh position={[0.08, 0.1, -0.04]} rotation={[0.3, 0.4, 0]}><boxGeometry args={[0.14, 0.02, 0.12]} /><Mat color="#c98a3c" /></mesh>
    {[-0.09, -0.05, -0.12].map((x, i) => (
      <mesh key={x} position={[x, 0.1, 0.07 - i * 0.05]}><cylinderGeometry args={[0.018, 0.018, 0.02, 12]} /><Mat color="#5aa65a" /></mesh>
    ))}
  </group>
);

const Plate = ({color}: {color: string}) => (
  <mesh position={[0, -0.04, 0]} castShadow><boxGeometry args={[0.5, 0.03, 0.3]} /><Mat color={color} roughness={0.3} /></mesh>
);
export const Sashimi = () => (
  <group>
    <Plate color="#33415c" />
    {[-0.16, -0.08, 0, 0.08, 0.16].map((x, i) => (
      <mesh key={x} position={[x, 0.015, 0]} rotation={[0, 0, -0.45]} castShadow>
        <boxGeometry args={[0.028, 0.12, 0.2]} /><Mat color={i < 3 ? '#d9534a' : '#f39a6b'} roughness={0.25} />
      </mesh>
    ))}
    <mesh position={[0.2, 0.0, 0.1]}><sphereGeometry args={[0.03, 16, 12]} /><Mat color="#8fc06a" /></mesh>
  </group>
);
export const Yakitori = () => (
  <group>
    <Plate color="#ece5d6" />
    {[-0.09, 0, 0.09].map((z) => (
      <group key={z} position={[0, 0.02, z]}>
        <mesh rotation={[0, 0, Math.PI / 2]}><cylinderGeometry args={[0.007, 0.007, 0.56, 8]} /><Mat color="#d8bd84" /></mesh>
        {[-0.13, -0.045, 0.04, 0.125].map((x, i) => (
          <mesh key={x} position={[x, 0, 0]} castShadow><boxGeometry args={[0.07, 0.06, 0.07]} /><Mat color={i % 2 ? '#6fa352' : '#a5582a'} roughness={0.3} /></mesh>
        ))}
      </group>
    ))}
  </group>
);
export const IceCream = () => (
  <group>
    <mesh position={[0, 0, 0]} rotation={[Math.PI, 0, 0]} castShadow><coneGeometry args={[0.09, 0.26, 24]} /><Mat color="#d79a4e" /></mesh>
    {[[0, 0.17, 0.11], [0, 0.28, 0.08]].map(([x, y, r]) => (
      <mesh key={y} position={[x, y, 0]} castShadow><sphereGeometry args={[r, 24, 20]} /><Mat color="#efe3c4" roughness={0.35} /></mesh>
    ))}
    {/* Hạt nattō */}
    {[[-0.06, 0.2, 0.08], [0.05, 0.16, 0.09], [0.0, 0.26, 0.08], [0.04, 0.32, 0.05], [-0.04, 0.33, 0.04], [0.08, 0.23, 0.04]].map((p, i) => (
      <mesh key={i} position={p as [number, number, number]} scale={[1.3, 1, 1]}><sphereGeometry args={[0.02, 12, 10]} /><Mat color="#8a5a24" roughness={0.2} /></mesh>
    ))}
  </group>
);

/** Đồ vật bất kỳ dạng nhãn dán viền trắng, đứng quay mặt về máy quay. */
export const Emoji = ({text}: {text: string}) => {
  const map = useMemo(() => {
    const c = document.createElement('canvas');
    c.width = c.height = 320;
    const g = c.getContext('2d')!;
    g.font = '216px "Noto Color Emoji", "Apple Color Emoji", "Segoe UI Emoji", sans-serif';
    g.textAlign = 'center';
    g.textBaseline = 'middle';
    // Viền trắng: bóng trắng không nhòe, dời quanh hình.
    g.shadowColor = '#ffffff';
    for (let i = 0; i < 24; i++) {
      g.shadowOffsetX = Math.cos((i * Math.PI) / 12) * 13;
      g.shadowOffsetY = Math.sin((i * Math.PI) / 12) * 13;
      g.fillText(text, 160, 172);
    }
    g.shadowColor = 'transparent';
    g.fillText(text, 160, 172);
    const t = new CanvasTexture(c);
    t.colorSpace = SRGBColorSpace;
    return t;
  }, [text]);
  return (
    <mesh position={[0, 0.16, 0.04]} castShadow>
      <planeGeometry args={[0.52, 0.52]} />
      <meshBasicMaterial map={map} transparent alphaTest={0.3} toneMapped={false} side={DoubleSide} />
    </mesh>
  );
};
