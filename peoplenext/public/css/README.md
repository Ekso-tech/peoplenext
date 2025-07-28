# PeopleNext Dashboard Customizations

This directory contains custom CSS and JavaScript files that transform the Frappe desk page to match a modern dashboard design.

## Files Overview

### CSS Files

1. **peoplenext.css** - Main styling file containing:
   - Global layout overrides
   - Sidebar styling with dark theme
   - Dashboard card styling with color variations
   - Responsive design rules
   - Animation keyframes

2. **dashboard.css** - Dashboard-specific enhancements:
   - Widget-specific styling
   - Grid layout improvements
   - Chart widget styling
   - Loading animations
   - Print-friendly styles

### JavaScript Files

1. **dashboard_enhancements.js** - Interactive functionality:
   - Dynamic welcome messages
   - Widget icon assignments
   - Loading animations
   - Interactive effects (ripple, hover)
   - Status indicators
   - Refresh functionality

## Features Implemented

### Visual Design
- **Modern Card Layout**: Clean, rounded cards with subtle shadows
- **Color-coded Widgets**: Each widget type has its own color scheme
- **Gradient Accents**: Top borders with gradient effects
- **Dark Sidebar**: Professional dark theme for navigation
- **Improved Typography**: Better font weights and spacing

### Interactive Elements
- **Hover Effects**: Cards lift and expand shadows on hover
- **Loading Animations**: Smooth slide-in animations for cards
- **Ripple Effects**: Material Design-style click feedback
- **Refresh Buttons**: Individual widget refresh functionality
- **Status Indicators**: Visual status dots based on data values

### Responsive Design
- **Mobile-friendly**: Adapts to smaller screens
- **Flexible Grid**: Auto-adjusting card layout
- **Touch-friendly**: Appropriate sizing for mobile interactions

## Implementation

The customizations are automatically loaded through the Frappe hooks system configured in `hooks.py`:

```python
app_include_css = [
    "/assets/peoplenext/css/peoplenext.css",
    "/assets/peoplenext/css/dashboard.css"
]
app_include_js = "/assets/peoplenext/js/dashboard_enhancements.js"
```

## Browser Compatibility

- Chrome/Chromium: Full support
- Firefox: Full support
- Safari: Full support
- Edge: Full support
- Mobile browsers: Responsive design supported

## Customization

To modify the design:

1. **Colors**: Update color variables in the CSS files
2. **Icons**: Modify the icon mappings in `dashboard_enhancements.js`
3. **Animations**: Adjust animation durations and effects in CSS
4. **Layout**: Modify grid properties and spacing values

## Maintenance

- CSS uses `!important` declarations to override Frappe's default styles
- JavaScript enhancements are applied on route changes
- Responsive breakpoints can be adjusted for different screen sizes
- Print styles ensure dashboard looks good when printed

## Performance

- Animations use CSS transforms for optimal performance
- JavaScript enhancements are applied only when needed
- CSS is minified in production builds
- Icons use Font Awesome classes for consistency