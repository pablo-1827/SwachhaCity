document.addEventListener('DOMContentLoaded', () => {
    // 1. Intersection Observer for Process Cards Fade-in
    const observerOptions = {
        threshold: 0.2
    };

    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('visible');
                // Optional: Unobserve after animation
                // observer.unobserve(entry.target);
            }
        });
    }, observerOptions);

    const processCards = document.querySelectorAll('.process-card');
    processCards.forEach(card => observer.observe(card));

    // 2. Counter Animation for Reality Check
    const counterElement = document.getElementById('resolvedCounter');
    const targetValue = 1240;
    const duration = 2000; // 2 seconds

    const animateCounter = () => {
        let startTime = null;

        const step = (timestamp) => {
            if (!startTime) startTime = timestamp;
            const progress = Math.min((timestamp - startTime) / duration, 1);
            const currentValue = Math.floor(progress * targetValue);
            counterElement.textContent = currentValue.toLocaleString() + '+';
            
            if (progress < 1) {
                window.requestAnimationFrame(step);
            }
        };

        window.requestAnimationFrame(step);
    };

    // Trigger counter when Reality Check enters view
    const realitySection = document.querySelector('.reality-check');
    const realityObserver = new IntersectionObserver((entries) => {
        if (entries[0].isIntersecting) {
            animateCounter();
            realityObserver.unobserve(realitySection);
        }
    }, { threshold: 0.3 });

    if (realitySection) {
        realityObserver.observe(realitySection);
    }
});
