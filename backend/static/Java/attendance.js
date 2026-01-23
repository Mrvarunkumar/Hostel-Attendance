// Camera setup
const videoElement = document.getElementById('videoElement');
const verifyBtn = document.getElementById('verifyBtn');
const submitBtn = document.getElementById('submitBtn');
const statusMsg = document.getElementById('status-msg');
const scanFrame = document.getElementById('scanFrame');
const successOverlay = document.getElementById('successOverlay');
const successModal = document.getElementById('successModal');
const modalMessage = document.getElementById('modalMessage');
const modalClose = document.getElementById('modalClose');
const studentUSNInput = document.getElementById('student_USN');
const verifyStep = document.getElementById('verifyStep');
const submitStep = document.getElementById('submitStep');

let stream = null;
let isVerified = false;
let verifiedStudent = null;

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
        videoElement.srcObject = stream;
        
        // Hide placeholder, show video
        document.getElementById('cameraPlaceholder').style.display = 'none';
        videoElement.style.display = 'block';
        
        updateStatus('✅ Camera ready for verification', 'success');
        
    } catch (err) {
        console.error("Camera error:", err);
        updateStatus('❌ Camera access denied. Please allow camera permissions.', 'error');
    }
}

// Update status message
function updateStatus(text, type = 'info') {
    const statusIcon = statusMsg.querySelector('.status-icon');
    const statusText = statusMsg.querySelector('.status-text');
    
    statusText.textContent = text;
    
    if (type === 'success') {
        statusIcon.textContent = '✅';
        statusMsg.style.backgroundColor = '#D1FAE5';
        statusMsg.style.color = '#065F46';
    } else if (type === 'error') {
        statusIcon.textContent = '❌';
        statusMsg.style.backgroundColor = '#FEE2E2';
        statusMsg.style.color = '#991B1B';
    } else {
        statusIcon.textContent = '⏳';
        statusMsg.style.backgroundColor = '#FEF3C7';
        statusMsg.style.color = '#92400E';
    }
}

// Capture face image
function captureFaceImage() {
    const canvas = document.createElement('canvas');
    canvas.width = videoElement.videoWidth;
    canvas.height = videoElement.videoHeight;
    const ctx = canvas.getContext('2d');
    ctx.drawImage(videoElement, 0, 0, canvas.width, canvas.height);
    return canvas.toDataURL('image/jpeg', 0.8);
}

// Verify face
verifyBtn.addEventListener('click', async () => {
    verifyBtn.disabled = true;
    verifyBtn.querySelector('.btn-text').textContent = 'Scanning Face...';
    
    // Show scanning animation
    scanFrame.classList.add('scanning');
    
    try {
        const faceImage = captureFaceImage();
        
        const response = await fetch('http://localhost:5000/api/verify_face', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ face_image: faceImage })
        });

        const result = await response.json();

        if (result.success) {
            if (result.verified) {
                // Face verified successfully
                isVerified = true;
                verifiedStudent = result.student;
                
                // Update USN field
                studentUSNInput.value = result.student.usn;
                studentUSNInput.disabled = true;
                
                // Show success animation
                scanFrame.classList.remove('scanning');
                successOverlay.style.display = 'flex';
                
                // Update progress
                verifyStep.classList.add('completed');
                submitStep.classList.add('active');
                
                // Enable submit button
                submitBtn.disabled = false;
                
                updateStatus(`✅ Verified: ${result.student.name} (${result.student.usn}) - Confidence: ${result.confidence}%`, 'success');
                
            } else {
                updateStatus(`❌ Face not recognized. Confidence: ${result.confidence}%`, 'error');
            }
        } else {
            updateStatus(`❌ Error: ${result.error}`, 'error');
        }
    } catch (error) {
        updateStatus('⚠️ Network error: ' + error.message, 'error');
    } finally {
        verifyBtn.disabled = false;
        verifyBtn.querySelector('.btn-text').textContent = 'Scan Face to Verify';
        scanFrame.classList.remove('scanning');
        
        // If not verified, re-enable USN field
        if (!isVerified) {
            studentUSNInput.disabled = false;
        }
    }
});

// Form submission
document.getElementById('attendanceForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const usn = studentUSNInput.value.trim();
    const faceImage = captureFaceImage();
    
    if (!usn && !isVerified) {
        alert("Please either verify your face or enter USN manually.");
        return;
    }
    
    // Show loading state
    submitBtn.disabled = true;
    submitBtn.querySelector('.btn-text').textContent = 'Submitting...';
    
    try {
        const requestData = { face_image: faceImage };
        
        // If USN is entered, include it
        if (usn && !isVerified) {
            requestData.student_USN = usn;
        }
        
        const response = await fetch('http://localhost:5000/api/submit_attendance', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(requestData)
        });

        const result = await response.json();

        if (result.success) {
            modalMessage.textContent = `✅ Attendance marked successfully!\nStudent: ${result.attendance.name}\nUSN: ${result.attendance.usn}\nTime: ${result.attendance.time}\nConfidence: ${result.attendance.confidence}`;
            successModal.classList.add('active');
            
            // Reset form
            setTimeout(() => {
                resetForm();
            }, 3000);
            
        } else {
            alert(`❌ Error: ${result.error}`);
        }
    } catch (error) {
        alert('⚠️ Network error: ' + error.message);
    } finally {
        submitBtn.disabled = false;
        submitBtn.querySelector('.btn-text').textContent = 'Mark Attendance';
    }
});

// Reset form
function resetForm() {
    isVerified = false;
    verifiedStudent = null;
    studentUSNInput.value = '';
    studentUSNInput.disabled = false;
    successOverlay.style.display = 'none';
    verifyStep.classList.remove('completed');
    submitStep.classList.remove('active');
    submitStep.classList.remove('completed');
    submitBtn.disabled = true;
    updateStatus('Ready for verification', 'info');
}

// Close modal
modalClose.addEventListener('click', () => {
    successModal.classList.remove('active');
    resetForm();
});

// Initialize camera on page load
window.addEventListener('DOMContentLoaded', initCamera);