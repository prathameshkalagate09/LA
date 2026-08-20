document.addEventListener('DOMContentLoaded', () => {
    // Dark/Light Theme Handler
    const themeToggle = document.getElementById('theme-toggle');
    const systemPrefersDark = window.matchMedia('(prefers-color-scheme: dark)');
    
    // Determine initial theme
    const savedTheme = localStorage.getItem('theme');
    let activeTheme = 'light';
    
    if (savedTheme) {
        activeTheme = savedTheme;
    } else if (systemPrefersDark.matches) {
        activeTheme = 'dark';
    }
    
    setTheme(activeTheme);
    
    if (themeToggle) {
        themeToggle.addEventListener('click', () => {
            const currentTheme = document.documentElement.getAttribute('data-bs-theme');
            const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
            setTheme(newTheme);
        });
    }
    
    function setTheme(theme) {
        document.documentElement.setAttribute('data-bs-theme', theme);
        localStorage.setItem('theme', theme);
        
        const themeIcon = document.getElementById('theme-icon');
        if (themeIcon) {
            if (theme === 'dark') {
                themeIcon.className = 'bi bi-sun-fill';
            } else {
                themeIcon.className = 'bi bi-moon-fill';
            }
        }
    }

    // Auto-resize Plotly charts on mobile/desktop window resize
    window.addEventListener('resize', () => {
        if (window.Plotly) {
            document.querySelectorAll('.plotly-graph-container').forEach(container => {
                if (container && container.children.length > 0) {
                    try {
                        Plotly.Plots.resize(container);
                    } catch (e) {
                        // ignore uninitialized containers
                    }
                }
            });
        }
    });
});
