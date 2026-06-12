# ER Diagram — StoreFront Management System

![ER diagram](er-diagram.png)

```mermaid
erDiagram
    USER ||--o{ PRODUCT : "sells (seller)"
    USER ||--o| CART : "owns (buyer)"
    USER ||--o{ ORDER : "places (buyer)"
    CART ||--o{ CART_ITEM : contains
    PRODUCT ||--o{ CART_ITEM : "added to"
    ORDER ||--o{ ORDER_ITEM : contains
    PRODUCT ||--o{ ORDER_ITEM : "purchased as"

    USER {
        bigint id PK
        varchar username UK
        varchar email
        varchar password "hashed"
        varchar role "seller | buyer"
    }

    PRODUCT {
        bigint id PK
        bigint seller_id FK "-> USER.id"
        varchar title
        text description
        varchar image "file path"
        decimal unit_price
        int quantity "available stock"
        datetime created_at
        datetime updated_at
    }

    CART {
        bigint id PK
        bigint buyer_id FK "-> USER.id, unique (one cart per buyer)"
        datetime created_at
    }

    CART_ITEM {
        bigint id PK
        bigint cart_id FK "-> CART.id"
        bigint product_id FK "-> PRODUCT.id"
        int quantity
    }

    ORDER {
        bigint id PK
        bigint buyer_id FK "-> USER.id"
        varchar status
        datetime created_at
    }

    ORDER_ITEM {
        bigint id PK
        bigint order_id FK "-> ORDER.id"
        bigint product_id FK "-> PRODUCT.id (PROTECT)"
        int quantity
        decimal unit_price "snapshot at purchase time"
    }
```

## Design notes

- **USER** uses a single table with a `role` column (`seller`/`buyer`) instead of separate tables — both share identical auth fields, and role-based access is enforced at the API permission layer.
- **CART ↔ PRODUCT** and **ORDER ↔ PRODUCT** are many-to-many relationships, realized through the junction tables `CART_ITEM` and `ORDER_ITEM`.
- **CART_ITEM** has a unique constraint on (`cart_id`, `product_id`) so the same product appears once per cart with an adjustable quantity.
- **ORDER_ITEM.unit_price** snapshots the price at purchase time, so sellers editing a product later cannot change historical order totals. `product_id` uses `PROTECT` so a product referenced by past orders cannot be hard-deleted accidentally.
- Stock decrement happens transactionally at checkout: each `ORDER_ITEM.quantity` is subtracted from `PRODUCT.quantity` inside a single DB transaction with row locking to prevent overselling.
