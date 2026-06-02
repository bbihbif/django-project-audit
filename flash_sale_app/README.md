# Flash Sale App README

This Django app presents the High-Performance Flash-Sale & Inventory System as a portfolio case study.

Open the Django case-study page at:

```text
http://127.0.0.1:8000/flash-sale/
```

## What This App Explains

The project demonstrates a checkout system where many buyers try to buy limited stock at the same time.

The goal is to prevent this problem:

```text
Stock becomes negative because too many buyers purchased the same limited item.
```

The solution uses:

- FastAPI
- Redis
- PostgreSQL
- SQLAlchemy
- Redis Lua scripts
- Database transactions
- SQLAlchemy `SELECT FOR UPDATE` locking

## Main Django Files

```text
flash_sale_app/views.py
```

This file holds the case-study page content.

```text
flash_sale_app/urls.py
```

This file connects `/flash-sale/` to the case-study view.

```text
templates/flash_sale_app/overview.html
```

This file controls the case-study page layout.

```text
static/css/flash_sale.css
```

This file controls the case-study page styling.

## Backend Files

The actual FastAPI backend is inside:

```text
flash_sale_app/api/
```

The backend README is here:

```text
flash_sale_app/api/README.md
```

Open that file in PyCharm to understand:

- the normal user website
- `/docs`
- `/health`
- `POST /products`
- `POST /checkout`
- Redis and PostgreSQL
- why stock becomes zero
- why Docker is useful

## Normal Demo Website

The FastAPI backend also has a normal user-facing demo website:

```text
http://127.0.0.1:8001/
```

Use that page when you want to test the buying flow without using Swagger.
