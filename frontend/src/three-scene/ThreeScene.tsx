import React, { useRef, useMemo } from "react";
import { Canvas, useFrame } from "@react-three/fiber";
import { OrbitControls, Grid, Text } from "@react-three/drei";
import * as THREE from "three";
import type { Mesh } from "three";

interface Props {
  riskLevel: "stable" | "warning" | "hazard";
  fs?: number;
}

const RISK_COLORS: Record<Props["riskLevel"], number> = {
  stable:  0x22c55e,
  warning: 0xf59e0b,
  hazard:  0xef4444,
};

const TerrainMesh: React.FC<{ riskLevel: Props["riskLevel"] }> = ({ riskLevel }) => {
  const meshRef = useRef<Mesh>(null!);
  const color = RISK_COLORS[riskLevel];

  const geometry = useMemo(() => {
    const geo = new THREE.PlaneGeometry(10, 10, 30, 30);
    const pos = geo.attributes.position;
    for (let i = 0; i < pos.count; i++) {
      const x = pos.getX(i);
      const y = pos.getY(i);
      pos.setZ(i, Math.sin(x * 0.5) * 0.4 + Math.cos(y * 0.5) * 0.3 + (Math.random() - 0.5) * 0.15);
    }
    geo.computeVertexNormals();
    return geo;
  }, []);

  useFrame(({ clock }) => {
    if (riskLevel !== "stable") {
      meshRef.current.position.y = Math.sin(clock.elapsedTime * 1.5) * 0.02;
    }
  });

  return (
    <mesh ref={meshRef} geometry={geometry} rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
      <meshStandardMaterial color={color} wireframe={false} roughness={0.8} metalness={0.1} />
    </mesh>
  );
};

const SlopeIndicator: React.FC<{ riskLevel: Props["riskLevel"]; fs?: number }> = ({ riskLevel, fs }) => {
  const color = RISK_COLORS[riskLevel];
  return (
    <group position={[0, 2, -3]}>
      <Text fontSize={0.4} color={`#${color.toString(16).padStart(6, "0")}`} anchorX="center">
        {`Fs = ${fs?.toFixed(4) ?? "—"}`}
      </Text>
      <Text fontSize={0.25} color="#94a3b8" position={[0, -0.5, 0]} anchorX="center">
        {riskLevel.toUpperCase()}
      </Text>
    </group>
  );
};

const ThreeScene: React.FC<Props> = ({ riskLevel, fs }) => (
  <Canvas
    camera={{ position: [0, 6, 12], fov: 45 }}
    style={{ background: "#0f172a", width: "100%", height: "100vh" }}
    shadows
  >
    <ambientLight intensity={0.4} />
    <directionalLight position={[10, 10, 5]} intensity={1} castShadow />
    <pointLight position={[-5, 5, -5]} intensity={0.5} color="#60a5fa" />

    <TerrainMesh riskLevel={riskLevel} />
    <SlopeIndicator riskLevel={riskLevel} fs={fs} />

    {/* Soil layer indicators */}
    <mesh position={[0, -0.25, 0]} rotation={[-Math.PI / 2, 0, 0]}>
      <planeGeometry args={[10, 10]} />
      <meshStandardMaterial color={0x78350f} opacity={0.6} transparent />
    </mesh>
    <mesh position={[0, -0.8, 0]} rotation={[-Math.PI / 2, 0, 0]}>
      <planeGeometry args={[10, 10]} />
      <meshStandardMaterial color={0x374151} opacity={0.5} transparent />
    </mesh>

    <Grid args={[20, 20]} position={[0, -1.2, 0]} cellColor="#1e293b" sectionColor="#334155" />
    <OrbitControls makeDefault enablePan enableZoom enableRotate />
  </Canvas>
);

export default ThreeScene;