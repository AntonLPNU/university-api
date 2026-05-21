CREATE OR REPLACE FUNCTION check_part_stock_fn()
RETURNS TRIGGER AS $$
DECLARE
    current_stock INT;
BEGIN
    SELECT stock_quantity INTO current_stock
    FROM spare_parts
    WHERE part_id = NEW.part_id;

    IF current_stock < NEW.quantity THEN
        RAISE EXCEPTION 'Not enough spare parts in stock';
    END IF;

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_check_part_stock
BEFORE INSERT ON order_spare_parts
FOR EACH ROW
EXECUTE FUNCTION check_part_stock_fn();

CREATE OR REPLACE FUNCTION decrease_part_stock_fn()
RETURNS TRIGGER AS $$
BEGIN
    UPDATE spare_parts
    SET stock_quantity = stock_quantity - NEW.quantity
    WHERE part_id = NEW.part_id;

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_decrease_part_stock
AFTER INSERT ON order_spare_parts
FOR EACH ROW
EXECUTE FUNCTION decrease_part_stock_fn();

CREATE OR REPLACE FUNCTION audit_order_status_fn()
RETURNS TRIGGER AS $$
BEGIN
    IF OLD.status IS DISTINCT FROM NEW.status THEN
        INSERT INTO order_audit(order_id, old_status, new_status, note)
        VALUES (NEW.order_id, OLD.status, NEW.status, 'Змінено статус замовлення');
    END IF;

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_audit_order_status
AFTER UPDATE OF status ON orders
FOR EACH ROW
EXECUTE FUNCTION audit_order_status_fn();

CREATE OR REPLACE FUNCTION order_total(p_order_id INT)
RETURNS NUMERIC AS $$
DECLARE
    total NUMERIC;
BEGIN
    SELECT
        COALESCE((SELECT SUM(price) FROM performed_works WHERE order_id = p_order_id), 0)
        +
        COALESCE((SELECT SUM(quantity * sale_price) FROM order_spare_parts WHERE order_id = p_order_id), 0)
    INTO total;

    RETURN total;
END;
$$ LANGUAGE plpgsql;

CREATE OR REPLACE FUNCTION order_details(p_order_id INT)
RETURNS TABLE(item_type TEXT, item_name TEXT, qty NUMERIC, amount NUMERIC) AS $$
BEGIN
    RETURN QUERY
    SELECT 'work', w.work_name, w.labor_hours, w.price
    FROM performed_works w
    WHERE w.order_id = p_order_id
    UNION ALL
    SELECT 'part', p.part_name, osp.quantity::NUMERIC, osp.quantity * osp.sale_price
    FROM order_spare_parts osp
    JOIN spare_parts p ON osp.part_id = p.part_id
    WHERE osp.order_id = p_order_id;
END;
$$ LANGUAGE plpgsql;

CREATE OR REPLACE VIEW active_orders_view AS
SELECT
    o.order_id,
    c.full_name,
    car.brand,
    car.model,
    car.license_plate,
    o.status,
    order_total(o.order_id) AS total
FROM orders o
JOIN cars car ON o.car_id = car.car_id
JOIN clients c ON car.client_id = c.client_id
WHERE o.status IN ('new', 'in_progress');
