// --- JavaScript Logic ---
ADMIN_USERNAME = 'NewUsername';
ADMIN_PASSWORD = 'NewPassword123';

// config.js
const ADMIN_USERNAME = 'VTU_admin';
const ADMIN_PASSWORD = 'VTUklbg@123';

// --- Interactive JS Functionality ---
document.addEventListener('DOMContentLoaded', () => {
    const btnMark = document.getElementById('btnMark');
    const btnAdmin = document.getElementById('btnAdmin');

    // Add smooth transition logic for navigation
    const navigate = (url) => {
        // Add a small delay for click animation to finish
        document.querySelector('.container').style.opacity = '0';
        document.querySelector('.container').style.transform = 'scale(0.9) translateY(-20px)';
        document.querySelector('.container').style.transition = 'all 0.5s ease';

        setTimeout(() => {
            window.location.href = url;
        }, 400);
    };

    btnMark.addEventListener('click', () => {
        // For demonstration in preview, we show an alert if the file doesn't exist
        // otherwise it redirects
        navigate('/attendance.html');
    });

    btnAdmin.addEventListener('click', () => {
        navigate('/admin_login.html');
    });

    // Log entry
    console.log("VTU Attendance Portal Loaded...");
});
// --- 3D Background Logic ---
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(75, window.innerWidth / window.innerHeight, 0.1, 1000);
const renderer = new THREE.WebGLRenderer({
    canvas: document.querySelector('#bg-canvas'),
    alpha: true, // Allows CSS background to show through if needed
    antialias: true
});

renderer.setPixelRatio(window.devicePixelRatio);
renderer.setSize(window.innerWidth, window.innerHeight);
camera.position.setZ(5);

// Lighting
const ambientLight = new THREE.AmbientLight(0xffffff, 2);
scene.add(ambientLight);

const pointLight = new THREE.PointLight(0xffffff, 5);
pointLight.position.set(5, 5, 5);
scene.add(pointLight);

// Load GLB Model
// --- Interactive JS Functionality ---
document.addEventListener('DOMContentLoaded', () => {
    const btnMark = document.getElementById('btnMark');
    const btnAdmin = document.getElementById('btnAdmin');
    const loadingOverlay = document.getElementById('loadingOverlay');
    const container = document.querySelector('.container');

    // Enhanced navigation with loading animation
    const navigate = (url) => {
        // Show loading overlay
        loadingOverlay.classList.add('active');

        // Animate container out
        container.style.opacity = '0';
        container.style.transform = 'scale(0.9) translateY(-30px)';

        setTimeout(() => {
            window.location.href = url;
        }, 600);
    };

    // Button click handlers
    btnMark.addEventListener('click', (e) => {
        createRipple(e, btnMark);
        setTimeout(() => {
            navigate('/attendance.html');
        }, 300);
    });

    btnAdmin.addEventListener('click', (e) => {
        createRipple(e, btnAdmin);
        setTimeout(() => {
            navigate('/admin_login.html');
        }, 300);
    });

    // Ripple effect function
    function createRipple(event, button) {
        const ripple = document.createElement('span');
        const rect = button.getBoundingClientRect();
        const size = Math.max(rect.width, rect.height);
        const x = event.clientX - rect.left - size / 2;
        const y = event.clientY - rect.top - size / 2;

        ripple.style.width = ripple.style.height = size + 'px';
        ripple.style.left = x + 'px';
        ripple.style.top = y + 'px';
        ripple.classList.add('ripple-effect');

        button.appendChild(ripple);

        setTimeout(() => {
            ripple.remove();
        }, 600);
    }

    // Add dynamic ripple styles
    const style = document.createElement('style');
    style.textContent = `
        .ripple-effect {
            position: absolute;
            border-radius: 50%;
            background: rgba(255, 255, 255, 0.6);
            transform: scale(0);
            animation: ripple-animation 0.6s ease-out;
            pointer-events: none;
        }
        @keyframes ripple-animation {
            to {
                transform: scale(4);
                opacity: 0;
            }
        }
    `;
    document.head.appendChild(style);

    // Parallax mouse movement effect
    container.addEventListener('mousemove', (e) => {
        const rect = container.getBoundingClientRect();
        const x = e.clientX - rect.left - rect.width / 2;
        const y = e.clientY - rect.top - rect.height / 2;

        const moveX = (x / rect.width) * 10;
        const moveY = (y / rect.height) * 10;

        container.style.transform = `perspective(1000px) rotateY(${moveX}deg) rotateX(${-moveY}deg)`;
    });

    container.addEventListener('mouseleave', () => {
        container.style.transform = 'perspective(1000px) rotateY(0deg) rotateX(0deg)';
    });

    // Log entry
    console.log("🎓 VTU Attendance Portal Loaded Successfully!");
    console.log("✨ Enhanced with animations and interactions");
});

