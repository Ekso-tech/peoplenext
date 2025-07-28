// PeopleNext Dashboard Enhancements
frappe.ready(function() {
    
    // Add dashboard enhancements when the page loads
    if (frappe.get_route()[0] === 'desk') {
        initializeDashboardEnhancements();
    }
    
    // Listen for route changes to re-apply enhancements
    $(document).on('route-changed', function() {
        if (frappe.get_route()[0] === 'desk') {
            setTimeout(initializeDashboardEnhancements, 500);
        }
        
        // Also handle list views
        if (frappe.get_route()[0] === 'List') {
            setTimeout(hideListViewSidebar, 500);
        }
    });
    
    // Handle list views that load directly
    $(document).ready(function() {
        if (window.location.pathname.includes('/List/') || frappe.get_route()[0] === 'List') {
            setTimeout(hideListViewSidebar, 500);
        }
    });
});

function initializeDashboardEnhancements() {
    
    // Add welcome message with user's name
    addWelcomeMessage();
    
    // Enhance widget cards
    enhanceWidgetCards();
    
    // Add loading animations
    addLoadingAnimations();
    
    // Add hover effects and interactions
    addInteractiveEffects();
    
    // Add status indicators
    addStatusIndicators();
    
    // Setup refresh functionality
    setupRefreshFunctionality();
    
    // Hide list view sidebar if we're on a list view
    hideListViewSidebar();
}

function hideListViewSidebar() {
    // Multiple selectors to catch different variations of the sidebar
    const sidebarSelectors = [
        '.layout-side-section',
        '.col-lg-2.layout-side-section',
        '.layout-side-section-wrapper',
        '.list-sidebar',
        '.page-container .col-lg-2',
        '[class*="layout-side"]',
        '.filter-section',
        '.list-filter-area'
    ];
    
    sidebarSelectors.forEach(selector => {
        $(selector).each(function() {
            const $element = $(this);
            // Check if this looks like a sidebar/filter element
            if ($element.find('.filter-area, .list-filter, .tag-filters, .standard-filter').length > 0 ||
                $element.hasClass('layout-side-section') ||
                $element.hasClass('list-sidebar') ||
                ($element.hasClass('col-lg-2') && $element.parent().find('.col-lg-10').length > 0)) {
                
                $element.hide();
                
                // Adjust the main content area
                const $mainSection = $element.siblings('.layout-main-section, .col-lg-10, [class*="col-lg-10"]');
                if ($mainSection.length) {
                    $mainSection.css({
                        'width': '100%',
                        'max-width': '100%',
                        'flex': '1',
                        'margin-left': '0'
                    });
                    
                    // Also update parent container
                    $mainSection.parent().css({
                        'width': '100%',
                        'max-width': '100%'
                    });
                }
            }
        });
    });
    
    // Force layout recalculation
    setTimeout(() => {
        $(window).trigger('resize');
    }, 100);
}

function addWelcomeMessage() {
    // Update page title with welcome message
    const pageTitle = $('.page-title');
    if (pageTitle.length && !pageTitle.hasClass('welcome-enhanced')) {
        const currentTitle = pageTitle.text();
        if (currentTitle === 'Desk' || currentTitle === 'Dashboard') {
            const userName = frappe.session.user_fullname || 'Administrator';
            pageTitle.html(`Welcome back, ${userName}`);
            pageTitle.addClass('welcome-enhanced');
        }
    }
}

function enhanceWidgetCards() {
    // Add icons to widget cards based on their content
    $('.number-widget, .widget').each(function(index, widget) {
        const $widget = $(widget);
        const title = $widget.find('.widget-title').text().toLowerCase();
        
        // Add appropriate icons based on widget titles
        let iconClass = 'fa-chart-bar'; // default icon
        
        if (title.includes('job') && title.includes('opening')) {
            iconClass = 'fa-briefcase';
        } else if (title.includes('referral')) {
            iconClass = 'fa-users';
        } else if (title.includes('interview')) {
            iconClass = 'fa-calendar-check';
        } else if (title.includes('offer')) {
            iconClass = 'fa-handshake';
        } else if (title.includes('employee')) {
            iconClass = 'fa-user-tie';
        } else if (title.includes('leave')) {
            iconClass = 'fa-calendar-times';
        } else if (title.includes('attendance')) {
            iconClass = 'fa-clock';
        }
        
        // Add icon if not already present
        if (!$widget.find('.widget-icon').length) {
            const iconHtml = `<div class="widget-icon"><i class="fa ${iconClass}"></i></div>`;
            $widget.find('.widget-head, .widget-body').first().prepend(iconHtml);
        }
    });
}

function addLoadingAnimations() {
    // Add loading states for widgets
    $('.number-widget, .widget').each(function() {
        const $widget = $(this);
        
        // Add loading class temporarily
        $widget.addClass('widget-loading-animation');
        
        // Remove loading class after content loads
        setTimeout(() => {
            $widget.removeClass('widget-loading-animation');
            $widget.addClass('widget-loaded');
        }, 300 + Math.random() * 500);
    });
}

