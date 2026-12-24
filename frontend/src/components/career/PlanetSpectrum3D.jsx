import { useEffect, useRef, useState } from 'react';
import * as THREE from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import { Pause, Play, RotateCcw } from 'lucide-react';
import { vizColor } from '@/components/viz/ReportViz';
export function PlanetSpectrum3D({ planets, live, label = '3D planetary field' }) {
    const mountRef = useRef(null);
    const barsRef = useRef([]);
    const controlsRef = useRef(null);
    const groupRef = useRef(null);
    const renderRef = useRef(null);
    const [rotating, setRotating] = useState(true);
    const [webglError, setWebglError] = useState(false);
    useEffect(() => {
        const mount = mountRef.current;
        if (!mount)
            return;
        let renderer;
        try {
            renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true });
        }
        catch {
            setWebglError(true);
            return;
        }
        renderer.setPixelRatio(Math.min(window.devicePixelRatio, 1.5));
        renderer.setClearColor(0x050810, 0);
        renderer.shadowMap.enabled = true;
        renderer.shadowMap.type = THREE.PCFSoftShadowMap;
        renderer.outputColorSpace = THREE.SRGBColorSpace;
        renderer.toneMapping = THREE.ACESFilmicToneMapping;
        renderer.toneMappingExposure = 1.18;
        mount.appendChild(renderer.domElement);
        renderer.domElement.setAttribute('aria-label', 'Interactive three-dimensional planetary strength chart');
        renderer.domElement.setAttribute('role', 'img');
        const scene = new THREE.Scene();
        scene.fog = new THREE.FogExp2(0x0a0b0d, 0.024);
        const camera = new THREE.PerspectiveCamera(38, 1, 0.1, 80);
        camera.position.set(8.8, 7.2, 9.6);
        const controls = new OrbitControls(camera, renderer.domElement);
        controls.target.set(0, 1.15, 0);
        controls.update();
        controls.saveState();
        controls.enableDamping = true;
        controls.dampingFactor = 0.07;
        controls.enableZoom = false;
        controls.enablePan = false;
        controls.minPolarAngle = Math.PI * 0.18;
        controls.maxPolarAngle = Math.PI * 0.43;
        controls.autoRotateSpeed = 0.55;
        controlsRef.current = controls;
        scene.add(new THREE.HemisphereLight(0xffe4ad, 0x0b1220, 2.1));
        const key = new THREE.DirectionalLight(0xffd58a, 3.2);
        key.position.set(5, 10, 7);
        key.castShadow = true;
        key.shadow.mapSize.set(1024, 1024);
        scene.add(key);
        const rim = new THREE.DirectionalLight(0x34d399, 1.4);
        rim.position.set(-7, 4, -5);
        scene.add(rim);
        const group = new THREE.Group();
        group.rotation.y = -0.32;
        scene.add(group);
        groupRef.current = group;
        const base = new THREE.Mesh(new THREE.CylinderGeometry(5.25, 5.4, 0.18, 96), new THREE.MeshStandardMaterial({ color: 0x0c1220, metalness: 0.55, roughness: 0.64 }));
        base.position.y = -0.12;
        base.receiveShadow = true;
        group.add(base);
        const ringMaterial = new THREE.LineBasicMaterial({ color: 0x334155, transparent: true, opacity: 0.55 });
        [1.8, 3.45, 5.05].forEach((radius) => {
            const points = Array.from({ length: 97 }, (_, index) => {
                const angle = (index / 96) * Math.PI * 2;
                return new THREE.Vector3(Math.cos(angle) * radius, 0.015, Math.sin(angle) * radius);
            });
            group.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints(points), ringMaterial));
        });
        const spokeMaterial = new THREE.LineBasicMaterial({ color: 0x1e293b, transparent: true, opacity: 0.8 });
        const bars = [];
        planets.forEach((planet, index) => {
            const angle = (index / planets.length) * Math.PI * 2 - Math.PI / 2;
            const radius = 3.75;
            const x = Math.cos(angle) * radius;
            const z = Math.sin(angle) * radius;
            group.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(0, 0.02, 0), new THREE.Vector3(x, 0.02, z)]), spokeMaterial));
            const material = new THREE.MeshStandardMaterial({
                color: new THREE.Color(vizColor(planet.status)),
                emissive: new THREE.Color(vizColor(planet.status)),
                emissiveIntensity: 0.18,
                metalness: 0.48,
                roughness: 0.32,
            });
            const mesh = new THREE.Mesh(new RoundedBoxGeometry(0.72, 1, 0.72, 3, 0.075), material);
            mesh.position.set(x, 0.25, z);
            mesh.castShadow = true;
            mesh.receiveShadow = true;
            group.add(mesh);
            const cap = new THREE.Mesh(new THREE.CylinderGeometry(0.49, 0.49, 0.06, 4), new THREE.MeshStandardMaterial({ color: 0xffd0a0, emissive: 0xff9e40, emissiveIntensity: 0.55, metalness: 0.5 }));
            cap.rotation.y = Math.PI / 4;
            cap.position.set(x, 0.55, z);
            group.add(cap);
            bars.push({ mesh, cap, baseAngle: angle });
        });
        barsRef.current = bars;
        const center = new THREE.Mesh(new THREE.CylinderGeometry(0.74, 0.9, 0.34, 48), new THREE.MeshStandardMaterial({ color: 0x111a2b, emissive: 0xff9e40, emissiveIntensity: 0.12, metalness: 0.75 }));
        center.position.y = 0.12;
        group.add(center);
        const orbitalMaterial = new THREE.MeshStandardMaterial({ color: 0xff9e40, emissive: 0xff9e40, emissiveIntensity: 1.1, metalness: 0.7, roughness: 0.2 });
        [0.95, 1.35].forEach((radius, index) => {
            const orbit = new THREE.Mesh(new THREE.TorusGeometry(radius, 0.018, 8, 96), orbitalMaterial);
            orbit.rotation.x = Math.PI / 2 + index * 0.28;
            orbit.rotation.y = index * 0.45;
            orbit.position.y = 0.42 + index * 0.12;
            group.add(orbit);
        });
        const crystal = new THREE.Mesh(new THREE.IcosahedronGeometry(0.52, 1), new THREE.MeshStandardMaterial({ color: 0x5fa8c7, emissive: 0x5fa8c7, emissiveIntensity: 0.65, wireframe: true, transparent: true, opacity: 0.75 }));
        crystal.position.y = 0.85;
        group.add(crystal);
        const particlePositions = [];
        for (let index = 0; index < 128; index += 1) {
            const angle = index * 2.399963;
            const radius = 1.6 + ((index * 37) % 100) / 100 * 4.2;
            particlePositions.push(Math.cos(angle) * radius, 0.2 + ((index * 53) % 100) / 100 * 4.8, Math.sin(angle) * radius);
        }
        const particleGeometry = new THREE.BufferGeometry();
        particleGeometry.setAttribute('position', new THREE.Float32BufferAttribute(particlePositions, 3));
        const particles = new THREE.Points(particleGeometry, new THREE.PointsMaterial({ color: 0x5fa8c7, size: 0.035, transparent: true, opacity: 0.48, depthWrite: false }));
        group.add(particles);
        const render = () => {
            controls.update();
            renderer.render(scene, camera);
            mount.dataset.drawcalls = String(renderer.info.render.calls);
            mount.dataset.triangles = String(renderer.info.render.triangles);
        };
        renderRef.current = render;
        const resize = () => {
            const { width, height } = mount.getBoundingClientRect();
            if (!width || !height)
                return;
            renderer.setSize(width, height, false);
            camera.aspect = width / height;
            camera.updateProjectionMatrix();
            render();
        };
        const observer = new ResizeObserver(resize);
        observer.observe(mount);
        resize();
        let frame = 0;
        const animate = () => {
            frame = requestAnimationFrame(animate);
            render();
        };
        const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
        controls.autoRotate = !reducedMotion;
        if (reducedMotion)
            setRotating(false);
        animate();
        render();
        mount.dataset.ready = 'true';
        const sceneWindow = window;
        sceneWindow.__SCENE_READY__ = true;
        sceneWindow.__seek = (time) => {
            group.rotation.y = -0.32 + time * 0.1;
            controls.update();
            renderer.render(scene, camera);
        };
        return () => {
            cancelAnimationFrame(frame);
            observer.disconnect();
            controls.dispose();
            scene.traverse((object) => {
                if (object instanceof THREE.Mesh || object instanceof THREE.Line || object instanceof THREE.Points) {
                    object.geometry.dispose();
                    const materials = Array.isArray(object.material) ? object.material : [object.material];
                    materials.forEach((material) => material.dispose());
                }
            });
            renderer.dispose();
            renderer.domElement.remove();
            sceneWindow.__SCENE_READY__ = false;
        };
        // Scene construction is intentionally one-time; live values are applied below.
        // eslint-disable-next-line react-hooks/exhaustive-deps
    }, []);
    useEffect(() => {
        barsRef.current.forEach((bar, index) => {
            const point = planets[index];
            if (!point)
                return;
            const height = 0.16 + (point.score / 100) * 4.1;
            bar.mesh.scale.y = height;
            bar.mesh.position.y = height / 2;
            bar.cap.position.y = height + 0.04;
            const color = new THREE.Color(vizColor(point.status));
            bar.mesh.material.color.copy(color);
            bar.mesh.material.emissive.copy(color);
            bar.mesh.material.emissiveIntensity = live ? 0.3 : 0.18;
            bar.cap.rotation.z = point.score / 100;
        });
        renderRef.current?.();
    }, [planets, live]);
    useEffect(() => {
        if (controlsRef.current)
            controlsRef.current.autoRotate = rotating && !window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    }, [rotating]);
    const resetView = () => {
        if (groupRef.current)
            groupRef.current.rotation.y = -0.32;
        controlsRef.current?.reset();
        renderRef.current?.();
    };
    return (<div className="spectrum-shell">
      <div className="spectrum-toolbar">
        <div>
          <span className="chart-kicker">{label}</span>
          <span className="chart-subtitle">Drag to orbit · scroll-free view</span>
        </div>
        <div className="chart-actions">
          <button type="button" className="icon-button" onClick={() => setRotating((value) => !value)} aria-label={rotating ? 'Pause 3D rotation' : 'Resume 3D rotation'}>
            {rotating ? <Pause size={15}/> : <Play size={15}/>}
          </button>
          <button type="button" className="icon-button" onClick={resetView} aria-label="Reset 3D view"><RotateCcw size={15}/></button>
        </div>
      </div>
      {webglError ? (<div className="spectrum-fallback" aria-label="Planetary strength bar fallback">
          {planets.map((planet) => <div key={planet.planet}><span style={{ height: `${Math.max(3, planet.score)}%` }}/><small>{planet.planet}</small></div>)}
        </div>) : <div ref={mountRef} className="spectrum-canvas"/>}
      <div className="spectrum-legend">
        {planets.map((planet) => (<div key={planet.planet} className="spectrum-legend-item">
            <span className="legend-dot" style={{ backgroundColor: vizColor(planet.status) }}/>
            <span>{planet.planet}</span><strong>{planet.score.toFixed(1)}%</strong>
          </div>))}
      </div>
    </div>);
}
