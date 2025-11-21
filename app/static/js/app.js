// ============================================
// BITCREDIT - INTERACTIVE JAVASCRIPT
// ============================================

document.addEventListener('DOMContentLoaded', function() {
    
    // ============================================
    // NAVIGATION
    // ============================================
    
    const navbar = document.getElementById('navbar');
    const mobileMenuToggle = document.getElementById('mobileMenuToggle');
    const mobileMenuOverlay = document.getElementById('mobileMenuOverlay');
    const mobileMenuClose = document.getElementById('mobileMenuClose');
    const navLinks = document.querySelectorAll('.nav-link, .mobile-nav-link');
    
    // Navbar scroll effect
    window.addEventListener('scroll', () => {
        if (window.scrollY > 50) {
            navbar.classList.add('scrolled');
        } else {
            navbar.classList.remove('scrolled');
        }
    });
    
    // Mobile menu toggle
    mobileMenuToggle.addEventListener('click', () => {
        mobileMenuOverlay.classList.add('active');
        document.body.style.overflow = 'hidden';
    });
    
    mobileMenuClose.addEventListener('click', () => {
        closeMobileMenu();
    });
    
    mobileMenuOverlay.addEventListener('click', (e) => {
        if (e.target === mobileMenuOverlay) {
            closeMobileMenu();
        }
    });
    
    function closeMobileMenu() {
        mobileMenuOverlay.classList.remove('active');
        document.body.style.overflow = 'auto';
    }
    
    // Active navigation link
    navLinks.forEach(link => {
        link.addEventListener('click', function(e) {
            if (this.getAttribute('href').startsWith('#')) {
                e.preventDefault();
                const targetId = this.getAttribute('href');
                const targetSection = document.querySelector(targetId);
                
                if (targetSection) {
                    targetSection.scrollIntoView({ behavior: 'smooth' });
                    
                    // Update active state
                    document.querySelectorAll('.nav-link').forEach(l => {
                        l.classList.remove('active');
                    });
                    
                    const correspondingNavLink = document.querySelector(`.nav-link[href="${targetId}"]`);
                    if (correspondingNavLink) {
                        correspondingNavLink.classList.add('active');
                    }
                    
                    // Close mobile menu if open
                    closeMobileMenu();
                }
            }
        });
    });
    
    // Update active nav link on scroll
    const sections = document.querySelectorAll('section[id]');
    
    window.addEventListener('scroll', () => {
        let current = '';
        sections.forEach(section => {
            const sectionTop = section.offsetTop;
            const sectionHeight = section.clientHeight;
            if (window.scrollY >= (sectionTop - 200)) {
                current = section.getAttribute('id');
            }
        });
        
        navLinks.forEach(link => {
            link.classList.remove('active');
            if (link.getAttribute('href') === `#${current}`) {
                link.classList.add('active');
            }
        });
    });
    
    // ============================================
    // LOAN CALCULATOR
    // ============================================
    
    const loanAmountSlider = document.getElementById('loanAmount');
    const loanDurationSlider = document.getElementById('loanDuration');
    const loanAmountValue = document.getElementById('loanAmountValue');
    const loanDurationValue = document.getElementById('loanDurationValue');
    const monthlyPayment = document.getElementById('monthlyPayment');
    const totalInterest = document.getElementById('totalInterest');
    const totalAmount = document.getElementById('totalAmount');
    
    function calculateLoan() {
        const principal = parseFloat(loanAmountSlider.value);
        const months = parseInt(loanDurationSlider.value);
        const annualRate = 0.07; // 7% annual interest
        const monthlyRate = annualRate / 12;
        
        // Calculate monthly payment using amortization formula
        const monthlyPmt = principal * (monthlyRate * Math.pow(1 + monthlyRate, months)) / 
                          (Math.pow(1 + monthlyRate, months) - 1);
        
        const totalPaid = monthlyPmt * months;
        const interest = totalPaid - principal;
        
        // Update display
        loanAmountValue.textContent = principal.toLocaleString();
        loanDurationValue.textContent = months;
        monthlyPayment.textContent = '$' + Math.round(monthlyPmt).toLocaleString();
        totalInterest.textContent = '$' + Math.round(interest).toLocaleString();
        totalAmount.textContent = '$' + Math.round(totalPaid).toLocaleString();
    }
    
    if (loanAmountSlider && loanDurationSlider) {
        loanAmountSlider.addEventListener('input', calculateLoan);
        loanDurationSlider.addEventListener('input', calculateLoan);
        
        // Initial calculation
        calculateLoan();
    }
    
    // ============================================
    // FAQ ACCORDION
    // ============================================
    
    const faqItems = document.querySelectorAll('.faq-item');
    
    faqItems.forEach(item => {
        const question = item.querySelector('.faq-question');
        
        question.addEventListener('click', () => {
            const isActive = item.classList.contains('active');
            
            // Close all items
            faqItems.forEach(i => {
                i.classList.remove('active');
            });
            
            // Open clicked item if it wasn't active
            if (!isActive) {
                item.classList.add('active');
            }
        });
    });
    
    // ============================================
    // MODAL FUNCTIONALITY
    // ============================================
    
    const signUpModal = document.getElementById('signUpModal');
    const signInModal = document.getElementById('signInModal');
    
    window.showSignUp = function() {
        closeAllModals();
        signUpModal.classList.add('active');
        document.body.style.overflow = 'hidden';
    };
    
    window.showSignIn = function() {
        closeAllModals();
        signInModal.classList.add('active');
        document.body.style.overflow = 'hidden';
    };
    
    window.closeModal = function(modalId) {
        const modal = document.getElementById(modalId);
        if (modal) {
            modal.classList.remove('active');
            document.body.style.overflow = 'auto';
        }
    };
    
    function closeAllModals() {
        const modals = document.querySelectorAll('.modal');
        modals.forEach(modal => {
            modal.classList.remove('active');
        });
        document.body.style.overflow = 'auto';
    }
    
    // Close modal on overlay click
    document.querySelectorAll('.modal').forEach(modal => {
        modal.addEventListener('click', (e) => {
            if (e.target === modal) {
                modal.classList.remove('active');
                document.body.style.overflow = 'auto';
            }
        });
    });
    
    // Close modal on ESC key
    document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape') {
            closeAllModals();
        }
    });
    
    // ============================================
    // FORM HANDLING
    // ============================================
    
    // Sign Up Form
    const signUpForm = document.getElementById('signUpForm');
    if (signUpForm) {
        signUpForm.addEventListener('submit', function(e) {
            e.preventDefault();
            
            const formData = new FormData(this);
            const email = formData.get('email');
            
            // Simple validation
            if (!email) {
                alert('Please fill in all required fields');
                return;
            }
            
            // Show success message
            showNotification('Account created successfully! Please check your email to verify your account.', 'success');
            
            // Reset form and close modal
            this.reset();
            setTimeout(() => {
                closeModal('signUpModal');
            }, 1500);
        });
    }
    
    // Sign In Form
    const signInForm = document.getElementById('signInForm');
    if (signInForm) {
        signInForm.addEventListener('submit', function(e) {
            e.preventDefault();
            
            const formData = new FormData(this);
            const email = formData.get('email');
            
            // Simple validation
            if (!email) {
                alert('Please fill in all required fields');
                return;
            }
            
            // Show success message
            showNotification('Welcome back! Redirecting to your dashboard...', 'success');
            
            // Reset form and close modal
            this.reset();
            setTimeout(() => {
                closeModal('signInModal');
            }, 1500);
        });
    }
    
    // Contact Form
    const contactForm = document.getElementById('contactForm');
    if (contactForm) {
        contactForm.addEventListener('submit', function(e) {
            e.preventDefault();
            
            // Show success message
            showNotification('Thank you for your message! We will get back to you within 24 hours.', 'success');
            
            // Reset form
            this.reset();
        });
    }
    
    // ============================================
    // NOTIFICATION SYSTEM
    // ============================================
    
    function showNotification(message, type = 'success') {
        // Remove existing notifications
        const existingNotification = document.querySelector('.notification');
        if (existingNotification) {
            existingNotification.remove();
        }
        
        // Create notification element
        const notification = document.createElement('div');
        notification.className = `notification notification-${type}`;
        notification.innerHTML = `
            <div class="notification-content">
                <i class="fas fa-${type === 'success' ? 'check-circle' : 'exclamation-circle'}"></i>
                <span>${message}</span>
            </div>
        `;
        
        // Add styles
        const styles = `
            .notification {
                position: fixed;
                top: 100px;
                right: 20px;
                background: white;
                padding: 16px 24px;
                border-radius: 12px;
                box-shadow: 0 8px 24px rgba(0, 0, 0, 0.15);
                z-index: 10000;
                animation: slideInRight 0.3s ease;
                max-width: 400px;
            }
            
            .notification-content {
                display: flex;
                align-items: center;
                gap: 12px;
                font-size: 15px;
                color: #1a1f36;
            }
            
            .notification-success .notification-content i {
                color: #00d98e;
                font-size: 20px;
            }
            
            .notification-error .notification-content i {
                color: #ff4a4a;
                font-size: 20px;
            }
            
            @keyframes slideInRight {
                from {
                    transform: translateX(400px);
                    opacity: 0;
                }
                to {
                    transform: translateX(0);
                    opacity: 1;
                }
            }
            
            @keyframes slideOutRight {
                from {
                    transform: translateX(0);
                    opacity: 1;
                }
                to {
                    transform: translateX(400px);
                    opacity: 0;
                }
            }
        `;
        
        // Add styles if not already added
        if (!document.getElementById('notification-styles')) {
            const styleSheet = document.createElement('style');
            styleSheet.id = 'notification-styles';
            styleSheet.textContent = styles;
            document.head.appendChild(styleSheet);
        }
        
        // Add to DOM
        document.body.appendChild(notification);
        
        // Remove after 4 seconds
        setTimeout(() => {
            notification.style.animation = 'slideOutRight 0.3s ease';
            setTimeout(() => {
                notification.remove();
            }, 300);
        }, 4000);
    }
    
    // ============================================
    // ANIMATION ON SCROLL
    // ============================================
    
    const observerOptions = {
        threshold: 0.1,
        rootMargin: '0px 0px -100px 0px'
    };
    
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.style.opacity = '1';
                entry.target.style.transform = 'translateY(0)';
            }
        });
    }, observerOptions);
    
    // Observe elements for animation
    const animateElements = document.querySelectorAll('.feature-card, .step-card, .testimonial-card, .help-card');
    animateElements.forEach(el => {
        el.style.opacity = '0';
        el.style.transform = 'translateY(30px)';
        el.style.transition = 'opacity 0.6s ease, transform 0.6s ease';
        observer.observe(el);
    });
    
    // ============================================
    // MINI CHART IN HERO SECTION
    // ============================================
    
    const miniChartCanvas = document.getElementById('miniChart');
    if (miniChartCanvas) {
        const ctx = miniChartCanvas.getContext('2d');
        miniChartCanvas.width = miniChartCanvas.offsetWidth;
        miniChartCanvas.height = miniChartCanvas.offsetHeight;
        
        // Draw a simple line chart
        const data = [30, 45, 35, 50, 45, 60, 55, 70, 65, 80, 75, 85];
        const maxValue = Math.max(...data);
        const padding = 10;
        const chartWidth = miniChartCanvas.width - padding * 2;
        const chartHeight = miniChartCanvas.height - padding * 2;
        const stepX = chartWidth / (data.length - 1);
        
        // Create gradient
        const gradient = ctx.createLinearGradient(0, 0, 0, miniChartCanvas.height);
        gradient.addColorStop(0, 'rgba(26, 90, 255, 0.3)');
        gradient.addColorStop(1, 'rgba(26, 90, 255, 0)');
        
        // Draw area under the line
        ctx.beginPath();
        ctx.moveTo(padding, miniChartCanvas.height - padding);
        
        data.forEach((value, index) => {
            const x = padding + index * stepX;
            const y = miniChartCanvas.height - padding - (value / maxValue * chartHeight);
            ctx.lineTo(x, y);
        });
        
        ctx.lineTo(miniChartCanvas.width - padding, miniChartCanvas.height - padding);
        ctx.closePath();
        ctx.fillStyle = gradient;
        ctx.fill();
        
        // Draw line
        ctx.beginPath();
        data.forEach((value, index) => {
            const x = padding + index * stepX;
            const y = miniChartCanvas.height - padding - (value / maxValue * chartHeight);
            if (index === 0) {
                ctx.moveTo(x, y);
            } else {
                ctx.lineTo(x, y);
            }
        });
        
        ctx.strokeStyle = '#1a5aff';
        ctx.lineWidth = 2;
        ctx.stroke();
    }
    
    // ============================================
    // SMOOTH SCROLL FOR ANCHOR LINKS
    // ============================================
    
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            const href = this.getAttribute('href');
            if (href && href !== '#' && document.querySelector(href)) {
                e.preventDefault();
                document.querySelector(href).scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });
    
    // ============================================
    // PREVENT FORM DEFAULT BEHAVIORS
    // ============================================
    
    document.querySelectorAll('form').forEach(form => {
        form.addEventListener('submit', function(e) {
            // Allow forms with custom submit handlers
            if (!this.dataset.allowDefault) {
                const submitBtn = this.querySelector('button[type="submit"]');
                if (submitBtn) {
                    submitBtn.disabled = true;
                    submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Processing...';
                    
                    setTimeout(() => {
                        submitBtn.disabled = false;
                        submitBtn.innerHTML = submitBtn.dataset.originalText || 'Submit';
                    }, 2000);
                }
            }
        });
    });
    
    // ============================================
    // COUNTER ANIMATION FOR STATS
    // ============================================
    
    function animateCounter(element, target) {
        const duration = 2000;
        const start = 0;
        const increment = target / (duration / 16);
        let current = start;
        
        const timer = setInterval(() => {
            current += increment;
            if (current >= target) {
                element.textContent = target.toLocaleString();
                clearInterval(timer);
            } else {
                element.textContent = Math.floor(current).toLocaleString();
            }
        }, 16);
    }
    
    // Animate counters when they come into view
    const statBoxes = document.querySelectorAll('.stat-box h3');
    const counterObserver = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting && !entry.target.dataset.animated) {
                const text = entry.target.textContent;
                const number = parseInt(text.replace(/[^0-9]/g, ''));
                if (!isNaN(number)) {
                    entry.target.dataset.animated = 'true';
                    animateCounter(entry.target, number);
                }
            }
        });
    }, { threshold: 0.5 });
    
    statBoxes.forEach(box => {
        counterObserver.observe(box);
    });
    
    // ============================================
    // LAZY LOADING FOR IMAGES
    // ============================================
    
    const imageObserver = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                const img = entry.target;
                if (img.dataset.src) {
                    img.src = img.dataset.src;
                    img.removeAttribute('data-src');
                    imageObserver.unobserve(img);
                }
            }
        });
    });
    
    document.querySelectorAll('img[data-src]').forEach(img => {
        imageObserver.observe(img);
    });
    
    // ============================================
    // FLOATING BUTTON (BACK TO TOP)
    // ============================================
    
    const backToTopButton = document.createElement('button');
    backToTopButton.innerHTML = '<i class="fas fa-arrow-up"></i>';
    backToTopButton.className = 'back-to-top';
    backToTopButton.style.cssText = `
        position: fixed;
        bottom: 30px;
        right: 30px;
        width: 50px;
        height: 50px;
        background: linear-gradient(135deg, #1a5aff 0%, #0d3db8 100%);
        color: white;
        border: none;
        border-radius: 50%;
        cursor: pointer;
        display: none;
        align-items: center;
        justify-content: center;
        font-size: 20px;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
        transition: all 0.3s ease;
        z-index: 999;
    `;
    
    document.body.appendChild(backToTopButton);
    
    window.addEventListener('scroll', () => {
        if (window.scrollY > 500) {
            backToTopButton.style.display = 'flex';
        } else {
            backToTopButton.style.display = 'none';
        }
    });
    
    backToTopButton.addEventListener('click', () => {
        window.scrollTo({ top: 0, behavior: 'smooth' });
    });
    
    backToTopButton.addEventListener('mouseenter', () => {
        backToTopButton.style.transform = 'translateY(-5px) scale(1.1)';
    });
    
    backToTopButton.addEventListener('mouseleave', () => {
        backToTopButton.style.transform = 'translateY(0) scale(1)';
    });
    
    // ============================================
    // LOADING SCREEN (OPTIONAL)
    // ============================================
    
    window.addEventListener('load', () => {
        const loader = document.querySelector('.page-loader');
        if (loader) {
            setTimeout(() => {
                loader.style.opacity = '0';
                setTimeout(() => {
                    loader.style.display = 'none';
                }, 300);
            }, 500);
        }
    });
    
    // ============================================
    // CONSOLE MESSAGE
    // ============================================
    
    console.log('%c🚀 BitCredit Platform', 'color: #1a5aff; font-size: 24px; font-weight: bold;');
    console.log('%cWelcome to the future of crypto lending!', 'color: #00d98e; font-size: 14px;');
    console.log('%cInterested in our API? Visit https://bitcredit.com/api', 'color: #697386; font-size: 12px;');
    
    // ============================================
    // PERFORMANCE MONITORING
    // ============================================
    
    if ('PerformanceObserver' in window) {
        const perfObserver = new PerformanceObserver((items) => {
            items.getEntries().forEach((entry) => {
                // Log performance metrics if needed for debugging
                // console.log(entry.name, entry.startTime);
            });
        });
        
        try {
            perfObserver.observe({ entryTypes: ['measure', 'navigation'] });
        } catch (e) {
            // PerformanceObserver not fully supported
        }
    }
    
    // ============================================
    // ACCESSIBILITY ENHANCEMENTS
    // ============================================
    
    // Add keyboard navigation for modals
    document.addEventListener('keydown', (e) => {
        if (e.key === 'Tab') {
            const activeModal = document.querySelector('.modal.active');
            if (activeModal) {
                const focusableElements = activeModal.querySelectorAll(
                    'button, [href], input, select, textarea, [tabindex]:not([tabindex="-1"])'
                );
                const firstElement = focusableElements[0];
                const lastElement = focusableElements[focusableElements.length - 1];
                
                if (e.shiftKey && document.activeElement === firstElement) {
                    lastElement.focus();
                    e.preventDefault();
                } else if (!e.shiftKey && document.activeElement === lastElement) {
                    firstElement.focus();
                    e.preventDefault();
                }
            }
        }
    });
    
    // ============================================
    // PRELOAD CRITICAL ASSETS
    // ============================================
    
    function preloadImage(url) {
        const img = new Image();
        img.src = url;
    }
    
    // Preload hero images or critical assets
    // preloadImage('path/to/critical/image.jpg');
    
    // ============================================
    // INITIALIZATION COMPLETE
    // ============================================
    
    console.log('%c✓ BitCredit initialized successfully', 'color: #00d98e; font-size: 12px;');
    
});

