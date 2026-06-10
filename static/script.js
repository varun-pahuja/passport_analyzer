// Tab switching
document.querySelectorAll('.tab-btn').forEach(btn => {
    btn.addEventListener('click', () => {
        const tabName = btn.dataset.tab;
        
        // Update active button
        document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        
        // Update active tab
        document.querySelectorAll('.tab-content').forEach(tab => tab.classList.remove('active'));
        document.getElementById(tabName).classList.add('active');
    });
});

// Password visibility toggles
function setupPasswordToggle(inputId, buttonId) {
    const input = document.getElementById(inputId);
    const button = document.getElementById(buttonId);
    
    if (input && button) {
        button.addEventListener('click', (e) => {
            e.preventDefault();
            const isPassword = input.type === 'password';
            input.type = isPassword ? 'text' : 'password';
            button.textContent = isPassword ? '🙈' : '👁️';
        });
    }
}

setupPasswordToggle('password', 'togglePassword');
setupPasswordToggle('regPassword', 'toggleRegPassword');
setupPasswordToggle('cpOldPassword', 'toggleCpOldPassword');
setupPasswordToggle('cpNewPassword', 'toggleCpNewPassword');

// Toast notification
function showToast(message, type = 'info') {
    const toast = document.getElementById('toast');
    toast.textContent = message;
    toast.className = `toast show ${type}`;
    setTimeout(() => {
        toast.classList.remove('show');
    }, 3000);
}

// Analyzer Form
const analyzerForm = document.getElementById('analyzerForm');
analyzerForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const password = document.getElementById('password').value;
    const username = document.getElementById('username').value;
    
    try {
        const response = await fetch('/api/analyze', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ password, username })
        });
        
        const data = await response.json();
        displayAnalysisResult(data);
        
    } catch (error) {
        showToast('Error analyzing password', 'error');
        console.error(error);
    }
});

function displayAnalysisResult(data) {
    const checks = data.checks;
    const score = data.score;
    const strength = data.strength;
    const feedback = data.feedback;
    
    // Update strength meter
    const strengthContainer = document.getElementById('strengthContainer');
    const strengthBar = document.getElementById('strengthBar');
    const strengthLevel = document.getElementById('strengthLevel');
    const strengthScore = document.getElementById('strengthScore');
    
    strengthContainer.style.display = 'block';
    strengthBar.style.width = score + '%';
    strengthScore.textContent = score;
    
    // Set color based on strength
    const strengthClass = strength.toLowerCase().replace(' ', '-');
    strengthLevel.textContent = strength;
    strengthLevel.className = `strength-level ${strengthClass}`;
    
    // Color bar based on score
    if (score < 20) strengthBar.style.backgroundColor = '#ff4757';
    else if (score < 40) strengthBar.style.backgroundColor = '#ffa502';
    else if (score < 60) strengthBar.style.backgroundColor = '#ffd93d';
    else if (score < 80) strengthBar.style.backgroundColor = '#6bcf7f';
    else strengthBar.style.backgroundColor = '#2ed573';
    
    // Update checklist
    const checklistDiv = document.getElementById('checklist');
    checklistDiv.style.display = 'block';
    
    const checkMapping = {
        'length_ok': 'length',
        'has_uppercase': 'uppercase',
        'has_lowercase': 'lowercase',
        'has_digit': 'digit',
        'has_special': 'special',
        'not_common': 'common',
        'not_sequential': 'sequential',
        'not_repeated': 'repeated',
        'not_reused': 'reused'
    };
    
    Object.entries(checkMapping).forEach(([checkKey, displayKey]) => {
        const checkElement = document.getElementById(`check-${displayKey}`);
        if (checks[checkKey]) {
            checkElement.textContent = '✓';
            checkElement.classList.add('passed');
        } else {
            checkElement.textContent = '✗';
            checkElement.classList.remove('passed');
        }
    });
    
    // Update feedback
    const feedbackDiv = document.getElementById('feedback');
    const feedbackList = document.getElementById('feedbackList');
    
    feedbackDiv.style.display = 'block';
    feedbackList.innerHTML = feedback.map(f => `<li>${f}</li>`).join('');
}

// Suggest Password Button
document.getElementById('suggestBtn').addEventListener('click', async () => {
    try {
        const response = await fetch('/api/suggest', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ length: 16 })
        });
        
        const data = await response.json();
        document.getElementById('suggestedPassword').value = data.password;
        document.getElementById('suggestion').style.display = 'block';
        
        // Analyze the suggestion
        const response2 = await fetch('/api/analyze', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ password: data.password })
        });
        
        const analysisData = await response2.json();
        displayAnalysisResult(analysisData);
        
    } catch (error) {
        showToast('Error generating password', 'error');
        console.error(error);
    }
});

// Copy Suggestion
document.getElementById('copySuggestion').addEventListener('click', () => {
    const input = document.getElementById('suggestedPassword');
    input.select();
    document.execCommand('copy');
    showToast('Password copied to clipboard!', 'success');
});

// Register Form
const registerForm = document.getElementById('registerForm');
registerForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const username = document.getElementById('regUsername').value;
    const email = document.getElementById('regEmail').value;
    const password = document.getElementById('regPassword').value;
    
    try {
        const response = await fetch('/api/register', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ username, email, password })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            showToast('Registration successful!', 'success');
            registerForm.reset();
        } else {
            if (data.feedback) {
                const regFeedback = document.getElementById('regFeedback');
                const regFeedbackList = document.getElementById('regFeedbackList');
                regFeedback.style.display = 'block';
                regFeedbackList.innerHTML = data.feedback.map(f => `<li>${f}</li>`).join('');
            }
            showToast(data.error || 'Registration failed', 'error');
        }
        
    } catch (error) {
        showToast('Error during registration', 'error');
        console.error(error);
    }
});

// Change Password Form
const changePasswordForm = document.getElementById('changePasswordForm');
changePasswordForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const username = document.getElementById('cpUsername').value;
    const old_password = document.getElementById('cpOldPassword').value;
    const new_password = document.getElementById('cpNewPassword').value;
    
    try {
        const response = await fetch('/api/change-password', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ username, old_password, new_password })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            showToast('Password changed successfully!', 'success');
            changePasswordForm.reset();
        } else {
            if (data.feedback) {
                const cpFeedback = document.getElementById('cpFeedback');
                const cpFeedbackList = document.getElementById('cpFeedbackList');
                cpFeedback.style.display = 'block';
                cpFeedbackList.innerHTML = data.feedback.map(f => `<li>${f}</li>`).join('');
            }
            showToast(data.error || 'Password change failed', 'error');
        }
        
    } catch (error) {
        showToast('Error changing password', 'error');
        console.error(error);
    }
});

// Real-time password analysis as user types
document.getElementById('password').addEventListener('input', () => {
    const password = document.getElementById('password').value;
    if (password) {
        // Optional: trigger analysis automatically
        // For now, user must click the button
    }
});
