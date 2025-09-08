// Dashboard JavaScript functionality for FraudShield

class Dashboard {
    constructor() {
        this.refreshInterval = 30000; // 30 seconds
        this.charts = {};
        this.autoRefreshEnabled = true;
        this.init();
    }

    init() {
        this.setupEventListeners();
        this.setupGuardian();
        this.startAutoRefresh();
        console.log('Dashboard initialized');
    }

    setupEventListeners() {
        // Refresh button
        const refreshBtn = document.querySelector('[onclick="refreshDashboard()"]');
        if (refreshBtn) {
            refreshBtn.addEventListener('click', () => this.refreshDashboard());
        }

        // Alert action buttons
        document.addEventListener('click', (e) => {
            if (e.target.matches('[onclick*="viewAlert"]')) {
                const alertId = e.target.getAttribute('onclick').match(/\d+/)[0];
                this.viewAlert(alertId);
            }
            if (e.target.matches('[onclick*="resolveAlert"]')) {
                const alertId = e.target.getAttribute('onclick').match(/\d+/)[0];
                this.resolveAlert(alertId);
            }
        });
    }

    async refreshDashboard() {
        try {
            this.showLoading(true);

            // Fetch latest statistics
            const statsResponse = await fetch('/api/stats');
            const stats = await statsResponse.json();

            // Update statistics cards
            this.updateStats(stats);

            // Fetch latest alerts
            await this.loadAlerts();

            this.showLoading(false);
            this.showNotification('Dashboard updated successfully', 'success');

        } catch (error) {
            console.error('Error refreshing dashboard:', error);
            this.showNotification('Failed to refresh dashboard', 'error');
            this.showLoading(false);
        }
    }

    async loadAlerts() {
        try {
            const response = await fetch('/api/alerts');
            const alerts = await response.json();

            this.updateAlertsTable(alerts);

        } catch (error) {
            console.error('Error loading alerts:', error);
            this.showNotification('Failed to load alerts', 'error');
        }
    }

    updateStats(stats) {
        // Update statistics cards
        const totalAlertsEl = document.getElementById('total-alerts');
        const highRiskEl = document.getElementById('high-risk-count');
        const mediumRiskEl = document.getElementById('medium-risk-count');
        const lowRiskEl = document.getElementById('low-risk-count');

        if (totalAlertsEl) totalAlertsEl.textContent = stats.active_alerts;
        if (highRiskEl) highRiskEl.textContent = stats.high_risk_alerts;

        // Animate number changes
        this.animateNumber(totalAlertsEl, stats.active_alerts);
        this.animateNumber(highRiskEl, stats.high_risk_alerts);
    }

    updateAlertsTable(alerts) {
        const container = document.getElementById('alerts-container');
        if (!container) return;

        if (alerts.length === 0) {
            container.innerHTML = `
                <div class="text-center text-muted py-5">
                    <i data-feather="check-circle" width="64" height="64" class="mb-3"></i>
                    <h5>No Active Alerts</h5>
                    <p>The system is actively monitoring for fraudulent activity.</p>
                </div>
            `;
            feather.replace();
            return;
        }

        const tableHTML = `
            <div class="table-responsive">
                <table class="table table-hover">
                    <thead>
                        <tr>
                            <th>Risk Score</th>
                            <th>Severity</th>
                            <th>Content Type</th>
                            <th>Content Preview</th>
                            <th>Detected</th>
                            <th>Actions</th>
                        </tr>
                    </thead>
                    <tbody>
                        ${alerts.map(alert => this.createAlertRow(alert)).join('')}
                    </tbody>
                </table>
            </div>
        `;

        container.innerHTML = tableHTML;
        feather.replace();
    }

    createAlertRow(alert) {
        const severityClass = this.getSeverityClass(alert.risk_score);
        const contentTypeIcon = this.getContentTypeIcon(alert.content_type);
        const formattedDate = new Date(alert.created_at).toLocaleDateString('en-US', {
            month: '2-digit',
            day: '2-digit',
            hour: '2-digit',
            minute: '2-digit'
        });

        return `
            <tr class="alert-row" data-alert-id="${alert.id}">
                <td>
                    <span class="badge bg-${severityClass}">
                        ${alert.risk_score.toFixed(1)}/10
                    </span>
                </td>
                <td>
                    <span class="badge bg-${this.getSeverityBadgeClass(alert.severity)}">
                        ${alert.severity.charAt(0).toUpperCase() + alert.severity.slice(1)}
                    </span>
                </td>
                <td>
                    <i data-feather="${contentTypeIcon}" class="me-1"></i>
                    ${alert.content_type.charAt(0).toUpperCase() + alert.content_type.slice(1)}
                </td>
                <td>
                    <span class="text-truncate d-inline-block" style="max-width: 300px;">
                        ${alert.content_preview}
                    </span>
                </td>
                <td>
                    <small class="text-muted">${formattedDate}</small>
                </td>
                <td>
                    <div class="btn-group btn-group-sm">
                        <button class="btn btn-outline-primary" onclick="viewAlert(${alert.id})">
                            <i data-feather="eye" width="14" height="14"></i>
                        </button>
                        <button class="btn btn-outline-success" onclick="resolveAlert(${alert.id})">
                            <i data-feather="check" width="14" height="14"></i>
                        </button>
                    </div>
                </td>
            </tr>
        `;
    }

