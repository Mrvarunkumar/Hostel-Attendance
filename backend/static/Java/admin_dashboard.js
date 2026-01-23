// Admin dashboard enhancements for face management
document.addEventListener('DOMContentLoaded', function() {
    // Load face data status
    loadFaceDataStatus();
});

async function loadFaceDataStatus() {
    try {
        const response = await fetch('http://localhost:5000/api/students/with_faces');
        const result = await response.json();
        
        if (result.success) {
            // Update stats card if exists
            const statsCard = document.querySelector('.stats');
            if (statsCard) {
                // Add face data stat card
                const faceStatsCard = document.createElement('div');
                faceStatsCard.className = 'stat-card';
                faceStatsCard.innerHTML = `
                    <h3>Students with Face Data</h3>
                    <div class="number">${result.students_with_faces}/${result.count}</div>
                `;
                statsCard.appendChild(faceStatsCard);
            }
        }
    } catch (error) {
        console.error('Error loading face data status:', error);
    }
}

// Function to enroll face for existing student
async function enrollFaceForStudent(usn) {
    const faceImage = await captureFaceImage(); // You'll need to implement this
    if (!faceImage) {
        alert('Failed to capture face image');
        return;
    }
    
    try {
        const response = await fetch('http://localhost:5000/api/face/enroll', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ usn: usn, face_image: faceImage })
        });
        
        const result = await response.json();
        
        if (result.success) {
            alert(`✅ Face data enrolled for ${result.student.name}`);
        } else {
            alert(`❌ Error: ${result.error}`);
        }
    } catch (error) {
        alert('⚠️ Network error: ' + error.message);
    }
}