// --- 3D Background Logic ---
try {
    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(
        75,
        window.innerWidth / window.innerHeight,
        0.1,
        1000
    );
    const renderer = new THREE.WebGLRenderer({
        canvas: document.querySelector('#bg-canvas'),
        alpha: true,
        antialias: true
    });

    renderer.setPixelRatio(window.devicePixelRatio);
    renderer.setSize(window.innerWidth, window.innerHeight);
    camera.position.setZ(30);

    // Enhanced Lighting
    const ambientLight = new THREE.AmbientLight(0xffffff, 0.5);
    scene.add(ambientLight);

    const pointLight = new THREE.PointLight(0xff6f91, 2);
    pointLight.position.set(10, 10, 10);
    scene.add(pointLight);

    const pointLight2 = new THREE.PointLight(0x8a2be2, 1.5);
    pointLight2.position.set(-10, -10, 10);
    scene.add(pointLight2);

    // Create floating geometric shapes
    const shapes = [];
    const geometries = [
        new THREE.TorusGeometry(3, 0.8, 16, 100),
        new THREE.OctahedronGeometry(2.5),
        new THREE.IcosahedronGeometry(2),
        new THREE.TetrahedronGeometry(2.5)
    ];

    const materials = [
        new THREE.MeshStandardMaterial({ 
            color: 0xff6f91, 
            wireframe: true,
            emissive: 0xff6f91,
            emissiveIntensity: 0.2
        }),
        new THREE.MeshStandardMaterial({ 
            color: 0x8a2be2, 
            wireframe: true,
            emissive: 0x8a2be2,
            emissiveIntensity: 0.2
        }),
        new THREE.MeshStandardMaterial({ 
            color: 0xff9900, 
            wireframe: true,
            emissive: 0xff9900,
            emissiveIntensity: 0.2
        })
    ];

    // Add multiple shapes
    for (let i = 0; i < 4; i++) {
        const geometry = geometries[i % geometries.length];
        const material = materials[i % materials.length];
        const shape = new THREE.Mesh(geometry, material);

        const [x, y, z] = Array(3).fill().map(() => THREE.MathUtils.randFloatSpread(50));
        shape.position.set(x, y, z);
        
        shape.rotation.x = Math.random() * Math.PI;
        shape.rotation.y = Math.random() * Math.PI;
        
        scene.add(shape);
        shapes.push({
            mesh: shape,
            rotationSpeed: {
                x: (Math.random() - 0.5) * 0.02,
                y: (Math.random() - 0.5) * 0.02,
                z: (Math.random() - 0.5) * 0.01
            },
            floatSpeed: Math.random() * 0.02 + 0.01,
            floatOffset: Math.random() * Math.PI * 2
        });
    }

    // Add stars/particles
    const starGeometry = new THREE.BufferGeometry();
    const starVertices = [];

    for (let i = 0; i < 200; i++) {
        const x = (Math.random() - 0.5) * 100;
        const y = (Math.random() - 0.5) * 100;
        const z = (Math.random() - 0.5) * 100;
        starVertices.push(x, y, z);
    }

    starGeometry.setAttribute(
        'position',
        new THREE.Float32BufferAttribute(starVertices, 3)
    );

    const starMaterial = new THREE.PointsMaterial({
        color: 0xffffff,
        size: 0.5,
        transparent: true,
        opacity: 0.8
    });

    const stars = new THREE.Points(starGeometry, starMaterial);
    scene.add(stars);

    // Mouse interaction
    let mouseX = 0;
    let mouseY = 0;

    document.addEventListener('mousemove', (event) => {
        mouseX = (event.clientX / window.innerWidth) * 2 - 1;
        mouseY = -(event.clientY / window.innerHeight) * 2 + 1;
    });

    // Animation Loop
    let time = 0;
    function animate() {
        requestAnimationFrame(animate);
        time += 0.01;

        // Animate shapes
        shapes.forEach((shape) => {
            shape.mesh.rotation.x += shape.rotationSpeed.x;
            shape.mesh.rotation.y += shape.rotationSpeed.y;
            shape.mesh.rotation.z += shape.rotationSpeed.z;
            
            // Floating animation
            shape.mesh.position.y += Math.sin(time + shape.floatOffset) * shape.floatSpeed;
        });

        // Rotate stars slowly
        stars.rotation.y += 0.0005;

        // Camera follows mouse slightly
        camera.position.x += (mouseX * 5 - camera.position.x) * 0.05;
        camera.position.y += (mouseY * 5 - camera.position.y) * 0.05;
        camera.lookAt(scene.position);

        // Animate lights
        pointLight.position.x = Math.sin(time) * 15;
        pointLight.position.z = Math.cos(time) * 15;
        
        pointLight2.position.x = Math.cos(time * 0.7) * 15;
        pointLight2.position.z = Math.sin(time * 0.7) * 15;

        renderer.render(scene, camera);
    }

    // Responsive resizing
    window.addEventListener('resize', () => {
        camera.aspect = window.innerWidth / window.innerHeight;
        camera.updateProjectionMatrix();
        renderer.setSize(window.innerWidth, window.innerHeight);
    });

    // Start animation
    animate();

} catch (error) {
    console.warn('3D background could not be initialized:', error);
    // Gracefully degrade if Three.js fails
}renderer.setSize(window.innerWidth, window.innerHeight);

renderer.setSize(window.innerWidth, window.innerHeight);

animate();

// --- Keep your existing button navigation logic below ---
document.addEventListener('DOMContentLoaded', () => {
    // ... (rest of your existing code)
});
