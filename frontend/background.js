/**
 * SWACHHACITY PREMIUM INTERACTIVE BACKGROUND (v2.0)
 * Features:
 * - Particle System (Light Green/White)
 * - Multi-layer Blurred Blobs (Parallax)
 * - Click Ripple (Wave effect)
 * - Mouse Glow & Parallax
 * - High Performance Animation Loop
 */

(function() {
  'use strict';

  const canvas = document.getElementById('ecoBg');
  if (!canvas) return;
  const ctx = canvas.getContext('2d');

  let W, H, dpr;
  const mouse = { x: 0, y: 0, tx: 0, ty: 0, active: false };
  const particles = [];
  const blobs = [];
  const ripples = [];
  
  // STRICT PALETTE
  const PALETTE = {
    bg: '#051F20',
    layer: '#0B2B26',
    mid: '#163832',
    teal: '#235347',
    soft: '#8EB69B',
    mint: '#DAF1DE'
  };

  function resize() {
    dpr = Math.min(window.devicePixelRatio || 1, 2);
    W = window.innerWidth;
    H = window.innerHeight;
    canvas.width = W * dpr;
    canvas.height = H * dpr;
    ctx.scale(dpr, dpr);
  }

  window.addEventListener('resize', resize);
  resize();

  // MOUSE & CLICK
  window.addEventListener('mousemove', e => {
    mouse.tx = e.clientX;
    mouse.ty = e.clientY;
    mouse.active = true;
  });
  window.addEventListener('mousedown', e => {
    ripples.push({ x: e.clientX, y: e.clientY, r: 0, maxR: 300, a: 0.5 });
  });

  const rand = (min, max) => Math.random() * (max - min) + min;
  const lerp = (a, b, t = 0.05) => a + (b - a) * t;

  // BLOB CLASS (Depth & Softness)
  class Blob {
    constructor() {
      this.reset();
      this.x = rand(0, W);
      this.y = rand(0, H);
    }
    reset() {
      this.size = rand(400, 700);
      this.x = rand(-this.size, W + this.size);
      this.y = rand(-this.size, H + this.size);
      this.vx = rand(-0.15, 0.15);
      this.vy = rand(-0.15, 0.15);
      this.color = [PALETTE.layer, PALETTE.mid, PALETTE.teal][Math.floor(rand(0, 3))];
      this.alpha = rand(0.08, 0.15);
      this.parallax = rand(0.01, 0.04);
    }
    update() {
      this.x += this.vx;
      this.y += this.vy;
      if (this.x < -this.size * 2) this.x = W + this.size;
      if (this.x > W + this.size * 2) this.x = -this.size;
      if (this.y < -this.size * 2) this.y = H + this.size;
      if (this.y > H + this.size * 2) this.y = -this.size;
    }
    draw() {
      const px = (mouse.x - W/2) * this.parallax;
      const py = (mouse.y - H/2) * this.parallax;
      const g = ctx.createRadialGradient(
        this.x + px, this.y + py, 0,
        this.x + px, this.y + py, this.size
      );
      g.addColorStop(0, this.color);
      g.addColorStop(1, 'transparent');
      ctx.globalAlpha = this.alpha;
      ctx.fillStyle = g;
      ctx.beginPath();
      ctx.arc(this.x + px, this.y + py, this.size, 0, Math.PI * 2);
      ctx.fill();
    }
  }

  // PARTICLE CLASS (Light Eco Particles)
  class Particle {
    constructor() {
      this.reset();
    }
    reset() {
      this.x = rand(0, W);
      this.y = rand(0, H);
      this.size = rand(1, 3);
      this.vx = rand(-0.4, 0.4);
      this.vy = rand(-0.4, 0.4);
      this.a = rand(0.1, 0.4);
      this.color = PALETTE.soft;
    }
    update() {
      this.x += this.vx;
      this.y += this.vy;
      if (mouse.active) {
        const dx = mouse.x - this.x, dy = mouse.y - this.y;
        const d = Math.sqrt(dx*dx + dy*dy);
        if (d < 150) {
          this.x += dx * 0.002;
          this.y += dy * 0.002;
        }
      }
      if (this.x < 0) this.x = W; if (this.x > W) this.x = 0;
      if (this.y < 0) this.y = H; if (this.y > H) this.y = 0;
    }
    draw() {
      ctx.globalAlpha = this.a;
      ctx.fillStyle = this.color;
      ctx.beginPath();
      ctx.arc(this.x, this.y, this.size, 0, Math.PI * 2);
      ctx.fill();
    }
  }

  // INIT
  for (let i = 0; i < 7; i++) blobs.push(new Blob());
  for (let i = 0; i < 50; i++) particles.push(new Particle());

  function animate() {
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, W, H);
    
    // 1. BASE DARK GRADIENT
    const bgG = ctx.createLinearGradient(0, 0, W, H);
    bgG.addColorStop(0, PALETTE.bg);
    bgG.addColorStop(1, PALETTE.layer);
    ctx.globalAlpha = 1;
    ctx.fillStyle = bgG;
    ctx.fillRect(0, 0, W, H);

    mouse.x = lerp(mouse.x, mouse.tx);
    mouse.y = lerp(mouse.y, mouse.ty);

    // 2. BLOBS
    blobs.forEach(b => { b.update(); b.draw(); });

    // 3. CURSOR GLOW
    if (mouse.active) {
      const gl = ctx.createRadialGradient(mouse.x, mouse.y, 0, mouse.x, mouse.y, 200);
      gl.addColorStop(0, 'rgba(142, 182, 155, 0.08)');
      gl.addColorStop(1, 'transparent');
      ctx.globalAlpha = 1;
      ctx.fillStyle = gl;
      ctx.beginPath();
      ctx.arc(mouse.x, mouse.y, 200, 0, Math.PI * 2);
      ctx.fill();
    }

    // 4. PARTICLES
    particles.forEach(p => { p.update(); p.draw(); });

    // 5. RIPPLES (Soft Ripples)
    ctx.lineWidth = 2;
    for (let i = ripples.length - 1; i >= 0; i--) {
      const r = ripples[i];
      r.r += 5; r.a *= 0.95;
      if (r.a < 0.01) { ripples.splice(i, 1); continue; }
      ctx.globalAlpha = r.a;
      ctx.strokeStyle = PALETTE.soft;
      ctx.beginPath(); ctx.arc(r.x, r.y, r.r, 0, Math.PI * 2); ctx.stroke();
    }

    requestAnimationFrame(animate);
  }

  animate();
})();
