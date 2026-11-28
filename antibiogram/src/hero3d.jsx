// SCH Antibiogram header scene: glossy 3-D bacteria (bacilli with pili and flagella, a coccus cluster,
// a diplococcus) built with React Three Fiber. Bundled to one IIFE that exposes window.mountHero3D(el, opts).
import React, { useMemo, useRef, useEffect } from 'react'
import { createRoot } from 'react-dom/client'
import { Canvas, useFrame, useThree } from '@react-three/fiber'
import * as THREE from 'three'
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js'

const SKY = '#4fb3e0', BLUE = '#1f7fc4', DEEP = '#135f9e', PALE = '#a0e0ef'

function Environment() {
  const { gl, scene } = useThree()
  useEffect(() => {
    const pmrem = new THREE.PMREMGenerator(gl)
    const tex = pmrem.fromScene(new RoomEnvironment(), 0.04).texture
    scene.environment = tex
    return () => { scene.environment = null; tex.dispose(); pmrem.dispose() }
  }, [gl, scene])
  return null
}

function cellMaterial(color, transmission = 0.08) {
  return new THREE.MeshPhysicalMaterial({
    color, roughness: 0.22, metalness: 0.0, clearcoat: 1, clearcoatRoughness: 0.12,
    transmission, thickness: 1.4, ior: 1.33, sheen: 0.25, sheenColor: new THREE.Color(PALE), sheenRoughness: 0.4,
  })
}

// Pili: short hairs spread over a capsule's surface (one InstancedMesh)
function Pili({ radius, length, count = 70 }) {
  const ref = useRef()
  useEffect(() => {
    const m = new THREE.Matrix4(), q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0)
    for (let i = 0; i < count; i++) {
      const t = (i / count) * 2 - 1
      const y = t * (length / 2 + radius * 0.6)
      const a = i * 2.399963 // golden angle
      const n = new THREE.Vector3(Math.cos(a), 0, Math.sin(a))
      const capY = Math.max(0, Math.abs(y) - length / 2)
      const r = Math.sqrt(Math.max(radius * radius - capY * capY, 0.0001))
      const p = new THREE.Vector3(n.x * r, y, n.z * r)
      const dir = capY > 0 ? new THREE.Vector3(n.x * r, Math.sign(y) * capY, n.z * r).normalize() : n.clone()
      q.setFromUnitVectors(up, dir)
      m.compose(p.add(dir.clone().multiplyScalar(0.09)), q, new THREE.Vector3(1, 0.6 + (i % 5) * 0.08, 1))
      ref.current.setMatrixAt(i, m)
    }
    ref.current.instanceMatrix.needsUpdate = true
  }, [radius, length, count])
  return (
    <instancedMesh ref={ref} args={[null, null, count]}>
      <cylinderGeometry args={[0.012, 0.02, 0.22, 5]} />
      <meshStandardMaterial color={PALE} roughness={0.5} transparent opacity={0.85} />
    </instancedMesh>
  )
}

function Flagellum({ from, phase = 0, len = 3.2, still }) {
  const ref = useRef()
  const make = (t) => {
    const pts = []
    for (let i = 0; i <= 24; i++) {
      const s = i / 24
      pts.push(new THREE.Vector3(
        Math.sin(s * Math.PI * 3 + t + phase) * 0.22 * s,
        from - s * len,
        Math.cos(s * Math.PI * 3 + t + phase) * 0.12 * s,
      ))
    }
    return new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 48, 0.025, 6, false)
  }
  const geo = useMemo(() => make(0), [])
  useFrame(({ clock }) => {
    if (still || !ref.current) return
    const g = make(clock.elapsedTime * 2.2)
    ref.current.geometry.dispose(); ref.current.geometry = g
  })
  return (
    <mesh ref={ref} geometry={geo}>
      <meshStandardMaterial color={PALE} roughness={0.35} transparent opacity={0.75} />
    </mesh>
  )
}

function Bacillus({ radius = 0.42, length = 1.9, color = BLUE, flagella = 2, still, ...props }) {
  const mat = useMemo(() => cellMaterial(color), [color])
  const inner = useMemo(() => {
    const pts = []
    for (let i = 0; i <= 30; i++) { const s = i / 30; pts.push(new THREE.Vector3(Math.sin(s * 9) * radius * 0.35, (s - 0.5) * length * 0.9, Math.cos(s * 7) * radius * 0.25)) }
    return new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 80, 0.03, 6, false)
  }, [radius, length])
  return (
    <group {...props}>
      <mesh material={mat}><capsuleGeometry args={[radius, length, 16, 32]} /></mesh>
      <mesh geometry={inner}><meshStandardMaterial color="#0b2340" transparent opacity={0.55} /></mesh>
      <Pili radius={radius} length={length} />
      {Array.from({ length: flagella }, (_, i) => (
        <Flagellum key={i} from={-(length / 2 + radius * 0.9)} phase={i * 2.1} len={2.6 + i * 0.6} still={still} />
      ))}
    </group>
  )
}

