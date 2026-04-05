/**
 * Premium Interactive Background Logic
 * Includes: Animated Gradient Canvas, Particles, and Floating Orbs
 */

document.addEventListener('DOMContentLoaded', () => {
    initParticles();
    initOrbMovement();
});

function initParticles() {
    const canvas = document.getElementById('bg-canvas');
    if (!canvas) return;
    const ctx = canvas.getContext('2d');

    let width, height, particles;

    function resize() {
        width = window.innerWidth;
        height = window.innerHeight;
        canvas.width = width;
        canvas.height = height;
    }

    class Particle {
        constructor() {
            this.x = Math.random() * width;
            this.y = Math.random() * height;
            this.vx = (Math.random() - 0.5) * 0.4;
            this.vy = (Math.random() - 0.5) * 0.4;
            this.size = Math.random() * 2;
            this.opacity = Math.random() * 0.5 + 0.1;
        }

        update() {
            this.x += this.vx;
            this.y += this.vy;

            if (this.x < 0 || this.x > width) this.vx *= -1;
            if (this.y < 0 || this.y > height) this.vy *= -1;
        }

        draw() {
            ctx.beginPath();
            ctx.arc(this.x, this.y, this.size, 0, Math.PI * 2);
            ctx.fillStyle = `rgba(142, 182, 155, ${this.opacity})`;
            ctx.fill();
        }
    }

    function init() {
        resize();
        particles = Array.from({ length: 80 }, () => new Particle());
    }

    function animate() {
        ctx.clearRect(0, 0, width, height);
        particles.forEach(p => {
            p.update();
            p.draw();
        });
        requestAnimationFrame(animate);
    }

    window.addEventListener('resize', resize);
    init();
    animate();

    // Mouse Interaction for Particles
    window.addEventListener('mousemove', (e) => {
        const mx = e.clientX;
        const my = e.clientY;
        particles.forEach(p => {
            const dx = p.x - mx;
            const dy = p.y - my;
            const dist = Math.sqrt(dx * dx + dy * dy);
            if (dist < 150) {
                p.vx += dx * 0.00005;
                p.vy += dy * 0.00005;
            }
        });
    });
}

function initOrbMovement() {
    const orbs = ['#orb-1', '#orb-2', '#orb-3'];
    
    orbs.forEach((id, index) => {
        const orb = document.querySelector(id);
        if (!orb) return;

        gsap.to(orb, {
            x: 'random(-100, 100)',
            y: 'random(-100, 100)',
            duration: 'random(10, 20)',
            repeat: -1,
            yoyo: true,
            ease: "sine.inOut"
        });
    });

    // Parallax effect on mouse move
    window.addEventListener('mousemove', (e) => {
        const moveX = (e.clientX - window.innerWidth / 2) * 0.02;
        const moveY = (e.clientY - window.innerHeight / 2) * 0.02;

        gsap.to('.glow-orb', {
            x: (i) => moveX * (i + 1),
            y: (i) => moveY * (i + 1),
            duration: 1,
            overwrite: 'auto'
        });
    });
}
