// Camera setup
const video = document.getElementById('webcam');
const cameraStatus = document.getElementById('cameraStatus');
const form = document.getElementById('registrationForm');
const submitBtn = document.getElementById('submitBtn');
let stream = null;

// Initialize camera
async function initCamera() {
    try {
        stream = await navigator.mediaDevices.getUserMedia({ 
            video: { 
                width: 640, 
                height: 480,
                facingMode: 'user'
            } 
        });
        video.srcObject = stream;
        cameraStatus.textContent = "CAMERA ONLINE";
        cameraStatus.style.backgroundColor = "#10B981";
        
        // Auto-capture after 3 seconds
        setTimeout(() => {
            captureFaceForRegistration();
        }, 3000);
        
    } catch (err) {
        console.error("Camera error:", err);
        cameraStatus.textContent = "CAMERA ERROR";
        cameraStatus.style.backgroundColor = "#EF4444";
    }
}

// Capture face for registration
async function captureFaceForRegistration() {
    const canvas = document.createElement('canvas');
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    const ctx = canvas.getContext('2d');
    ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
    
    // Show scanning animation
    document.getElementById('scanOverlay').classList.add('scanning');
    
    // Convert to base64
    const faceImage = canvas.toDataURL('image/jpeg', 0.8);
    
    // Store in form as hidden input
    const faceInput = document.createElement('input');
    faceInput.type = 'hidden';
    faceInput.name = 'face_image';
    faceInput.value = faceImage;
    form.appendChild(faceInput);
    
    setTimeout(() => {
        document.getElementById('scanOverlay').classList.remove('scanning');
        alert("✅ Face captured successfully! You can now register.");
    }, 1000);
}

// Form submission
form.addEventListener('submit', async (e) => {
    e.preventDefault();

    // Disable button
    submitBtn.disabled = true;
    submitBtn.textContent = "Processing Registration...";

    try {
        // Get form data
        const formData = new FormData(form);
        const data = Object.fromEntries(formData);
        
        // Get face image
        const canvas = document.createElement('canvas');
        canvas.width = video.videoWidth;
        canvas.height = video.videoHeight;
        const ctx = canvas.getContext('2d');
        ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
        data.face_image = canvas.toDataURL('image/jpeg', 0.8);
        
        // Send to backend
        const response = await fetch('http://localhost:5000/api/register_with_face', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(data)
        });

        const result = await response.json();

        if (result.success) {
            alert(`✅ Student Registered Successfully!\nName: ${result.student.name}\nUSN: ${result.student.usn}\nFace encodings: ${result.student.face_encodings_count}`);
            form.reset();
            
            // Stop camera
            if (stream) {
                stream.getTracks().forEach(track => track.stop());
            }
            
            // Redirect after 2 seconds
            setTimeout(() => {
                window.location.href = 'admin_dashboard.html';
            }, 2000);
        } else {
            alert(`❌ Error: ${result.error}`);
        }
    } catch (error) {
        alert('⚠️ Network error: ' + error.message);
    } finally {
        submitBtn.disabled = false;
        submitBtn.textContent = "Register & Capture Face";
    }
});

// Initialize camera on page load
window.addEventListener('DOMContentLoaded', initCamera);