function Coccus({ r = 0.34, color = SKY, ...props }) {
  const mat = useMemo(() => cellMaterial(color, 0.05), [color])
  return <mesh material={mat} {...props}><sphereGeometry args={[r, 40, 40]} /></mesh>
}

function Cluster(props) {
  const balls = [[0, 0, 0, .36], [.6, .14, .1, .33], [.3, .6, -.1, .34], [-.48, .34, .05, .31], [.92, .62, -.05, .29], [-.2, -.5, .12, .3], [.42, -.5, -.08, .29], [-.7, -.22, -.1, .27]]
  return <group {...props}>{balls.map(([x, y, z, r], i) => <Coccus key={i} position={[x, y, z]} r={r} />)}</group>
}

function Particles({ count = 90 }) {
  const geo = useMemo(() => {
    const g = new THREE.BufferGeometry(), a = new Float32Array(count * 3)
    for (let i = 0; i < count; i++) { a[i * 3] = (Math.random() - .5) * 18; a[i * 3 + 1] = (Math.random() - .5) * 7; a[i * 3 + 2] = (Math.random() - .5) * 4 - 1 }
    g.setAttribute('position', new THREE.BufferAttribute(a, 3)); return g
  }, [count])
  return <points geometry={geo}><pointsMaterial color={PALE} size={0.05} transparent opacity={0.7} sizeAttenuation /></points>
}

function Float({ speed = 1, amp = 0.12, spin = 0.15, still, children, ...props }) {
  const ref = useRef(), seed = useMemo(() => Math.random() * 10, [])
  useFrame(({ clock }) => {
    if (still || !ref.current) return
    const t = clock.elapsedTime * speed + seed
    ref.current.position.y = (props.position?.[1] || 0) + Math.sin(t) * amp
    ref.current.rotation.z = (props.rotation?.[2] || 0) + Math.sin(t * 0.7) * spin
    ref.current.rotation.y += 0.002 * speed
  })
  return <group ref={ref} {...props}>{children}</group>
}

function Scene({ still }) {
  const { viewport, camera } = useThree()
  const narrow = viewport.width < 9
  const x0 = narrow ? viewport.width * 0.08 : viewport.width / 2 - 5.2
  const s = narrow ? 0.7 : 1.3
  useFrame(({ pointer }) => {
    if (still) return
    camera.position.x += (pointer.x * 0.5 - camera.position.x) * 0.04
    camera.position.y += (pointer.y * 0.3 - camera.position.y) * 0.04
    camera.lookAt(0, 0, 0)
  })
  return (
    <>
      <ambientLight intensity={0.25} />
      <directionalLight position={[4, 5, 6]} intensity={2.2} color="#ffffff" />
      <pointLight position={[-3, -2, 3]} intensity={18} color={SKY} />
      <Environment />
      <group position={[x0, 0, 0]} scale={s}>
        <Float position={[0.2, -0.05, 0]} rotation={[0.35, 0.2, -1.05]} still={still}><Bacillus still={still} /></Float>
        <Float position={[-1.7, -1.35, 0.6]} rotation={[0.2, -0.3, 1.25]} speed={1.3} still={still}><Bacillus radius={0.32} length={1.25} color={DEEP} flagella={1} still={still} /></Float>
        <Float position={[2.6, 0.95, -0.4]} speed={0.8} amp={0.08} still={still}><Cluster scale={0.9} /></Float>
        <Float position={[-2.35, 0.75, 0.3]} rotation={[0, 0, 0.4]} speed={1.5} still={still}><group><Coccus position={[0, 0, 0]} r={0.3} /><Coccus position={[0.56, 0.06, 0]} r={0.3} /></group></Float>
        <Float position={[1.2, 2.1, -2.2]} rotation={[0, 0, 0.6]} speed={0.6} still={still}><Bacillus radius={0.25} length={0.9} color={SKY} flagella={1} still={still} /></Float>
      </group>
      <Particles />
    </>
  )
}

window.mountHero3D = function mountHero3D(el, opts = {}) {
  const probe = document.createElement('canvas')
  if (!(probe.getContext('webgl2') || probe.getContext('webgl'))) return false
  const still = !!opts.still
  createRoot(el).render(
    <Canvas
      dpr={[1, 1.5]}
      camera={{ position: [0, 0, 9], fov: 35 }}
      gl={{ antialias: true, alpha: true, preserveDrawingBuffer: true, toneMapping: THREE.ACESFilmicToneMapping }}
      frameloop={still ? 'demand' : 'always'}
      onCreated={() => opts.onReady && setTimeout(opts.onReady, 60)}
    >
      <Scene still={still} />
    </Canvas>
  )
  return true
}
