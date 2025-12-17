// Workspace Theme JavaScript - Force apply styles if CSS doesn't work
(function() {
    'use strict';
    
    let isApplying = false;
    let appliedCount = 0;
    const MAX_APPLICATIONS = 10; // Prevent infinite loops
    
    function applyThemeStyles() {
        if (isApplying || appliedCount >= MAX_APPLICATIONS) {
            return;
        }
        
        try {
            isApplying = true;
            appliedCount++;
            
            // Apply navbar gradient
            const navbars = document.querySelectorAll('.navbar, header.navbar');
            navbars.forEach(function(navbar) {
                if (navbar && !navbar.dataset.themeApplied) {
                    navbar.style.setProperty('background', 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)', 'important');
                    navbar.style.setProperty('background-color', '#667eea', 'important');
                    navbar.style.setProperty('background-image', 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)', 'important');
                    navbar.dataset.themeApplied = 'true';
                }
            });
            
            // Apply sidebar white background
            const sidebars = document.querySelectorAll('.layout-side-section, .list-sidebar, .desk-sidebar');
            sidebars.forEach(function(sidebar) {
                if (sidebar && !sidebar.dataset.themeApplied) {
                    sidebar.style.setProperty('background-color', '#ffffff', 'important');
                    sidebar.style.setProperty('background', '#ffffff', 'important');
                    sidebar.dataset.themeApplied = 'true';
                }
            });
            
            // Apply page header gradient
            const pageHeads = document.querySelectorAll('.page-head, .page-head .page-head-content');
            pageHeads.forEach(function(pageHead) {
                if (pageHead && !pageHead.dataset.themeApplied) {
                    pageHead.style.setProperty('background', 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)', 'important');
                    pageHead.style.setProperty('background-color', '#667eea', 'important');
                    pageHead.dataset.themeApplied = 'true';
                }
            });
        } catch (e) {
            console.error('Error applying theme styles:', e);
        } finally {
            isApplying = false;
        }
    }
    
    // Apply on DOM ready
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', function() {
            setTimeout(applyThemeStyles, 100);
        });
    } else {
        setTimeout(applyThemeStyles, 100);
    }
    
    // Re-apply after delays (only a few times)
    setTimeout(applyThemeStyles, 500);
    setTimeout(applyThemeStyles, 1500);
    
    // Watch for DOM changes but throttle it
    let observerTimeout;
    try {
        const observer = new MutationObserver(function(mutations) {
            // Only apply if we haven't exceeded the limit
            if (appliedCount < MAX_APPLICATIONS) {
                clearTimeout(observerTimeout);
                observerTimeout = setTimeout(applyThemeStyles, 500);
            }
        });
        
        // Only observe after body exists
        if (document.body) {
            observer.observe(document.body, {
                childList: true,
                subtree: false, // Changed to false to reduce overhead
                attributes: false // Disabled to prevent infinite loops
            });
        } else {
            document.addEventListener('DOMContentLoaded', function() {
                if (document.body) {
                    observer.observe(document.body, {
                        childList: true,
                        subtree: false,
                        attributes: false
                    });
                }
            });
        }
    } catch (e) {
        console.error('Error setting up MutationObserver:', e);
    }
})();

