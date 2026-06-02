from datetime import datetime

from pydantic import BaseModel, Field


class ProductCreate(BaseModel):
    sku: str = Field(min_length=2, max_length=80)
    name: str = Field(min_length=2, max_length=160)
    stock: int = Field(ge=0)
    price_cents: int = Field(gt=0)
    flash_price_cents: int | None = Field(default=None, gt=0)
    image_url: str | None = Field(default=None, max_length=500)
    sale_start: datetime | None = None
    sale_end: datetime | None = None


class ProductUpdate(BaseModel):
    sku: str | None = Field(default=None, min_length=2, max_length=80)
    name: str | None = Field(default=None, min_length=2, max_length=160)
    price_cents: int | None = Field(default=None, gt=0)
    flash_price_cents: int | None = Field(default=None, gt=0)
    image_url: str | None = Field(default=None, max_length=500)
    sale_start: datetime | None = None
    sale_end: datetime | None = None


class StockUpdate(BaseModel):
    stock: int = Field(ge=0)
    reason: str = Field(default='admin_update', min_length=2, max_length=60)


class ProductRead(BaseModel):
    id: int
    sku: str
    name: str
    stock: int
    price_cents: int
    flash_price_cents: int | None = None
    image_url: str | None = None
    sale_start: datetime | None = None
    sale_end: datetime | None = None
    created_at: datetime | None = None

    model_config = {'from_attributes': True}


class CheckoutRequest(BaseModel):
    product_id: int = Field(gt=0)
    quantity: int = Field(gt=0, le=10)
    customer_email: str = Field(min_length=5, max_length=255)
    idempotency_key: str = Field(min_length=8, max_length=120)


class CheckoutResponse(BaseModel):
    order_id: int
    product_id: int
    quantity: int
    status: str
    remaining_stock: int


class StockResponse(BaseModel):
    product_id: int
    stock: int


class OrderRead(BaseModel):
    id: int
    product_id: int
    quantity: int
    customer_email: str
    status: str
    total_price_cents: int
    created_at: datetime | None = None

    model_config = {'from_attributes': True}


class InventoryLogRead(BaseModel):
    id: int
    product_id: int
    change_amount: int
    reason: str
    created_at: datetime | None = None

    model_config = {'from_attributes': True}


class DemoResetRequest(BaseModel):
    stock: int = Field(default=10, ge=0, le=1000)


class DemoRushRequest(BaseModel):
    buyers: int = Field(default=25, ge=1, le=500)
    stock: int = Field(default=10, ge=0, le=1000)


class DemoRushResponse(BaseModel):
    buyers: int
    starting_stock: int
    confirmed: int
    rejected: int
    remaining_stock: int
