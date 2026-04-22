/**
 * Premium Interactive Background Logic - SwachhaCity v3.2
 * Includes: Quantum Particles, Magnetic Mouse Aura, and Scroll-Driven Aura
 */

gsap.registerPlugin(ScrollTrigger);

document.addEventListener('DOMContentLoaded', () => {
    initParticles();
    initOrbMovement();
    initBackgroundTransitions();
});

function initParticles() {
    const canvas = document.getElementById('bg-canvas');
    if (!canvas) return;
    const ctx = canvas.getContext('2d');

    let width, height, particles;
    let mouse = { x: -1000, y: -1000 };

    function resize() {
        width = window.innerWidth;
        height = window.innerHeight;
        canvas.width = width;
        canvas.height = height;
    }

    class Particle {
        constructor() {
            this.init();
        }

        init() {
            this.x = Math.random() * width;
            this.y = Math.random() * height;
            this.vx = (Math.random() - 0.5) * 0.3;
            this.vy = (Math.random() - 0.5) * 0.3;
            this.size = Math.random() * 2;
            this.baseSize = this.size;
            this.opacity = Math.random() * 0.3 + 0.1;
            this.baseOpacity = this.opacity;
        }

        update() {
            this.x += this.vx;
            this.y += this.vy;

            // Mouse interaction
            const dx = this.x - mouse.x;
            const dy = this.y - mouse.y;
            const dist = Math.sqrt(dx * dx + dy * dy);
            
            if (dist < 200) {
                const force = (200 - dist) / 200;
                this.x += (dx / dist) * force * 2;
                this.y += (dy / dist) * force * 2;
                this.size = this.baseSize * (1 + force * 2);
                this.opacity = Math.min(1, this.baseOpacity + force);
            } else {
                this.size = gsap.utils.interpolate(this.size, this.baseSize, 0.1);
                this.opacity = gsap.utils.interpolate(this.opacity, this.baseOpacity, 0.1);
            }

            if (this.x < 0) this.x = width;
            if (this.x > width) this.x = 0;
            if (this.y < 0) this.y = height;
            if (this.y > height) this.y = 0;
        }

        draw() {
            ctx.beginPath();
            ctx.arc(this.x, this.y, this.size, 0, Math.PI * 2);
            ctx.fillStyle = `rgba(27, 127, 94, ${this.opacity * 0.5})`;
            ctx.fill();
        }
    }

    function init() {
        resize();
        particles = Array.from({ length: 100 }, () => new Particle());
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
    window.addEventListener('mousemove', (e) => {
        mouse.x = e.clientX;
        mouse.y = e.clientY;
    });

    init();
    animate();
}

function initOrbMovement() {
    const orbs = ['#orb-1', '#orb-2', '#orb-3'];
    const mouseOrb = document.querySelector('#orb-mouse');
    
    // Static random movement for base orbs
    orbs.forEach((id) => {
        const orb = document.querySelector(id);
        if (!orb) return;

        gsap.to(orb, {
            x: 'random(-150, 150)',
            y: 'random(-150, 150)',
            duration: 'random(15, 25)',
            repeat: -1,
            yoyo: true,
            ease: "sine.inOut"
        });
    });

    // High-performance Mouse Listener
    window.addEventListener('mousemove', (e) => {
        const { clientX, clientY } = e;
        const centerX = window.innerWidth / 2;
        const centerY = window.innerHeight / 2;
        
        // Tilt Effect for entire container
        const tiltX = (clientY - centerY) * 0.005;
        const tiltY = (clientX - centerX) * -0.005;

        gsap.to('#premium-bg-container', {
            rotationX: tiltX,
            rotationY: tiltY,
            duration: 1.2,
            ease: "power2.out"
        });

        // Mouse Aura Follower
        if (mouseOrb) {
            gsap.to(mouseOrb, {
                x: clientX - 150,
                y: clientY - 150,
                duration: 1.5,
                ease: "power3.out"
            });
        }

        // Parallax for regular orbs
        orbs.forEach((id, i) => {
            gsap.to(id, {
                x: (clientX - centerX) * (0.01 * (i + 1)),
                y: (clientY - centerY) * (0.01 * (i + 1)),
                duration: 1.5,
                ease: "power2.out"
            });
        });
    });
}

function initBackgroundTransitions() {
    // Scroll-triggered aura intensity
    const sections = document.querySelectorAll('section');
    
    sections.forEach((section, index) => {
        ScrollTrigger.create({
            trigger: section,
            start: "top center",
            end: "bottom center",
            onEnter: () => updateBackgroundTheme(index),
            onEnterBack: () => updateBackgroundTheme(index)
        });
    });
}

function updateBackgroundTheme(index) {
    const auraColors = [
        '#1B7F5E', // Hero - Primary Green
        '#34D399', // Features - Accent Green
        '#A7D7C5', // AQI - Light Green
        '#F4F8F6'  // Contact - Background
    ];
    
    const color = auraColors[index % auraColors.length];
    
    gsap.to('#orb-mouse', {
        background: color,
        duration: 2,
        ease: "power2.inOut"
    });

    gsap.to('.glow-orb', {
        opacity: (i) => i === index % 3 ? 0.15 : 0.05,
        duration: 1.5
    });
}

