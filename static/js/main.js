(() => {
    const root = document.documentElement;
    const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    const savedTheme = localStorage.getItem('cv-theme');
    const themeToggle = document.querySelector('[data-theme-toggle]');

    if (savedTheme) {
        root.dataset.theme = savedTheme;
    }

    const syncThemeButton = () => {
        if (!themeToggle) {
            return;
        }

        const isDark = root.dataset.theme === 'dark';
        themeToggle.setAttribute('aria-pressed', String(isDark));
        themeToggle.title = isDark ? 'Use light theme' : 'Use dark theme';
    };

    syncThemeButton();

    themeToggle?.addEventListener('click', () => {
        const nextTheme = root.dataset.theme === 'dark' ? 'light' : 'dark';
        root.dataset.theme = nextTheme;
        localStorage.setItem('cv-theme', nextTheme);
        syncThemeButton();
    });

    const updateScrollProgress = () => {
        const scrollable = document.documentElement.scrollHeight - window.innerHeight;
        const progress = scrollable <= 0 ? 0 : (window.scrollY / scrollable) * 100;
        root.style.setProperty('--scroll-progress', `${Math.min(progress, 100)}%`);
    };

    updateScrollProgress();
    window.addEventListener('scroll', updateScrollProgress, { passive: true });
    window.addEventListener('resize', updateScrollProgress);

    const revealElement = (element) => {
        element.classList.add('is-visible');

        if (element.dataset.skillLevel) {
            element.style.setProperty('--skill-level', `${element.dataset.skillLevel}%`);
        }

        element.querySelectorAll('[data-count]').forEach((counter) => {
            if (counter.dataset.counted) {
                return;
            }

            counter.dataset.counted = 'true';
            animateCounter(counter);
        });
    };

    const revealSelectors = [
        '[data-reveal]',
        '.section-heading',
        '.section-text',
        '.hero-actions',
        '.stats-strip article',
        '.skill-pill',
        '.project-card',
        '.check-list li',
        '.timeline-item',
        '.plain-list li',
        '.contact-panel h2',
        '.contact-panel p',
    ];

    const revealElements = Array.from(
        document.querySelectorAll(revealSelectors.join(', '))
    );

    revealElements.forEach((element, index) => {
        element.classList.add('scroll-reveal');
        element.style.setProperty('--reveal-delay', `${Math.min(index % 5, 4) * 70}ms`);
    });

    const animateCounter = (counter) => {
        const target = Number(counter.dataset.count || 0);
        const suffix = counter.dataset.suffix || '';

        if (reduceMotion) {
            counter.textContent = `${target}${suffix}`;
            return;
        }

        const start = performance.now();
        const duration = 850;

        const tick = (now) => {
            const progress = Math.min((now - start) / duration, 1);
            const eased = 1 - Math.pow(1 - progress, 3);
            counter.textContent = `${Math.round(target * eased)}${suffix}`;

            if (progress < 1) {
                requestAnimationFrame(tick);
            }
        };

        requestAnimationFrame(tick);
    };

    if ('IntersectionObserver' in window) {
        const observer = new IntersectionObserver(
            (entries) => {
                entries.forEach((entry) => {
                    if (!entry.isIntersecting) {
                        return;
                    }

                    revealElement(entry.target);
                    observer.unobserve(entry.target);
                });
            },
            {
                rootMargin: '0px 0px -12% 0px',
                threshold: 0.18,
            }
        );

        revealElements.forEach((element) => observer.observe(element));
    } else {
        revealElements.forEach(revealElement);
    }

    if (!reduceMotion) {
        document.querySelectorAll('[data-tilt]').forEach((card) => {
            card.addEventListener('pointermove', (event) => {
                const rect = card.getBoundingClientRect();
                const x = (event.clientX - rect.left) / rect.width;
                const y = (event.clientY - rect.top) / rect.height;
                const rotateY = (x - 0.5) * 7;
                const rotateX = (0.5 - y) * 7;

                card.style.setProperty('--tilt-x', `${rotateX}deg`);
                card.style.setProperty('--tilt-y', `${rotateY}deg`);
                card.style.setProperty('--shine-x', `${x * 100}%`);
                card.style.setProperty('--shine-y', `${y * 100}%`);
            });

            card.addEventListener('pointerleave', () => {
                card.style.setProperty('--tilt-x', '0deg');
                card.style.setProperty('--tilt-y', '0deg');
                card.style.setProperty('--shine-x', '50%');
                card.style.setProperty('--shine-y', '0%');
            });
        });
    }
})();
