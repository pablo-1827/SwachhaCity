/**
 * Elite Motion Logic
 * Entrance, Scroll-triggered animations, and cursor effects
 */

document.addEventListener('DOMContentLoaded', () => {

    // 1. Initialize AOS
    AOS.init({
        duration: 800,
        offset: 100,
        easing: 'ease-in-out-cubic'
    });

    // 2. Entrance Timeline (Staggered Hero Reveal)
    const tl = gsap.timeline({ defaults: { ease: "power3.out" } });

    // Split text logic simulation (if SplitText not available)
    const title = document.querySelector('.hero-title');
    if (title) {
        tl.from(".hero-title", {
            y: 100,
            opacity: 0,
            duration: 1.2,
            skewY: 7,
            stagger: 0.1
        })
        .from(".hero-quote", {
            opacity: 0,
            filter: "blur(10px)",
            duration: 1,
            delay: -0.5
        }, "-=0.5")
        .from(".hero-cta", {
            y: 50,
            opacity: 0,
            duration: 0.8,
            stagger: 0.2
        }, "-=0.3");
    }

    // 3. Algorithm Connecting Lines (GSAP ScrollTrigger)
    // Draw connecting path through cards
    const algorithmPath = document.querySelector('#algorithmPath');
    if (algorithmPath) {
        gsap.from(algorithmPath, {
            drawSVG: "0%", // Note: DrawSVG is a GSAP plugin, simulating for vanilla
            strokeDashoffset: 100,
            scrollTrigger: {
                trigger: ".algorithm-grid",
                start: "top 70%",
                end: "bottom 30%",
                scrub: 1
            }
        });
    }

    // 4. Numerical Reality Check Counter
    const counter = document.querySelector('#resolvedCounter');
    if (counter) {
        gsap.from(counter, {
            textContent: 0,
            duration: 2,
            ease: "circ.out",
            snap: { textContent: 1 },
            stagger: 1,
            scrollTrigger: {
                trigger: ".reality-check",
                start: "top 80%"
            },
            onUpdate: function() {
                counter.innerText = Math.floor(counter.innerText).toLocaleString() + "+";
            }
        });
    }

    // 5. Magnetic Hover for Nav & Footer Links
    const magneticItems = document.querySelectorAll('.nav-link, .footer-link, .social-btn');
    magneticItems.forEach(item => {
        item.addEventListener('mousemove', (e) => {
            const bound = item.getBoundingClientRect();
            const x = e.clientX - bound.left - bound.width / 2;
            const y = e.clientY - bound.top - bound.height / 2;
            
            gsap.to(item, {
                x: x * 0.3,
                y: y * 0.3,
                duration: 0.3,
                ease: "power2.out"
            });
        });

        item.addEventListener('mouseleave', () => {
            gsap.to(item, {
                x: 0,
                y: 0,
                duration: 0.6,
                ease: "elastic.out(1, 0.3)"
            });
        });
    });

    // 6. Social Icon Pop Effect
    gsap.utils.toArray('.social-btn').forEach(btn => {
        btn.addEventListener('mouseenter', () => {
            gsap.to(btn, {
                scale: 1.3,
                rotation: 15,
                duration: 0.3,
                ease: "back.out(2)"
            });
        });
        btn.addEventListener('mouseleave', () => {
            gsap.to(btn, {
                scale: 1,
                rotation: 0,
                duration: 0.3,
                ease: "power2.inOut"
            });
        });
    });

    // Disable heavy animations for Reduced Motion
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
        gsap.globalTimeline.clear();
        AOS.refreshHard();
    }
});
