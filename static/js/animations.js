/**
 * SwachhaCity Premium Animations
 * GSAP ScrollTrigger & Text Effects
 */

gsap.registerPlugin(ScrollTrigger);

document.addEventListener('DOMContentLoaded', () => {
    initHeroAnimations();
    initScrollReveals();
    initAQICounter();
});

function initHeroAnimations() {
    const tl = gsap.timeline();

    tl.to('#hero-title', {
        opacity: 1,
        y: 0,
        duration: 1.5,
        ease: "expo.out",
        delay: 0.5
    })
    .to('#hero-subtext', {
        opacity: 1,
        y: 0,
        duration: 1.2,
        ease: "power3.out"
    }, "-=1")
    .to('#hero-btns', {
        opacity: 1,
        y: 0,
        duration: 1,
        ease: "power2.out"
    }, "-=0.8");
}

function initScrollReveals() {
    // Reveal Reveal-Up elements
    const reveals = document.querySelectorAll('.reveal-up');
    reveals.forEach(el => {
        gsap.to(el, {
            scrollTrigger: {
                trigger: el,
                start: "top 85%",
                toggleActions: "play none none none"
            },
            opacity: 1,
            y: 0,
            duration: 1,
            ease: "power2.out"
        });
    });

    // Feature Cards Stagger (If not using AOS for this)
    // We already have AOS for cards, but let's add some extra GSAP polish
}

function initAQICounter() {
    const counter = document.getElementById('aqi-counter');
    if (!counter) return;

    ScrollTrigger.create({
        trigger: '#aqi',
        start: "top 60%",
        onEnter: () => {
            gsap.fromTo(counter, 
                { innerHTML: 0 }, 
                { 
                    innerHTML: 42, 
                    duration: 2, 
                    ease: "power2.out",
                    snap: { innerHTML: 1 },
                    onUpdate: function() {
                        counter.innerHTML = Math.floor(this.targets()[0].innerHTML);
                    }
                }
            );
        }
    });
}