// ============================================
// SERVICE WORKER REGISTRATION (OPTIONAL)
// ============================================

if ('serviceWorker' in navigator) {
    window.addEventListener('load', () => {
        // Uncomment to enable service worker
        // navigator.serviceWorker.register('/sw.js')
        //     .then(registration => console.log('SW registered'))
        //     .catch(err => console.log('SW registration failed'));
    });
}

// ============================================
// UTILITY FUNCTIONS
// ============================================

// Debounce function for performance
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// Throttle function for scroll events
function throttle(func, limit) {
    let inThrottle;
    return function() {
        const args = arguments;
        const context = this;
        if (!inThrottle) {
            func.apply(context, args);
            inThrottle = true;
            setTimeout(() => inThrottle = false, limit);
        }
    };
}

// Format currency
function formatCurrency(amount) {
    return new Intl.NumberFormat('en-US', {
        style: 'currency',
        currency: 'USD'
    }).format(amount);
}

// Validate email
function isValidEmail(email) {
    const re = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return re.test(email);
}

// Copy to clipboard
function copyToClipboard(text) {
    if (navigator.clipboard) {
        navigator.clipboard.writeText(text).then(() => {
            showNotification('Copied to clipboard!', 'success');
        });
    } else {
        // Fallback for older browsers
        const textarea = document.createElement('textarea');
        textarea.value = text;
        textarea.style.position = 'fixed';
        textarea.style.opacity = '0';
        document.body.appendChild(textarea);
        textarea.select();
        document.execCommand('copy');
        document.body.removeChild(textarea);
        showNotification('Copied to clipboard!', 'success');
    }
}

// Export functions for global use
window.BitCredit = {
    showSignUp,
    showSignIn,
    closeModal,
    debounce,
    throttle,
    formatCurrency,
    isValidEmail,
    copyToClipboard
};
