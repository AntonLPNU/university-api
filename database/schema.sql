CREATE TABLE IF NOT EXISTS clients (
    client_id SERIAL PRIMARY KEY,
    full_name VARCHAR(120) NOT NULL,
    phone VARCHAR(20) UNIQUE NOT NULL,
    email VARCHAR(120) UNIQUE,
    address VARCHAR(200),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS cars (
    car_id SERIAL PRIMARY KEY,
    client_id INT NOT NULL REFERENCES clients(client_id) ON DELETE CASCADE,
    brand VARCHAR(60) NOT NULL,
    model VARCHAR(60) NOT NULL,
    license_plate VARCHAR(20) UNIQUE NOT NULL,
    vin VARCHAR(30) UNIQUE,
    car_year INT CHECK (car_year BETWEEN 1980 AND 2030),
    mileage INT CHECK (mileage >= 0)
);

CREATE TABLE IF NOT EXISTS orders (
    order_id SERIAL PRIMARY KEY,
    car_id INT NOT NULL REFERENCES cars(car_id) ON DELETE CASCADE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    planned_finish DATE,
    status VARCHAR(20) DEFAULT 'new' CHECK (status IN ('new', 'in_progress', 'done', 'cancelled')),
    problem_description TEXT NOT NULL,
    total_amount NUMERIC(10,2) DEFAULT 0 CHECK (total_amount >= 0)
);

CREATE TABLE IF NOT EXISTS performed_works (
    work_id SERIAL PRIMARY KEY,
    order_id INT NOT NULL REFERENCES orders(order_id) ON DELETE CASCADE,
    work_name VARCHAR(120) NOT NULL,
    mechanic_name VARCHAR(100),
    labor_hours NUMERIC(5,2) CHECK (labor_hours >= 0),
    price NUMERIC(10,2) CHECK (price >= 0),
    completed_at DATE
);

CREATE TABLE IF NOT EXISTS spare_parts (
    part_id SERIAL PRIMARY KEY,
    part_name VARCHAR(120) NOT NULL,
    article VARCHAR(40) UNIQUE NOT NULL,
    category VARCHAR(60),
    price NUMERIC(10,2) CHECK (price >= 0),
    stock_quantity INT DEFAULT 0 CHECK (stock_quantity >= 0),
    supplier VARCHAR(120)
);

CREATE TABLE IF NOT EXISTS order_spare_parts (
    order_part_id SERIAL PRIMARY KEY,
    order_id INT NOT NULL REFERENCES orders(order_id) ON DELETE CASCADE,
    part_id INT NOT NULL REFERENCES spare_parts(part_id),
    quantity INT NOT NULL CHECK (quantity > 0),
    sale_price NUMERIC(10,2) NOT NULL CHECK (sale_price >= 0),
    UNIQUE(order_id, part_id)
);

CREATE TABLE IF NOT EXISTS order_audit (
    audit_id SERIAL PRIMARY KEY,
    order_id INT REFERENCES orders(order_id) ON DELETE CASCADE,
    old_status VARCHAR(20),
    new_status VARCHAR(20),
    action_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    note TEXT
);

CREATE INDEX IF NOT EXISTS idx_cars_client_id ON cars(client_id);
CREATE INDEX IF NOT EXISTS idx_cars_license_plate ON cars(license_plate);
CREATE INDEX IF NOT EXISTS idx_orders_car_id ON orders(car_id);
CREATE INDEX IF NOT EXISTS idx_orders_status ON orders(status);
CREATE INDEX IF NOT EXISTS idx_works_order_id ON performed_works(order_id);
CREATE INDEX IF NOT EXISTS idx_order_parts_order_id ON order_spare_parts(order_id);
CREATE INDEX IF NOT EXISTS idx_order_parts_part_id ON order_spare_parts(part_id);