    async viewAlert(alertId) {
        try {
            // In a real implementation, fetch detailed alert information
            const alertDetails = `
                <div class="row">
                    <div class="col-12">
                        <h6>Alert ID: ${alertId}</h6>
                        <p>Detailed analysis and fraud indicators would be displayed here.</p>
                        <div class="alert alert-warning">
                            <strong>Risk Assessment:</strong> This alert requires immediate attention.
                        </div>
                    </div>
                </div>
            `;

            document.getElementById('alert-details').innerHTML = alertDetails;

            const modal = new bootstrap.Modal(document.getElementById('alertModal'));
            modal.show();

        } catch (error) {
            console.error('Error viewing alert:', error);
            this.showNotification('Failed to load alert details', 'error');
        }
    }

    async resolveAlert(alertId) {
        if (!confirm('Are you sure you want to mark this alert as resolved?')) {
            return;
        }

        try {
            // In a real implementation, send API request to resolve alert
            console.log(`Resolving alert ${alertId}`);

            // Remove alert row from table
            const alertRow = document.querySelector(`[data-alert-id="${alertId}"]`);
            if (alertRow) {
                alertRow.style.opacity = '0.5';
                setTimeout(() => {
                    alertRow.remove();
                }, 300);
            }

            this.showNotification('Alert marked as resolved', 'success');

        } catch (error) {
            console.error('Error resolving alert:', error);
            this.showNotification('Failed to resolve alert', 'error');
        }
    }

    getSeverityClass(riskScore) {
        if (riskScore >= 8) return 'danger';
        if (riskScore >= 6) return 'warning';
        if (riskScore >= 3) return 'info';
        return 'success';
    }

    getSeverityBadgeClass(severity) {
        switch (severity) {
            case 'critical': return 'danger';
            case 'high': return 'warning';
            case 'medium': return 'info';
            case 'low': return 'success';
            default: return 'secondary';
        }
    }

    getContentTypeIcon(contentType) {
        switch (contentType) {
            case 'text': return 'file-text';
            case 'url': return 'link';
            case 'image': return 'image';
            case 'video': return 'video';
            default: return 'file';
        }
    }

    animateNumber(element, newValue) {
        if (!element) return;

        const currentValue = parseInt(element.textContent) || 0;
        const increment = (newValue - currentValue) / 20;
        let current = currentValue;

        const animation = setInterval(() => {
            current += increment;
            if ((increment > 0 && current >= newValue) || (increment < 0 && current <= newValue)) {
                current = newValue;
                clearInterval(animation);
            }
            element.textContent = Math.round(current);
        }, 50);
    }

    showLoading(show) {
        const refreshBtn = document.querySelector('[onclick="refreshDashboard()"]');
        if (!refreshBtn) return;

        if (show) {
            refreshBtn.disabled = true;
            refreshBtn.innerHTML = '<i data-feather="loader" class="me-1"></i>Refreshing...';
        } else {
            refreshBtn.disabled = false;
            refreshBtn.innerHTML = '<i data-feather="refresh-cw" class="me-1"></i>Refresh';
        }
        feather.replace();
    }

    showNotification(message, type = 'info') {
        // Create notification element
        const notification = document.createElement('div');
        notification.className = `alert alert-${type === 'error' ? 'danger' : type} alert-dismissible fade show position-fixed`;
        notification.style.cssText = 'top: 20px; right: 20px; z-index: 9999; min-width: 300px;';
        notification.innerHTML = `
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        `;

        document.body.appendChild(notification);

        // Auto-remove after 3 seconds
        setTimeout(() => {
            notification.remove();
        }, 3000);
    }

    startAutoRefresh() {
        if (!this.autoRefreshEnabled) return;

        this.refreshTimer = setInterval(() => {
            this.loadAlerts();
        }, this.refreshInterval);
    }

    stopAutoRefresh() {
        if (this.refreshTimer) {
            clearInterval(this.refreshTimer);
            this.refreshTimer = null;
        }
    }

