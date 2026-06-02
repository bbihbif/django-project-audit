def portfolio_context():
    profile = {
        'name': 'Ohanugo Stephen',
        'role': 'Backend-Focused Python and Django Developer',
        'location': 'Nigeria',
        'nationality': 'Nigerian',
        'email': 'lotastephen54@gmail.com',
        'phone': '+234 7069987257',
        'phone_href': '+2347069987257',
        'github': 'https://github.com/your-username',
        'linkedin': 'https://www.linkedin.com/feed/',
        'summary': (
            'Backend-focused developer building Django applications, JSON APIs, '
            'async workflows, and clean JavaScript-powered operational interfaces.'
        ),
    }

    recommendation = (
        'Stephen is a Django-focused Python developer who approaches projects '
        'with care, patience, and a strong sense of ownership. He builds clean, '
        'practical web applications, pays attention to structure and user '
        'experience, and keeps improving through real project work. His '
        'communication, problem-solving mindset, and steady learning habits '
        'show the professionalism expected from a dependable engineering team '
        'member.'
    )

    skills = [
        {'name': 'Python', 'level': 78, 'focus': 'Core programming'},
        {'name': 'Django', 'level': 76, 'focus': 'Models, views, routing, APIs'},
        {'name': 'Async Python', 'level': 68, 'focus': 'asyncio service workflows'},
        {'name': 'JavaScript', 'level': 70, 'focus': 'API-driven frontends'},
        {'name': 'HTML', 'level': 82, 'focus': 'Page structure'},
        {'name': 'CSS', 'level': 74, 'focus': 'Responsive layouts'},
        {'name': 'SQLite', 'level': 58, 'focus': 'Relational data modeling'},
        {'name': 'System Design', 'level': 62, 'focus': 'Queues, retries, observability'},
    ]

    highlights = [
        {'label': 'Nationality', 'value': 'Nigerian'},
        {'label': 'Project style', 'value': 'Useful, clean, and easy to update'},
        {'label': 'Career goal', 'value': 'Backend Python developer role'},
    ]

    stats = [
        {'label': 'Production-style projects', 'count': 7, 'suffix': ''},
        {'label': 'Core tools practiced', 'count': 10, 'suffix': ''},
        {'label': 'Learning focus', 'count': 100, 'suffix': '%'},
    ]

    projects = [
        {
            'name': 'Enterprise Event-Driven Notification Engine',
            'description': 'A Django-backed operational control center for async notifications, Kafka-style topics, retries, dead-letter handling, and live delivery telemetry.',
            'impact': 'Built with tenant-aware models, template rendering, correlation IDs, request signatures, retry backoff, event replay, delivery logs, and JavaScript APIs.',
            'tools': 'Django, asyncio, JavaScript, Kafka-style queues, Observability',
            'url': '/notification-engine/',
        },
        {
            'name': 'Secure File Processing & Metadata API',
            'description': 'A secure media pipeline for presigned upload sessions, chunk tracking, processing workers, metadata extraction, compression, and signed sharing.',
            'impact': 'Built with Django models for object storage, upload chunks, worker jobs, security validation, metadata, audit logs, and temporary share links.',
            'tools': 'Django, asyncio, JavaScript, S3-style storage, FFmpeg-style workers',
            'url': '/file-processing/',
        },
        {
            'name': 'Distributed Web Scraper Command Center',
            'description': 'A Django-served scraping operations console for creating jobs, monitoring workers, inspecting logs, and reviewing extracted data.',
            'impact': 'Built with Django models, JSON APIs, queue metrics, worker health, progress simulation, extraction records, and a polished JavaScript UI.',
            'tools': 'Django, JavaScript, JSON APIs, Queue Design, Worker Monitoring',
            'url': '/scraper/',
        },
        {
            'name': 'High-Performance Flash-Sale & Inventory System',
            'description': 'An asynchronous checkout API that protects limited inventory during heavy buying traffic.',
            'impact': 'Built with FastAPI, Redis Lua scripts, PostgreSQL transactions, and SQLAlchemy SELECT FOR UPDATE locking to prevent double-selling.',
            'tools': 'FastAPI, Redis, PostgreSQL, SQLAlchemy',
            'url': '/flash-sale/',
        },
        {
            'name': 'G1 Driving School Landing Page',
            'description': 'A launch-ready small-business landing page for G1 Driving School with booking flow, packages, testimonials, FAQ, contact details, and WhatsApp handoff.',
            'impact': 'Built as a standalone responsive HTML experience with inline styling, mobile navigation, package sections, booking validation, map embed, and FAQ accordion.',
            'tools': 'HTML, CSS, JavaScript, Responsive UI, LocalStorage',
            'url': '/business-landing/',
        },
        {
            'name': 'Learning Tracker',
            'description': 'A Django productivity app for logging study sessions, tracking weekly goals, reviewing analytics, saving resources, and building learning streaks.',
            'impact': 'Built with user-owned models, backend aggregation, XP/rank logic, goal toggles, resource library, Pomodoro timer, draft autosave, and JSON APIs.',
            'tools': 'Django, Models, Auth Architecture, JavaScript, Analytics',
            'url': '/learning-tracker/',
        },
        {
            'name': 'Personal CV Website',
            'description': 'A responsive Django portfolio site that presents my profile, skills, projects, and contact details in one place.',
            'impact': 'Built with reusable template data, static files, responsive CSS, and print-friendly styling.',
            'tools': 'Django, HTML, CSS',
            'url': '/',
        },
    ]

    strengths = [
        'Patient learner who likes understanding how each part works.',
        'Comfortable asking questions, testing ideas, and improving from feedback.',
        'Able to turn everyday problems into small, practical software projects.',
        'Focused on readable code, clear pages, and steady progress.',
    ]

    experience = [
        {'title': 'Python Developer in Training', 'company': 'Independent Projects', 'period': '2026 - Present', 'details': 'Building small Django projects, learning virtual environments, routing, templates, static files, and project structure.'},
        {'title': 'Customer-Focused Problem Solver', 'company': 'Previous Work / Personal Experience', 'period': 'Before Tech', 'details': 'Developed communication, patience, organization, and practical problem-solving skills that transfer into software development.'},
    ]

    return {
        'profile': profile,
        'recommendation': recommendation,
        'skills': skills,
        'highlights': highlights,
        'stats': stats,
        'projects': projects,
        'strengths': strengths,
        'experience': experience,
        'education': ['Python and Django self-study', 'Hands-on web development projects', 'Continuous practice with real project builds'],
        'next_steps': ['Build more Django projects with forms, databases, and user accounts.', 'Publish projects on GitHub with clear README files.', 'Practice deployment so finished work can be shared online.'],
    }
