import * as THREE from 'three';

/**
 * ThreeCore: Global 3D Environment for SwachhaCity
 * Scene, Fog, Floating Waste Drift, and Mouse Control
 */

// Initialize Exported Variables at Global Scope
let scene, camera, renderer;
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
    scene.fog = new THREE.FogExp2(0x8EB69B, 0.015);

    // Deep Gradient Background Simulation
    scene.background = new THREE.Color(0x051F20);

    // Light Setup
    const ambientLight = new THREE.AmbientLight(0xffffff, 0.5);
    scene.add(ambientLight);
    
    const pointLight = new THREE.PointLight(0xDAF1DE, 1);
    pointLight.position.set(5, 5, 5);
    scene.add(pointLight);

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
        color: 0xDAF1DE,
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

// Execute Initialization
init3DEngine();

export { scene, camera };