    // AI Guardian Methods
    setupGuardian() {
        this.loadGuardianStatus();

        // Setup guardian toggle
        const toggle = document.getElementById('guardianToggle');
        if (toggle) {
            toggle.addEventListener('change', (e) => {
                if (e.target.checked) {
                    this.activateGuardian();
                } else {
                    this.deactivateGuardian();
                }
            });
        }
    }

    async loadGuardianStatus() {
        try {
            const response = await fetch('/api/guardian/status');
            const status = await response.json();
            this.updateGuardianUI(status);
        } catch (error) {
            console.error('Error loading guardian status:', error);
        }
    }

    async activateGuardian() {
        try {
            const response = await fetch('/api/guardian/activate', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                }
            });

            const result = await response.json();
            if (result.success) {
                this.updateGuardianUI(result.status);
                this.showNotification('🛡️ AI Guardian activated - Now monitoring 24/7!', 'success');
            }
        } catch (error) {
            console.error('Error activating guardian:', error);
            this.showNotification('Failed to activate AI Guardian', 'error');
        }
    }

    async deactivateGuardian() {
        try {
            const response = await fetch('/api/guardian/deactivate', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                }
            });

            const result = await response.json();
            if (result.success) {
                this.updateGuardianUI(result.status);
                this.showNotification('AI Guardian deactivated', 'info');
            }
        } catch (error) {
            console.error('Error deactivating guardian:', error);
            this.showNotification('Failed to deactivate AI Guardian', 'error');
        }
    }

    updateGuardianUI(status) {
        const toggle = document.getElementById('guardianToggle');
        const statusLabel = document.getElementById('guardianStatus');
        const statsDiv = document.getElementById('guardianStats');

        if (toggle) {
            toggle.checked = status.is_active;
        }

        if (statusLabel) {
            if (status.is_active) {
                statusLabel.textContent = '🔴 Guardian Active - Monitoring 24/7';
                statusLabel.className = 'form-check-label text-white ms-2 fw-bold';
            } else {
                statusLabel.textContent = '⚪ Guardian Off';
                statusLabel.className = 'form-check-label text-white ms-2';
            }
        }

        if (statsDiv) {
            if (status.is_active) {
                statsDiv.style.display = 'block';

                // Update stats
                const threatsBlocked = document.getElementById('threatsBlocked');
                const protectionDays = document.getElementById('protectionDays');
                const lastAlert = document.getElementById('lastAlert');

                if (threatsBlocked) threatsBlocked.textContent = status.threats_blocked_today;
                if (protectionDays) protectionDays.textContent = status.total_protection_days;
                if (lastAlert) {
                    if (status.last_alert) {
                        const alertDate = new Date(status.last_alert);
                        const now = new Date();
                        const diffHours = Math.floor((now - alertDate) / (1000 * 60 * 60));

                        if (diffHours < 1) {
                            lastAlert.textContent = 'Just now';
                        } else if (diffHours < 24) {
                            lastAlert.textContent = `${diffHours}h ago`;
                        } else {
                            lastAlert.textContent = alertDate.toLocaleDateString();
                        }
                    } else {
                        lastAlert.textContent = 'Never';
                    }
                }
            } else {
                statsDiv.style.display = 'none';
            }
        }
    }

    async simulateThreat() {
        try {
            this.showNotification('🔍 Simulating threat detection...', 'info');

            const response = await fetch('/api/guardian/simulate-threat', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                }
            });

            const result = await response.json();
            if (result.success) {
                this.showNotification(`🚨 Threat detected: ${result.alert.title}`, 'warning');
                // Refresh guardian status to show updated stats
                setTimeout(() => {
                    this.loadGuardianStatus();
                }, 1000);
            } else {
                this.showNotification(result.message, 'warning');
            }
        } catch (error) {
            console.error('Error simulating threat:', error);
            this.showNotification('Failed to simulate threat', 'error');
        }
    }
}

// Global functions for inline event handlers
function refreshDashboard() {
    if (window.dashboard) {
        window.dashboard.refreshDashboard();
    }
}

function loadAlerts() {
    if (window.dashboard) {
        window.dashboard.loadAlerts();
    }
}

function viewAlert(alertId) {
    if (window.dashboard) {
        window.dashboard.viewAlert(alertId);
    }
}

function resolveAlert(alertId) {
    if (window.dashboard) {
        window.dashboard.resolveAlert(alertId);
    }
}

function resolveCurrentAlert() {
    // This would resolve the currently viewed alert in the modal
    console.log('Resolving current alert');
}

function simulateThreat() {
    if (window.dashboard) {
        window.dashboard.simulateThreat();
    }
}

