CREATE TABLE customers (
    id bigint PRIMARY KEY,
    email text NOT NULL UNIQUE
);

CREATE TABLE orders (
    id bigint PRIMARY KEY,
    customer_id bigint NOT NULL REFERENCES customers(id),
    created_at timestamp NOT NULL
);

CREATE TABLE order_items (
    order_id bigint NOT NULL REFERENCES orders(id),
    sku text NOT NULL,
    quantity integer NOT NULL
);

CREATE INDEX orders_created_at ON orders(created_at);
CREATE INDEX orders_by_date ON orders(created_at);
