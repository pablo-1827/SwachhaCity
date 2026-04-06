import * as THREE from 'three';
import { scene, camera } from './three_core.js';

/**
 * ThreeJourney: Premium Roadmap and Interactive Inter-city Logic
 */

document.addEventListener('DOMContentLoaded', () => {

    const impactCounterEl = document.getElementById('impactCounter');
    const realitySlider = document.getElementById('realitySlider');
    const sliderHandle = document.getElementById('sliderHandle');
    const realityLeft = document.getElementById('realityLeft');
    const realityRight = document.getElementById('realityRight');
    const roadmapCards = document.querySelectorAll('.forest-glass-card');
    const flowLine = document.getElementById('flowLine');
    const realityScanToggle = document.getElementById('realityScanToggle');

    gsap.registerPlugin(ScrollTrigger);

    // 1. GSAP Impact Counter Animation (0 -> 1,240+)
    if (impactCounterEl) {
        gsap.from(impactCounterEl, {
            textContent: 0,
            duration: 3,
            ease: "power2.out",
            snap: { textContent: 1 },
            scrollTrigger: {
                trigger: impactCounterEl,
                start: "top 80%",
                toggleActions: "play none none none"
            },
            onUpdate: function() {
                impactCounterEl.innerText = Math.floor(this.targets()[0].textContent).toLocaleString() + "+";
            }
        });
    }

    // 2. Sequential Card Entrance & SVG Flow Line Drawing
    if (roadmapCards.length > 0 && flowLine) {
        // Staggered Entrance for Cards (No-Clash Rule)
        gsap.from(roadmapCards, {
            scale: 0.9,
            opacity: 0,
            y: 100,
            duration: 1.2,
            stagger: 0.2,
            ease: "power3.out",
            scrollTrigger: {
                trigger: "#algorithm",
                start: "top 60%",
                toggleActions: "play none none none"
            }
        });

        // SVG Flow Line (Energy Line) Animation
        gsap.to(flowLine, {
            strokeDashoffset: 0,
            ease: "none",
            scrollTrigger: {
                trigger: "#algorithm",
                start: "top 40%",
                end: "bottom 60%",
                scrub: 1.5
            }
        });
    }

    // 3. Mouse-Driven 3D Tilt Logic (Vanilla Implementation)
    roadmapCards.forEach(card => {
        card.addEventListener('mousemove', (e) => {
            const rect = card.getBoundingClientRect();
            const x = e.clientX - rect.left;
            const y = e.clientY - rect.top;
            const centerX = rect.width / 2;
            const centerY = rect.height / 2;
            const rotateX = (y - centerY) / 10;
            const rotateY = (centerX - x) / 10;

            gsap.to(card, {
                rotateX: rotateX,
                rotateY: rotateY,
                duration: 0.5,
                ease: "power2.out"
            });

            // Light up the Flow Line on Hover
            if (flowLine) {
                gsap.to(flowLine, {
                    stroke: "#DAF1DE",
                    filter: "drop-shadow(0 0 15px rgba(218, 241, 222, 0.8))",
                    duration: 0.3
                });
            }
        });

        card.addEventListener('mouseleave', () => {
            gsap.to(card, {
                rotateX: 0,
                rotateY: 0,
                duration: 1,
                ease: "elastic.out(1, 0.3)"
            });

            // Dim the Flow Line
            if (flowLine) {
                gsap.to(flowLine, {
                    stroke: "#8EB69B",
                    filter: "drop-shadow(0 0 5px rgba(142, 182, 155, 0.5))",
                    duration: 0.5
                });
            }
        });
    });

    // 4. Reality Scan Toggle (Global State)
    if (realityScanToggle) {
        let isScanActive = false;
        realityScanToggle.addEventListener('click', () => {
            isScanActive = !isScanActive;
            
            // Toggle Logic: Emit Event or Direct Manipulation
            if (isScanActive) {
                realityScanToggle.classList.add('active-glow');
                realityScanToggle.innerHTML = '<span class="mr-3 scale-125 transition-transform inline-block">🌲</span> Clean Pune';
                // Transition Three.js Fog/Background
                if (scene && scene.background) {
                    gsap.to(scene.background, { r: 0.05, g: 0.1, b: 0.1, duration: 2 });
                }
            } else {
                realityScanToggle.classList.remove('active-glow');
                realityScanToggle.innerHTML = '<span class="mr-3 scale-125 transition-transform inline-block">🚀</span> Reality Scan';
                if (scene && scene.background) {
                    gsap.to(scene.background, { r: 0.02, g: 0.12, b: 0.12, duration: 2 });
                }
            }
        });
    }

    // 5. Draggable Comparison Slider (Sync with Scanning Line)
    const scanningLine = document.getElementById('scanningLine');

    if (realitySlider && sliderHandle) {
        let isDragging = false;

        const updateSlider = (posX) => {
            const rect = realitySlider.getBoundingClientRect();
            const percentage = Math.max(0, Math.min(100, ((posX - rect.left) / rect.width) * 100));
            
            sliderHandle.style.left = `${percentage}%`;
            if (scanningLine) scanningLine.style.left = `${percentage}%`;
            
            realityLeft.style.flex = `${percentage / 100}`;
            realityRight.style.flex = `${(100 - percentage) / 100}`;
        };

        const onMove = (e) => {
            if (!isDragging) return;
            updateSlider(e.clientX || e.touches[0].clientX);
        };

        const onStart = () => { isDragging = true; realitySlider.style.cursor = 'ew-resize'; };
        const onEnd = () => { isDragging = false; realitySlider.style.cursor = 'default'; };

        sliderHandle.addEventListener('mousedown', onStart);
        sliderHandle.addEventListener('touchstart', onStart);
        window.addEventListener('mousemove', onMove);
        window.addEventListener('touchmove', onMove);
        window.addEventListener('mouseup', onEnd);
        window.addEventListener('touchend', onEnd);
    }
});
