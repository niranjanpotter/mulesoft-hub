/* Option A: Stripe/Linear-grade 3D WebGL API-Led Network + GSAP Polish
 * Scoped strictly to D:\mulesoft-hub\index.html (zero impact on blog subpages).
 * Performance guardrails:
 *  - Lazy-loads Three.js & GSAP after first paint
 *  - Auto-pauses WebGL via IntersectionObserver when hero scrolls off-screen
 *  - Caps DPR at 1.75; gracefully degrades on mobile / prefers-reduced-motion
 */
(function () {
  "use strict";

  const prefersReduced =
    window.matchMedia &&
    window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  // 1. Cursor-Spotlight Glass Cards (desktop pointermove)
  function initCursorSpotlights() {
    if (window.innerWidth < 768) return;
    const cards = document.querySelectorAll(
      ".hero-live-card, .docs-panel, .role-start-grid a"
    );
    cards.forEach((card) => {
      card.addEventListener(
        "pointermove",
        (e) => {
          const rect = card.getBoundingClientRect();
          card.style.setProperty("--mx", `${e.clientX - rect.left}px`);
          card.style.setProperty("--my", `${e.clientY - rect.top}px`);
        },
        { passive: true }
      );
    });

    // Subtle 3D perspective tilt on the Hero Live Code Card
    const liveCard = document.querySelector(".hero-live-card");
    if (liveCard) {
      liveCard.addEventListener(
        "pointermove",
        (e) => {
          const r = liveCard.getBoundingClientRect();
          const nx = (e.clientX - r.left) / r.width - 0.5;
          const ny = (e.clientY - r.top) / r.height - 0.5;
          liveCard.style.transform = `perspective(900px) rotateY(${(
            nx * 6
          ).toFixed(2)}deg) rotateX(${(-ny * 5).toFixed(2)}deg) translateY(-2px)`;
        },
        { passive: true }
      );
      liveCard.addEventListener("pointerleave", () => {
        liveCard.style.transform = "";
      });
    }
  }

  // 2. GSAP Entrance Choreography + Animated Guide Counter
  function loadScript(src) {
    return new Promise((resolve, reject) => {
      const s = document.createElement("script");
      s.src = src;
      s.async = true;
      s.crossOrigin = "anonymous";
      s.onload = resolve;
      s.onerror = reject;
      document.head.appendChild(s);
    });
  }

  async function initGSAP() {
    if (prefersReduced || window.innerWidth < 960) return;
    if (navigator.connection && navigator.connection.saveData) return;
    try {
      await loadScript(
        "https://cdn.jsdelivr.net/npm/gsap@3.12.5/dist/gsap.min.js"
      );
      if (!window.gsap) return;
      const gsap = window.gsap;

      // Never hide #portal-hero-h1 (LCP element) from opacity:0
      const heroItems = [
        ".hero-kicker",
        ".hero-meta-inline",
        ".docs-hero-actions",
      ].filter((sel) => document.querySelector(sel));

      gsap.from(heroItems, {
        y: 12,
        opacity: 0,
        duration: 0.5,
        stagger: 0.05,
        ease: "power3.out",
        clearProps: "transform,opacity",
      });

      if (document.querySelector(".hero-live-card")) {
        gsap.from(".hero-live-card", {
          y: 22,
          opacity: 0,
          scale: 0.97,
          duration: 0.8,
          delay: 0.14,
          ease: "power3.out",
          clearProps: "transform,opacity",
        });
      }

      if (document.querySelectorAll(".docs-panel").length) {
        gsap.from(".docs-panel", {
          y: 20,
          opacity: 0,
          duration: 0.7,
          stagger: 0.1,
          delay: 0.22,
          ease: "power3.out",
          clearProps: "transform,opacity",
        });
      }

      // Animate 0 -> 45 guide counter inside the hero live card
      const countEl = document.getElementById("hlc-guide-counter");
      if (countEl) {
        const target = parseInt(countEl.dataset.target || "45", 10);
        const obj = { val: 0 };
        gsap.to(obj, {
          val: target,
          duration: 1.15,
          delay: 0.25,
          ease: "power2.out",
          onUpdate: () => {
            countEl.textContent = `${Math.round(obj.val)} Guides`;
          },
        });
      }
    } catch (_) {
      // Graceful fallback: static CSS already renders cleanly
    }
  }

  // 3. Interactive Three.js 3D API-Led Network Mesh (Desktop >= 768px)
  // Renders a crisp static 3D hero when prefers-reduced-motion is enabled; animates at 60fps otherwise.
  async function initThreeHero() {
    if (window.innerWidth < 768) return;
    const band = document.querySelector(".docs-hero-band");
    const canvas = document.getElementById("hero-webgl-canvas");
    if (!band || !canvas) return;

    try {
      const THREE = await import(
        "https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.min.js"
      );

      const renderer = new THREE.WebGLRenderer({
        canvas,
        alpha: true,
        antialias: true,
        powerPreference: "high-performance",
      });
      renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 1.75));

      const scene = new THREE.Scene();
      const camera = new THREE.PerspectiveCamera(46, 1, 0.1, 100);
      camera.position.set(0, 0.15, 9.2);

      // Root group centered cleanly in the unobstructed right half of the hero
      const world = new THREE.Group();
      world.position.set(3.2, 0.05, 0);
      world.scale.setScalar(1.12);
      scene.add(world);

      // Central MuleSoft API Core (luminous icosahedron + dual orbital rings)
      const coreGeo = new THREE.IcosahedronGeometry(1.48, 1);
      const coreWireMat = new THREE.MeshBasicMaterial({
        color: 0x38bdf8,
        wireframe: true,
        transparent: true,
        opacity: 0.34,
      });
      const coreMesh = new THREE.Mesh(coreGeo, coreWireMat);
      world.add(coreMesh);

      const innerCore = new THREE.Mesh(
        new THREE.OctahedronGeometry(0.76, 0),
        new THREE.MeshBasicMaterial({
          color: 0x0ea5e9,
          wireframe: true,
          transparent: true,
          opacity: 0.42,
        })
      );
      world.add(innerCore);

      const ring1 = new THREE.Mesh(
        new THREE.TorusGeometry(2.35, 0.014, 12, 96),
        new THREE.MeshBasicMaterial({
          color: 0x38bdf8,
          transparent: true,
          opacity: 0.3,
        })
      );
      ring1.rotation.set(Math.PI * 0.36, Math.PI * 0.18, 0);
      world.add(ring1);

      const ring2 = new THREE.Mesh(
        new THREE.TorusGeometry(3.25, 0.011, 12, 110),
        new THREE.MeshBasicMaterial({
          color: 0x818cf8,
          transparent: true,
          opacity: 0.22,
        })
      );
      ring2.rotation.set(-Math.PI * 0.28, Math.PI * 0.42, 0);
      world.add(ring2);

      // 3-Tier API-Led Nodes (Experience / Process / System)
      const nodeColors = [0x38bdf8, 0x818cf8, 0x2dd4bf];
      const nodePositions = [];
      const nodeMeshes = [];
      const nodeGeo = new THREE.SphereGeometry(0.085, 14, 14);

      for (let i = 0; i < 20; i++) {
        const tier = i % 3;
        const radius = 2.0 + tier * 1.15 + ((i * 17) % 10) * 0.06;
        const theta = (i / 20) * Math.PI * 2 + tier * 0.7;
        const phi = Math.acos(2 * ((i * 0.6180339) % 1) - 1);
        const pos = new THREE.Vector3(
          radius * Math.sin(phi) * Math.cos(theta),
          radius * Math.cos(phi) * 0.68,
          radius * Math.sin(phi) * Math.sin(theta) * 0.75
        );
        nodePositions.push(pos);
        const m = new THREE.Mesh(
          nodeGeo,
          new THREE.MeshBasicMaterial({
            color: nodeColors[tier],
            transparent: true,
            opacity: 0.85,
          })
        );
        m.position.copy(pos);
        world.add(m);
        nodeMeshes.push(m);
      }

      // Fiber-optic connection edges + animated data packets
      const edgeCoords = [];
      const edgePairs = [];
      for (let i = 0; i < nodePositions.length; i++) {
        // Connect to core for inner-tier nodes
        if (i % 3 === 0) {
          edgeCoords.push(0, 0, 0, nodePositions[i].x, nodePositions[i].y, nodePositions[i].z);
          edgePairs.push([new THREE.Vector3(0, 0, 0), nodePositions[i]]);
        }
        for (let j = i + 1; j < nodePositions.length; j++) {
          if (nodePositions[i].distanceTo(nodePositions[j]) < 2.65) {
            edgeCoords.push(
              nodePositions[i].x,
              nodePositions[i].y,
              nodePositions[i].z,
              nodePositions[j].x,
              nodePositions[j].y,
              nodePositions[j].z
            );
            edgePairs.push([nodePositions[i], nodePositions[j]]);
          }
        }
      }

      const lineGeo = new THREE.BufferGeometry();
      lineGeo.setAttribute(
        "position",
        new THREE.Float32BufferAttribute(edgeCoords, 3)
      );
      const lineMesh = new THREE.LineSegments(
        lineGeo,
        new THREE.LineBasicMaterial({
          color: 0x38bdf8,
          transparent: true,
          opacity: 0.17,
        })
      );
      world.add(lineMesh);

      // Streaming Data Packets along network edges
      const packetCount = Math.min(26, edgePairs.length);
      const packets = [];
      const packetGeo = new THREE.SphereGeometry(0.045, 8, 8);
      for (let i = 0; i < packetCount; i++) {
        const pair = edgePairs[i % edgePairs.length];
        const mesh = new THREE.Mesh(
          packetGeo,
          new THREE.MeshBasicMaterial({
            color: i % 2 === 0 ? 0x7dd3fc : 0x4ade80,
            transparent: true,
            opacity: 0.95,
          })
        );
        world.add(mesh);
        packets.push({
          mesh,
          a: pair[0],
          b: pair[1],
          t: Math.random(),
          speed: 0.004 + Math.random() * 0.005,
        });
      }

      // Ambient Starfield / Depth Particles across full hero width
      const starCount = 150;
      const starPos = new Float32Array(starCount * 3);
      for (let i = 0; i < starCount; i++) {
        starPos[i * 3] = (Math.random() - 0.5) * 18;
        starPos[i * 3 + 1] = (Math.random() - 0.5) * 7.5;
        starPos[i * 3 + 2] = (Math.random() - 0.5) * 6 - 2;
      }
      const starGeo = new THREE.BufferGeometry();
      starGeo.setAttribute("position", new THREE.BufferAttribute(starPos, 3));
      const stars = new THREE.Points(
        starGeo,
        new THREE.PointsMaterial({
          color: 0x93c5fd,
          size: 0.045,
          transparent: true,
          opacity: 0.45,
        })
      );
      scene.add(stars);

      function resize() {
        const w = band.clientWidth || window.innerWidth;
        const h = band.clientHeight || 520;
        renderer.setSize(w, h, false);
        camera.aspect = w / h;
        camera.updateProjectionMatrix();
        world.position.x = w < 1024 ? 1.8 : 3.2;
      }
      resize();
      if (window.ResizeObserver) {
        new ResizeObserver(resize).observe(band);
      } else {
        window.addEventListener("resize", resize, { passive: true });
      }

      // Smooth damped mouse-parallax
      let targetX = 0;
      let targetY = 0;
      band.addEventListener(
        "pointermove",
        (e) => {
          const r = band.getBoundingClientRect();
          targetX = ((e.clientX - r.left) / r.width - 0.5) * 0.65;
          targetY = ((e.clientY - r.top) / r.height - 0.5) * 0.45;
        },
        { passive: true }
      );

      // Pause WebGL when hero is off-screen
      let visible = true;
      let rafId = 0;
      if (window.IntersectionObserver) {
        const io = new IntersectionObserver(
          (entries) => {
            visible = entries[0].isIntersecting;
            if (visible && !rafId) loop();
          },
          { threshold: 0.02 }
        );
        io.observe(band);
      }

      let t = 0;
      function loop() {
        if (!visible) {
          rafId = 0;
          return;
        }
        rafId = requestAnimationFrame(loop);
        t += 0.006;

        coreMesh.rotation.y += 0.0032;
        coreMesh.rotation.x += 0.0014;
        innerCore.rotation.y -= 0.0055;
        innerCore.rotation.z += 0.002;
        ring1.rotation.z += 0.0022;
        ring2.rotation.z -= 0.0016;

        world.rotation.y += (targetX * 0.55 - world.rotation.y) * 0.045;
        world.rotation.x += (targetY * 0.35 - world.rotation.x) * 0.045;
        stars.rotation.y = t * 0.03;

        for (let i = 0; i < packets.length; i++) {
          const pk = packets[i];
          pk.t += pk.speed;
          if (pk.t > 1) pk.t = 0;
          pk.mesh.position.lerpVectors(pk.a, pk.b, pk.t);
        }

        renderer.render(scene, camera);
      }

      // First frame render + smooth fade-in
      for (let i = 0; i < packets.length; i++) {
        packets[i].mesh.position.lerpVectors(packets[i].a, packets[i].b, packets[i].t);
      }
      renderer.render(scene, camera);
      canvas.style.opacity = "1";
      if (!prefersReduced) {
        loop();
      }
    } catch (_) {
      // WebGL blocked or unavailable — CSS fallback stays crisp
    }
  }

  function boot() {
    initCursorSpotlights();
    if (prefersReduced || window.innerWidth < 960) return;
    if (navigator.connection && navigator.connection.saveData) return;
    if ("requestIdleCallback" in window) {
      window.requestIdleCallback(() => {
        initGSAP();
        initThreeHero();
      }, { timeout: 2200 });
    } else {
      setTimeout(() => {
        initGSAP();
        initThreeHero();
      }, 600);
    }
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", boot, { once: true });
  } else {
    boot();
  }
})();
