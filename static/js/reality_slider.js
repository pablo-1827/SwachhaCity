/**
 * Reality Slider Logic
 * Draggable vertical divider for before/after views
 */

document.addEventListener('DOMContentLoaded', () => {
    const slider = document.getElementById('realitySlider');
    const realityView = document.getElementById('realityView');
    const handle = document.getElementById('sliderHandle');

    if (!slider || !realityView || !handle) return;

    let isResizing = false;

    // Handle Start Resize (Mouse/Touch)
    const onStart = (e) => {
        isResizing = true;
    };

    const onEnd = () => {
        isResizing = false;
    };

    const onMove = (e) => {
        if (!isResizing) return;

        // Get relative mouse position within the slider
        const rect = slider.getBoundingClientRect();
        let x = (e.clientX || e.touches[0].clientX) - rect.left;

        // Constraint within slider bounds
        if (x < 0) x = 0;
        if (x > rect.width) x = rect.width;

        // Update width and handle position
        const percent = (x / rect.width) * 100;
        realityView.style.width = `${percent}%`;
        handle.style.left = `${percent}%`;
    };

    // Event Listeners
    handle.addEventListener('mousedown', onStart);
    handle.addEventListener('touchstart', onStart, { passive: true });
    
    window.addEventListener('mouseup', onEnd);
    window.addEventListener('touchend', onEnd);
    
    window.addEventListener('mousemove', onMove);
    window.addEventListener('touchmove', onMove, { passive: true });

    // Initial State Check
    realityView.style.width = '50%';
    handle.style.left = '50%';
});
