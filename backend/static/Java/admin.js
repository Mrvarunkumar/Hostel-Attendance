// Update the login form submission
document.getElementById('loginForm').addEventListener('submit', async function(e) {
    e.preventDefault();
    
    const username = document.getElementById('username').value;
    const password = document.getElementById('password').value;
    
    try {
        const response = await fetch('http://localhost:5000/api/admin/login', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ username, password })
        });
        
        const result = await response.json();
        
        if (result.success) {
            alert('✅ Login Successful! Redirecting to dashboard...');
            window.location.href = 'admin_dashboard.html';
        } else {
            alert(`❌ Login failed: ${result.error}`);
        }
    } catch (error) {
        alert('⚠️ Network error: ' + error.message);
    }
});