function addInteractiveEffects() {
    // Add click ripple effect to widgets
    $('.number-widget, .widget').on('click', function(e) {
        const $widget = $(this);
        const ripple = $('<span class="ripple"></span>');
        
        const rect = this.getBoundingClientRect();
        const x = e.clientX - rect.left;
        const y = e.clientY - rect.top;
        
        ripple.css({
            left: x + 'px',
            top: y + 'px'
        });
        
        $widget.append(ripple);
        
        setTimeout(() => {
            ripple.remove();
        }, 600);
    });
    
    // Add smooth scroll to widget sections
    $('[data-widget-scroll]').on('click', function() {
        const target = $(this).data('widget-scroll');
        $(target).get(0).scrollIntoView({
            behavior: 'smooth',
            block: 'start'
        });
    });
}

function addStatusIndicators() {
    // Add status indicators to widgets based on their values
    $('.number-widget').each(function() {
        const $widget = $(this);
        const numberValue = parseInt($widget.find('.number').text());
        
        if (!isNaN(numberValue)) {
            let statusClass = '';
            let statusText = '';
            
            // Determine status based on value ranges
            if (numberValue === 0) {
                statusClass = 'status-empty';
                statusText = 'No items';
            } else if (numberValue < 5) {
                statusClass = 'status-low';
                statusText = 'Low activity';
            } else if (numberValue < 15) {
                statusClass = 'status-normal';
                statusText = 'Normal activity';
            } else {
                statusClass = 'status-high';
                statusText = 'High activity';
            }
            
            // Add status indicator
            if (!$widget.find('.status-indicator').length) {
                $widget.append(`<div class="status-indicator ${statusClass}" title="${statusText}"></div>`);
            }
        }
    });
}

function setupRefreshFunctionality() {
    // Add refresh buttons to widgets
    $('.widget-head, .number-widget').each(function() {
        const $head = $(this);
        
        if (!$head.find('.refresh-widget').length) {
            const refreshBtn = $(`
                <button class="btn btn-xs btn-default refresh-widget" title="Refresh widget">
                    <i class="fa fa-refresh"></i>
                </button>
            `);
            
            $head.append(refreshBtn);
            
            // Handle refresh click
            refreshBtn.on('click', function(e) {
                e.stopPropagation();
                const $widget = $(this).closest('.widget, .number-widget');
                refreshWidget($widget);
            });
        }
    });
}

function refreshWidget($widget) {
    // Add loading state
    $widget.addClass('widget-refreshing');
    
    // Simulate refresh delay
    setTimeout(() => {
        $widget.removeClass('widget-refreshing');
        
        // Add success indicator
        $widget.addClass('widget-refreshed');
        setTimeout(() => {
            $widget.removeClass('widget-refreshed');
        }, 2000);
        
        // Trigger actual refresh if widget has refresh method
        if (typeof $widget.data('refresh') === 'function') {
            $widget.data('refresh')();
        }
    }, 1500);
}

// Add custom CSS for JavaScript enhancements
const customStyles = `
<style>
/* Widget Icons */
.widget-icon {
    position: absolute;
    top: 20px;
    right: 20px;
    width: 50px;
    height: 50px;
    border-radius: 12px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 20px;
    opacity: 0.8;
    z-index: 1;
}

/* Loading Animation */
.widget-loading-animation {
    opacity: 0;
    transform: translateY(20px);
    transition: all 0.6s ease;
}

.widget-loaded {
    opacity: 1;
    transform: translateY(0);
}

/* Ripple Effect */
.ripple {
    position: absolute;
    border-radius: 50%;
    background: rgba(255, 255, 255, 0.6);
    transform: scale(0);
    animation: rippleEffect 0.6s linear;
    pointer-events: none;
    width: 20px;
    height: 20px;
    margin-left: -10px;
    margin-top: -10px;
}

@keyframes rippleEffect {
    to {
        transform: scale(4);
        opacity: 0;
    }
}

/* Refresh States */
.widget-refreshing {
    opacity: 0.7;
    position: relative;
}

.widget-refreshing::after {
    content: '';
    position: absolute;
    top: 50%;
    left: 50%;
    width: 20px;
    height: 20px;
    margin: -10px 0 0 -10px;
    border: 2px solid #e2e8f0;
    border-top: 2px solid #4299e1;
    border-radius: 50%;
    animation: spin 1s linear infinite;
    z-index: 10;
}

.widget-refreshed {
    transform: scale(1.02);
    transition: transform 0.3s ease;
}

/* Status Indicators Enhanced */
.status-indicator.status-empty {
    background: #e53e3e;
}

.status-indicator.status-low {
    background: #ed8936;
}

.status-indicator.status-normal {
    background: #38a169;
}

.status-indicator.status-high {
    background: #3182ce;
}

/* Refresh Button */
.refresh-widget {
    opacity: 0;
    transition: all 0.3s ease;
    position: absolute;
    top: 10px;
    right: 10px;
    z-index: 5;
    border: none !important;
    background: rgba(255, 255, 255, 0.8) !important;
    border-radius: 50% !important;
    width: 30px !important;
    height: 30px !important;
    padding: 0 !important;
}

.widget:hover .refresh-widget,
.number-widget:hover .refresh-widget {
    opacity: 1;
}

.refresh-widget:hover {
    background: rgba(255, 255, 255, 1) !important;
    transform: rotate(180deg);
}
</style>
`;

// Inject custom styles
if (!$('#peoplenext-dashboard-styles').length) {
    $('head').append(customStyles.replace('<style>', '<style id="peoplenext-dashboard-styles">'));
}