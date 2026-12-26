CREATE TABLE stores(store_id int primary key, store_name text, city text, state text, opened_on date, opens_at time, closes_at time, weekly_off text, phone text, has_experience_zone boolean);
CREATE TABLE products(product_id int primary key, product_name text, category text, material text, warranty_months int, assembly_included boolean, status text, launched_on date);
CREATE TABLE variants(variant_id int primary key, product_id int references products, sku text, size text, colour text, mrp int, sale_price int, is_sellable boolean);
CREATE TABLE stock(store_id int references stores, variant_id int references variants, qty_available int, last_restocked_on date, primary key(store_id,variant_id));
CREATE TABLE customers(customer_id int primary key, full_name text, city text, mobile text, member_since date, loyalty_tier text);
CREATE TABLE orders(order_id int primary key, customer_id int references customers, store_id int references stores, order_date date, status text, promised_delivery date, delivered_on date, payment_mode text, order_total int);
CREATE TABLE order_items(line_id int primary key, order_id int references orders, variant_id int references variants, qty int, unit_price int);
CREATE TABLE policies(policy_key text primary key, policy_text text);
