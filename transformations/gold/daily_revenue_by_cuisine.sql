-- Gold layer: revenue per delivery day per cuisine.
-- Joins validated silver deliveries with the restaurants dimension on restaurant_id.
CREATE OR REFRESH MATERIALIZED VIEW daily_revenue_by_cuisine
COMMENT 'Daily revenue and delivery count per cuisine from validated deliveries'
CLUSTER BY (delivery_date, cuisine)
AS SELECT
  date(order_ts) AS delivery_date,
  r.cuisine AS cuisine,
  COUNT(*) AS delivery_count,
  SUM(d.order_amount) AS total_revenue
FROM deliveries_silver d
JOIN workspace.default.restaraunts r
  ON d.restaurant_id = r.restaurant_id
GROUP BY ALL;