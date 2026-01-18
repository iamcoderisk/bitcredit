// Dashboard JavaScript

// Initialize sidebar toggle
document.addEventListener('DOMContentLoaded', function() {
    // Mobile sidebar toggle
    const sidebarToggle = document.querySelector('.mobile-sidebar-toggle');
    const sidebar = document.querySelector('.dashboard-sidebar');
    
    if (sidebarToggle && sidebar) {
        sidebarToggle.addEventListener('click', function() {
            sidebar.classList.toggle('mobile-active');
        });
        
        // Close sidebar when clicking outside
        document.addEventListener('click', function(e) {
            if (!sidebar.contains(e.target) && !sidebarToggle.contains(e.target)) {
                sidebar.classList.remove('mobile-active');
            }
        });
    }
    
    // Initialize charts if on dashboard page
    if (document.getElementById('transactionChart')) {
        initializeCharts();
    }
});

// Initialize Chart.js charts
function initializeCharts() {
    const monthlyDataElement = document.getElementById('monthlyData');
    if (!monthlyDataElement) return;
    
    let monthlyData;
    try {
        monthlyData = JSON.parse(monthlyDataElement.textContent);
    } catch(e) {
        console.log('No chart data available');
        return;
    }
    
    const transactionCtx = document.getElementById('transactionChart');
    if (transactionCtx && monthlyData) {
        new Chart(transactionCtx, {
            type: 'line',
            data: {
                labels: monthlyData.map(d => d.month),
                datasets: [
                    {
                        label: 'Disbursements',
                        data: monthlyData.map(d => d.disbursements),
                        borderColor: '#00d98e',
                        backgroundColor: 'rgba(0, 217, 142, 0.1)',
                        borderWidth: 3,
                        fill: true,
                        tension: 0.4
                    },
                    {
                        label: 'Payments',
                        data: monthlyData.map(d => d.payments),
                        borderColor: '#1a5aff',
                        backgroundColor: 'rgba(26, 90, 255, 0.1)',
                        borderWidth: 3,
                        fill: true,
                        tension: 0.4
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        display: true,
                        position: 'bottom'
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        ticks: {
                            callback: function(value) {
                                return '$' + value;
                            }
                        }
                    }
                }
            }
        });
    }
}

// Format currency
function formatCurrency(amount) {
    return new Intl.NumberFormat('en-US', {
        style: 'currency',
        currency: 'USD'
    }).format(amount);
}

// Show toast notification
function showToast(message, type = 'success') {
    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;
    toast.style.cssText = 'position:fixed;top:20px;right:20px;padding:15px 25px;border-radius:8px;color:white;z-index:9999;';
    toast.style.backgroundColor = type === 'success' ? '#00d98e' : '#dc3545';
    toast.innerHTML = `<i class="fas fa-${type === 'success' ? 'check-circle' : 'exclamation-circle'}"></i> ${message}`;
    
    document.body.appendChild(toast);
    
    setTimeout(() => {
        toast.remove();
    }, 3000);
}

// NO form interception - let forms submit normally to the server!
// The server handles form processing and redirects
