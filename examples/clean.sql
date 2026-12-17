CREATE TABLE customers (id integer PRIMARY KEY);
CREATE TABLE orders (id integer, customer_id integer REFERENCES customers(id));
ALTER TABLE orders ADD PRIMARY KEY (id);
CREATE INDEX ON orders (customer_id);
