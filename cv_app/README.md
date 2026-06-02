# CV App README

This Django app controls the CV and portfolio homepage.

Open this app in the browser at:

```text
http://127.0.0.1:8000/
```

## Main Files

```text
cv_app/views.py
```

This file holds the CV data: name, role, email, phone, skills, projects, experience, education, and recommendation.

```text
cv_app/urls.py
```

This file connects the homepage URL to the CV view.

```text
templates/cv_app/home.html
```

This file controls the HTML layout of the CV page.

```text
static/css/cv.css
```

This file controls the CV design and styling.

```text
static/js/main.js
```

This file controls the scroll animations, theme switcher, counters, and card effects.

## How It Connects To Other Apps

The CV page lists portfolio projects. One of those projects links to:

```text
http://127.0.0.1:8000/flash-sale/
```

That page belongs to `flash_sale_app`.

## What To Edit First

Edit this file when you want to update your CV content:

```text
cv_app/views.py
```

Important fields to replace before sharing:

```text
github
linkedin
summary
projects
experience
education
```