// Chatbot functions
function sendMessage() {
    const messageInput = document.getElementById('messageInput');
    const message = messageInput.value.trim();

    if (!message) return;

    // Add user message to chat
    addMessage(message, 'user');
    messageInput.value = '';

    // Show typing indicator
    showTypingIndicator();

    // Send to API
    fetch('/api/chatbot', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({ message: message })
    })
    .then(response => response.json())
    .then(data => {
        hideTypingIndicator();
        if (data.response) {
            // Add language indicator and fraud alerts
            let botResponse = data.response;

            if (data.detected_language && data.detected_language !== 'en') {
                const languageNames = {
                    'hi': 'हिंदी',
                    'te': 'తెలుగు', 
                    'ta': 'தமிழ்',
                    'mr': 'मराठी',
                    'gu': 'ગુજરાતી',
                    'bn': 'বাংলা',
                    'kn': 'ಕನ್ನಡ',
                    'ml': 'മലയാളം'
                };
                const langName = languageNames[data.detected_language] || data.detected_language;
                botResponse = `<small class="text-primary">Responding in ${langName}</small><br><br>${botResponse}`;
            }

            if (data.fraud_indicators && data.fraud_indicators.length > 0) {
                botResponse += `<br><br><div class="alert alert-danger mt-2"><strong>⚠️ Fraud Indicators Detected:</strong><br>${data.fraud_indicators.join(', ')}</div>`;
            }

            if (data.mentioned_stocks && data.mentioned_stocks.length > 0) {
                botResponse += `<br><br><small class="text-info">📊 Stocks mentioned: ${data.mentioned_stocks.join(', ')}</small>`;
            }

            addMessage(botResponse, 'bot', true);
        } else if (data.error) {
            addMessage(`Sorry, ${data.error}. Please try again.`, 'bot');
        } else {
            addMessage('Sorry, I encountered an error. Please try again.', 'bot');
        }
    })
    .catch(error => {
        hideTypingIndicator();
        console.error('Error:', error);
        addMessage('Sorry, I encountered an error. Please try again.', 'bot');
    });
}

function addMessage(message, sender, allowHTML = false) {
    const chatMessages = document.getElementById('chatMessages');
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${sender}-message`;

    const time = new Date().toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'});

    if (sender === 'user') {
        messageDiv.innerHTML = `
            <div class="d-flex justify-content-end mb-3">
                <div class="bg-primary text-white rounded p-3" style="max-width: 75%;">
                    ${allowHTML ? message : escapeHtml(message)}
                    <small class="d-block mt-1 opacity-75">${time}</small>
                </div>
            </div>
        `;
    } else {
        messageDiv.innerHTML = `
            <div class="d-flex align-items-start mb-3">
                <div class="bg-primary rounded-circle p-2 me-3">
                    <i data-feather="cpu" width="16" height="16" style="color: white;"></i>
                </div>
                <div class="bg-light rounded p-3" style="max-width: 75%;">
                    ${allowHTML ? message : escapeHtml(message)}
                    <small class="d-block mt-1 text-muted">${time}</small>
                </div>
            </div>
        `;
    }

    chatMessages.appendChild(messageDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;

    // Re-initialize Feather icons
    if (typeof feather !== 'undefined') {
        feather.replace();
    }
}

function escapeHtml(unsafe) {
    return unsafe
         .replace(/&/g, "&amp;")
         .replace(/</g, "&lt;")
         .replace(/>/g, "&gt;")
         .replace(/"/g, "&quot;")
         .replace(/'/g, "&#039;");
}

// Placeholder functions for typing indicator (to be implemented)
function showTypingIndicator() {
    // Implementation to show a typing indicator
    const chatMessages = document.getElementById('chatMessages');
    const typingIndicator = document.createElement('div');
    typingIndicator.id = 'typingIndicator';
    typingIndicator.className = 'message bot-message';
    typingIndicator.innerHTML = `
        <div class="d-flex align-items-start mb-3">
            <div class="bg-primary rounded-circle p-2 me-3">
                <i data-feather="cpu" width="16" height="16" style="color: white;"></i>
            </div>
            <div class="bg-light rounded p-3" style="max-width: 75%;">
                <div class="typing-dots">
                    <span></span><span></span><span></span>
                </div>
            </div>
        </div>
    `;
    chatMessages.appendChild(typingIndicator);
    chatMessages.scrollTop = chatMessages.scrollHeight;
    if (typeof feather !== 'undefined') {
        feather.replace();
    }
}

function hideTypingIndicator() {
    const typingIndicator = document.getElementById('typingIndicator');
    if (typingIndicator) {
        typingIndicator.remove();
    }
}


// Initialize dashboard when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    window.dashboard = new Dashboard();
});