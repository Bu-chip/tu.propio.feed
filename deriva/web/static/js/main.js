/**
 * DERIVA - Main JavaScript
 * Common functions and utilities for the web interface
 */

// Toast Notifications
function showToast(message, type = 'info', duration = 3000) {
    const container = document.getElementById('toast-container');

    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    toast.textContent = message;

    container.appendChild(toast);

    // Auto-remove after duration
    setTimeout(() => {
        toast.style.opacity = '0';
        toast.style.transform = 'translateX(400px)';
        setTimeout(() => toast.remove(), 300);
    }, duration);
}

// API Helper Functions
async function apiGet(endpoint) {
    try {
        const response = await fetch(endpoint);
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        return await response.json();
    } catch (error) {
        console.error(`API GET error (${endpoint}):`, error);
        showToast('API request failed', 'error');
        throw error;
    }
}

async function apiPost(endpoint, data = {}) {
    try {
        const response = await fetch(endpoint, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(data),
        });

        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }

        return await response.json();
    } catch (error) {
        console.error(`API POST error (${endpoint}):`, error);
        showToast('API request failed', 'error');
        throw error;
    }
}

async function apiDelete(endpoint) {
    try {
        const response = await fetch(endpoint, {
            method: 'DELETE',
        });

        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }

        return await response.json();
    } catch (error) {
        console.error(`API DELETE error (${endpoint}):`, error);
        showToast('API request failed', 'error');
        throw error;
    }
}

// Format helpers
function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleString();
}

function formatRelativeTime(dateString) {
    const date = new Date(dateString);
    const now = new Date();
    const diffMs = now - date;

    const diffSec = Math.floor(diffMs / 1000);
    const diffMin = Math.floor(diffSec / 60);
    const diffHour = Math.floor(diffMin / 60);
    const diffDay = Math.floor(diffHour / 24);

    if (diffSec < 60) return `${diffSec}s ago`;
    if (diffMin < 60) return `${diffMin}m ago`;
    if (diffHour < 24) return `${diffHour}h ago`;
    if (diffDay < 7) return `${diffDay}d ago`;

    return date.toLocaleDateString();
}

// Keyboard shortcuts
document.addEventListener('keydown', (e) => {
    // Cmd/Ctrl + K: Focus search
    if ((e.metaKey || e.ctrlKey) && e.key === 'k') {
        e.preventDefault();
        const searchInput = document.getElementById('search-filter');
        if (searchInput) {
            searchInput.focus();
        }
    }

    // Cmd/Ctrl + S: Save (on config page)
    if ((e.metaKey || e.ctrlKey) && e.key === 's') {
        e.preventDefault();
        if (typeof saveConfig === 'function') {
            saveConfig();
        }
    }

    // Escape: Clear search/close modals
    if (e.key === 'Escape') {
        const searchInput = document.getElementById('search-filter');
        if (searchInput && searchInput.value) {
            searchInput.value = '';
            if (typeof filterLogs === 'function') {
                filterLogs();
            }
        }
    }
});

// Smooth scroll to top
function scrollToTop() {
    window.scrollTo({
        top: 0,
        behavior: 'smooth'
    });
}

// Copy to clipboard
function copyToClipboard(text) {
    navigator.clipboard.writeText(text).then(() => {
        showToast('Copied to clipboard', 'success');
    }).catch(err => {
        console.error('Failed to copy:', err);
        showToast('Failed to copy', 'error');
    });
}

// Debug mode
if (localStorage.getItem('deriva_debug') === 'true') {
    console.log('🌊 Deriva Debug Mode Enabled');
    window.derivaDebug = true;
}

// Export for use in other scripts
window.showToast = showToast;
window.apiGet = apiGet;
window.apiPost = apiPost;
window.apiDelete = apiDelete;
window.formatDate = formatDate;
window.formatRelativeTime = formatRelativeTime;
window.copyToClipboard = copyToClipboard;
