/**
 * SwachhaCity Premium Animations
 * GSAP ScrollTrigger & Text Effects
 */

gsap.registerPlugin(ScrollTrigger);

// Prevention of double-initialization in nested templates
if (window.swAnimationsInitialized) {
    console.log("SwachhaCity Animations already active. Skipping re-init.");
} else {
    window.swAnimationsInitialized = true;
    
    document.addEventListener('DOMContentLoaded', () => {
        // Initialize AOS (Animate On Scroll)
        if (typeof AOS !== 'undefined' && !document.body.classList.contains('aos-init')) {
            AOS.init({
                duration: 1000,
                once: true,
                offset: 100,
                easing: 'ease-out-quad',
            });
        }

        initHeroAnimations();
        initScrollReveals();
        initAQICounter();
        initInteractiveWordAnimations();
    });
}

function initInteractiveWordAnimations() {
    const textElements = document.querySelectorAll('.interactive-text');
    
    textElements.forEach(textEl => {
        if (textEl.dataset.processed) return;

        // Find associated headline - restricted to card or section
        const card = textEl.closest('.feature-card') || 
                   textEl.closest('.glass') || 
                   textEl.closest('.section-container') || 
                   textEl.parentElement;
                   
        const headline = card.querySelector('.interactive-headline');

        if (headline) {
            // Only split if it's a simple text-heavy element. 
            // If it's a list or has many children, we'll just animate the element itself
            const hasComplexChildren = Array.from(textEl.children).some(c => c.tagName !== 'B' && c.tagName !== 'I' && c.tagName !== 'SPAN');
            
            if (hasComplexChildren) {
                // Just set initial opacity
                gsap.set(textEl, { opacity: 0.7 });
                
                headline.addEventListener('mouseenter', () => {
                    gsap.to(textEl, { opacity: 1, y: -5, duration: 0.6, ease: "power2.out", overwrite: true });
                    gsap.to(headline, { color: '#8EB69B', scale: 1.02, duration: 0.4 });
                });
                
                headline.addEventListener('mouseleave', () => {
                    gsap.to(textEl, { opacity: 0.7, y: 0, duration: 0.5, ease: "power2.inOut", overwrite: true });
                    gsap.to(headline, { color: '', scale: 1, duration: 0.4 });
                });
            } else {
                // Split into words for simple text/paragraphs
                const textContent = textEl.innerText;
                const wordsArr = textContent.trim().split(/\s+/);
                textEl.innerHTML = '';
                
                wordsArr.forEach(word => {
                    const wrapper = document.createElement('span');
                    wrapper.className = 'word-wrapper';
                    const wordSpan = document.createElement('span');
                    wordSpan.className = 'word';
                    wordSpan.innerText = word;
                    wrapper.appendChild(wordSpan);
                    textEl.appendChild(wrapper);
                    textEl.appendChild(document.createTextNode(' '));
                });

                const wordSpans = textEl.querySelectorAll('.word');
                gsap.set(wordSpans, { opacity: 0.7 });

                headline.addEventListener('mouseenter', () => {
                    gsap.to(wordSpans, {
                        opacity: 1,
                        y: -8,
                        scale: 1.05,
                        color: '#DAF1DE',
                        textShadow: '0 0 20px rgba(142, 182, 155, 0.8)',
                        duration: 0.6,
                        stagger: { amount: 0.4, from: "start" },
                        ease: "back.out(3)",
                        overwrite: true
                    });
                    gsap.to(headline, { color: '#8EB69B', scale: 1.02, duration: 0.4 });
                });

                headline.addEventListener('mouseleave', () => {
                    gsap.to(wordSpans, {
                        opacity: 0.7,
                        y: 0,
                        scale: 1,
                        color: '',
                        textShadow: 'none',
                        duration: 0.5,
                        stagger: { amount: 0.2, from: "end" },
                        ease: "power2.inOut",
                        overwrite: true
                    });
                    gsap.to(headline, { color: '', scale: 1, duration: 0.4 });
                });
            }
            textEl.dataset.processed = "true";
        }
    });
}

function initHeroAnimations() {
    const title = document.getElementById('hero-title');
    if (!title) return;

    const tl = gsap.timeline();

    tl.to(title, {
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
