-- Daily revenue, in currency units (stored in integer cents)
SELECT order_date, COUNT(*) AS orders, SUM(quantity) AS units,
       SUM(quantity * unit_cents)/100.0 AS revenue
FROM orders GROUP BY order_date ORDER BY order_date;
-- Product performance
SELECT product_id, SUM(quantity) AS units, SUM(quantity * unit_cents)/100.0 AS revenue
FROM orders GROUP BY product_id ORDER BY revenue DESC;
-- Batch lineage and data quality
SELECT source, accepted, rejected FROM batches ORDER BY rowid;
SELECT reason, COUNT(*) AS rows FROM quarantine GROUP BY reason;
