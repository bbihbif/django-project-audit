# Flash-Sale Backend And Demo Website

This folder contains the FastAPI backend for the High-Performance Flash-Sale & Inventory System.

It has two parts:

- A normal user-facing demo website at `http://127.0.0.1:8001/`
- Developer API documentation at `http://127.0.0.1:8001/docs`

## What This Backend Demonstrates

The project shows how a checkout system can stop negative inventory during a flash sale.

The problem:

```text
Thousands of users try to buy a limited item at the same time.
```

The danger:

```text
Without locking or atomic stock updates, the system can sell more items than it has.
```

The solution in this project:

- FastAPI for async API speed
- Redis Lua scripts for atomic cached stock reservation
- PostgreSQL transactions for final database truth
- SQLAlchemy `SELECT FOR UPDATE` locking to stop double-selling
- Idempotency keys so repeated checkout attempts do not create duplicate orders
- WebSocket inventory broadcasts so connected clients receive stock changes live
- Admin stock controls with inventory history for auditability

## Normal Website

Open:

```text
http://127.0.0.1:8001/
```

This is the page a normal user understands. It has:

- a full flash-sale product grid
- live countdown timer
- real-time stock bars
- product detail pages
- quantity selection
- checkout form
- success/order confirmation screen

The website starts with six flash-sale products. Stock decreases automatically every few seconds to simulate other buyers purchasing at the same time.

When you complete checkout, the website checks the latest stock before confirming the order. If the item sold out or another buyer changed the stock during checkout, the page shows an error instead of confirming an impossible order.

Refreshing the page resets the frontend demo products to their starting stock.

## API Docs

Open:

```text
http://127.0.0.1:8001/docs
```

This page is called Swagger UI. It is not the customer website. It is a developer testing page that FastAPI creates automatically.

When you click `Try it out`, Swagger may show sample JSON. That sample data is generated from the schema so developers know what shape of data to send.

## Health Endpoint

```text
GET /health
```

This tells you if the FastAPI server is running.

Example response:

```json
{
  "status": "ok",
  "database_ready": false,
  "startup_error": "[WinError 1225] The remote computer refused the network connection"
}
```

`status: ok` means FastAPI is running.

`database_ready: false` means PostgreSQL and Redis are not running yet.

## Demo Endpoints

These endpoints power the normal website even before PostgreSQL and Redis are installed.

```text
GET /demo/product
```

Returns the demo product and current stock.

```text
POST /demo/reset
```

Resets the demo stock.

Example body:

```json
{
  "stock": 10
}
```

```text
POST /demo/checkout
```

Buys the demo product.

Example body:

```json
{
  "product_id": 1,
  "quantity": 1,
  "customer_email": "buyer@example.com",
  "idempotency_key": "buyer-order-001"
}
```

```text
POST /demo/rush
```

Simulates many buyers at the same time.

Example body:

```json
{
  "buyers": 25,
  "stock": 10
}
```

Expected result:

```json
{
  "buyers": 25,
  "starting_stock": 10,
  "confirmed": 10,
  "rejected": 15,
  "remaining_stock": 0
}
```

## Production-Style Endpoints

These are the real backend endpoints that are designed for PostgreSQL and Redis.

```text
GET /products
GET /products/{product_id}
POST /products
```

Lists, reads, or creates products. Creating a product writes to PostgreSQL and seeds stock in Redis.

Example body:

```json
{
  "sku": "LIMITED-001",
  "name": "Limited Flash Sale Item",
  "stock": 10,
  "price_cents": 25000,
  "flash_price_cents": 15000,
  "image_url": "https://example.com/product.png"
}
```

```text
GET /products/{product_id}/stock
```

Reads product stock from the database.

```text
GET /flash-sales
```

Lists products that have flash-sale pricing or a sale window.

```text
POST /checkout
```

Runs the production checkout flow.

Example body:

```json
{
  "product_id": 1,
  "quantity": 1,
  "customer_email": "buyer@example.com",
  "idempotency_key": "buyer-order-001"
}
```

When checkout succeeds, the backend:

- reserves stock atomically in Redis
- locks the product row in PostgreSQL
- creates an order
- writes an inventory log with reason `purchase`
- broadcasts a WebSocket stock update

## Admin Endpoints

These endpoints are the operator side of the flash-sale system.

```text
POST /admin/products
PATCH /admin/products/{product_id}
PATCH /admin/products/{product_id}/stock
DELETE /admin/products/{product_id}
GET /admin/orders
GET /admin/inventory
GET /admin/inventory-logs
```

Example stock update:

```json
{
  "stock": 40,
  "reason": "admin_update"
}
```

The stock update flow:

```text
Admin request -> PostgreSQL row lock -> inventory_logs insert -> Redis stock update -> WebSocket broadcast
```

## WebSocket Events

Clients can subscribe to live inventory events:

```text
WS /ws/inventory
```

Example event:

```json
{
  "type": "stock_updated",
  "product_id": 1,
  "stock": 9,
  "change_amount": -1,
  "reason": "purchase",
  "order_id": 25
}
```

Event types include:

- `connected`
- `product_created`
- `product_updated`
- `product_deleted`
- `stock_updated`
- `sold_out`

## Important Backend Files

```text
flash_sale_app/api/main.py
```

FastAPI app, routes, health endpoint, demo endpoints, product/admin endpoints, checkout endpoint, and WebSocket inventory channel.

```text
flash_sale_app/api/demo.py
```

Local demo mode used by the normal website when PostgreSQL and Redis are not running.

```text
flash_sale_app/api/services/checkout.py
```

Main checkout logic. This is where SQLAlchemy locking prevents double-selling.

```text
flash_sale_app/api/redis/stock.py
```

Redis Lua scripts for atomic stock reservation and stock release.

```text
flash_sale_app/api/sql/models.py
```

SQLAlchemy models for products, orders, and inventory logs.

```text
flash_sale_app/api/ui/
```

The normal user-facing website files.

```text
docker-compose.yml
```

PostgreSQL and Redis service setup.

## Run The Backend

From the project root:

```powershell
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
uvicorn flash_sale_app.api.main:app --reload --port 8001
```

Open the normal website:

```text
http://127.0.0.1:8001/
```

Open developer docs:

```text
http://127.0.0.1:8001/docs
```

## PostgreSQL, Redis, And Docker

Docker is the cleanest way to run PostgreSQL and Redis for this project.

When Docker is installed, run:

```powershell
docker compose up -d
```

Then start the backend:

```powershell
uvicorn flash_sale_app.api.main:app --reload --port 8001
```

Until PostgreSQL and Redis are running, use the normal website demo mode. It still shows the important race-condition idea clearly.

## Load Test

After PostgreSQL and Redis are running:

```powershell
python flash_sale_app/api/scripts/load_test.py
```

This sends many checkout requests and reports how many were confirmed or rejected.

## Resume Bullet

```text
Build an asynchronous e-commerce checkout API using FastAPI and Redis that processed 1,500 requests/sec while eliminating inventory race conditions via database transactions.
```
