"use client";

import * as React from "react";
import gsap from "gsap";
import * as THREE from "three";

export function FloatingBrandOrb({ className }: { className?: string }) {
  const mountRef = React.useRef<HTMLDivElement>(null);
  const [fallback, setFallback] = React.useState(false);

  React.useEffect(() => {
    const container = mountRef.current;
    if (!container || typeof window === "undefined") return;

    const prefersReduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (prefersReduced) {
      setFallback(true);
      return;
    }

    let renderer: THREE.WebGLRenderer | null = null;
    try {
      renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, powerPreference: "low-power" });
    } catch {
      setFallback(true);
      return;
    }

    const width = container.clientWidth || 260;
    const height = container.clientHeight || 220;
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    renderer.setSize(width, height);
    container.innerHTML = "";
    container.appendChild(renderer.domElement);

    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(40, width / height, 0.1, 100);
    camera.position.set(0, 0.15, 5.2);

    const ambient = new THREE.AmbientLight(0xffffff, 1.15);
    const keyLight = new THREE.DirectionalLight(0xffffff, 1.4);
    keyLight.position.set(3, 4, 4);
    const rimLight = new THREE.DirectionalLight(0xf0a830, 0.85);
    rimLight.position.set(-3, -2, 2);
    scene.add(ambient, keyLight, rimLight);

    const group = new THREE.Group();
    scene.add(group);

    // 1. Central ocean-teal icosahedron (#477F99)
    const coreGeo = new THREE.IcosahedronGeometry(1.05, 1);
    const coreMat = new THREE.MeshStandardMaterial({
      color: 0x477f99,
      roughness: 0.28,
      metalness: 0.22,
    });
    const coreMesh = new THREE.Mesh(coreGeo, coreMat);
    group.add(coreMesh);

    const wireGeo = new THREE.IcosahedronGeometry(1.09, 1);
    const wireMat = new THREE.MeshBasicMaterial({
      color: 0xbebed9,
      wireframe: true,
      transparent: true,
      opacity: 0.35,
    });
    const wireMesh = new THREE.Mesh(wireGeo, wireMat);
    group.add(wireMesh);

    // 2. Orbiting vivid-blue torus ring (#2537B9)
    const ringGeo = new THREE.TorusGeometry(1.55, 0.055, 16, 64);
    const ringMat = new THREE.MeshStandardMaterial({
      color: 0x2537b9,
      roughness: 0.25,
      metalness: 0.35,
    });
    const ringMesh = new THREE.Mesh(ringGeo, ringMat);
    ringMesh.rotation.set(1.1, 0.4, 0);
    group.add(ringMesh);

    // 3. Floating warm-copper accent sphere (#BD7945)
    const orbGeo = new THREE.SphereGeometry(0.24, 24, 24);
    const orbMat = new THREE.MeshStandardMaterial({
      color: 0xbd7945,
      roughness: 0.2,
      metalness: 0.3,
    });
    const orbMesh = new THREE.Mesh(orbGeo, orbMat);
    orbMesh.position.set(1.45, 0.72, 0.4);
    group.add(orbMesh);

    const ctx = gsap.context(() => {
      gsap.to(group.position, {
        y: 0.14,
        duration: 2.6,
        repeat: -1,
        yoyo: true,
        ease: "sine.inOut",
      });
      gsap.to(orbMesh.position, {
        y: 0.96,
        duration: 1.9,
        repeat: -1,
        yoyo: true,
        ease: "sine.inOut",
      });
    });

    const onPointerMove = (e: PointerEvent) => {
      const rect = container.getBoundingClientRect();
      const nx = ((e.clientX - rect.left) / Math.max(1, rect.width) - 0.5) * 0.5;
      const ny = ((e.clientY - rect.top) / Math.max(1, rect.height) - 0.5) * 0.4;
      gsap.to(group.rotation, {
        y: nx,
        x: ny,
        duration: 0.6,
        ease: "power2.out",
      });
    };
    container.addEventListener("pointermove", onPointerMove);

    let rafId = 0;
    const renderLoop = () => {
      if (!document.hidden) {
        coreMesh.rotation.y += 0.004;
        wireMesh.rotation.y += 0.004;
        ringMesh.rotation.z += 0.005;
        renderer?.render(scene, camera);
      }
      rafId = window.requestAnimationFrame(renderLoop);
    };
    rafId = window.requestAnimationFrame(renderLoop);

    return () => {
      window.cancelAnimationFrame(rafId);
      container.removeEventListener("pointermove", onPointerMove);
      ctx.revert();
      coreGeo.dispose();
      coreMat.dispose();
      wireGeo.dispose();
      wireMat.dispose();
      ringGeo.dispose();
      ringMat.dispose();
      orbGeo.dispose();
      orbMat.dispose();
      renderer?.dispose();
    };
  }, []);

  if (fallback) {
    return (
      <div
        className={`flex items-center justify-center rounded-[var(--dn-radius-card)] border border-[var(--dn-color-border-card)] bg-[var(--dn-palette-canvas)] p-6 ${className ?? ""}`}
        aria-hidden="true"
      >
        <div className="flex h-20 w-20 items-center justify-center rounded-full bg-gradient-to-br from-[#3F6E8B] via-[#477F99] to-[#2537B9] text-lg font-bold text-white shadow-sm">
          DN
        </div>
      </div>
    );
  }

  return (
    <div
      ref={mountRef}
      className={`h-[220px] w-full select-none ${className ?? ""}`}
      aria-hidden="true"
    />
  );
}
