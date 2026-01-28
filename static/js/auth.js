// Authentication functions

function checkAuth() {
    const token = localStorage.getItem('token');
    const user = localStorage.getItem('user');

    const loginLink = document.getElementById('login-link');
    const registerLink = document.getElementById('register-link');
    const logoutBtn = document.getElementById('logout-btn');
    const userGreeting = document.getElementById('user-greeting');
    const adminLink = document.getElementById('admin-link');
    const usernameSpan = document.getElementById('nav-username');

    if (token && user) {
        const userData = JSON.parse(user);

        // Hide login/register, show logout
        if (loginLink) loginLink.style.display = 'none';
        if (registerLink) registerLink.style.display = 'none';
        if (logoutBtn) logoutBtn.style.display = 'inline';
        if (userGreeting) userGreeting.style.display = 'inline';
        if (usernameSpan) usernameSpan.textContent = userData.username;

        // Show admin link if user is admin
        if (userData.is_admin && adminLink) {
            adminLink.style.display = 'inline';
        }
    } else {
        // Show login/register, hide logout
        if (loginLink) loginLink.style.display = 'inline';
        if (registerLink) registerLink.style.display = 'inline';
        if (logoutBtn) logoutBtn.style.display = 'none';
        if (userGreeting) userGreeting.style.display = 'none';
        if (adminLink) adminLink.style.display = 'none';
    }
}

function logout() {
    localStorage.removeItem('token');
    localStorage.removeItem('refresh_token');
    localStorage.removeItem('user');
    window.location.href = '/';
}

// Check authentication status on page load
document.addEventListener('DOMContentLoaded', function() {
    checkAuth();

    const logoutBtn = document.getElementById('logout-btn');
    if (logoutBtn) {
        logoutBtn.addEventListener('click', logout);
    }
});

// Function to make authenticated API requests
async function authenticatedFetch(url, options = {}) {
    const token = localStorage.getItem('token');

    if (!options.headers) {
        options.headers = {};
    }

    if (token) {
        options.headers['Authorization'] = `Bearer ${token}`;
    }

    const response = await fetch(url, options);

    // If unauthorized, try to refresh token
    if (response.status === 401) {
        const refreshed = await refreshToken();
        if (refreshed) {
            // Retry the request with new token
            options.headers['Authorization'] = `Bearer ${localStorage.getItem('token')}`;
            return await fetch(url, options);
        } else {
            // Refresh failed, redirect to login
            localStorage.removeItem('token');
            localStorage.removeItem('refresh_token');
            localStorage.removeItem('user');
            window.location.href = '/login';
        }
    }

    return response;
}

async function refreshToken() {
    const refreshToken = localStorage.getItem('refresh_token');
    if (!refreshToken) return false;

    try {
        const response = await fetch('/api/auth/refresh', {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${refreshToken}`
            }
        });

        if (response.ok) {
            const data = await response.json();
            localStorage.setItem('token', data.access_token);
            return true;
        }
    } catch (error) {
        console.error('Token refresh error:', error);
    }

    return false;
}