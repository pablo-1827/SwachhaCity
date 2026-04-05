/**
 * Waste Sorcerer - Civic Sense Mini-Game
 * A high-performance sorting game for mobile & desktop.
 */

document.addEventListener('DOMContentLoaded', () => {
    const gameContainer = document.getElementById('game-container');
    const startBtn = document.getElementById('start-game-btn');
    const startOverlay = document.getElementById('game-start-overlay');
    const scoreEl = document.getElementById('game-score');
    const meritEl = document.getElementById('game-merit');

    if (!gameContainer || !startBtn) return;

    let score = 0;
    let merit = 0;
    let isGameRunning = false;
    let spawnTimer;
    let speedMultiplier = 1;

    const wasteItems = [
        { emoji: '🍌', type: 'bio' },
        { emoji: '🍎', type: 'bio' },
        { emoji: '🥬', type: 'bio' },
        { emoji: '🥑', type: 'bio' },
        { emoji: '🧴', type: 'cycle' },
        { emoji: '📦', type: 'cycle' },
        { emoji: '🥫', type: 'cycle' },
        { emoji: '📰', type: 'cycle' },
        { emoji: '🔋', type: 'toxic' },
        { emoji: '🧪', type: 'toxic' },
        { emoji: '💡', type: 'toxic' },
        { emoji: '🌡️', type: 'toxic' }
    ];

    startBtn.addEventListener('click', startGame);

    function startGame() {
        // Clear previous state
        const items = document.querySelectorAll('.game-item');
        items.forEach(i => i.remove());
        
        score = 0;
        merit = 0;
        speedMultiplier = 1;
        updateUI();
        isGameRunning = true;
        
        startOverlay.style.opacity = '0';
        setTimeout(() => {
            startOverlay.style.display = 'none';
        }, 500);

        if (spawnTimer) clearInterval(spawnTimer);
        spawnTimer = setInterval(spawnItem, 2000);
    }

    function spawnItem() {
        if (!isGameRunning) return;

        const itemData = wasteItems[Math.floor(Math.random() * wasteItems.length)];
        const itemEl = document.createElement('div');
        itemEl.className = 'game-item';
        itemEl.innerText = itemData.emoji;
        itemEl.dataset.type = itemData.type;

        const containerWidth = gameContainer.offsetWidth;
        const xPos = Math.random() * (containerWidth - 80);
        itemEl.style.left = `${xPos}px`;
        itemEl.style.top = '-80px';

        gameContainer.appendChild(itemEl);

        const fallDuration = (5 + Math.random() * 2) / speedMultiplier;
        const fallAnim = gsap.to(itemEl, {
            y: gameContainer.offsetHeight + 100,
            duration: fallDuration,
            ease: "none",
            onComplete: () => {
                if (itemEl.parentElement) {
                    itemEl.remove();
                    handleMiss();
                }
            }
        });

        // GSAP Draggable Implementation
        Draggable.create(itemEl, {
            type: "x,y",
            onPress: function() {
                fallAnim.pause();
                gsap.to(this.target, { scale: 1.2, duration: 0.2 });
            },
            onDrag: function() {
                checkOverlap(this.target);
            },
            onRelease: function() {
                const result = checkOverlap(this.target, true);
                if (!result) {
                    // Bounce back or keep falling
                    gsap.to(this.target, {
                        scale: 1,
                        y: gameContainer.offsetHeight + 100,
                        duration: fallDuration * (1 - (gsap.getProperty(this.target, "y") / gameContainer.offsetHeight)),
                        ease: "none",
                        onComplete: () => {
                            if (this.target.parentElement) this.target.remove();
                        }
                    });
                }
            }
        });
    }

    function checkOverlap(item, isRelease = false) {
        const bins = document.querySelectorAll('.game-bin');
        const itemRect = item.getBoundingClientRect();
        let overlappedBin = null;

        bins.forEach(bin => {
            const binRect = bin.getBoundingClientRect();
            // Check intersection
            if (
                itemRect.left < binRect.right &&
                itemRect.right > binRect.left &&
                itemRect.top < binRect.bottom &&
                itemRect.bottom > binRect.top
            ) {
                overlappedBin = bin;
                if (!isRelease) bin.classList.add('active');
            } else {
                bin.classList.remove('active');
            }
        });

        if (isRelease && overlappedBin) {
            const success = item.dataset.type === overlappedBin.dataset.type;
            handleSort(success, overlappedBin);
            item.remove();
            return true;
        }

        return false;
    }

    function handleSort(success, bin) {
        if (success) {
            score += 1;
            merit += 10;
            bin.classList.add('correct');
            setTimeout(() => bin.classList.remove('correct'), 500);
            
            // Dynamic difficulty
            if (score % 5 === 0) {
                speedMultiplier += 0.15;
                if (spawnTimer) {
                    clearInterval(spawnTimer);
                    spawnTimer = setInterval(spawnItem, Math.max(800, 2000 - (score * 20)));
                }
            }
            
            // Success burst animation
            createParticles(bin, '#8EB69B');
        } else {
            score = Math.max(0, score - 1);
            merit = Math.max(0, merit - 5);
            bin.classList.add('wrong');
            setTimeout(() => bin.classList.remove('wrong'), 500);
            createParticles(bin, '#ff3c3c');
        }
        updateUI();
    }

    function handleMiss() {
        // Subtle penalty for missing items
        merit = Math.max(0, merit - 2);
        updateUI();
    }

    function updateUI() {
        scoreEl.innerText = score;
        meritEl.innerText = merit;
    }

    function createParticles(target, color) {
        for (let i = 0; i < 8; i++) {
            const p = document.createElement('div');
            p.className = 'absolute w-2 h-2 rounded-full pointer-events-none';
            p.style.backgroundColor = color;
            p.style.left = '50%';
            p.style.top = '50%';
            target.appendChild(p);

            gsap.to(p, {
                x: (Math.random() - 0.5) * 200,
                y: (Math.random() - 0.5) * 200,
                opacity: 0,
                scale: 0,
                duration: 0.8,
                ease: "power2.out",
                onComplete: () => p.remove()
            });
        }
    }
});
