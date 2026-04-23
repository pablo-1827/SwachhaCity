import * as THREE from 'three';

/**
 * ThreeCore: Global 3D Environment for SwachhaCity
 * Scene, Fog, Floating Waste Drift, and Mouse Control
 */

// Initialize Exported Variables at Global Scope
let scene, camera, renderer, fog, pointLight;
let particles = [];
let mouse = { x: 0, y: 0 };
let targetRotation = { x: 0, y: 0 };

// Initialize Scene
function init3DEngine() {
    const canvas = document.getElementById('threeViewport');
    if (!canvas) {
        console.log("3D Viewport not found. Three.js engine deactivated.");
        return;
    }

    // Create Scene Components
    scene = new THREE.Scene();
    camera = new THREE.PerspectiveCamera(75, window.innerWidth / window.innerHeight, 0.1, 1000);
    renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });

    renderer.setSize(window.innerWidth, window.innerHeight);
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));

    // Fog: Volumetric Ethereal Swirl
    fog = new THREE.FogExp2(0xA7D7C5, 0.01);
    scene.fog = fog;

    // Deep Gradient Background Simulation
    scene.background = new THREE.Color(0xF4F8F6);

    // Light Setup
    const ambientLight = new THREE.AmbientLight(0xffffff, 0.5);
    scene.add(ambientLight);
    
    pointLight = new THREE.PointLight(0x34D399, 1);
    pointLight.position.set(5, 5, 5);
    scene.add(pointLight);

    // Initialize Theme
    const savedTheme = localStorage.getItem('sw-theme');
    if (savedTheme === 'dark') {
        update3DTheme(true);
    }

    // Floating Waste/Eco Elements Engine
    createFloatingElements();

    camera.position.z = 10;
    
    animate();
}

// Procedural Floating Elements (Low-poly bottles, leaves, phones)
function createFloatingElements() {
    const geometries = [
        new THREE.IcosahedronGeometry(0.2, 0), // Bottle placeholder
        new THREE.OctahedronGeometry(0.15, 0), // Leaf placeholder
        new THREE.BoxGeometry(0.2, 0.35, 0.05) // Phone placeholder
    ];

    const material = new THREE.MeshPhongMaterial({
        color: 0x1B7F5E,
        transparent: true,
        opacity: 0.3,
        shininess: 100
    });

    for (let i = 0; i < 50; i++) {
        const geo = geometries[Math.floor(Math.random() * geometries.length)];
        const mesh = new THREE.Mesh(geo, material);
        
        mesh.position.set(
            (Math.random() - 0.5) * 30,
            (Math.random() - 0.5) * 30,
            (Math.random() - 0.5) * 30
        );
        
        mesh.rotation.set(Math.random(), Math.random(), Math.random());
        mesh.userData.drift = Math.random() * 0.01;
        
        particles.push(mesh);
        scene.add(mesh);
    }
}

// Window Listeners
window.addEventListener('resize', () => {
    if (!renderer || !camera) return;
    renderer.setSize(window.innerWidth, window.innerHeight);
    camera.aspect = window.innerWidth / window.innerHeight;
    camera.updateProjectionMatrix();
});

window.addEventListener('mousemove', (e) => {
    mouse.x = (e.clientX / window.innerWidth) * 2 - 1;
    mouse.y = -(e.clientY / window.innerHeight) * 2 + 1;
});

// Animation Loop
function animate() {
    requestAnimationFrame(animate);

    if (!scene || !camera || !renderer) return;

    // Mouse Interaction: Tilt 3D Scene
    targetRotation.x += (mouse.y * 0.1 - targetRotation.x) * 0.05;
    targetRotation.y += (mouse.x * 0.1 - targetRotation.y) * 0.05;
    
    scene.rotation.x = targetRotation.x;
    scene.rotation.y = targetRotation.y;

    // Drifting Waste Elements
    particles.forEach(p => {
        p.rotation.x += p.userData.drift;
        p.rotation.y += p.userData.drift;
        p.position.y += Math.sin(Date.now() * 0.001 * p.userData.drift) * 0.01;
    });

    renderer.render(scene, camera);
}

// Dynamic Theme Switching for 3D Engine
function update3DTheme(isDark) {
    if (!scene) return;
    
    const colors = isDark ? {
        background: 0x0F172A,
        fog: 0x020617,
        light: 0x34D399,
        particles: 0x34D399
    } : {
        background: 0xF4F8F6,
        fog: 0xA7D7C5,
        light: 0x34D399,
        particles: 0x1B7F5E
    };

    scene.background.setHex(colors.background);
    if (scene.fog) scene.fog.color.setHex(colors.fog);
    if (pointLight) pointLight.color.setHex(colors.light);
    
    particles.forEach(p => {
        p.material.color.setHex(colors.particles);
        p.material.opacity = isDark ? 0.2 : 0.3;
    });
}

// Execute Initialization
init3DEngine();

// Expose to window for global access from settings
window.update3DTheme = update3DTheme;

export { scene, camera, update3DTheme };
